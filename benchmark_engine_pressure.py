"""Four-pass bounded engine probe. Passer distance is only a pressure proxy."""
import json
import math
import random
import sys
import time
import engine


def run(seed):
    h, a = engine.fixtures()[0][0]
    start = time.perf_counter()
    result = engine.match(engine.new(), h, a, random.Random(seed), physical_pass_limit=4)
    for e in result['actions']:
        yield dict(seed=seed, completed=e['completed'], distance=e['intended_distance'],
                   launch=math.hypot(*e['launch_velocity']), passer_gap=e['passer_nearest_defender'],
                   first_contact=e['first_contact'],
                   contact_speed=math.hypot(*e['first_contact_velocity']) if e['first_contact_velocity'] else None,
                   actual_holder=e['actual_holder'])
    yield dict(seed=seed, stop=result['stop_reason'], n=len(result['actions']),
               runtime=time.perf_counter()-start)


if __name__ == '__main__':
    for seed in map(int, sys.argv[1:] or ('0', '1', '2', '3', '8', '10')):
        for row in run(seed):
            print(json.dumps(row), flush=True)
