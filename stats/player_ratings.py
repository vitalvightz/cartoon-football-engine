"""Experimental positional percentiles, not gameplay grades or validated real-world ratings."""
from collections import defaultdict
from statistics import mean


def role(position):
    return {'GK': 'GK', 'CB': 'CB', 'LB': 'FB', 'RB': 'FB', 'DM': 'CM', 'CM': 'CM',
            'AM': 'AM', 'LM': 'W', 'RM': 'W', 'LW': 'W', 'RW': 'W', 'ST': 'ST'}.get(position)


def features(st, a, group):
    minutes = st.get('minutes', 0)
    if minutes < 30 or not group:
        return None
    scale = 90 / minutes
    get = st.get
    errors = -(get('errors_to_shot', 0) + get('red', 0) + get('penalties_conceded', 0)) * scale
    progression = a['xt_net'] * scale
    if group == 'GK':
        saves, conceded = get('saves', 0), get('goals_conceded', 0)
        # No save percentage when there were no recorded shots on target faced.
        if saves + conceded == 0:
            return None
        return ((saves / (saves + conceded),), (progression,), (errors,))
    return ((a['xg'] * scale, (get('goals', 0) - a['xg']) * scale),
            (a['xg_assisted'] * scale, progression),
            ((get('tackles', 0) + get('interceptions', 0) + get('aerials', 0)) * scale, errors))


def rate_players(report, analytics, history):
    """Compare against earlier complete matches with the same model/grid; ties get midrank."""
    reference = defaultdict(list)
    for old in history:
        a = old.get('analytics', {})
        if (a.get('status') != 'complete' or a['model'] != analytics['model']
                or a['grid_sha256'] != analytics['grid_sha256']):
            continue
        for k, row in a['players'].items():
            group = role(a['positions'].get(k))
            values = features(old['stats'][k], row, group)
            if values is not None:
                reference[group].append(values)
    ratings = {}
    for k, row in analytics['players'].items():
        group = role(analytics['positions'].get(k))
        values = features(report['stats'][k], row, group)
        peers = reference[group]
        if analytics['status'] != 'complete' or values is None or len(peers) < 30:
            continue
        domains = []
        for i, domain in enumerate(values):
            percentiles = []
            for j, value in enumerate(domain):
                percentiles.append(100 * sum((p[i][j] < value) + .5 * (p[i][j] == value)
                                             for p in peers) / len(peers))
            domains.append(mean(percentiles))
        # Equal domain weights are a provisional, transparent design choice.
        ratings[k] = dict(percentile=round(mean(domains), 1), role=group, reference_apps=len(peers),
                          domains=dict(zip((('keeping', 'distribution', 'discipline') if group == 'GK' else ('shooting', 'creation', 'defending')),
                                           (round(v, 1) for v in domains))))
    return dict(method='position_percentile_v1_experimental', min_reference_apps=30,
                min_minutes=30, players=ratings)
