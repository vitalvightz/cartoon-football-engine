"""Derive comparable ground-pass proximity counts from Hudl StatsBomb open data.

Usage: python -m benchmarks.benchmark_statsbomb_360 /path/to/open-data
Source: https://github.com/hudl/open-data (StatsBomb; Euro 2020).
Output is CSV on stdout. See source JSON for the exact input blob hashes.
"""
import csv
import json
import math
from pathlib import Path
import sys

MATCHES = (3788758, 3788773, 3788765)


def xy(p):
    return p[0]*105/120, p[1]*68/80


def edge_distance(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    length = dx*dx+dy*dy
    t = max(0., min(1., ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/length)) if length else 0.
    return math.dist(p, (a[0]+t*dx, a[1]+t*dy))


def visible_circle(p, polygon, radius=4.):
    edges = list(zip(polygon, polygon[1:]+polygon[:1]))
    inside = sum((a[1]>p[1]) != (b[1]>p[1]) and
                 p[0] < (b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]
                 for a,b in edges) % 2
    return inside and min(edge_distance(p,a,b) for a,b in edges)>=radius


def rows(root, match):
    events = json.loads((root/'data/events'/f'{match}.json').read_text())
    frames = {f['event_uuid']:f for f in json.loads((root/'data/three-sixty'/f'{match}.json').read_text())}
    for e in events:
        action = e.get('pass', {})
        if (e['type']['name']!='Pass' or action.get('height',{}).get('name')!='Ground Pass'
                or action.get('type') or 'location' not in e or 'end_location' not in action):
            continue
        p = xy(e['location'])
        distance = math.dist(p,xy(action['end_location']))
        if not .486<=distance<=30:
            continue
        frame = frames.get(e['id'], {})
        area = frame.get('visible_area', [])
        if len(area)<6 or not visible_circle(p,[xy(area[i:i+2]) for i in range(0,len(area),2)]):
            continue
        opponents = [xy(z['location']) for z in frame['freeze_frame'] if not z['teammate'] and not z['keeper']]
        if opponents:
            yield match, e['id'], round(distance,4), round(min(math.dist(p,q) for q in opponents),4), int('outcome' not in action), int(e.get('under_pressure',False))


if __name__ == '__main__':
    writer = csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(('match_id','event_id','recorded_length_m','nearest_visible_outfield_opponent_m','completed','under_pressure'))
    for match in MATCHES:
        writer.writerows(rows(Path(sys.argv[1]),match))
