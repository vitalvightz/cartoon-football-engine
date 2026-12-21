"""Four-pass bounded engine probe. Passer distance is only a pressure proxy."""
import json
import math
import random
import argparse
import time
import engine


def run(seed, fixture=0):
    h, a = engine.fixtures()[0][fixture]
    start = time.perf_counter()
    result = engine.match(engine.new(), h, a, random.Random(seed), physical_pass_limit=4)
    for e in result['actions']:
        yield dict(fixture=fixture, seed=seed, completed=e['completed'], distance=e['intended_distance'],
                   launch=math.hypot(*e['launch_velocity']), passer_gap=e['passer_nearest_defender'],
                   first_contact=e['first_contact'],
                   contact_speed=math.hypot(*e['first_contact_velocity']) if e['first_contact_velocity'] else None,
                   actual_holder=e['actual_holder'])
    yield dict(fixture=fixture, seed=seed, stop=result['stop_reason'], n=len(result['actions']),
               runtime=time.perf_counter()-start)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(__doc__)
    parser.add_argument('seeds', nargs='*', type=int, default=[0,1,2,3,8,10])
    parser.add_argument('--fixture', type=int, default=0)
    args=parser.parse_args()
    for seed in args.seeds:
        for row in run(seed,args.fixture):
            print(json.dumps(row), flush=True)
