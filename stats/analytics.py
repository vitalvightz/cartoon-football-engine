"""Optional post-match analytics. Never used to decide match outcomes or form."""
import hashlib
import json
import os
import subprocess
from collections import Counter
from math import isfinite
from pathlib import Path

from stats.assisted_xg import assisted_xg
from stats.xt import expected_threat
from stats.player_ratings import rate_players
from stats.playerank_v7c import playerank


def analyse(report, positions, prediction, grid):
    if len(grid) != 8 or any(len(row) != 12 for row in grid) or any(
            not isfinite(x) or not 0 <= x <= 1 for row in grid for x in row):
        raise ValueError('Invalid xT grid')
    shots = {s['action_order']: s for s in report['shot_events']}
    if len(shots) != len(report['shot_events']):
        raise ValueError('Duplicate shot order')
    teams = {t: Counter() for t in (report['home'], report['away'])}
    players = {k: Counter(minutes=st['minutes']) for k, st in report['stats'].items()}
    values = prediction['predictions']
    assisted = assisted_xg(report, values)  # validates probability and uniqueness
    threat = expected_threat(report, grid)
    for order, shot in shots.items():
        key = shot['team'] + '/' + shot['player']
        players[key]['shots'] += 1
        teams[shot['team']]['shots'] += 1
    for p in values:
        shot = shots[p['action_order']]
        key = shot['team'] + '/' + shot['player']
        if shot.get('type') != 'penalty' and shot.get('outcome') not in (None, 'goal'):
            players[key]['model_big_chances_missed'] += int(p['xg'] >= .30)
        if shot.get('keeper_id') in players and shot.get('keeper_xg_counted') is True:
            players[shot['keeper_id']]['xg_faced'] += p['xg']
        for row in (players[key], teams[shot['team']]):
            row['xg'] += p['xg']
            row['shots_predicted'] += 1
    for group, rows in (('players', players), ('teams', teams)):
        for key in assisted[group].keys() | threat[group].keys():
            row = rows[key]
            row['xg_assisted'] = assisted[group].get(key, 0.)
            for field, value in threat[group].get(key, {}).items():
                row['xt_' + field] = value
        for row in rows.values():
            for field in ('xg', 'xg_assisted', 'xt_created', 'xt_reduced', 'xt_net', 'xt_actions', 'shots', 'shots_predicted'):
                row.setdefault(field, 0)
    if len(values) == len(shots) and all(shot.get('outcome') is not None for shot in shots.values()):
        for row in players.values():
            row.setdefault('model_big_chances_missed', 0)
    else:
        for row in players.values():
            row.pop('model_big_chances_missed', None)
    # Only replace keeper expectation when every shot has explicit attribution.
    if all(shot.get('keeper_xg_counted') is False or (shot.get('keeper_xg_counted') is True and shot.get('keeper_id') in players) for shot in shots.values()) and len(values) == len(shots):
        for key, row in players.items():
            if positions.get(key) == 'GK':
                row.setdefault('xg_faced', 0)
    else:
        for row in players.values():
            row.pop('xg_faced', None)
    complete = (len(values) == len(shots) and threat['skipped'] == 0 and not any(
        report['shot_events'][i].get('type') not in ('penalty', 'direct_free_kick')
        for i in assisted['skipped']))
    return dict(status='complete' if complete else 'partial', model=prediction['model'],
                grid_sha256=hashlib.sha256(json.dumps(grid, separators=(',', ':')).encode()).hexdigest(),
                players={k: dict(v) for k, v in players.items()}, teams={k: dict(v) for k, v in teams.items()},
                coverage=dict(shots=len(shots), shots_predicted=len(values), xt_skipped=threat['skipped'],
                              assisted_links_skipped=assisted['skipped']),
                positions={k: positions.get(k) for k in players})


def attach_analytics(report, season):
    command, grid_path = os.environ.get('FOOTBALL_XG_COMMAND'), os.environ.get('FOOTBALL_XT_GRID')
    if command is None and grid_path is None:
        return report
    try:
        argv = json.loads(command or 'null')
        if not isinstance(argv, list) or not argv or not all(isinstance(a, str) and a for a in argv) or not grid_path:
            raise ValueError('Configure FOOTBALL_XG_COMMAND as JSON argv and FOOTBALL_XT_GRID as a path')
        grid = json.loads(Path(grid_path).read_text())
        source = {k: report[k] for k in ('home', 'away', 'action_events', 'shot_events')}
        result = subprocess.run(argv, input=json.dumps(source), text=True, capture_output=True,
                                check=True, timeout=120)
        analytics = analyse(report, {k: p['pos'] for k, p in season['players'].items()},
                            json.loads(result.stdout), grid)
        analytics['ratings'] = rate_players(report, analytics, season['history'])
        analytics['playerank_v7c'] = playerank(report, analytics, grid)
        report['analytics'] = analytics
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or '').strip().splitlines()
        report['analytics'] = dict(status='error', error=detail[-1][:500] if detail else f'xG worker exit {exc.returncode}')
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as exc:
        report['analytics'] = dict(status='error', error=str(exc))
    return report


def season_totals(history):
    """Keep models/grids separate and report coverage rather than counting missing matches as zero."""
    groups = {}
    coverage = Counter()
    for report in history:
        a = report.get('analytics', {})
        coverage[a.get('status', 'not_run')] += 1
        if a.get('status') not in ('complete', 'partial'):
            continue
        method = a.get('ratings', {}).get('method', 'none')
        key = (a['model'], a['grid_sha256'], method)
        group = groups.setdefault(key, dict(model=a['model'], grid_sha256=a['grid_sha256'], matches=0, rating_method=method,
                                            partial_matches=0, players={}, teams={}))
        group['matches'] += 1
        group['partial_matches'] += a['status'] == 'partial'
        for player, rating in a.get('ratings', {}).get('players', {}).items():
            row = group['players'].setdefault(player, Counter())
            if 'rating' in rating:
                row.update(rating_sum=rating['rating'], rated_apps=1)
            if 'percentile' in rating:
                row.update(percentile_sum=rating['percentile'], percentile_apps=1)
        v7c = a.get('playerank_v7c', {})
        if v7c.get('status') == 'mapped':
            for player, rating in v7c['players'].items():
                group['players'].setdefault(player, Counter()).update(playerank_v7c_sum=rating['score'], playerank_v7c_apps=1)
        for field in ('players', 'teams'):
            for player, row in a[field].items():
                totals = group[field].setdefault(player, Counter())
                totals.update(row)
    for group in groups.values():
        for row in group['players'].values():
            if row['playerank_v7c_apps']:
                row['mean_playerank_v7c'] = row['playerank_v7c_sum'] / row['playerank_v7c_apps']
            if row['rated_apps']:
                row['mean_rating'] = round(row['rating_sum'] / row['rated_apps'], 1)
            if row['percentile_apps']:
                row['mean_rating_percentile'] = round(row['percentile_sum'] / row['percentile_apps'], 1)
    return dict(coverage=dict(coverage), groups=list(groups.values()))

