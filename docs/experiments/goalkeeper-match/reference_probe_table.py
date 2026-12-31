"""Compact table of exact capture values."""
import json,csv
from matches import ROOT
r=json.loads((ROOT/'REFERENCE_PROBE.json').read_text());rows=[]
keys='time actual_holder seen_holder old_x old_y next_holder weight ball_x ball_y old_check_x old_check_y forecast_anchor_x forecast_anchor_y inertial_anchor_x inertial_anchor_y uncovered perceived_line next_x next_y forecast_check_x forecast_check_y holder_x holder_y actual_ball_x actual_ball_y chosen_x chosen_y eligible'.split()
for group in ('tracked','controls'):
    for q in r[group]:
        if q is None:continue
        a=q['values'];row=dict(group=group,spell=q['spell'],cut=q.get('cut',''),seed=q['seed'],residual=q.get('end_residual',''),shift=q.get('shift',''))
        row.update(dict(zip(keys,a)));rows.append(row)
with (ROOT/'REFERENCE_PROBE.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
