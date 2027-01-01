"""Review the first attack of the FA exercise and the earlier six frozen controls."""
import csv,gzip,json,sys
from pathlib import Path
import numpy as np

def opening(q):
    f=np.array(q['frames'])
    holder=f[:,1].astype(int)
    ours=f[:,7:11].reshape(-1,2,2)
    attack=f[:,13:17].reshape(-1,2,2)
    live=(holder==20)|(holder==21)
    beats=live&(f[:,2]<ours[:,:,0].min(axis=1))
    shots=sum(e[1]=='kicked' and e[4]==5 for e in q['events'])
    regained=any(e[1] in ('got','tackled') and 0<=e[2]<11 for e in q['events'])
    # The tracking ball can be ahead of the actual carrier between touches.
    past=live&(attack[np.arange(len(f)),np.maximum(0,holder-20).clip(0,1),0]<ours[:,:,0].min(axis=1))
    return [q['seed'],q['mirror'],q['width'],q['depth'],q['reason'],q['end'],int(regained),shots,int(beats.any()),int(past.any()),min(f[:,2])]
def frozen(q):
    f=q['frames']
    x=np.array([a['x'] for a in f]);y=np.array([a['y'] for a in f])
    ball=np.array([a['ball'][:2] for a in f])
    near=np.hypot(x[:,2:4]-ball[:,0,None],y[:,2:4]-ball[:,1,None]).min(axis=1)
    return [q['case'],q['mirror'],f[-1]['t'],near.mean(),near[-1],(x[:,2:4].min(axis=1)>ball[:,0]).sum()]
if __name__=='__main__':
    root=Path(sys.argv[1])
    for kind,header in [('fa','run seed mirror width depth reason seconds recovery_or_tackle shots ball_past carrier_past min_x'),('frozen','run case mirror end mean_ball_gap final_ball_gap ball_past_frames')]:
        with open(kind+'.csv','w') as file:
            w=csv.writer(file,lineterminator='\n')
            w.writerow(header.split())
            for label in ('control','localgap','support','combined',*sys.argv[2:]):
                if kind=='fa':
                    rows=list(map(opening,json.load(gzip.open(root/(label+'-fa.gz')))))
                    assert len(rows)==64
                    print(label,'regains shots ball_past carrier_past',np.array([r[6:10] for r in rows]).sum(axis=0))
                else:
                    rows=list(map(frozen,json.load(open(root/(label+'-frozen.json')))))
                    assert len(rows)==6
                    print(label,'frozen',np.array([r[3:] for r in rows]).mean(axis=0))
                w.writerows([[label,*row] for row in rows])
