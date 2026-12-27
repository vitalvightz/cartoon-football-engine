"""Run independent, seeded physics cases against the native engine."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
import tempfile
import zlib

import native
from body import GAIT_STYLES
from movement import PhysicalPlayer, PlayerIntent
from movement.player_row import limit_row, player_row
from movement.traits import body_mass
from physics import with_gait
from tests.body_helpers import footballer


def configuration(seed, index):
    # Each index can be generated directly and survives reordering or sharding.
    rng = random.Random(f'physics-v1:{seed}:{index}')
    uniform = rng.uniform
    return dict(
        **{name: rng.randint(1, 99) for name in ('pace', 'acceleration', 'agility', 'balance', 'strength')},
        height=uniform(1.58, 2.04), style=rng.choice(sorted(GAIT_STYLES)),
        gait_key=f'property-{rng.getrandbits(32)}', facing=uniform(-math.pi, math.pi),
        travel=uniform(-.65, .65), effort=rng.choice((0., .2, .55, .9)),
        target_turn=uniform(-.9, .9), grip=uniform(.55, 1.15),
        uneven=uniform(0, .2), pitch=rng.randrange(100), freshness=uniform(.55, 1),
        angle=uniform(-1.05, 1.05), impact_speed=uniform(4, 33),
        surface_speed=uniform(-3, 10), restitution=uniform(.15, .85),
        friction=uniform(.12, .8), drop=uniform(.02, .8), spin=uniform(-40, 40),
        density=rng.choice((0., 0., uniform(.65, 1.15))), wind=uniform(-6, 6),
        rolling_decel=uniform(.25, 1.6), reach=rng.choice((0., uniform(.01, 1.6))),
    )


def inputs(config):
    ratings = {name: config[name] for name in ('pace', 'acceleration', 'agility', 'balance')}
    limits = footballer(65, **ratings)
    facing, height, strength = (config[key] for key in ('facing', 'height', 'strength'))
    direction = facing + config['travel']
    speed = config['effort'] * limits['top']
    velocity = speed * math.cos(direction), speed * math.sin(direction)
    turn = facing + config['target_turn']
    target = 30 + 20 * math.cos(turn), 34 + 20 * math.sin(turn)
    player = PhysicalPlayer(
        (30., 34., *velocity), facing, PlayerIntent(target, turn, 0., 0.),
        height=height, mass=body_mass(height, strength), strength=strength,
        balance=config['balance'], gait_style=config['style'], grip=config['grip'],
        turf=(config['uneven'], config['pitch']), freshness=config['freshness'],
        capacity=limits,
    )
    player = with_gait(config['gait_key'], player, 0.)
    # Conditions in physics_properties.cpp is a row of doubles.
    conditions = ('angle', 'impact_speed', 'surface_speed', 'restitution', 'friction',
                  'drop', 'spin', 'density', 'wind', 'rolling_decel', 'reach')
    return (player_row(player), limit_row({}, limits),
            (ctypes.c_double * len(conditions))(*(config[key] for key in conditions)))


def prepare(config):
    try:
        return inputs(config), None
    except (ValueError, RuntimeError) as error:
        return None, f'case setup: {error}'


def cpu_budget():
    count = len(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else os.cpu_count() or 1
    quota = Path('/sys/fs/cgroup/cpu.max')
    if quota.is_file():
        value, period = quota.read_text().split()
        if value != 'max':
            count = min(count, max(1, int(value) // int(period)))
    return count


def _build_driver(cache_dir: Path) -> Path:
    """Compile and cache the physics properties driver, invalidating on source, flags, or engine library changes."""
    cpp = Path(__file__).with_suffix('.cpp')
    lib = native.build()
    win = sys.platform == 'win32'
    compiler = native._compiler()
    using_zig = 'ziglang' in compiler
    flags = [f for f in native.FLAGS if not (win and f == '-fPIC') and not (using_zig and f == '-flto=auto')] + (
        ['-Wno-braced-scalar-init'] if using_zig else []
    )
    command = [*compiler, *flags, '-shared', f'-I{native.HERE}', str(cpp), str(lib)]
    if win:
        command.append('-Wl,--export-all-symbols')
    ext = '.dll' if win else '.so'
    key = repr(command) + '\n' + cpp.read_text(encoding='utf-8') + '\n' + lib.name
    stem = f'physics_properties-{zlib.crc32(key.encode()):08x}-{sys.platform}-{platform.machine()}'
    if win:
        driver_dir = cache_dir / stem
        driver = driver_dir / f'properties{ext}'
        if not driver.exists() or not (driver_dir / 'engine.dll').exists():
            cache_dir.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=cache_dir) as temp:
                tmp_dir = Path(temp)
                subprocess.run([*command, '-o', str(tmp_dir / f'properties{ext}')], check=True)
                shutil.copy2(lib, tmp_dir / 'engine.dll')
                if driver_dir.exists():
                    shutil.rmtree(driver_dir)
                os.replace(tmp_dir, driver_dir)
        return driver
    driver = cache_dir / f'{stem}{ext}'
    if not driver.exists():
        cache_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cache_dir) as temp:
            tmp_driver = Path(temp, f'properties{ext}')
            subprocess.run([*command, '-o', str(tmp_driver)], check=True)
            os.replace(tmp_driver, driver)
    return driver


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=20261224)
    cases = parser.add_mutually_exclusive_group()
    cases.add_argument('--cases', type=int, default=48)
    cases.add_argument('--case', type=int, help='replay one case index')
    parser.add_argument('--jobs', type=int, default=4, help='maximum native worker threads')
    parser.add_argument('--report', type=Path, default=Path('tools/checks/__pycache__/physics-failures.jsonl'))
    args = parser.parse_args()
    if args.cases < 1 or args.jobs < 1 or (args.case is not None and args.case < 0):
        parser.error('case index must be nonnegative and cases/jobs must be positive')
    indices = iter(range(args.cases) if args.case is None else (args.case,))
    jobs = min(args.jobs, cpu_budget(), args.cases if args.case is None else 1)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    driver = _build_driver(Path(__file__).parent / '__pycache__')
    if hasattr(os, 'add_dll_directory'):
        os.add_dll_directory(str(driver.parent.resolve()))
    run_case = ctypes.CDLL(str(driver.resolve())).physics_property_case
    run_case.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.POINTER(ctypes.c_double),
                         ctypes.POINTER(ctypes.c_uint64), ctypes.c_char_p, ctypes.c_size_t]
    run_case.restype = ctypes.c_int

    def run(prepared):
        payload, error = prepared
        if error is not None:
            return 0, error
        fingerprint = ctypes.c_uint64()
        error = ctypes.create_string_buffer(256)
        failed = run_case(*payload, ctypes.byref(fingerprint), error, len(error))
        return fingerprint.value, error.value.decode() if failed else None

    digest = hashlib.sha256()
    failures = total = 0
    with ThreadPoolExecutor(jobs) as pool, args.report.open('w') as report:
        while batch := list(itertools.islice(indices, 4 * jobs)):
            configs = [configuration(args.seed, index) for index in batch]
            results = pool.map(run, map(prepare, configs))
            for index, config, (fingerprint, error) in zip(batch, configs, results):
                total += 1
                digest.update(fingerprint.to_bytes(8, 'little'))
                if error is None:
                    continue
                repro = f'python3 -m tools.checks.physics_properties --seed {args.seed} --case {index}'
                json.dump(dict(seed=args.seed, case=index, error=error, configuration=config, reproduce=repro),
                          report, separators=(',', ':'))
                report.write('\n')
                report.flush()
                failures += 1
                if failures <= 3:
                    print(f'{error} | {repro}')
    print(f'Physics properties: {total} cases, {failures} failed, seed {args.seed}, trace {digest.hexdigest()[:16]}')
    if failures:
        print(f'Failure configurations: {args.report}')
    return bool(failures)


if __name__ == '__main__':
    raise SystemExit(main())
