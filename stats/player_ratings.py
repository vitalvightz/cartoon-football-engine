"""Experimental extension of the existing match grade; never used for form."""
from collections import Counter, defaultdict
from ratings import match_rating


def role(position):
    return {'GK': 'GK', 'CB': 'CB', 'LB': 'FB', 'RB': 'FB', 'DM': 'CM', 'CM': 'CM',
            'AM': 'AM', 'LM': 'W', 'RM': 'W', 'LW': 'W', 'RW': 'W', 'ST': 'ST'}.get(position)


def rate_players(report, analytics, history):
    reference = defaultdict(list)
    for old in history:
        a = old.get('analytics', {})
        if (a.get('status') != 'complete' or a['model'] != analytics['model']
                or a['grid_sha256'] != analytics['grid_sha256']
                or a.get('ratings', {}).get('method') != 'combined_v4_experimental'):
            continue
        for k, row in a['ratings']['players'].items():
            if old['stats'][k]['minutes'] >= 30:
                reference[row['role']].append(row['rating'])
    ratings = {}
    if analytics['status'] == 'complete':
        for k, row in analytics['players'].items():
            st = Counter(report['stats'][k])
            pos = analytics['positions'].get(k)
            group = role(pos)
            if not group or st['minutes'] <= 0:
                continue
            i = 0 if k.startswith(report['home'] + '/') else 1
            gf, ga = report['score'][i], report['score'][1-i]
            grade = round(match_rating(st, pos, gf, ga, analytics=row), 1)
            result = dict(rating=grade, legacy_rating=round(match_rating(st, pos, gf, ga), 1), role=group)
            peers = reference[group]
            if st['minutes'] >= 30 and len(peers) >= 30:
                result.update(percentile=round(100 * sum((p < grade) + .5 * (p == grade) for p in peers) / len(peers), 1),
                              reference_apps=len(peers))
            ratings[k] = result
    return dict(method='combined_v4_experimental', min_reference_apps=30,
                min_minutes=30, players=ratings)
