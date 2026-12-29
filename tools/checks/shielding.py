"""Whether strength holds ground: one player shielding side-on met by another, and two pushing face to face.

    python3 tools/checks/shielding.py [ROOT] [-n SEEDS] [-v SPEEDS] [-set]

ROOT: the checkout to measure (default: this one), so that a change can be held against the code before it with the same
starts. Only one strength is changed at a time (balance 78, 76 kg, 1.80 m). SPEEDS: how fast the other sets off, km/h.
-set: he starts 1.6-2.2 m off, not .6-.9, so that the shielder has set himself before they meet.
What to expect is in docs/TESTING_STANDARD.md, "Strength in shielding".
"""
import argparse, math, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from statistics import mean, stdev

PAIRS = [(s, 78) for s in (20, 50, 78, 99)]+[(78, s) for s in (20, 50, 99)]              # shielder, the one who comes
PUSHES = {'99 v 20': (99, 20, 76, 76), '99 v 75': (99, 75, 76, 76), '75 v 20': (75, 20, 76, 76), '90 v 65 kg': (75, 75, 90, 65)}


def ready(root):
    for path in (root, root+'/tools/viz', root+'/tests'):
        if path not in sys.path: sys.path.insert(0, path)


def shielded(job):
    """Whether each fell, and how far the shielder was driven back a second after they met, m. None: they missed."""
    root, strengths, speed, far, seed = job; ready(root)
    import controls
    r = random.Random(seed*7919); aside, gap = r.uniform(-.15, .15), (1.6+r.uniform(0, .6) if far else .6+r.uniform(0, .3))
    def player(strength, x, y, toward, v):
        go = math.radians(toward)
        return {'x': x, 'y': y, 'speed_kmh': v, 'facing_deg': toward, 'move_deg': toward, 'height_cm': 180, 'weight_kg': 76, 'running_style': 'textbook', 'pure_style': True,
                'target_x': x+40*math.cos(go), 'target_y': y+40*math.sin(go), 'ratings': {'strength': strength, 'balance': 78}}
    one, two = player(strengths[0], 30, 30, 90, 0), player(strengths[1], 30+gap, 30+aside, 180, speed)
    one.update(target_x=30, target_y=30, stance='side_on_shield', arm_action='bar_nearest')
    keys = 'ab' if seed % 2 else 'ba'       # (where in its stride a player starts goes by its name)
    rows, _, _ = controls.simulate_config(controls.resolve_config({'extends': 'headon_both6', 'use_preset_script': False, 'duration_s': 2.8 if far else 1.6, 'players': dict(zip(keys, (one, two)))}))
    met = next((i for i, row in enumerate(rows) if any(row[1][k].sway is not None for k in 'ab')), None)
    if met is None: return None
    back = rows[met][1][keys[0]].position[0]-rows[min(len(rows)-1, met+240)][1][keys[0]].position[0]
    return [any(row[1][k].dive is not None for row in rows) for k in keys], back


def pushed(job):
    """How far the first drives the pair back in 1.6 s, m, from ``n`` of 24 distances and either end."""
    root, (s1, s2, m1, m2), n, near = job; ready(root)
    from tests.test_contacts import PlayerContactTests
    test = PlayerContactTests(); gap = .56+.01*n; (a, b), (m, k) = ((s1, s2), (m1, m2)) if near else ((s2, s1), (m2, m1))
    rows = test.run_pair(test.player(20., 34., 0., 0., (23., 34.), strength=a, mass=m), test.player(20.+gap, 34., 0., 0., (17.+gap, 34.), math.pi, strength=b, mass=k), 1.6)
    return (1 if near else -1)*(sum(p.position[0] for p in rows[-1][1].values())/2-20-gap/2)


def spread(values): return stdev(values)/len(values)**.5


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('root', nargs='?', default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    parser.add_argument('-n', type=int, default=64); parser.add_argument('-v', default='2,5,9'); parser.add_argument('-set', action='store_true'); args = parser.parse_args(); root = os.path.abspath(args.root)
    speeds = [float(v) for v in args.v.split(',')]
    jobs = [(root, pair, v, args.set, s) for v in speeds for pair in PAIRS for s in range(args.n)]; more = [(root, p, n, near) for p in ({} if args.set else PUSHES).values() for n in range(24) for near in (True, False)]
    with ProcessPoolExecutor(min(4, os.cpu_count())) as pool:
        met = dict(zip(jobs, pool.map(shielded, jobs, chunksize=8))); gains = dict(zip(more, pool.map(pushed, more, chunksize=8)))
    even = (78, 78); print('driven back a second after they meet, cm; "against": the same starts, 78 v 78; "less": in how many of them he gave less ground')
    for v in speeds:
        for pair in PAIRS:
            runs = [(met[root, pair, v, args.set, s], met[root, even, v, args.set, s]) for s in range(args.n)]; runs = [(a, b) for a, b in runs if a and b]
            more = [100*(a[1]-b[1]) for a, b in runs]
            print('%4.0f km/h  shielder %2d other %2d  %4.0f cm  against %+4.0f +- %2.0f  less %3.0f%%  fall %3.0f%% %3.0f%%' % (v, *pair, 100*mean(a[1] for a, _ in runs), mean(more), spread(more),
                  100*mean(m < 0 for m in more), *(100*mean(a[0][i] for a, _ in runs) for i in (0, 1))))
    for name, pair in ({} if args.set else PUSHES).items():
        won = [gains[root, pair, n, near] for n in range(24) for near in (True, False)]
        print('face to face %-10s first gains %+3.0f +- %1.0f cm, wins %2d of %d' % (name, 100*mean(won), 100*spread(won), sum(w > 0 for w in won), len(won)))


if __name__ == '__main__': main()
