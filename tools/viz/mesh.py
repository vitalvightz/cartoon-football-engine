"""Non-overlapping MP4 video export with unique descriptive filenames.

Supports:
1. Remuxing/transcoding live Three.js WebGL capture streams (`webm`/`mp4`) into
   universal H.264 `.mp4` (`yuv420p`, `+faststart`) via `ffmpeg`.
2. Pure-Python server-side software rendering directly from packed engine capsule
   frames to H.264 `.mp4` via `ffmpeg` (works headlessly without a browser GPU).
"""
from __future__ import annotations

import datetime as dt
import math
import re
import shutil
import subprocess
import threading
import uuid
from pathlib import Path
from typing import Callable

import numpy as np

EXPORT_DIR = Path(__file__).resolve().parent / 'exports'
_EXPORT_LOCK = threading.Lock()


def ffmpeg_path() -> str:
    found = shutil.which('ffmpeg')
    if found:
        return found
    import sys
    candidate = Path(sys.executable).resolve().parent / 'Scripts' / 'ffmpeg.exe'
    if candidate.exists():
        return str(candidate)
    raise RuntimeError('ffmpeg executable not found on PATH')


def make_video_filename(cfg: dict, suffix: str = '.mp4') -> str:
    """Create a unique, descriptive filename: YYYYMMDD_HHMMSS_<scenario>_<players>_<dur>s_<id>.mp4"""
    stamp = dt.datetime.now().strftime('%Y%m%d_%H%M%S')
    preset = cfg.get('preset_id') or 'custom'
    count = max(1, min(3, int(cfg.get('player_count', 2))))
    slots = ('a', 'b', 'c')[:count]
    tags = []
    for k in slots:
        p = cfg.get('players', {}).get(k, {})
        arch = p.get('archetype') or 'Player'
        style = p.get('running_style')
        tag = arch if style in (None, '', 'Automatic') else f'{arch}-{style}'
        tags.append(tag)
    dur = float(cfg.get('duration_s', 3.0))
    raw = f"{stamp}_{preset}_{'_vs_'.join(tags)}_{dur:.1f}s_{uuid.uuid4().hex[:6]}"
    clean = re.sub(r'[^a-zA-Z0-9._-]+', '_', raw).strip('_')
    return clean + suffix


def render_packed_frame_rgb(
    capsules: np.ndarray,
    ball_row: list[float],
    *,
    width: int = 960,
    height: int = 540,
    yaw_deg: float = -75.0,
    pitch_deg: float = 18.0,
    scale: float = 95.0,
    centre: tuple[float, float] = (30.0, 34.0),
) -> np.ndarray:
    """Fast vectorized CPU capsule rasterizer for headless MP4 export."""
    cx, cy = centre
    y_rad, p_rad = math.radians(yaw_deg), math.radians(pitch_deg)
    d = np.array([math.cos(y_rad) * math.cos(p_rad), math.sin(y_rad) * math.cos(p_rad), math.sin(p_rad)])
    r = np.array([-math.sin(y_rad), math.cos(y_rad), 0.0])
    u = np.cross(d, r)
    o = np.array([cx, cy, 0.0])
    base = height * 0.22

    Y, X = np.mgrid[0:height, 0:width]
    a = (X - width / 2.0) / scale
    b = ((height - base) - Y) / scale
    mat = np.array([[r[0], r[1]], [u[0], u[1]]])
    if abs(np.linalg.det(mat)) > 1e-8:
        inv = np.linalg.inv(mat)
        gx = cx + inv[0, 0] * a + inv[0, 1] * b
        gy = cy + inv[1, 0] * a + inv[1, 1] * b
        stripe = (np.floor(gx / 3.0) % 2 == 0)[..., None]
        img = np.where(stripe, np.array((74.0, 134.0, 82.0)), np.array((66.0, 122.0, 74.0)))
        pitch_line = (
            (np.abs(gx) < 0.06) | (np.abs(gx - 105.0) < 0.06) | (np.abs(gx - 52.5) < 0.06)
            | (np.abs(gy) < 0.06) | (np.abs(gy - 68.0) < 0.06)
        ) & (gx >= -0.2) & (gx <= 105.2) & (gy >= -0.2) & (gy <= 68.2)
        grid = (np.minimum(np.abs(gx - np.round(gx)), np.abs(gy - np.round(gy))) < 0.012)
        img[grid] = (86.0, 148.0, 94.0)
        img[pitch_line] = (232.0, 238.0, 232.0)
        if pitch_deg < 60.0:
            fade = np.clip((b - 1.2) / 3.5, 0.0, 1.0)[..., None]
            img = img * (1.0 - fade) + np.array((24.0, 32.0, 44.0)) * fade
    else:
        img = np.full((height, width, 3), (68.0, 126.0, 76.0))

    Z = np.full((height, width), -1e9, dtype=np.float64)
    light = d * 0.55 + u * 0.70 - r * 0.35
    light /= np.linalg.norm(light)
    lr, lu, ld = float(light @ r), float(light @ u), float(light @ d)

    # Append ball as sphere capsule
    bx, by, bz = ball_row[:3]
    ball_cap = np.array([[bx, by, bz, 0.11, bx, by, bz, 0.11, float((248 << 16) | (248 << 8) | 248), 9.0]], dtype=np.float32)
    all_caps = np.vstack([capsules, ball_cap]) if len(capsules) else ball_cap

    for row in all_caps:
        p0 = row[0:3].astype(np.float64)
        p1 = row[4:7].astype(np.float64)
        ra, rb = float(row[3]), float(row[7])
        rgb_int = int(row[8])
        col = np.array(((rgb_int >> 16) & 255, (rgb_int >> 8) & 255, rgb_int & 255), dtype=np.float64)
        is_ball = row[9] > 8.0

        seg_len = float(np.linalg.norm(p1 - p0))
        steps = max(1, int(seg_len / 0.014) + 1) if seg_len > 1e-5 else 1
        for s_idx in range(steps):
            f = s_idx / (steps - 1) if steps > 1 else 0.0
            q = p0 + (p1 - p0) * f
            R = max(1.2, (ra + (rb - ra) * f) * scale)
            v = q - o
            px = width / 2.0 + float(v @ r) * scale
            py = (height - base) - float(v @ u) * scale
            pz = float(v @ d)
            x0, x1 = max(0, int(px - R)), min(width, int(px + R) + 2)
            y0, y1 = max(0, int(py - R)), min(height, int(py + R) + 2)
            if x0 >= x1 or y0 >= y1:
                continue
            dx = (X[y0:y1, x0:x1] - px) / R
            dy = (py - Y[y0:y1, x0:x1]) / R
            q2 = 1.0 - dx * dx - dy * dy
            m = q2 > 0.0
            if not np.any(m):
                continue
            dz = np.sqrt(np.where(m, q2, 0.0))
            zz = pz + dz * R / scale
            m &= zz > Z[y0:y1, x0:x1]
            if not np.any(m):
                continue
            l_val = np.clip(dx * lr + dy * lu + dz * ld, 0.0, 1.0)
            shaded = col * (0.48 + 0.56 * l_val)[..., None]
            if is_ball:
                pat = (np.sin(dx * 7.0) * np.sin(dy * 7.0) * dz) > 0.35
                shaded = np.where(pat[..., None], shaded * 0.2, shaded)
            img[y0:y1, x0:x1][m] = np.clip(shaded, 0.0, 255.0)[m]
            Z[y0:y1, x0:x1][m] = zz[m]

    return img.astype(np.uint8)


class VideoExporter:
    """Thread-safe non-overlapping MP4 exporter with progress and cancellation."""

    def __init__(self):
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        self.cancel_event = threading.Event()
        self.state = {'busy': False, 'progress': 0.0, 'message': 'Idle', 'filename': None}

    def cancel(self):
        self.cancel_event.set()

    def encode_jpeg_stream(self, concat_jpegs: bytes, cfg: dict, fps: float = 60.0) -> Path:
        """Encode concatenated JPEG frames from WebGL canvas into H.264 MP4 via ffmpeg image2pipe."""
        if not _EXPORT_LOCK.acquire(blocking=False):
            raise RuntimeError('Another video export is already in progress.')
        self.cancel_event.clear()
        self.state.update(busy=True, progress=0.85, message='Encoding H.264 MP4…', filename=None)
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        out_name = make_video_filename(cfg, '.mp4')
        out_path = EXPORT_DIR / out_name
        try:
            if not concat_jpegs:
                raise ValueError('No video frames captured')
            ff = ffmpeg_path()
            safe_fps = max(3.0, min(120.0, float(fps)))
            cmd = [
                ff, '-y', '-loglevel', 'error',
                '-f', 'image2pipe', '-c:v', 'mjpeg',
                '-framerate', f'{safe_fps:.3f}',
                '-i', '-',
                '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                str(out_path),
            ]
            res = subprocess.run(cmd, input=concat_jpegs, capture_output=True)
            if res.returncode != 0:
                err_txt = res.stderr.decode('utf-8', 'replace').strip()
                raise RuntimeError(f'ffmpeg failed: {err_txt or res.returncode}')
            self.state.update(busy=False, progress=1.0, message=f'Saved {out_name}', filename=out_name)
            return out_path
        except Exception:
            out_path.unlink(missing_ok=True)
            self.state.update(busy=False, progress=0.0, message='Export failed')
            raise
        finally:
            _EXPORT_LOCK.release()

    def export_headless_mp4(
        self,
        packed_buffer: np.ndarray,
        overlays: dict,
        cfg: dict,
        *,
        width: int = 960,
        height: int = 540,
        yaw_deg: float = -75.0,
        pitch_deg: float = 18.0,
        scale: float = 95.0,
        playback_speed: float = 1.0,
        progress_cb: Callable[[float, str], None] | None = None,
    ) -> Path:
        """Render packed engine geometry directly to H.264 MP4 via ffmpeg stdin pipe."""
        if not _EXPORT_LOCK.acquire(blocking=False):
            raise RuntimeError('Another video export is already in progress.')
        self.cancel_event.clear()
        EXPORT_DIR.mkdir(parents=True, exist_ok=True)
        out_name = make_video_filename(cfg, '.mp4')
        out_path = EXPORT_DIR / out_name
        fps = max(10, int(round(int(cfg.get('fps', 60)) * max(0.1, min(2.0, playback_speed)))))
        offsets = overlays['offsets']
        n_frames = len(offsets) - 1
        keys = overlays['keys']

        self.state.update(busy=True, progress=0.0, message=f'Rendering {n_frames} frames…', filename=None)
        proc = None
        try:
            ff = ffmpeg_path()
            cmd = [
                ff, '-y', '-loglevel', 'error',
                '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                '-s', f'{width}x{height}', '-r', str(fps),
                '-i', '-',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                str(out_path),
            ]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            assert proc.stdin is not None
            for i in range(n_frames):
                if self.cancel_event.is_set():
                    raise InterruptedError('Video export cancelled')
                caps_i = packed_buffer[offsets[i]:offsets[i + 1]]
                pts = [overlays['hud'][k][i][:2] for k in keys]
                cx = sum(p[0] for p in pts) / len(pts)
                cy = sum(p[1] for p in pts) / len(pts)
                rgb = render_packed_frame_rgb(
                    caps_i, overlays['ball'][i],
                    width=width, height=height, yaw_deg=yaw_deg,
                    pitch_deg=pitch_deg, scale=scale, centre=(cx, cy),
                )
                proc.stdin.write(rgb.tobytes())
                pct = (i + 1) / max(1, n_frames)
                self.state.update(progress=pct, message=f'Exporting frame {i + 1}/{n_frames}…')
                if progress_cb:
                    progress_cb(pct, self.state['message'])
            proc.stdin.close()
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f'ffmpeg exited with status {rc}')
            self.state.update(busy=False, progress=1.0, message=f'Exported {out_name}', filename=out_name)
            return out_path
        except Exception:
            if proc and proc.poll() is None:
                proc.kill()
            out_path.unlink(missing_ok=True)
            self.state.update(busy=False, progress=0.0, message='Export cancelled or failed')
            raise
        finally:
            _EXPORT_LOCK.release()
