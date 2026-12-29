"""Do our player ratings measure a footballer's own quality? Checked on real matches.

    python -m benchmarks.benchmark_playerank load wyscout   RAW TM OUT.pkl [COMPETITION ...]
    python -m benchmarks.benchmark_playerank load statsbomb RAW TM OUT.pkl [COMPETITION/SEASON ...]
    python -m benchmarks.benchmark_playerank check OUT.pkl [LATER.pkl]

RAW: events.zip, matches.zip, players.json (doi 10.6084/m9.figshare.c.4415000), or a clone of
github.com/statsbomb/open-data. TM: player_valuations.csv.gz, players.csv.gz (github.com/dcaribou/
transfermarkt-datasets). None of it is in the repo. Needs numpy and xgboost.
Method, limits fixed before running and results: docs/PLAYER_RATING_VALIDATION.md.
"""
import csv
import gzip
import json
import math
import pickle
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ratings import match_rating
from stats.playerank import event_features
from stats.playerank_xg import shot_xg

STATS = Path(__file__).parents[1]/'stats'
ROLES = ('Goalkeeper', 'Defender', 'Midfielder', 'Forward')
WEIGHTS = {m: json.loads((STATS/f'playerank_{m.lower()}.json').read_text())['weights'] for m in ('V7c', 'V8')}


# ---- One row a player a match, the same from either provider -------------------------------------

def finish(comp, match, date, teams, score, squads, moves, goals, features, people):
    """squads: team -> starters. moves: (minute, team, off, on). goals: (minute, team scoring)."""
    on = {p: 0. for t in teams for p in squads[t]}
    off, side, stints, pitch, last = {}, {p: t for t in teams for p in squads[t]}, [], {t: set(squads[t]) for t in teams}, 0.
    for minute, team, out, came in sorted(moves, key=lambda m: m[0]) + [(90., None, None, None)]:
        minute = min(90., minute)
        if minute > last:
            stints.append((minute-last, frozenset(pitch[teams[0]]), frozenset(pitch[teams[1]]),
                           sum((1 if t == teams[0] else -1) for m, t in goals if last < m <= minute or m == last == 0)))
            last = minute
        if out in on and out not in off:
            off[out] = minute
            pitch[team].discard(out)
        if came and came not in on:
            on[came], side[came] = minute, team
            pitch[team].add(came)
    rows = []
    for p, start in on.items():
        t, end, f = side[p], off.get(p, 90.), features.get(p, Counter())
        i = teams.index(t)
        if people[p]['role'] == 'Goalkeeper':
            for q, g in features.items():
                if side.get(q) == teams[1-i]:
                    for minute, xg, on_target, goal in g.get('shots', ()):
                        if start <= minute <= end:
                            f['xG faced'] += xg
                            f['Goal conceded'] += goal
                            f['On target faced'] += on_target
                            f['On target xG faced'] += xg*on_target
        rows.append(dict(comp=comp, match=match, date=date, team=t, player=p, minutes=end-start, side=i,
                         gf=score[i], ga=score[1-i], f={k: v for k, v in f.items() if k != 'shots'}, **people[p]))
    return rows, dict(comp=comp, match=match, date=date, stints=stints)


def shot(f, role, minute, xg, on_target, goal, penalty):
    f['Shot attempt'] += 1
    f[role+'|Shot attempt'] += 1
    f['xG'] += xg
    f['Finishing xG'] += xg
    f['Goal'] += goal
    f['On target'] += on_target
    f['Penalty missed'] += penalty and not goal
    f['Big chance missed'] += xg >= .30 and not goal
    f.setdefault('shots', []).append((minute, xg, on_target, goal))


def wyscout(raw, comps):
    grid = json.loads((STATS/'playerank_xt_grid.json').read_text())
    ze, zm = zipfile.ZipFile(raw/'events.zip'), zipfile.ZipFile(raw/'matches.zip')
    people = {p['wyId']: dict(name=' '.join((p['firstName'], p['lastName'])).encode().decode('unicode_escape'),
                              born=p['birthDate'], role=p['role']['name']) for p in json.loads((raw/'players.json').read_text())}
    for comp in comps:
        events = defaultdict(list)
        for e in json.loads(ze.read(f'events_{comp}.json')):
            events[e['matchId']].append(e)
        for m in json.loads(zm.read(f'matches_{comp}.json')):
            teams, features, goals, moves = sorted(int(t) for t in m['teamsData']), {}, [], []
            for e in events[m['wyId']]:
                p, tags = e['playerId'], {t['id'] for t in e['tags']}
                minute = (45 if e['matchPeriod'] == '2H' else 0)+min(45, e['eventSec']/60)
                if p not in people or e['matchPeriod'] not in ('1H', '2H'):
                    continue
                role, f = people[p]['role'], features.setdefault(p, Counter())
                kind = e['subEventName']
                if e['eventName'] == 'Shot' or kind in ('Penalty', 'Free kick shot'):
                    a = e['positions'][0]
                    xg = shot_xg(a['x']*1.05, (100-a['y'])*.68, 403 in tags, kind)
                    shot(f, role, minute, xg, 1801 in tags or 101 in tags, 101 in tags, kind == 'Penalty')
                    if 101 in tags:
                        goals.append((minute, e['teamId']))
                else:
                    f.update(event_features(e, role, {}, grid))
                f['Assist'] += 301 in tags
                f['Actions'] += 1
                if 102 in tags:
                    goals.append((minute, teams[1-teams.index(e['teamId'])]))
                if tags & {1701, 1703}:
                    moves.append((minute, e['teamId'], p, None))
                if kind == 'Ground attacking duel' and tags & {503, 504}:
                    f['Take-on won' if 703 in tags else 'Take-on lost'] += 1
            squads = {}
            for t in teams:
                shape = m['teamsData'][str(t)]['formation']
                squads[t] = [p['playerId'] for p in shape['lineup'] if p['playerId'] in people]
                subs = shape['substitutions']
                moves += [(s['minute'], t, s['playerOut'], s['playerIn'] if s['playerIn'] in people else None)
                          for s in (subs if isinstance(subs, list) else ())]
            yield finish(comp, m['wyId'], m['dateutc'][:10], teams, [m['teamsData'][str(t)]['score'] for t in teams],
                         squads, moves, goals, features, people)


# StatsBomb's position, in our four roles; its pitch is 120 x 80 with y down, ours 105 x 68.
def place(name):
    return ('Goalkeeper' if name == 'Goalkeeper' else 'Defender' if name.endswith('Back') else
            'Midfielder' if 'Midfield' in name else 'Forward')


def statsbomb(raw, comps):
    grid = json.loads((STATS/'playerank_xt_grid.json').read_text())
    def threat(a):
        return grid[min(7, int(a[1]/10))][min(11, int(a[0]/10))]
    def quality(e):         # yards from the goal, so the box is its real size
        x, y = 105-(120-e['location'][0])*.9144, 34+(e['location'][1]-40)*.9144
        return shot_xg(min(105, max(0, x)), min(68, max(0, y)), e['shot']['body_part']['name'] == 'Head',
                       {'Penalty': 'Penalty', 'Free Kick': 'Free kick shot'}.get(e['shot']['type']['name'], 'Shot'))
    for comp in comps:
        for m in json.loads((raw/f'data/matches/{comp}.json').read_text()):
            events = json.loads((raw/f"data/events/{m['match_id']}.json").read_text())
            names = {p['player_id']: p.get('player_nickname') or p['player_name'] for t in
                     json.loads((raw/f"data/lineups/{m['match_id']}.json").read_text()) for p in t['lineup']}
            teams = [m['home_team']['home_team_id'], m['away_team']['away_team_id']]
            people, features, goals, moves, squads = {}, {}, [], [], {}
            chances = {e['shot']['key_pass_id']: quality(e) for e in events if e.get('shot', {}).get('key_pass_id')
                       and e['shot']['outcome']['name'] != 'Goal'}
            for e in events:            # who played where, first
                kind = e['type']['name']
                if kind == 'Starting XI':
                    squads[e['team']['id']] = [x['player']['id'] for x in e['tactics']['lineup']]
                    for x in e['tactics']['lineup']:
                        people[x['player']['id']] = place(x['position']['name'])
                elif 'player' in e and 'position' in e and kind != 'Substitution':
                    people.setdefault(e['player']['id'], place(e['position']['name']))
            people = {p: dict(name=names.get(p, ''), born='', role=r) for p, r in people.items()}
            for e in events:
                p, kind = e.get('player', {}).get('id'), e['type']['name']
                if p not in people or e['period'] > 2:
                    continue
                minute = min(45*e['period'], e['minute']+e['second']/60)
                role, f, d = people[p]['role'], features.setdefault(p, Counter()), e.get({'Goal Keeper': 'goalkeeper', '50/50': '50_50'}.get(kind, kind.lower().replace(' ', '_')), {})
                name = lambda k: d.get(k, {}).get('name', '')
                acts = []
                if kind == 'Substitution':
                    came = d['replacement']['id']
                    people.setdefault(came, dict(name=names.get(came, ''), born='', role=role))
                    moves.append((minute, e['team']['id'], p, came))
                    continue
                if kind == 'Pass':
                    good, restart = 'outcome' not in d, name('type')
                    fixed = {'Corner': 'Corner', 'Goal Kick': 'Goal kick', 'Throw-in': 'Throw in',
                             'Free Kick': 'Free kick cross' if d.get('cross') else 'Free Kick'}.get(restart)
                    part = name('body_part')
                    long = d['length'] > 45 and name('height') == 'High Pass'
                    acts.append(fixed or ('Cross' if d.get('cross') else 'Smart pass' if d.get('through_ball') else
                                'Head pass' if part == 'Head' else 'Hand pass' if part == 'Keeper Arm' else
                                'Launch' if long and role == 'Goalkeeper' else 'High pass' if name('height') == 'High Pass' else
                                'Simple pass')+(' accurate' if good else ' inaccurate'))
                    if restart == 'Interception':
                        acts.append('Interception')
                    if chances.get(e['id'], 0) >= .05:      # Wyscout's key pass is a good chance; theirs is any shot
                        acts.append('Key pass')
                    f['Assist'] += bool(d.get('goal_assist'))
                    if good and not fixed:
                        f['xT'] += threat(d['end_location'])-threat(e['location'])
                elif kind == 'Shot':
                    goal = name('outcome') == 'Goal'
                    shot(f, role, minute, quality(e), goal or name('outcome') in ('Saved', 'Saved to Post'), goal, name('type') == 'Penalty')
                    if goal:
                        goals.append((minute, e['team']['id']))
                elif kind == 'Dribble':
                    won = name('outcome') == 'Complete'
                    acts.append('Ground attacking duel '+('won' if won else 'lost'))
                    f['Take-on won' if won else 'Take-on lost'] += 1
                elif kind == 'Duel' and name('type') == 'Tackle':
                    acts.append('Ground defending duel '+('lost' if 'Lost' in name('outcome') else 'won'))
                elif kind == 'Duel':
                    acts.append('Air duel lost')
                elif kind == 'Dribbled Past':
                    acts.append('Ground defending duel lost')
                elif kind == '50/50':
                    acts.append('Ground loose ball duel '+('won' if name('outcome') in ('Won', 'Success To Team') else 'lost'))
                elif kind == 'Interception' and 'Lost' not in name('outcome'):
                    acts.append('Interception')
                elif kind == 'Goal Keeper' and name('type') in ('Shot Saved', 'Penalty Saved'):
                    acts.append('Successful save attempt')
                elif kind == 'Foul Committed':
                    acts.append('Foul')
                elif kind == 'Own Goal For':
                    goals.append((minute, e['team']['id']))
                if any(e.get(k, {}).get('aerial_won') for k in ('pass', 'shot', 'clearance', 'miscontrol')):
                    acts.append('Air duel won')
                card = name('card') if kind in ('Foul Committed', 'Bad Behaviour') else ''
                if card:
                    acts.append({'Yellow Card': 'Yellow card', 'Red Card': 'Red card', 'Second Yellow': 'Second yellow'}[card])
                    if card != 'Yellow Card':
                        moves.append((minute, e['team']['id'], p, None))
                f.update(acts)
                f.update(role+'|'+a for a in acts)
                f['Actions'] += kind in ('Pass', 'Shot', 'Dribble', 'Duel', 'Interception', 'Clearance', 'Foul Committed', 'Dribbled Past', '50/50')
            for t in teams:             # an own goal is sometimes recorded without a player
                if not any(e['type']['name'] == 'Own Goal For' and 'player' in e for e in events):
                    goals += [(min(45*e['period'], e['minute']+e['second']/60), t) for e in events
                              if e['type']['name'] == 'Own Goal For' and e['team']['id'] == t]
            yield finish(comp, m['match_id'], m['match_date'], teams, [m['home_score'], m['away_score']],
                         squads, moves, goals, features, people)


# ---- The systems compared --------------------------------------------------------------------------

def legacy(row):
    """ratings.match_rating on a real performance. Errors and penalties given away aren't in the data."""
    f, st = row['f'], Counter()
    passes = [(k, v) for k, v in f.items() if '|' not in k and k.endswith('accurate')]
    st.update(minutes=row['minutes'], passes=sum(v for _, v in passes), passes_completed=sum(v for k, v in passes if not k.endswith('inaccurate')),
              interceptions=f.get('Interception', 0), key_passes=f.get('Key pass', 0), assists=f.get('Assist', 0),
              tackles=f.get('Ground defending duel won', 0), aerials=f.get('Air duel won', 0),
              dribbles_completed=f.get('Take-on won', 0), dribbles=f.get('Take-on won', 0)+f.get('Take-on lost', 0),
              goals=f.get('Goal', 0), on_target=f.get('On target', 0), big_chances_missed=f.get('Big chance missed', 0),
              penalties_missed=f.get('Penalty missed', 0), saves=f.get('Successful save attempt', 0),
              xg_faced=f.get('xG faced', 0), goals_conceded=f.get('Goal conceded', 0),
              yellow=f.get('Yellow card', 0), red=f.get('Red card', 0)+f.get('Second yellow', 0))
    st['tackle_attempts'] = st['tackles']+f.get('Ground defending duel lost', 0)
    st['aerial_attempts'] = st['aerials']+f.get('Air duel lost', 0)
    return match_rating(st, dict(zip(ROLES, ('GK', 'CB', 'CM', 'ST')))[row['role']], row['gf'], row['ga'])


def weighted(name):
    return lambda row: sum(WEIGHTS[name][k]*v for k, v in row['f'].items() if k in WEIGHTS[name])


# V8 with three changes, chosen on Wyscout 2017/18. Not used by the game.
#  - a chance is worth something even when missed: V8 takes back .25 of the .15 it gives for it
#  - winning the ball by interception counts a quarter: it mostly shows how a team plays
#  - a keeper is judged on goals prevented, not on how many shots his team lets him face
WEIGHTS['candidate'] = {**WEIGHTS['V8'], **{f'{role}|Interception': 0. for role in ROLES}, 'Interception': .005,
                        'Finishing xG': -.05, 'Successful save attempt': 0., 'Goalkeeper|Successful save attempt': 0.,
                        'xG faced': .15, 'Goal conceded': -.15}
SYSTEMS = {'legacy': legacy, **{name: weighted(name) for name in WEIGHTS}}


# ---- What a player was worth before the season: an opinion of him not made from these matches -------

def plain(name):
    text = unicodedata.normalize('NFKD', name.replace('ø', 'o').replace('ł', 'l').replace('đ', 'd').replace('ß', 'ss'))
    return ''.join(c if c.isalpha() else ' ' for c in text if not unicodedata.combining(c)).lower().split()


def table(path):
    with gzip.open(path, 'rt', encoding='utf-8') as f:
        yield from csv.DictReader(f)


def add_values(rows, tm):
    """Transfermarkt's id, position, age and last value before the season, by birthday or name."""
    start = min(r['date'] for r in rows)[:4]+'-08-01'
    after = str(int(start[:4])+1)+'-10-31'
    values, clubs = defaultdict(list), defaultdict(set)
    for v in table(tm/'player_valuations.csv.gz'):
        if v['market_value_in_eur']:
            values[v['player_id']].append((v['date'], float(v['market_value_in_eur'])))
    born, named = defaultdict(list), defaultdict(list)
    for p in table(tm/'players.csv.gz'):
        if p['player_id'] in values and p['date_of_birth']:
            q = dict(id=p['player_id'], words=set(plain(p['name'])), sub=p['sub_position'], born=p['date_of_birth'][:10], group=p['position'])
            born[q['born']].append(q)
            named[' '.join(sorted(q['words']))].append(q)
    found = {}
    for r in rows:
        if r['player'] in found:
            continue
        words = set(plain(r['name']))
        near = [q for q in born[r['born']] if q['words'] & words] if r['born'] else named[' '.join(sorted(words))]
        group = dict(zip(ROLES, ('Goalkeeper', 'Defender', 'Midfield', 'Attack')))[r['role']]
        if not r['born'] and len(near) > 1:
            near = [q for q in near if q['group'] == group and any(start[:4] <= d[:4] <= str(int(start[:4])+1) for d, _ in values[q['id']])]
        best = max(near, key=lambda q: len(q['words'] & words), default=None) if r['born'] or len(near) == 1 else None
        before = sorted(v for v in values[best['id']] if v[0] < start) if best else ()
        later = sorted(v for v in values[best['id']] if start[:4]+'-12-31' < v[0] <= after) if best else ()
        found[r['player']] = dict(later=later[-1][1] if later else None, tm=best and best['id'], sub=best and best['sub'], value=before[-1][1] if before else None,
                                  age=(float(start[:4])+.58-float(best['born'][:4])-float(best['born'][5:7])/12) if best else None)
    for r in rows:
        r.update(found[r['player']])


def one(job):
    source, raw, comp = job
    return list(source(Path(raw), [comp]))


def load(source, raw, tm, comps):
    with Pool(min(4, len(comps))) as pool:
        played = [m for ms in pool.map(one, [(source, raw, c) for c in comps], 1) for m in ms]
    rows = [r for rs, _ in played for r in rs]
    add_values(rows, Path(tm))
    return rows, [m for _, m in played]


# ---- The measures ----------------------------------------------------------------------------------

def residual(y, *controls):
    x = np.column_stack([np.ones(len(y)), *controls])
    return y-x @ np.linalg.lstsq(x, y, rcond=None)[0]


def dummies(labels):
    kinds = sorted(set(labels), key=str)[1:]
    return np.array([[x == k for k in kinds] for x in labels], float).reshape(len(labels), len(kinds))


def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1]) if len(a) > 9 and np.std(a) and np.std(b) else math.nan


def plus_minus(matches, prior=900.):
    """Goals his side gained while he was on, shared among all 22 by ridge regression (minutes of
    average play as the prior). It never sees an event of his, so it is independent of the ratings."""
    ids = {p: i for i, p in enumerate(sorted({p for m in matches for s in m['stints'] for p in s[1] | s[2]}))}
    a, b = np.eye(len(ids)+1)*prior, np.zeros(len(ids)+1)
    for m in matches:
        for minutes, home, away, goals in m['stints']:
            x = np.zeros(len(ids)+1)
            x[[ids[p] for p in home]], x[[ids[p] for p in away]], x[-1] = 1, -1, 1
            i = np.nonzero(x)[0]
            a[np.ix_(i, i)] += minutes*np.outer(x[i], x[i])
            b[i] += goals*x[i]
    fit = np.linalg.solve(a, b)*90
    return {p: fit[i] for p, i in ids.items()}


def seasons(rows, matches, systems, least=10):
    """A line a player a season: his mean rating, whole and in halves, and what else is known of him."""
    comps = defaultdict(list)
    for m in matches:
        comps[m['comp']].append(m)
    half = {}
    for c, ms in comps.items():
        ms.sort(key=lambda m: (m['date'], m['match']))
        half.update({m['match']: i for i, m in enumerate(ms)})
    # Odd and even rounds, so both halves hold every club: ten matches a round is close enough.
    half = {m: i//10 % 2 for m, i in half.items()}
    effect = {(c, h): plus_minus([m for m in ms if half[m['match']] == h]) for c, ms in comps.items() for h in (0, 1)}
    strength, squad = defaultdict(list), defaultdict(dict)
    for r in rows:
        if r['minutes'] >= 60:
            strength[r['comp'], r['team']].append(r['gf']-r['ga'])
            if r['value']:
                squad[r['comp'], r['team']][r['player']] = math.log(r['value'])
    players = defaultdict(list)
    for r in rows:
        if r['minutes'] >= 60:
            players[r['comp'], r['team'], r['player']].append(r)
    out = []
    for (c, t, p), rs in players.items():
        halves = [[r for r in rs if half[r['match']] == h] for h in (0, 1)]
        if len(rs) < least or min(map(len, halves)) < 4:
            continue
        minutes, f = sum(r['minutes'] for r in rs), Counter()
        for r in rs:
            f.update({k: v for k, v in r['f'].items() if '|' not in k})
        passes = sum(v for k, v in f.items() if k.endswith('accurate'))
        out.append(dict(comp=c, team=t, player=p, tm=rs[0]['tm'], name=rs[0]['name'], role=rs[0]['role'], sub=rs[0]['sub'] or '?',
                        age=rs[0]['age'], value=rs[0]['value'] and math.log(rs[0]['value']),
                        later=rs[0]['later'] and math.log(rs[0]['later']), games=len(rs),
                        strength=np.mean(strength[c, t]), squad=np.mean([v for q, v in squad[c, t].items() if q != p]),
                        effect=[effect[c, h].get(p, 0.) for h in (0, 1)],
                        style=[f['Actions']/minutes*90, passes/max(1, f['Actions']), sum(v for k, v in f.items() if 'uel' in k)/minutes*90],
                        **{s: [np.mean([fn(r) for r in q]) for q in (rs, *halves)] for s, fn in systems.items()}))
    return out


def measures(lines, system, role, pick=None):
    """How one system does for one role. Every player is set against others of his role and league."""
    q = [l for l in lines if l['role'] == role]
    if pick is not None:
        q = [q[i] for i in pick(len(q))]
    col = lambda f, l=None: np.array([f(x) for x in (q if l is None else l)], float)
    league = dummies([l['comp'] for l in q])
    r, one, two = (residual(col(lambda l: l[system][i]), league) for i in range(3))
    k = [l for l in q if l['value'] and l['later'] and l['age'] is not None]
    base = [dummies([l['comp'] for l in k]), dummies([l['sub'] for l in k]), col(lambda l: l['age'], k), col(lambda l: l['age']**2, k)]
    club = [col(lambda l: l['strength'], k), col(lambda l: l['squad'], k)]
    style = [np.array([l['style'] for l in k])]
    x, v = col(lambda l: l[system][0], k), col(lambda l: l['value'], k)
    how = [dummies([l['sub'] for l in q]), np.array([l['style'] for l in q])]
    team = [col(lambda l: l['strength'])]
    return dict(players=len(q), repeats=corr(one, two),
                value=corr(residual(x, *base), residual(v, *base)),
                value_own=corr(residual(x, *base, *club), residual(v, *base, *club)),
                growth=corr(residual(x, *base, *club, v), residual(col(lambda l: l['later'], k), *base, *club, v)),
                value_own_not_style=corr(residual(x, *base, *club, *style), residual(v, *base, *club, *style)),
                effect=np.mean([corr(one, residual(col(lambda l: l['effect'][1]), league)), corr(two, residual(col(lambda l: l['effect'][0]), league))]),
                style=1-np.var(residual(r, *how))/np.var(r), club=1-np.var(residual(r, *team))/np.var(r))


def carried(first, second, system, role, moved):
    """The same men two seasons apart, all or only those who changed club: a rating of the man goes
    with him, a rating of his team stays behind."""
    def ranked(lines):
        q = [l for l in lines if l['role'] == role and l['tm']]
        x = residual(np.array([l[system][0] for l in q]), dummies([l['comp'] for l in q]))
        return {l['tm']: v for l, v in zip(q, x/x.std())}
    a, b = ranked(first), ranked(second)
    old, new = ({l['tm']: l['team'] for l in lines if l['tm']} for lines in (first, second))
    # The providers number clubs differently: a club's next self is where most of its men are found.
    self = {t: Counter(new[m] for m in old if old[m] == t and m in new).most_common(1) for t in set(old.values())}
    both = [m for m in a if m in b and (not moved or self[old[m]][0][0] != new[m])]
    return [(a[m], b[m]) for m in both]


def check(lines, later=None, draws=300):
    """Every measure for every role and system, then each against V8 with a 95% interval."""
    rng, others, gaps = np.random.default_rng(1), [s for s in SYSTEMS if s != 'V8'], defaultdict(list)
    def span(gap, keys):
        return ''.join('{:>21}'.format('{:+.2f} to {:+.2f}'.format(*np.nanpercentile([g[k] for g in gap], (2.5, 97.5)))) for k in keys)
    for role in ROLES:
        table = {s: measures(lines, s, role) for s in SYSTEMS}
        n = [m.pop('players') for m in table.values()][0]
        keys = list(table['V8'])
        print(f'\n{role}, {n} player seasons\n{"":14}'+''.join(f'{k:>21}' for k in keys))
        for s, m in table.items():
            print(f'{s:14}'+''.join(f'{m[k]:21.2f}' for k in keys))
        drawn = [rng.integers(0, n, n) for _ in range(draws)]
        got = {s: [measures(lines, s, role, lambda _: d) for d in drawn] for s in SYSTEMS}
        for s in others:
            gap = [{k: a[k]-b[k] for k in keys} for a, b in zip(got[s], got['V8'])]
            print(f'{s+"-V8":14}'+span(gap, keys))
            if role != 'Goalkeeper':
                gaps[s].append(gap)
        if role != 'Goalkeeper':
            for s in SYSTEMS:
                gaps[s, 'itself'].append(got[s])
    print('\nThe three outfield roles, averaged')
    for s, of in gaps.items():
        name = s[0] if isinstance(s, tuple) else s+'-V8'
        print(f'{name:14}'+span([{k: np.mean([g[k] for g in gs]) for k in keys} for gs in zip(*of)], keys))
    if later:
        for moved in (False, True):
            for roles in (ROLES[:1], ROLES[1:]):
                pairs = {s: [p for role in roles for p in carried(lines, later, s, role, moved)] for s in SYSTEMS}
                print('two seasons on,', 'new club,' if moved else 'all,', roles, len(pairs['V8']),
                      {s: round(corr(*zip(*p)), 2) for s, p in pairs.items()})


if __name__ == '__main__':
    if sys.argv[1] == 'load':
        kind, raw, tm, out, *comps = sys.argv[2:]
        data = load({'wyscout': wyscout, 'statsbomb': statsbomb}[kind], raw, tm, comps)
        Path(out).write_bytes(pickle.dumps(data))
    else:
        check(*(seasons(*pickle.loads(Path(p).read_bytes()), SYSTEMS) for p in sys.argv[2:4]))
