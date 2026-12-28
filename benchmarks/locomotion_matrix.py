"""Feed production player and rating rows to the native locomotion matrix.

Run python -m benchmarks.locomotion_matrix OUTPUT_DIR from the repository root.
"""
import argparse
import csv
from dataclasses import replace
from itertools import product
import os
from pathlib import Path
import subprocess
from time import perf_counter

from body import GAIT_STYLES
from movement import PhysicalPlayer, PlayerIntent
from movement.player_row import limit_row, player_row
from native import HERE, build
from physics import with_gait
from tests.body_helpers import footballer


def run(output, keys, library=None, uniform=False):
    output.mkdir(parents=True, exist_ok=True)
    lib = library or build()
    runner = output/'run-matrix'
    subprocess.run([os.environ.get('CXX', 'c++'), '-std=c++17', '-O3', '-Wall', '-Wextra', '-Werror',
                    '-I', str(HERE), str(Path(__file__).with_suffix('.cpp')),
                    str(lib.resolve()), '-o', str(runner)], check=True)
    reference = (1.8, 75., 65, 65, 65)
    profiles = [reference, *product((1.65, 1.95), (60., 90.), (40, 90), (40, 90), (40, 90))]
    with (output/'inputs.bin').open('wb') as data, (output/'cases.csv').open('w', newline='') as cases:
        columns = ('case', 'key', 'height', 'mass', 'strength', 'pace', 'acceleration', 'gait')
        writer = csv.writer(cases)
        writer.writerow(columns)
        for i, (key, profile, gait) in enumerate(product(keys, profiles, GAIT_STYLES)):
            height, mass, strength, pace, acceleration = profile
            player = PhysicalPlayer((10., 34., 0., 0.), 0., PlayerIntent((100., 34.), 0., 0., 0.),
                                    height=height, mass=mass, strength=strength, balance=65, gait_style=gait)
            if uniform:
                player = replace(player, turf=(0., 0.))
            data.write(player_row(with_gait(key, player, 0.)))
            data.write(limit_row(footballer(65, pace=pace, acceleration=acceleration), None))
            writer.writerow((i, key, *profile, gait))
    start = perf_counter()
    with (output/'inputs.bin').open('rb') as data, (output/'metrics.csv').open('w') as metrics:
        subprocess.run([str(runner.resolve())], stdin=data, stdout=metrics, check=True)
    print(f'{len(keys)*len(profiles)*len(GAIT_STYLES)} cases in {perf_counter()-start:.2f} s (native run)')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--keys', nargs='+', default=('k', 'a', 'b', 'c'))
    parser.add_argument('--library', type=Path, help='Use a compatible prebuilt native library')
    parser.add_argument('--uniform', action='store_true', help='Remove turf grip variation')
    args = parser.parse_args()
    run(args.output, args.keys, args.library, args.uniform)
