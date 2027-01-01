from measure import read,metrics
import csv,sys
from pathlib import Path
root=Path(sys.argv[1])
baseline=read(root/'carrier/traces','1008.json.gz')
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('mask x y pace mean_gap travel reversal final_y'.split())
for mask in (0,16,8,24,17,25):
    q=read(root/f'check{mask}/traces','1008.json.gz')
    assert q['real']==baseline['real'] and q['meta']==baseline['meta']
    for s,b in zip(q['shadows'],baseline['shadows'],strict=True):
        assert s['t']==b['t'] and s['who']==b['who']
        if not mask:assert s['x']==b['x'] and s['y']==b['y']
        if s['who']==2:
            w.writerow([mask,*s['notes'][0]['chosen'][2:5],*metrics(s,q['real']),s['y'][-1][2]])
