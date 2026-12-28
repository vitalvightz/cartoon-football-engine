"""Agent / command-line front end of the sandbox. Same backend as the web studio (controls.run), no browser.

    py -3.12 tools/viz/lab.py list [-c CATEGORY] [-s TEXT] [--tier TIER]  find presets (counts only, until filtered)
    py -3.12 tools/viz/lab.py validate [PRESET ...] [--suite NAME] [--tier TIER]  evaluate against peer-reviewed ranges
    py -3.12 tools/viz/lab.py schema                              every editable key, choice and rating
    py -3.12 tools/viz/lab.py show PRESET [--set path=value ...]  the config a run would use (only what differs from defaults)
    py -3.12 tools/viz/lab.py run [PRESET ...] [--config F] [--set p=v ...] [--out F] [--video] [--png T]
    py -3.12 tools/viz/lab.py ab PRESET --b players.a.running_style=long_strider
    py -3.12 tools/viz/lab.py sweep PRESET --vary players.a.ratings.pace=70..99:10 --vary seed=0,1,2
    py -3.12 tools/viz/lab.py check FILE                          re-run a saved --out file; report any change
    py -3.12 tools/viz/lab.py metrics                             names of every measurement

docs/SANDBOX_GUIDE.md explains everything. Output is compact JSON on stdout; errors are {"error": ...} with exit status 2.
"""
import sys; ARGV = sys.argv[1:]   # the engine's scene helpers overwrite sys.argv on import
import argparse, concurrent.futures as cf, copy, fnmatch, hashlib, importlib.util, itertools, json, os, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
for p in (HERE.parent.parent, HERE):
    if str(p) not in sys.path: sys.path.insert(0, str(p))
import controls
import scientific_benchmarks as sb

HEADLINE = ('*.peak_speed_kmh,*.distance_m,*.peak_accel_mps2,*.splits_s.*,*.gate_entry.*,*.mean_stride_length_m,*.mean_stride_freq_hz,*.mean_gct_ms,'
            '*.braking_distance_m,*.peak_turn_rate_dps,*.peak_contact_force_n,*.peak_grf_n,*.peak_*_torque_nm,*.fell,interaction.peak_overlap_cm,interaction.peak_ball_speed_kmh')


def dump(obj): print(json.dumps(obj, separators=(',', ':'), default=str))
def short_hash(obj): return hashlib.sha1(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:12]


def flat(tel, nulls=False):
    """Every measurement as {'a.peak_speed_kmh': 34.2, 'interaction.peak_overlap_cm': 1.1, ...}; time series left out."""
    out = {}
    def walk(prefix, o):
        if isinstance(o, dict):
            for k, v in o.items(): walk(f'{prefix}.{k}' if prefix else k, v)
        elif o is not None or nulls: out[prefix] = o
    for k, p in tel['players'].items(): walk(k, {a: b for a, b in p.items() if a != 'series'})
    walk('interaction', tel['interaction']); out['duration_s'] = tel['duration_s']
    return out


def select(metrics, patterns):
    pats = HEADLINE if patterns == 'headline' else patterns
    if pats == 'all': return metrics
    pats = [q.removeprefix('players.') for q in pats.split(',')]
    return {k: v for k, v in metrics.items() if any(fnmatch.fnmatchcase(k, q) for q in pats)}


def load_measure(spec):
    """``file.py:function``: function(rows, telemetry, cfg) -> dict of your own measurements, from the engine's raw frames."""
    path, _, name = spec.rpartition(':')
    mod = importlib.util.spec_from_file_location('lab_measure', path); m = importlib.util.module_from_spec(mod); mod.loader.exec_module(m)
    return getattr(m, name)


def work(job):
    """One experiment, measured. Runs in this process or a worker; returns JSON-able results."""
    try:
        cfg = job['cfg']; res = controls.run(cfg, fps=job['fps'], build_geometry=False)
        tel = res['telemetry']; allm = flat(tel)
        out = dict(name=job['name'], cfg_hash=short_hash(cfg), result_hash=short_hash(allm), metrics=select(allm, job['metrics']), wall_s=res['timing']['total_s'])
        if job.get('return_all'): out['all_metrics'] = allm
        if job.get('measure'): out['custom'] = load_measure(job['measure'])(res['rows'], tel, cfg)
        if job.get('series'): out['series'] = {k: dict(p['series'], times=tel['times']) for k, p in tel['players'].items()}
        return out
    except Exception as e:
        return dict(name=job['name'], error=f'{type(e).__name__}: {e}')


def run_jobs(jobs):
    workers = min(os.cpu_count() or 1, len(jobs))
    if len(jobs) < 2 or workers < 2: return [work(j) for j in jobs]
    with cf.ProcessPoolExecutor(workers) as pool: return list(pool.map(work, jobs))


def specs_from(args):
    """[(name, full config)] from presets named, or a --config file (a config, a partial config with "extends", or a saved --out file)."""
    found = []
    for path in ([args.config] if args.config else []):
        data = json.load(sys.stdin if path == '-' else open(path, encoding='utf-8'))
        for i, r in enumerate(data['runs'] if 'runs' in data else [data]):
            found.append((r.get('name') or f'{Path(path).stem}#{i}', r.get('config', r)))
    found += [(t, {'extends': t}) for t in args.targets]
    if not found: found = [('custom', {})]
    sets = getattr(args, 'set', None) or []
    out = []
    for name, spec in found:
        cfg = controls.apply_overrides(controls.resolve_config(spec), sets)
        if getattr(args, 'free', False): cfg['use_preset_script'] = False
        out.append((name, cfg))
    return out


def job(name, cfg, args): return dict(name=name, cfg=cfg, fps=args.fps, metrics=args.metrics, measure=args.measure, series=args.series)


def numeric(v): return isinstance(v, (int, float)) and not isinstance(v, bool)


def delta(a, b):
    return {k: [a[k], b[k], round(b[k] - a[k], 6)] for k in a if k in b and numeric(a[k]) and numeric(b[k]) and a[k] != b[k]} | \
           {k: [a[k], b[k]] for k in a if k in b and not numeric(a[k]) and a[k] != b[k]}


def expand(raw):
    """'1,2,3' or '70..99:5' -> values (JSON, else text)."""
    if '..' in raw:
        lo, _, rest = raw.partition('..'); hi, _, step = rest.partition(':'); lo, hi, step = float(lo), float(hi), float(step or 1)
        n = int(round((hi - lo) / step)) + 1; vals = [lo + i * step for i in range(n)]
        return [int(v) if v == int(v) else round(v, 6) for v in vals]
    out = []
    for item in raw.split(','):
        try: out.append(json.loads(item))
        except ValueError: out.append(item)
    return out


def diff_from_default(cfg, base, path=''):
    out = {}
    for k, v in cfg.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            d = diff_from_default(v, base[k], f'{path}{k}.')
            if d: out[k] = d
        elif base.get(k) != v: out[k] = v
    return out


def cmd_list(a):
    items = controls.discover_presets()
    if a.category or a.search or a.tier or a.all:
        s = (a.search or '').lower()
        items = [
            i for i in items
            if (not a.category or a.category.lower() in i['category'].lower())
            and (not a.tier or i.get('tier') == a.tier)
            and s in f"{i['id']} {i['title']} {i['description']}".lower()
        ]
        return dump([[i['id'], i['category'], i.get('tier', 'exploratory'), i['title']] for i in items])
    cats = {}
    tiers = {}
    for i in items:
        cats[i['category']] = cats.get(i['category'], 0) + 1
        t = i.get('tier', 'exploratory')
        tiers[t] = tiers.get(t, 0) + 1
    dump(dict(presets=len(items), tiers=tiers, categories=cats,
              suites=list(sb.STRATA_SUITES),
              hint='list -c CATEGORY | list --tier validated | list -s TEXT | list --all; validate [--tier validated|estimate] [--suite NAME]'))


def _validate_one(meta):
    cfg = controls.extract_preset_config(meta['id'])['config']
    res = controls.run(cfg, fps=30, build_geometry=False)
    ev = sb.evaluate_benchmark(res['telemetry'], meta)
    ev['wall_s'] = res['timing']['total_s']
    return ev


def cmd_validate(a):
    t0 = time.perf_counter()
    if a.suite:
        if a.suite not in sb.STRATA_SUITES:
            raise KeyError(f'Unknown suite: {a.suite} (have: {sorted(sb.STRATA_SUITES)})')
        suite = sb.STRATA_SUITES[a.suite]
        base = controls.extract_preset_config(suite['preset_id'])['config']
        jobs = []
        for c in suite['cases']:
            run = job(c['name'], controls.apply_overrides(base, c['sets']), a)
            if run['metrics'] != 'all':
                display = HEADLINE if run['metrics'] == 'headline' else run['metrics']
                run['metrics'] = ','.join((display, *c['expected']))
            jobs.append(run)
        results = run_jobs(jobs)
        cases = []
        for c, r in zip(suite['cases'], results):
            if 'error' in r:
                cases.append(dict(name=c['name'], error=r['error']))
                continue
            checks = []
            for m, (lo, hi) in c['expected'].items():
                val = r['metrics'].get(m)
                ok = val is not None and lo <= val <= hi
                checks.append(dict(metric=m, actual=val, range=[lo, hi], in_range=ok))
            cases.append(dict(name=c['name'], metrics=r['metrics'], checks=checks, all_in_range=all(x['in_range'] for x in checks)))
        dump(dict(suite=a.suite, title=suite['title'], tier=suite['tier'], citation=suite['citation'],
                  cases=cases, wall_s=round(time.perf_counter() - t0, 2)))
        if any('error' in c for c in cases): sys.exit(2)
        return

    presets = controls.discover_presets()
    by_id = {p['id']: p for p in presets}
    if a.targets:
        selected = [by_id[t] for t in a.targets if t in by_id and by_id[t].get('benchmark')]
        missing = [t for t in a.targets if t not in by_id or not by_id[t].get('benchmark')]
        if missing:
            raise KeyError(f'Not benchmark presets: {missing}')
    else:
        selected = [p for p in presets if p.get('benchmark') and (not a.tier or p.get('tier') == a.tier)]

    workers = min(os.cpu_count() or 1, len(selected))
    if len(selected) >= 2 and workers >= 2:
        with cf.ProcessPoolExecutor(workers) as pool:
            reports = list(pool.map(_validate_one, selected))
    else:
        reports = [_validate_one(m) for m in selected]
    if a.out:
        Path(a.out).write_text(json.dumps(dict(benchmarks=reports, wall_s=round(time.perf_counter() - t0, 2)), indent=2), encoding='utf-8')
    summary = {
        'total': len(reports),
        'protocol_verified': sum(1 for r in reports if r['protocol_verified']),
        'all_in_range': sum(1 for r in reports if r['all_in_range']),
        'discrepancies': sum(1 for r in reports if r['protocol_verified'] and not r['all_in_range']),
    }
    dump(dict(summary=summary, benchmarks=reports, wall_s=round(time.perf_counter() - t0, 2)))


def cmd_schema(a):
    cfg = controls.default_config(); pl = cfg['players']['a']
    dump(dict(top=[k for k in cfg if k not in ('players', 'ball', 'env')], ball=cfg['ball'], env=cfg['env'], player=[k for k in pl if k != 'ratings'],
              ratings=sorted(pl['ratings']) + ['(any attributes.GROUPS name)'], choices=controls.CHOICES, running_styles=list(controls.GAIT_STYLE_LABELS),
              archetypes=list(controls.ARCHETYPES), engine_fields='players.X.engine.<PhysicalPlayer field> (movement/player.py)',
              extends='config file "extends": ["preset", "preset:players.a=>players.b"]', defaults_player_a={k: v for k, v in pl.items() if k != 'ratings'}))


def cmd_metrics(a):
    cfg = controls.apply_overrides(controls.resolve_config({}), ['duration_s=0.6', 'ball_enabled=false'])
    tel = controls.run(cfg, fps=30, build_geometry=False)['telemetry']
    names = sorted({k.split('.', 1)[1] if k.split('.')[0] in 'abc' and k != 'duration_s' else k for k in flat(tel, nulls=True)})
    dump(dict(per_player=[n for n in names if not n.startswith('interaction') and n != 'duration_s'], shared=[n for n in names if n.startswith('interaction')] + ['duration_s'],
              note='select with --metrics "a.peak_*,b.splits_s.*"; null = not measurable in that run (e.g. braking with no stop)'))


def cmd_show(a):
    for name, cfg in specs_from(a):
        dump(dict(name=name, config=cfg) if a.full else dict(name=name, differs_from_defaults=diff_from_default(cfg, controls.default_config())))


def finish(a, results, jobs, t0, extra=None):
    runs = []
    for r, j in zip(results, jobs):
        r = dict(r)
        if a.out and 'error' not in r: r['config'] = j['cfg']
        runs.append(r)
    if a.out:
        Path(a.out).write_text(json.dumps(dict(fps=a.fps, runs=runs, **(extra or {})), indent=None), encoding='utf-8')
    for r in runs: r.pop('config', None)
    return runs


def cmd_run(a):
    t0 = time.perf_counter(); specs = specs_from(a); jobs = [job(n, c, a) for n, c in specs]
    want_visual = (a.video or a.png is not None) and len(jobs) == 1
    visual = {}
    if want_visual:
        import mesh
        cfg = jobs[0]['cfg']; j = jobs[0]
        try:
            res = controls.run(cfg, fps=a.fps, build_geometry=True)
            tel = res['telemetry']; allm = flat(tel)
            r = dict(name=j['name'], cfg_hash=short_hash(cfg), result_hash=short_hash(allm), metrics=select(allm, j['metrics']), wall_s=res['timing']['total_s'])
            if j.get('measure'): r['custom'] = load_measure(j['measure'])(res['rows'], tel, cfg)
            if j.get('series'): r['series'] = {k: dict(p['series'], times=tel['times']) for k, p in tel['players'].items()}
            results = [r]
            ov, w, h = res['overlays'], *(int(v) for v in a.size.split('x'))
            if a.video: visual['video'] = str(mesh.VideoExporter().export_headless_mp4(res['packed'], ov, cfg, width=w, height=h, yaw_deg=a.yaw, pitch_deg=a.pitch))
            if a.png is not None:
                from PIL import Image
                i = min(range(len(ov['times'])), key=lambda n: abs(ov['times'][n] - a.png)); pts = [ov['hud'][k][i][:2] for k in ov['keys']]
                rgb = mesh.render_packed_frame_rgb(res['packed'][ov['offsets'][i]:ov['offsets'][i + 1]], ov['ball'][i], width=w, height=h, yaw_deg=a.yaw, pitch_deg=a.pitch,
                                                   centre=(sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)))
                path = mesh.EXPORT_DIR / mesh.make_video_filename(cfg, '.png'); Image.fromarray(rgb).save(path); visual['png'] = str(path)
        except Exception as e:
            results = [dict(name=j['name'], error=f'{type(e).__name__}: {e}')]
    else:
        results = run_jobs(jobs)
    dump(dict(runs=finish(a, results, jobs, t0), wall_s=round(time.perf_counter() - t0, 2), fps=a.fps, **visual))
    if any('error' in r for r in results): sys.exit(2)


def cmd_ab(a):
    t0 = time.perf_counter(); (name, base), = specs_from(a)
    other = controls.apply_overrides(base, a.b)
    jobs = [dict(job('A', base, a), return_all=True), dict(job('B', other, a), return_all=True)]; ra, rb = run_jobs(jobs)
    if 'error' in ra or 'error' in rb:
        dump(dict(error=ra.get('error') or rb.get('error')))
        sys.exit(2)
    all_a, all_b = ra.pop('all_metrics', {}), rb.pop('all_metrics', {})
    if a.out: Path(a.out).write_text(json.dumps(dict(fps=a.fps, runs=[dict(r, config=j['cfg']) for r, j in zip((ra, rb), jobs)])), encoding='utf-8')
    sel_delta = delta(ra['metrics'], rb['metrics'])
    identical = ra['result_hash'] == rb['result_hash']
    extra = {}
    if not identical:
        other_delta = {k: v for k, v in delta(all_a, all_b).items() if k not in sel_delta}
        if other_delta: extra['other_delta'] = other_delta
    dump(dict(base=name, b=a.b, delta=sel_delta, identical=identical, wall_s=round(time.perf_counter() - t0, 2),
              **extra, **({'custom': [ra.get('custom'), rb.get('custom')]} if a.measure else {})))


def cmd_sweep(a):
    t0 = time.perf_counter(); (name, base), = specs_from(a)
    axes = [(v.partition('=')[0], expand(v.partition('=')[2])) for v in a.vary]
    jobs = [job(f'{name}[{i}]', controls.apply_overrides(base, [f'{p}={json.dumps(v)}' for (p, _), v in zip(axes, combo)]), a)
            for i, combo in enumerate(itertools.product(*[vals for _, vals in axes]))]
    combos = list(itertools.product(*[vals for _, vals in axes])); results = run_jobs(jobs)
    errors = [r['error'] for r in results if 'error' in r]
    cols = list(dict.fromkeys(k for r in results for k in r.get('metrics', {})))
    rows = [list(c) + [r.get('metrics', {}).get(k) for k in cols] for c, r in zip(combos, results)]
    if a.out: Path(a.out).write_text(json.dumps(dict(fps=a.fps, runs=[dict(r, config=j['cfg']) for r, j in zip(results, jobs)], axes=[p for p, _ in axes])), encoding='utf-8')
    dump(dict(cols=[p for p, _ in axes] + cols, rows=rows, wall_s=round(time.perf_counter() - t0, 2), **({'errors': errors[:3]} if errors else {})))
    if errors: sys.exit(2)


def cmd_check(a):
    t0 = time.perf_counter(); saved = json.load(open(a.file, encoding='utf-8'))
    jobs = [dict(name=r['name'], cfg=r['config'], fps=saved.get('fps', 60), metrics='all', measure=None, series=False) for r in saved['runs']]
    new = run_jobs(jobs); report = []
    for old, now in zip(saved['runs'], new):
        if 'error' in now: report.append(dict(name=old['name'], error=now['error'])); continue
        if old['result_hash'] == now['result_hash']: report.append(dict(name=old['name'], same=True)); continue
        bad = {k: [v, now['metrics'].get(k)] for k, v in old['metrics'].items()
               if (numeric(v) and (not numeric(now['metrics'].get(k)) or abs(now['metrics'][k] - v) > a.tol * max(1.0, abs(v)))) or (not numeric(v) and v != now['metrics'].get(k))}
        report.append(dict(name=old['name'], same=not bad, changed=dict(list(bad.items())[:12]), n_changed=len(bad)))
    dump(dict(all_same=all(r.get('same') for r in report), runs=report, wall_s=round(time.perf_counter() - t0, 2)))
    if any('error' in r for r in report): sys.exit(2)


def parser():
    p = argparse.ArgumentParser(prog='lab.py', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    def common(s, many=True):
        s.add_argument('targets', nargs='*' if many else '*', help='preset ids (see list)')
        s.add_argument('--config', help='JSON file (or - for stdin): a config, {"extends": ...}, or a saved --out file')
        s.add_argument('--set', action='append', default=[], metavar='PATH=VALUE', help='edit any config key; JSON value, or @other.path to copy')
        s.add_argument('--free', action='store_true', help='build a scene preset from parts instead of running the engine\'s own scene script')
    def measuring(s):
        s.add_argument('--fps', type=int, default=60, help='sampling of per-frame measures (CoM, torque, overlap); 240 = every tick')
        s.add_argument('--metrics', default='headline', help='headline | all | comma list of patterns like "a.peak_*,b.splits_s.*"')
        s.add_argument('--measure', metavar='FILE.py:FUNC', help='your own measurement: FUNC(rows, telemetry, cfg) -> dict')
        s.add_argument('--series', action='store_true', help='include per-player time series')
        s.add_argument('--out', help='save configs + results for `check` and for reproducing with --config')
    s = sub.add_parser('list'); s.add_argument('-c', '--category'); s.add_argument('-s', '--search'); s.add_argument('--tier', choices=('validated', 'estimate', 'exploratory')); s.add_argument('--all', action='store_true'); s.set_defaults(f=cmd_list)
    s = sub.add_parser('validate'); common(s); measuring(s); s.add_argument('--tier', choices=('validated', 'estimate')); s.add_argument('--suite'); s.set_defaults(f=cmd_validate)
    sub.add_parser('schema').set_defaults(f=cmd_schema); sub.add_parser('metrics').set_defaults(f=cmd_metrics)
    s = sub.add_parser('show'); common(s); s.add_argument('--full', action='store_true'); s.set_defaults(f=cmd_show)
    s = sub.add_parser('run'); common(s); measuring(s); s.set_defaults(f=cmd_run)
    s.add_argument('--video', action='store_true', help='render an MP4 (CPU, no browser) into tools/viz/exports/')
    s.add_argument('--png', type=float, metavar='SECONDS', help='render one still frame at that time')
    s.add_argument('--size', default='640x360'); s.add_argument('--yaw', type=float, default=-75.); s.add_argument('--pitch', type=float, default=18.)
    s = sub.add_parser('ab'); common(s); measuring(s); s.add_argument('--b', action='append', required=True, metavar='PATH=VALUE', help='what changes in B'); s.set_defaults(f=cmd_ab)
    s = sub.add_parser('sweep'); common(s); measuring(s); s.add_argument('--vary', action='append', required=True, metavar='PATH=V1,V2|LO..HI:STEP'); s.set_defaults(f=cmd_sweep)
    s = sub.add_parser('check'); s.add_argument('file'); s.add_argument('--tol', type=float, default=1e-6); s.set_defaults(f=cmd_check)
    return p


def main(argv=None):
    a = parser().parse_args(ARGV if argv is None else argv)
    try: a.f(a)
    except Exception as e:
        dump(dict(error=f'{type(e).__name__}: {e}')); sys.exit(2)


if __name__ == '__main__': main()
