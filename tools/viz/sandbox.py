"""Football Physics Sandbox — Local Web Studio Backend (`tools/viz/sandbox.py`).

Launches a local multithreaded HTTP server backed directly by the Mainn C++/Python
physics engine (`native/`, `physics/`, `movement/`, `body/`, `ball/`).

Usage:
    py -3.12 tools/viz/sandbox.py [--port 8765] [--no-browser]
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
import threading
import time
import traceback
import urllib.parse
import urllib.request
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ARGV = sys.argv[1:]  # scenes.py / check helpers overwrite sys.argv on import

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import native  # Ensure C++ engine library builds/loads upfront
import controls
import geometry
import mesh
import scientific_benchmarks as sb

THREE_CDN = 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.min.js'
THREE_CACHE = ROOT / 'native' / '__pycache__' / 'three.module.min.js'
STUDIO_HTML = HERE / 'studio.html'


def ensure_three_js() -> bytes:
    THREE_CACHE.parent.mkdir(parents=True, exist_ok=True)
    if not THREE_CACHE.exists():
        urllib.request.urlretrieve(THREE_CDN, THREE_CACHE)
    return THREE_CACHE.read_bytes()


class SandboxState:
    def __init__(self):
        self.lock = threading.Lock()
        self.jobs: dict[str, dict] = {}
        self.runs: dict[str, dict] = {}
        self.active_job_id: str | None = None
        self.exporter = mesh.VideoExporter()
        self.export_thread: threading.Thread | None = None

    def _prune_runs(self, keep: int = 6):
        while len(self.runs) > keep:
            oldest = next(iter(self.runs))
            self.runs.pop(oldest, None)

    def start_simulation(self, cfg_a: dict, cfg_b: dict | None = None) -> str:
        job_id = uuid.uuid4().hex[:10]
        cancel_ev = threading.Event()
        with self.lock:
            if self.active_job_id and self.active_job_id in self.jobs:
                prev = self.jobs[self.active_job_id]
                if prev['status'] == 'running':
                    prev['cancel'].set()
            job = {
                'id': job_id,
                'status': 'running',
                'progress': 0.02,
                'message': 'Starting 240 Hz physics engine…',
                'cancel': cancel_ev,
                'result': None,
                'error': None,
            }
            self.jobs[job_id] = job
            self.active_job_id = job_id
            while len(self.jobs) > 12:
                old_k = next(iter(self.jobs))
                if old_k != job_id:
                    self.jobs.pop(old_k, None)

        def worker():
            try:
                def run_one(cfg: dict, label_prefix: str, p_offset: float, p_scale: float):
                    def prog(p: float, msg: str):
                        job['progress'] = round(p_offset + p * p_scale, 3)
                        job['message'] = f'{label_prefix}{msg}'

                    out = controls.run(cfg, cancel_event=cancel_ev, progress_cb=prog)
                    run_id = uuid.uuid4().hex[:10]
                    with self.lock:
                        self.runs[run_id] = {
                            'id': run_id,
                            'config': copy.deepcopy(cfg),
                            'packed': out['packed'],
                            'overlays': out['overlays'],
                            'telemetry': out['telemetry'],
                        }
                        self._prune_runs(keep=6)
                    return {
                        'run_id': run_id,
                        'capsule_floats': int(out['packed'].size),
                        'overlays': out['overlays'],
                        'telemetry': out['telemetry'],
                        'benchmark': out.get('benchmark'),
                        'timing': out['timing'],
                    }

                if cfg_b is not None:
                    res_a = run_one(cfg_a, '[A] ', 0.0, 0.5)
                    res_b = run_one(cfg_b, '[B] ', 0.5, 0.5)
                    job['result'] = {'run_a': res_a, 'run_b': res_b}
                else:
                    res_a = run_one(cfg_a, '', 0.0, 1.0)
                    job['result'] = {'run_a': res_a, 'run_b': None}

                job['progress'] = 1.0
                job['message'] = 'Ready'
                job['status'] = 'done'
            except InterruptedError:
                job['status'] = 'cancelled'
                job['message'] = 'Cancelled'
            except Exception as exc:
                traceback.print_exc()
                job['status'] = 'error'
                job['error'] = f'{type(exc).__name__}: {exc}'
                job['message'] = job['error']

        t = threading.Thread(target=worker, daemon=True)
        t.start()
        return job_id

    def cancel(self, target: str = 'all'):
        with self.lock:
            if target in ('all', 'sim') and self.active_job_id in self.jobs:
                self.jobs[self.active_job_id]['cancel'].set()
        if target in ('all', 'export'):
            self.exporter.cancel()


STATE = SandboxState()


class StudioHandler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, fmt, *args):
        pass

    def _send_bytes(self, status: int, content_type: str, payload: bytes, extra_headers: dict | None = None):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(payload)))
        self.send_header('Cache-Control', 'no-store')
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(payload)

    def _send_json(self, status: int, obj: dict):
        data = json.dumps(obj, separators=(',', ':')).encode('utf-8')
        self._send_bytes(status, 'application/json; charset=utf-8', data)

    def _read_body(self) -> bytes:
        length = int(self.headers.get('Content-Length', '0'))
        return self.rfile.read(length) if length > 0 else b''

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        try:
            if path in ('/', '/index.html'):
                html_bytes = STUDIO_HTML.read_bytes()
                self._send_bytes(200, 'text/html; charset=utf-8', html_bytes)
                return

            if path == '/three.module.js':
                js_bytes = ensure_three_js()
                self._send_bytes(
                    200, 'application/javascript; charset=utf-8', js_bytes,
                    {'Cache-Control': 'public, max-age=86400'},
                )
                return

            if path == '/api/init':
                self._send_json(200, {
                    'ok': True,
                    'archetypes': controls.ARCHETYPES,
                    'gait_styles': controls.GAIT_STYLE_LABELS,
                    'categories': controls.CATEGORY_ORDER,
                    'tiers': sb.TIER_LABELS,
                    'suites': {k: {'title': v['title'], 'tier': v['tier'], 'citation': v['citation']} for k, v in sb.STRATA_SUITES.items()},
                    'presets': controls.discover_presets(),
                    'default_config': controls.default_config(),
                })
                return

            if path == '/api/preset':
                pid = (qs.get('id') or [''])[0]
                data = controls.extract_preset_config(pid)
                self._send_json(200, {'ok': True, **data})
                return

            if path == '/api/job':
                jid = (qs.get('id') or [''])[0]
                job = STATE.jobs.get(jid)
                if not job:
                    self._send_json(404, {'ok': False, 'message': 'Job not found'})
                    return
                self._send_json(200, {
                    'ok': True,
                    'id': job['id'],
                    'status': job['status'],
                    'progress': job['progress'],
                    'message': job['message'],
                    'error': job['error'],
                    'result': job['result'] if job['status'] == 'done' else None,
                })
                return

            if path == '/api/capsules':
                rid = (qs.get('run_id') or [''])[0]
                run = STATE.runs.get(rid)
                if not run:
                    self._send_json(404, {'ok': False, 'message': 'Run buffer expired'})
                    return
                raw = run['packed'].tobytes()
                self._send_bytes(200, 'application/octet-stream', raw)
                return

            if path == '/api/export_status':
                self._send_json(200, {'ok': True, **STATE.exporter.state})
                return

            if path.startswith('/exports/'):
                fname = Path(urllib.parse.unquote(path[len('/exports/'):])).name
                fpath = (mesh.EXPORT_DIR / fname).resolve()
                if not fpath.exists() or fpath.parent != mesh.EXPORT_DIR.resolve():
                    self._send_json(404, {'ok': False, 'message': 'Export file not found'})
                    return
                self._send_bytes(
                    200, 'video/mp4', fpath.read_bytes(),
                    {'Content-Disposition': f'attachment; filename="{fpath.name}"'},
                )
                return

            self._send_json(404, {'ok': False, 'message': f'Not found: {path}'})
        except Exception as exc:
            traceback.print_exc()
            self._send_json(500, {'ok': False, 'message': f'{type(exc).__name__}: {exc}'})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        try:
            raw = self._read_body()
            if path == '/api/simulate':
                payload = json.loads(raw.decode('utf-8'))
                cfg_a = payload['config']
                cfg_b = payload.get('compare_config')
                job_id = STATE.start_simulation(cfg_a, cfg_b)
                self._send_json(200, {'ok': True, 'job_id': job_id})
                return

            if path == '/api/cancel':
                payload = json.loads(raw.decode('utf-8')) if raw else {}
                STATE.cancel(payload.get('target', 'all'))
                self._send_json(200, {'ok': True})
                return

            if path == '/api/export_upload':
                speed = float((qs.get('speed') or ['1.0'])[0])
                rid = (qs.get('run_id') or [''])[0]
                cfg = STATE.runs[rid]['config'] if rid in STATE.runs else controls.default_config()
                base_fps = float(cfg.get('fps', 60))
                out_path = STATE.exporter.encode_jpeg_stream(raw, cfg, fps=base_fps * max(0.1, min(2.0, speed)))
                self._send_json(200, {
                    'ok': True,
                    'filename': out_path.name,
                    'url': f'/exports/{urllib.parse.quote(out_path.name)}',
                })
                return

            if path == '/api/export_headless':
                payload = json.loads(raw.decode('utf-8'))
                rid = payload.get('run_id', '')
                run = STATE.runs.get(rid)
                if not run:
                    self._send_json(404, {'ok': False, 'message': 'Run simulation first before exporting.'})
                    return
                if STATE.exporter.state['busy']:
                    self._send_json(409, {'ok': False, 'message': 'Another video export is already running.'})
                    return

                yaw = float(payload.get('yaw_deg', -75.0))
                pitch = float(payload.get('pitch_deg', 18.0))
                scale = float(payload.get('scale', 95.0))
                speed = float(payload.get('playback_speed', 1.0))

                def bg_export():
                    try:
                        STATE.exporter.export_headless_mp4(
                            run['packed'], run['overlays'], run['config'],
                            yaw_deg=yaw, pitch_deg=pitch, scale=scale, playback_speed=speed,
                        )
                    except Exception as e:
                        print('Export error:', e)

                STATE.export_thread = threading.Thread(target=bg_export, daemon=True)
                STATE.export_thread.start()
                self._send_json(200, {'ok': True, 'started': True})
                return

            self._send_json(404, {'ok': False, 'message': f'Unknown endpoint: {path}'})
        except RuntimeError as exc:
            self._send_json(409, {'ok': False, 'message': str(exc)})
        except Exception as exc:
            traceback.print_exc()
            self._send_json(500, {'ok': False, 'message': f'{type(exc).__name__}: {exc}'})


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(prog='sandbox.py', description='Football Physics Sandbox — Local Web Studio')
    parser.add_argument('--host', default='127.0.0.1', help='Bind host (default: 127.0.0.1)')
    parser.add_argument('--port', type=int, default=8765, help='Bind port (default: 8765)')
    parser.add_argument('--no-browser', action='store_true', help='Do not auto-open web browser')
    args = parser.parse_args(ARGV if argv is None else argv)

    print('Verifying native C++ physics engine…', flush=True)
    lib_path = native.build()
    native.library()
    print(f'Loaded native engine: {lib_path.name}', flush=True)

    server = ThreadingHTTPServer((args.host, args.port), StudioHandler)
    actual_port = server.server_address[1]
    url = f'http://{args.host}:{actual_port}'
    print(f'Football Physics Sandbox running at {url}', flush=True)
    if not args.no_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nShutting down sandbox…')
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
