"""Compare complete motions, not scores from different score functions."""
import csv,gzip,json,sys
from pathlib import Path
import numpy as np

def read(folder,name):
    return json.load(gzip.open(Path(folder)/name))

def metrics(s,real):
    k=s['who']
    xy=np.column_stack((np.array(s['x'])[:,k],np.array(s['y'])[:,k]))
    ref=np.array(real['us'])[:,k]
    idx=np.round(np.array(s['t'])*5).astype(int)
    sample=np.abs(idx-np.array(s['t'])*5)<.001
    gap=np.linalg.norm(xy[sample]-ref[idx[sample]],axis=1)
    travel=np.abs(np.diff(xy[:,0])).sum()
    return gap.mean(),travel,travel-abs(xy[-1,0]-xy[0,0])

def rows(folders):
    for path in sorted(Path(folders[0]).glob('*.json.gz')):
        ref=read(folders[0],path.name)
        for folder in folders:
            q=read(folder,path.name)
            assert q['meta']==ref['meta'] and q['real']==ref['real']
            for a,b in zip(ref['shadows'],q['shadows'],strict=True):
                assert a['who']==b['who'] and a['t']==b['t']
                yield (q['meta']['id'],a['who'],Path(folder).parent.name,*metrics(b,q['real']))

if __name__=='__main__':
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow(['case','cb','run','mean_gap_m','longitudinal_m','reversal_m'])
    w.writerows(rows(sys.argv[1:]))
