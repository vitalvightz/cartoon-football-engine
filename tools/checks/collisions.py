"""Who falls when two players run into each other, over many stride phases.

collisions.py [ROOT] [-n SEEDS] [-from SEED] [-j JOBS] [-only BLOCK,..] [-json FILE]

ROOT: the checkout to measure (default: this one), so that a change can be held against the code before it with the same
seeds. BLOCK: ratings, single (one thing changed at a time), bodies, contests (barges, shielding, run into from behind) or
league (any two of the game's own players). Players still speed up as they meet, as in a match; speeds in the tables are those at impact. What to expect is in
docs/TESTING_STANDARD.md, "Collisions between players".
"""
import json, math, os, random, sys
from concurrent.futures import ProcessPoolExecutor
from statistics import mean

# strength, balance, kg, m (and running style: the plain one unless named. Left to the game, it follows build and ratings,
# and would be measured along with them.)
EVEN, BEST, WEAK = (78, 78, 76, 1.80), (99, 99, 76, 1.80), (32, 17, 76, 1.80)
STRONG, STEADY = (99, 78, 76, 1.80), (78, 99, 76, 1.80)
PAIRS = {'even': (EVEN, EVEN), 'best v even': (BEST, EVEN), 'best v weak': (BEST, WEAK), 'weak v weak': (WEAK, WEAK),
         'strong v even': (STRONG, EVEN), 'steady v even': (STEADY, EVEN)}
BODIES = {'heavy v light': ((78, 78, 90, 1.80), (78, 78, 64, 1.80)), 'tall v short': ((78, 78, 76, 1.93), (78, 78, 76, 1.68)),
          'big v small': ((78, 78, 90, 1.93), (78, 78, 64, 1.68)), 'small best v big weak': ((99, 99, 64, 1.68), (32, 17, 90, 1.93))}
# One thing changed at a time, always against the same player.
SINGLE = {'rated 99': (BEST, EVEN), 'rated 32/17': (WEAK, EVEN), '90 kg': ((78, 78, 90, 1.80), EVEN), '64 kg': ((78, 78, 64, 1.80), EVEN),
          '1.93 m': ((78, 78, 76, 1.93), EVEN), '1.68 m': ((78, 78, 76, 1.68), EVEN),
          'powerful style': ((*EVEN, 'powerful'), EVEN), 'quick stepper': ((*EVEN, 'quick_stepper'), EVEN)}
SPEEDS = (7, 10, 13, 17, 22)        # as they start, 1.3 m from where they meet, km/h
# Where b comes from, as a sees it: 0 head-on, 90 across its path, None from behind a, who runs slower.
WAYS = {'head-on': 0, 'at 45': 45, 'across': 90, 'from behind': None}

# Contests: side by side at one speed, coming together shoulder to shoulder; a standing side-on as if over the ball, b coming
# into him; b running up into a's back.
CONTESTS = {'barge': 'beside', 'shield': 'shield', 'in the back': None}


def simulate(job):
    """One meeting: for a and b whether and when it fell, and how it was as they met. None: they missed."""
    root, a, b, speed, way, seed = job
    for path in (root, root+'/tools/viz'):
        if path not in sys.path: sys.path.insert(0, path)
    import controls
    # The same for every rating, body and checkout, so that only those differ.
    r = random.Random(seed*7919); aside, ahead = r.uniform(-.15, .15), (r.uniform(0, .9), r.uniform(0, .9))
    def player(who, x, y, toward, v):
        go = math.radians(toward)
        return {'x': x, 'y': y, 'speed_kmh': v, 'facing_deg': toward, 'move_deg': toward, 'height_cm': 100*who[3], 'weight_kg': who[2], 'running_style': who[4] if len(who) > 4 else 'textbook', 'pure_style': True,
                'target_x': x+40*math.cos(go), 'target_y': y+40*math.sin(go), 'ratings': {'strength': who[0], 'balance': who[1]}}
    # Each starts a little further back or nearer: another part of the stride as they meet.
    shift = (ahead[0]+ahead[1])/2
    if way is None: one, two = player(a, 30, 30+aside, 0, .6*speed), player(b, 28.9-shift, 30, 0, speed)
    elif way == 'beside': one, two = player(a, 30, 30+(ahead[0]-ahead[1])/8, 6, speed), player(b, 30+aside, 30.75+shift/4, -6, speed)
    elif way == 'shield':
        one, two = player(a, 30, 30, 90, 0), player(b, 30.9+shift, 30+aside, 180, speed); one.update(target_x=30, target_y=30, stance='side_on_shield', arm_action='bar_nearest')
    else:
        toward = 180-way; back = 1.3+shift; go = math.radians(toward)
        one = player(a, 30-back+(ahead[0]-ahead[1])/8, 30+aside, 0, speed)
        two = player(b, 30-back*math.cos(go), 30-back*math.sin(go), toward, speed)
    # Where in its stride a player starts goes by its name: every other time they swap names.
    keys = 'ab' if seed % 2 else 'ba'
    rows, _, _ = controls.simulate_config(controls.resolve_config({'extends': 'headon_both6', 'use_preset_script': False, 'duration_s': 1.25, 'players': dict(zip(keys, (one, two)))}))
    met = next((i for i, row in enumerate(rows) if any(row[1][k].sway is not None for k in 'ab')), None)
    if met is None: return None
    out = []
    for k in keys:
        fell = next((row[0]-rows[met][0] for row in rows if row[1][k].dive is not None), None); p = rows[max(0, met-1)][1][k]
        tripped = any(f.caught is not None for row in rows[met:] if fell is not None and row[0]-rows[met][0] <= fell+.01 for f in (row[1][k].gait.left, row[1][k].gait.right))
        out.append(dict(fell=fell, tripped=tripped, speed=3.6*math.hypot(*p.state[2:]), lean=math.degrees(p.gait.lean[0]), flies=all(f.lift is not None for f in (p.gait.left, p.gait.right)),
                        off=max((min(1., row[1][k].imbalance) for row in rows[met:] if row[1][k].dive is None), default=1.)))
    end = rows[-1][1][keys[0]].position; out[0]['moved'] = 30-end[0]          # (how far a shielder was driven back, m)
    return out


def blocks(root, seeds, first, only):
    """{(block, name, way, speed): jobs}"""
    jobs = {}
    def add(block, name, pair, way, speed, n):
        if not only or block in only: jobs[block, name, way, speed] = [(root, *pair, speed, {**WAYS, **CONTESTS}[way], s) for s in range(first, first+n)]
    for name, pair in PAIRS.items():
        for way in WAYS:
            for speed in SPEEDS: add('ratings', name, pair, way, speed, seeds)
    for name, pair in SINGLE.items():
        for way in ('head-on', 'at 45', 'across'):
            for speed in SPEEDS[1:4]: add('single', name, pair, way, speed, seeds)
    for name, pair in BODIES.items():
        for way in ('head-on', 'across'):
            for speed in SPEEDS[1:4]: add('bodies', name, pair, way, speed, seeds)
    for name, pair in (('99 v 78', (BEST, EVEN)), ('78 v 78', (EVEN, EVEN)), ('32/17 v 78', (WEAK, EVEN))):
        for way in CONTESTS:
            for speed in (6, 12, 18, 24): add('contests', name, pair, way, speed, seeds)
    if not only or 'league' in only:
        # Any two of the game's own players, met any way and at any speed.
        sys.path.insert(0, root); import players
        from movement.traits import body_mass
        def body(key, p):
            height = p.get('height') or players.estimate_height(p, key)
            return p['strength'], p['balance'], p.get('mass') or body_mass(height, p['strength']), height
        them = [body(*one) for one in sorted(players.new()['players'].items())]; some = []
        for s in range(first, first+20*seeds):
            r = random.Random(11*7919+s)          # (a seed is the same meeting whichever run it is part of)
            some.append((root, *r.sample(them, 2), r.uniform(8, 20), r.choice((0, 0, 45, 90)), s))
        jobs['league', 'league', 'any', 0] = some
    return jobs


def explained(xs, ys):
    """Share of the variance of ys that the columns xs explain together (least squares)."""
    n = len(ys); cols = [[1.]*n]+[list(c) for c in xs]
    m = [[sum(p*q for p, q in zip(a, b)) for b in cols]+[sum(p*y for p, y in zip(a, ys))] for a in cols]
    for i in range(len(m)):
        for j in range(len(m)):
            if j != i: k = m[j][i]/m[i][i]; m[j] = [v-k*w for v, w in zip(m[j], m[i])]
    fit = [sum(m[i][-1]/m[i][i]*cols[i][t] for i in range(len(cols))) for t in range(n)]; middle = mean(ys)
    return 1-sum((y-f)**2 for y, f in zip(ys, fit))/sum((y-middle)**2 for y in ys)


def main():
    args = sys.argv[1:]; opts = {}
    while any(a.startswith('-') for a in args): i = next(i for i, a in enumerate(args) if a.startswith('-')); opts[args[i]] = args[i+1]; del args[i:i+2]
    root = os.path.abspath(args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
    cells = blocks(root, int(opts.get('-n', 24)), int(opts.get('-from', 0)), opts.get('-only', '').split(',') if '-only' in opts else ()); flat = [job for jobs in cells.values() for job in jobs]
    with ProcessPoolExecutor(int(opts.get('-j', 4))) as pool: done = iter(list(pool.map(simulate, flat, chunksize=8)))
    found = {cell: [(job, got) for job, got in ((job, next(done)) for job in jobs) if got] for cell, jobs in cells.items()}
    print('%-34s%6s %7s %s' % ('', 'met', 'km/h', 'falls  a    b  | both one none | second fall tripped'))
    for (block, name, way, _), runs in found.items():
        if block == 'league' or not runs: continue
        a, b = ([got[i] for _, got in runs] for i in (0, 1)); share = lambda ps: mean(p['fell'] is not None for p in ps)
        both = mean(p['fell'] is not None and q['fell'] is not None for p, q in zip(a, b)); none = mean(p['fell'] is None and q['fell'] is None for p, q in zip(a, b))
        later = [max((p, q), key=lambda x: x['fell'])['tripped'] for p, q in zip(a, b) if None not in (p['fell'], q['fell'])]
        print('%-22s%-12s%6d %3.0f %3.0f %9.0f%% %3.0f%% | %3.0f%% %3.0f%% %3.0f%% | %s' % (name, way, len(runs), mean(p['speed'] for p in a), mean(p['speed'] for p in b), 100*share(a), 100*share(b), 100*both, 100*(1-both-none), 100*none, '%.0f%%' % (100*mean(later)) if later else '-'))
    for cell, runs in found.items():
        if cell[0] != 'league': continue
        # Where one went down and the other did not (or was thrown further off balance): what of it the difference between them explains.
        won = [(got[1]['off'] if got[1]['fell'] is None else 1.5)-(got[0]['off'] if got[0]['fell'] is None else 1.5) for _, got in runs]
        gap = lambda f: [f(job, got, 0)-f(job, got, 1) for job, got in runs]
        s, b, kg, h = (gap(lambda job, got, i, j=j: job[1+i][j]) for j in range(4)); lean = gap(lambda job, got, i: got[i]['lean']); v = gap(lambda job, got, i: got[i]['speed'])
        print('league: %d meetings, falls %.0f%%; of who comes off better, explained by strength %.2f, balance %.2f, kg %.2f, height %.2f, both ratings %.2f, the body %.2f, all four %.2f, speed and lean %.2f'
              % (len(runs), 100*mean(p['fell'] is not None for _, got in runs for p in got), *(explained([x], won) for x in (s, b, kg, h)), explained([s, b], won), explained([kg, h], won), explained([s, b, kg, h], won), explained([v, lean], won)))
    if '-json' in opts: json.dump([[list(cell), runs] for cell, runs in found.items()], open(opts['-json'], 'w'))


if __name__ == '__main__': main()
