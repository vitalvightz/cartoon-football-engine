"""Trace the #136 comparison through first proximity and control, without restarting play."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

from practice import lab, real
from practice.receiving_sample import TEAM, _full_tracking, exchanges, learning


def profiles(stretches, kicks=None):
    rows = []

    def collect(game, key, i, j, passer, receiver, path, ball, velocity, cosine, distance):
        speed = np.linalg.norm(velocity)
        along = (path[4:] - path[4]) @ (velocity/speed)
        near = np.flatnonzero(np.linalg.norm(path[4:]-ball, axis=1) < 1.8)[0]
        heading = np.sign(cosine) if abs(cosine) > .5 else 0
        # Split displacement at first proximity. Keep the last short segment separate.
        length = np.linalg.norm(np.diff(path[4:], axis=0), axis=1).sum()
        delivery = "tracking only"
        if kicks is not None:
            # The carrier proxy may precede or follow the actual kick.
            event = kicks[game]
            hits = event[(event['what'] == 1) & (event['who'] == passer)
                         & (abs(event['t']-i/5) <= .4) & (event['t'] < j/5)]
            if len(hits) != 1:
                nearby = event[(event['who'] == passer) & (abs(event['t']-i/5) <= .4)
                               & np.isin(event['what'], [3, 4, 12])]
                delivery = lab.EVENTS[nearby[0]['what']] if len(nearby) else 'no unique kick'
            elif hits[0]['kind'] != 2:
                delivery = 'other kick'
            elif hits[0]['to'] != receiver:
                delivery = 'other receiver'
            else:
                aim = np.array([hits[0]['tx'], hits[0]['ty']])
                delivery = [(aim-path[4]) @ (velocity/speed), along[-1]]
        metrics = [speed, (j-i)/5, distance, near/5, along[2], along[near],
                   along[-1]-along[near], along[-1], length, length-along[-1]]
        rows.append((delivery, (*key, heading), j-i, near, np.array(metrics)))

    count = sum(1 for _ in exchanges(stretches, profile=collect))
    print('exchanges', count, 'moving', len(rows))
    return rows


def match(pitch, reference):
    cells = defaultdict(list)
    for row in reference:
        cells[row[1]].append(row)
    print('speed, control time, distance, proximity time, along at .4 s, to proximity, '
          'after proximity, total along, path length, path minus along')
    for mode in ('release', 'proximity', 'control', 'distance'):
        pairs = []
        deliveries = []
        excluded = Counter()
        for delivery, key, duration, near, v in pitch:
            if not key[1]:
                continue
            like = [r for _, _, t, n, r in cells[key] if abs(v[0]-r[0]) <= .5
                    and (mode != 'proximity' or abs(n-near) <= 1)
                    and (mode not in ('control', 'distance') or abs(t-duration) <= 1)
                    and (mode != 'distance' or abs(v[2]-r[2]) <= 2)]
            if like:
                pairs.append((v, np.mean(like, axis=0)))
                if isinstance(delivery, str):
                    excluded[delivery] += 1
                else:
                    deliveries.append([*delivery, pairs[-1][1][7], v[8], pairs[-1][1][8]])
        if pairs:
            print(mode, len(pairs), excluded, np.mean(pairs, axis=0).round(2))
            if deliveries:
                print('linked ground passes, aim, simulated, real, both lengths', len(deliveries),
                      np.mean(deliveries, axis=0).round(2), 'shorter',
                      sum(row[1] < row[2] for row in deliveries))


def race(men, origin, velocity):
    import ctypes as C
    test = lab.lib().pitch_race
    test.argtypes = [C.c_void_p, C.c_int, C.c_void_p, C.c_void_p]
    test.restype = None
    state = np.ascontiguousarray(men, dtype=np.float64)
    kick = np.array([*origin, *velocity], dtype=np.float64)
    times = np.empty(len(state))
    if state.shape != (len(state), 4) or kick.shape != (4,):
        raise ValueError('Expected x, y, vx, vy for each player and the ball')
    test(state.ctypes.data, len(state), kick.ctypes.data, times.ctypes.data)
    return times


def german_events(folder, raw):
    """Use the 25 Hz frame clocks and event IDs, never the outcome to align a kick."""
    from datetime import datetime
    import mmap
    import re
    from xml.etree import ElementTree

    for path in sorted(_full_tracking(folder).glob('*.npz')):
        with open(Path(raw)/('03_'+path.stem+'.xml'), 'rb') as stream, \
                mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as xml, np.load(path) as z:
            events = ElementTree.parse(Path(raw)/('02_'+path.stem+'.xml')).findall('Event')
            for half, name in enumerate(('firstHalf', 'secondHalf')):
                start = xml.find(f'GameSection="{name}"'.encode())
                frame = re.search(rb'<Frame N="(\d+)" T="([^"]+)"', xml[start:start+1024])
                clock = datetime.fromisoformat(frame[2].decode())
                ticks = z[f'N{half}']
                players, ball, names = (z[f'{k}{half}'] for k in ('P', 'B', 'names'))
                for event in events:
                    play = event.find('Play')
                    if (play is None or play.find('Pass') is None or play.get('Height') != 'flat'
                            or play.get('FromOpenPlay') != 'true'):
                        continue
                    stamp = datetime.fromisoformat(event.get('EventTime'))
                    tick = int(frame[1]) + 25*(stamp-clock).total_seconds()
                    if not ticks[0] <= tick <= ticks[-1]:
                        continue
                    idx = np.argmin(abs(ticks-tick))
                    side, who = np.argwhere(names == play.get('Player'))[0]
                    yield play, names[side], players[:, side], players[:, 1-side], ball, idx, who


def infer(names, team, rivals, ball, idx, who):
    if idx < 4 or idx+4 >= len(ball):
        return 'edge'
    # Last close sample around the annotation with a measurable departure.
    for i in range(idx+2, idx-3, -1):
        if (np.linalg.norm(team[i, who]-ball[i, :2]) < 1.8
                and np.linalg.norm(team[i+2, who]-ball[i+2, :2]) >= 1.8):
            break
    else:
        return 'unaligned or no departure'
    path = ball[i:i+3, :2]
    mates = np.flatnonzero(np.isfinite(team[i, :, 0]))
    if (len(mates) != 11 or not np.isfinite(team[i-2:i+1, mates]).all()
            or not np.isfinite(path).all() or (np.isfinite(rivals[i:i+3, :, 0]).sum(1) != 11).any()):
        return 'incomplete'
    velocity = (path[2]-path[0])/.4
    if (np.linalg.norm(velocity)*.4 < 2.5 or
            np.min(np.linalg.norm(rivals[i+1:i+3]-path[1:, None], axis=2), initial=np.inf,
                   where=np.isfinite(rivals[i+1:i+3, :, 0])) <= .9):
        return 'short or possible block'
    options = mates[mates != who]
    times = race(np.c_[team[i, options], (team[i, options]-team[i-2, options])/.4], path[0], velocity)
    order = times.argsort()
    if times[order[0]] == 99:
        return 'unreachable'
    if times[order[1]]-times[order[0]] <= .2:
        return 'ambiguous'
    receiver = options[order[0]]
    speed = np.linalg.norm(team[i, receiver]-team[i-2, receiver])/.4
    pressure = np.nanmin(np.linalg.norm(rivals[i]-path[0], axis=1)) < 3
    travel = np.linalg.norm(team[i, receiver]-path[0])
        # Initial run direction comes from before the event.
    delta = team[i, receiver]-team[i-2, receiver]
    along = (team[i+2, receiver]-team[i, receiver]) @ delta / max(.001, np.linalg.norm(delta))
    return names[receiver], pressure and speed >= 2 and 4 <= travel <= 20, along


def validate(folder, raw, failed=False):
    counts = Counter()
    runs = []
    for play, *scene in german_events(folder, raw):
        if (play.get('Evaluation') == 'unsuccessful') != failed:
            continue
        if not failed and not play.get('Recipient'):
            counts['unlabelled'] += 1
            continue
        guess = infer(*scene)
        if isinstance(guess, str):
            counts[guess] += 1
        else:
            name, subset, along = guess
            if subset:
                runs.append(along)
            label = 'candidate' if failed else 'right' if name == play.get('Recipient') else 'wrong'
            counts[label, bool(subset)] += 1
    print('failed' if failed else 'completed', sum(counts.values()), counts, 'first .4 s', np.mean(runs) if runs else None)


def compare_arrivals(inside, players, frames, kick, contact, thoughts, picture, people, audit):
    """Change the inputs one at a time in the offline race, never in live play."""
    me, to, winner = (int(v) for v in (kick['who'], kick['to'], contact['who']))
    if contact['what'] not in (2, 7, 12) or winner < 0:
        return
    away = me >= 11
    order = ([*range(11, 22), *range(11)] if away else list(range(22)))
    order = [order[j] for j in people]

    def local(point):
        return [105, 68] - point if away else point

    def index(t):
        return np.searchsorted(frames['t'], t, side='right') - 1

    def actual(at):
        a, b = players[at, order], players[at-2, order]
        return np.c_[local(a), (-1 if away else 1)*(a-b)/.2]

    def shot(origin, aim):
        delta = aim-origin
        return 11*delta/np.linalg.norm(delta)

    n = inside.notes
    box = np.array([n.ball_x, n.ball_y])
    aim = local(np.array([kick['tx'], kick['ty']]))
    origin = local(np.array([kick['x'], kick['y']]))
    at = index(kick['t'])
    compared = index(inside.t+n.when[0]+.05)
    real_picture = actual(compared)
    real_launch = actual(at)
    # Both samples precede contact for the traces selected below.
    flown = np.array([frames['bx'][at+1:at+3], frames['by'][at+1:at+3]]).T
    launch_velocity = (local(flown[1])-local(flown[0]))/.1
    races = (race(picture, box, shot(box, aim)),
             race(real_picture, box, shot(box, aim)),
             race(real_launch, origin, shot(origin, aim)),
             race(real_launch, origin, launch_velocity))
    if winner == to:
        label = 'receiver won'
    elif winner in order:
        label = 'defender touched first'
    else:
        return
    worlds = [int(row[0] < min(row[1:])) for row in races]
    audit[label].append(worlds)
    if winner in order[1:] and worlds[0]:
        d = order.index(winner)
        misses = np.linalg.norm(picture[:, :2]-real_picture[:, :2], axis=1)
        before = index(contact['t'])
        point = np.array([contact['x'], contact['y']])
        flight = np.c_[frames['bx'][at+1:before+1], frames['by'][at+1:before+1]]
        closest = np.linalg.norm(players[at+1:before+1, to]-flight, axis=1).min()
        attempts = thoughts[(thoughts['who'] == to) & (thoughts['t'] > kick['t'])
                            & (thoughts['t'] < contact['t']) & (thoughts['chose']['kind'] == 1)]
        first = attempts[0]['t']-kick['t'] if len(attempts) else np.nan
        audit['apparently reachable interceptions'].append([
            kick['t'], me, to, winner, *worlds, n.options[n.chosen].pace,
            n.age[people[0]], n.age[people[d]], misses[0], misses[d],
            kick['t']-inside.t, contact['t']-kick['t'],
            np.linalg.norm(players[before, to]-point), np.linalg.norm(launch_velocity),
            closest, first, *[v for row in races for v in row[[0, d]]],
        ])


def picture(run, me, to, thought, target, path, success, audit, context=None):
    """What appeared reachable from this thought, before the result was known."""
    inside = run.inside(me, max(0, float(thought['t'])-1e-5))
    if not inside or abs(inside.t-thought['t']) > .001:
        return
    n = inside.notes
    if not 0 <= n.chosen < n.n or abs(n.when[0]-.15) > .001:
        return
    choice = n.options[n.chosen]
    if (choice.kind != 2 or choice.who != to%11 or
            not np.allclose([choice.x, choice.y], target)):
        return
    now = np.c_[n.x, n.y]
    expected = np.c_[n.next_x, n.next_y][:22]
    actual = path[round((inside.t+n.when[0])*10)]
    if me >= 11:
        actual = [105, 68]-actual
    miss = np.linalg.norm(expected[to%11]-actual)
    # Estimate motion from the two pictures. Never feed the actual run to the race.
    people = [to%11] + [i for i in range(11, 22) if n.playing[i]]
    state = np.c_[expected, (expected-now)/n.when[0]][people]
    ball = np.array([n.ball_x, n.ball_y])
    if context is not None:
        compare_arrivals(inside, *context, state, people, audit)
    # Diagnostic sensitivity only. Existing real.open_way speed and one ground
    # kick spread from World::kick at this rating before extra pressure.
    spread = .008+.035*(1-TEAM['level']/99)
    options = [choice]+[o for i, o in enumerate(n.options[:n.n])
                        if i != n.chosen and o.kind == 2 and o.who == choice.who]
    results = []
    for option in options:
        dx, dy = np.array([option.x, option.y])-ball
        angle = np.arctan2(dy, dx)
        wins = 0
        for direction in (angle-spread, angle, angle+spread):
            for speed in (11*(1-spread), 11, 11*(1+spread)):
                times = race(state, ball, speed*np.array([np.cos(direction), np.sin(direction)]))
                wins += int(times[0] < times[1:].min(initial=99))
        results.append(wins)
    audit['picture', success].append([miss, choice.pace, results[0], len(results) > 1,
                                      max(results) > results[0]])


def trace(frames, thoughts, events, counts, audit, run=None):
    """Keep the original decisions and execution. No imposed kicks or restarted minds."""
    xy = np.stack([frames['x'], frames['y']], axis=-1)
    ball = np.c_[frames['bx'], frames['by']]
    for k, kick in enumerate(events):
        if kick['t'] <= 15 or kick['what'] != 1 or kick['kind'] != 2:
            continue
        t, me, to = kick['t'], int(kick['who']), int(kick['to'])
        at = int(np.searchsorted(frames['t'], t, side='right'))-1
        side = me//11
        opponents = slice(11, 22) if side == 0 else slice(0, 11)
        origin = np.array([kick['x'], kick['y']])
        aim = np.array([kick['tx'], kick['ty']])
        counts['passes'] += 1
        # World records a first-time touch immediately before its kick.
        previous = events[k-1] if k else None
        first_time = (previous is not None and previous['t'] == t
                      and previous['who'] == me and previous['what'] == 2
                      and previous['kind'] == 2)
        counts['first-time' if first_time else 'ordinary'] += 1
        if to < 0 or at+4 >= len(xy):
            counts['no target or edge'] += 1
            continue
        path = xy[:, to]
        v = (path[at]-path[at-4])/.4
        speed = np.linalg.norm(v)
        d = np.linalg.norm(origin-path[at])
        press = np.linalg.norm(xy[at, opponents]-origin, axis=1).min()
        if speed < 2 or press >= 3 or not 4 <= d <= 20:
            continue
        unit = v/speed
        tail = events[k+1:]
        contacts = tail[np.isin(tail['what'], [1, 2, 6, 7, 8, 9, 10, 11, 12])]
        control = contacts[np.isin(contacts['what'], [1, 2, 7, 8, 9, 10, 11])]
        counts['moving under pressure'] += 1
        if not len(contacts) or not len(control):
            counts['censored'] += 1
            continue
        hit, got = contacts[0], control[0]
        def outcome(e):
            if e['what'] in (1, 8, 9, 10, 11):
                return 'dead or restart'
            return 'target' if e['who'] == to else 'mate' if e['who']//11 == side else 'opponent'
        counts[outcome(hit), outcome(got)] += 1
        if hit['t']-t < .4:
            counts['early'] += 1
            continue
        end = int(np.searchsorted(frames['t'], hit['t'], side='right'))-1
        track = path[at:end+1]-path[at]
        aim_run = (aim-path[at]) @ unit
        line = aim-origin
        ray = line/np.linalg.norm(line)
        actual = ball[at+4]-origin
        error = np.linalg.norm(actual-ray*(actual@ray))
        defenders = xy[:, opponents]
        nearest = np.linalg.norm(defenders[at]-aim, axis=1).argmin()
        closed = np.linalg.norm(defenders[at, nearest]-aim)-np.linalg.norm(defenders[end, nearest]-aim)
        first = np.array([hit['x'], hit['y']])
        along = track @ unit
        speeds = np.linalg.norm(np.diff(track, axis=0), axis=1)
        audit['all'].append([along[4], along[-1], aim_run, error, closed])
        if outcome(hit) == 'target':
            audit['target'].append([along[4], along[-1], aim_run, error, closed, speeds.sum(),
                                speed*(end-at)/10, (first-aim)@unit, (first-origin)@ray-np.linalg.norm(line)])
        if first_time:
            counts['early-flight first-time', outcome(hit)] += 1
            continue
        # A thought sharing the event timestamp runs on the next tick, after release.
        prior = thoughts[(thoughts['who'] == me) & (thoughts['t'] < t)]
        if not len(prior):
            continue
        opts = prior['chose']
        fits = (opts['kind'] == 2) & (opts['who'] == to%11)
        def global_xy(p):
            return np.array([105, 68])-p if side else p
        def target(q):
            return global_xy(np.array([q['x'], q['y']]))
        if not fits[-1] or not np.allclose(target(opts[-1]), aim):
            counts['unmatched thought'] += 1
            continue
        if run is not None:
            picture(run, me, to, prior[-1], global_xy(aim), path, outcome(hit), audit, (xy, frames, kick, hit, thoughts))
        if outcome(hit) != 'target':
            continue
        start = np.flatnonzero(~fits)
        start = start[-1]+1 if len(start) else 0
        seen = global_xy(prior[-1]['sees'].reshape(-1, 2)[to%11]/10)
        moment = round(prior[-1]['t']*10)
        response = thoughts[(thoughts['who'] == to) & (thoughts['t'] > t) & (thoughts['t'] < hit['t'])]
        wins = response[response['chose']['kind'] == 1]
        audit['choice'].append([t-prior[start]['t'], np.linalg.norm(target(opts[start])-aim),
                                np.linalg.norm(seen-path[moment]), opts[-1]['pace']])
        if len(wins):
            audit['meet'].append([wins[0]['t']-t, (target(wins[0]['chose'])-aim)@unit])


def game(seed):
    a = lab.side(**TEAM)
    run = lab.Run(a, a, seed, keeps=seed < 5009).go(180)
    return analyse(run.told()[:3], run if seed < 5009 else None, seed)


def analyse(buffers, run=None, seed=None):
    audit = defaultdict(list)
    counts = Counter()
    f, t, e = [np.frombuffer(buf, dtype=dtype) for buf, dtype in
               zip(buffers, (lab.Frame, lab.Thought, lab.Event))]
    trace(f, t, e, counts, audit, run)
    key = 'apparently reachable interceptions'
    if key in audit:
        audit[key] = [[seed, *row] for row in audit[key]]
    q = f[::2]
    p = np.stack([q['x'], q['y']], axis=-1).reshape(-1, 2, 11, 2)
    b = np.c_[q['bx'], q['by'], q['bz']]
    still = np.linalg.norm(np.diff(b[:, :2], axis=0, append=np.nan), axis=1)*real.HZ < .05
    return counts, audit, e.copy(), (p, b, q['side'], (q['side'] >= 0) & ~still & (q['t'] > 15))


def report(games):
    audit = defaultdict(list)
    counts = Counter()
    stretches = []
    kicks = []
    for events, rows, event_list, stretch in games:
        kicks.append(event_list)
        counts.update(events)
        for key, values in rows.items():
            audit[key].extend(values)
        stretches.append(stretch)
    print(counts)
    print('all/target: along at .4 s, total along, aim along, cross-track, defender closed')
    print('target also: path length, initial speed x time, contact past aim along run and pass')
    print('choice: seconds, revision, perceived error, chance. meet: seconds, beyond aim')
    print('picture: forecast miss, chance, wins/9, alternative present, alternative won more')
    print('arrival comparisons: receiver-first count from picture, corrected positions and '
          'velocities, release state, then measured early flight')
    for key, rows in audit.items():
        if key == 'apparently reachable interceptions':
            print(key, 'seed, time, passer, receiver, defender, four race results, chance, '
                  'two sight ages, two errors, wait, flight, receiver gap at touch, speed, '
                  'minimum receiver gap, first win decision, four arrival time pairs')
            for row in rows:
                print(np.round(row, 3).tolist())
        else:
            print(key, len(rows), np.mean(rows, axis=0).round(3))
    return profiles(stretches, kicks)


if __name__ == '__main__':
    german, skill, raw = sys.argv[1:]
    german = _full_tracking(german)
    pitch = report(lab.many([(game, seed) for seed in range(5001, 5025)]))
    print('German')
    match(pitch, profiles(real.real(german)))
    print('SkillCorner')
    match(pitch, profiles(learning(skill)))
    validate(german, raw)
    validate(german, raw, failed=True)
