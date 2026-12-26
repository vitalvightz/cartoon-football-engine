"""Frozen V7c action weights; reporting only, approximate simulator event mapping."""
import json
from collections import Counter
from pathlib import Path

from stats.xt import expected_threat

MODEL = json.loads(Path(__file__).with_name('playerank_v7c_weights.json').read_text())
ROLES = dict(GK='Goalkeeper', CB='Defender', LB='Defender', RB='Defender',
             DM='Midfielder', CM='Midfielder', AM='Midfielder', LM='Midfielder',
             RM='Midfielder', LW='Forward', RW='Forward', ST='Forward')
PASS_TYPES = dict(short='Simple pass', forward='Simple pass', backward='Simple pass',
                  switch='Simple pass', backheel='Simple pass', layoff='Simple pass',
                  cutback='Simple pass', through_ball='Smart pass', chipped='High pass')


def score_actions(actions, role):
    weights = MODEL['weights']
    return sum(count * (weights.get(action, 0) + weights.get(role + '|' + action, 0))
               for action, count in actions.items())


def playerank(report, analytics, grid):
    """Apply the exact frozen coefficients, not a new fit or a 0–10 grade."""
    result = dict(method='V7c', status='partial', players={}, teams={})
    if analytics['coverage']['shots'] != analytics['coverage']['shots_predicted']:
        return result
    actions = {k: Counter() for k, st in report['stats'].items() if st['minutes'] > 0}
    omitted = Counter()
    passes = []
    for event in report['pass_events']:
        key = event.get('player_id')
        if key not in actions:
            omitted['pass identity'] += 1
            continue
        kind = event.get('technique')
        restart = event.get('restart')
        if kind == 'throw_in':
            actions[key]['Throw in'] += 1
            continue
        if restart:
            label = {'goal_kick': 'Goal kick', 'corner': 'Corner',
                     'indirect_free_kick': 'Free kick cross'}.get(restart)
            if label:
                actions[key][label] += 1
            else:
                omitted['restart type'] += 1
            continue
        label = 'Cross' if event.get('stage') == 'cross' else PASS_TYPES.get(kind)
        if label is None:
            omitted['pass type'] += 1
            continue
        actions[key][label + (' accurate' if event.get('completed') else ' inaccurate')] += 1
        passes.append(event)
    threat = expected_threat(dict(report, pass_events=passes, dribble_events=[]), grid)
    if threat['skipped']:
        result['xt_skipped'] = threat['skipped']
        return result
    for event in report.get('tackle_events', ()):
        defender, attacker = event['defender'], event['attacker']
        outcome = event['outcome']
        if outcome == 'foul':
            continue
        pair = {'won': ('won', 'lost'), 'lost': ('lost', 'won'),
                'missed': ('lost', 'won'), 'contained': ('neutral', 'neutral'),
                'miscontrol': ('neutral', 'neutral')}.get(outcome)
        if pair is None or defender not in actions or attacker not in actions:
            omitted['ground duel'] += 1
            continue
        actions[defender]['Ground defending duel ' + pair[0]] += 1
        actions[attacker]['Ground attacking duel ' + pair[1]] += 1
    for key, counts in actions.items():
        st = Counter(report['stats'][key])
        model = analytics['players'][key]
        counts.update({'Air duel won': st['aerials'],
                       'Air duel lost': st['aerial_attempts'] - st['aerials'],
                       'Interception': st['interceptions'], 'Key pass': st['key_passes'],
                       'Foul': st['fouls'], 'Yellow card': st['yellow'] - st['second_yellow'],
                       'Red card': st['red'] - st['second_yellow'],
                       'Second yellow': st['second_yellow'], 'Successful save attempt': st['saves'],
                       'Shot attempt': model['shots'], 'xG': model['xg'],
                       'xT': threat['players'].get(key, {}).get('net', 0.)})
        role = ROLES.get(analytics['positions'].get(key))
        if role is None:
            omitted['unknown role'] += 1
            continue
        result['players'][key] = dict(role=role, score=score_actions(counts, role))
    if not omitted:
        result['status'] = 'mapped'
        result['teams'] = {team: MODEL['intercept'] + sum(
            row['score'] for key, row in result['players'].items() if key.startswith(team + '/'))
            for team in (report['home'], report['away'])}
    result['omitted'] = dict(omitted)
    return result
