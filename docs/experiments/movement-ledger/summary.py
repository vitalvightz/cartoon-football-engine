"""5 Hz source alignment and full-side diagnostics. No inference of professional intent."""
import json,gzip,sys,csv
from pathlib import Path
import numpy as np
norm=lambda x:np.linalg.norm(x,axis=-1)
def measure(q,model,kind):
    p=np.array(q['pro'])
    b=np.array(q['ball'])[:,:2]
    xy=np.array(q[model])
    for k in q['slots']:
        dx=np.diff(xy[:,k,0]);path=abs(dx).sum()
        yield [q['case'],k,model,norm(xy[:,k]-p[:,k]).mean(),path,path-abs(dx.sum())]
    if kind=='team':
        i,j=q['slots']; opp=np.array(q['opposition'])
        live=np.array(q['holder']); keep=(live>=0)&(live<11)
        sep=norm(xy[:,i]-xy[:,j])
        danger=norm(opp-[0,34]).argsort(axis=1)[:,:2]
        threats=opp[np.arange(len(opp))[:,None],danger]
        gap=norm(xy[:,1:,None]-threats[:,None]).min(axis=1)
        yield [q['case'],'team',model,sep.mean(),norm(xy-b[:,None]).min(axis=1)[keep].mean() if keep.any() else np.nan,gap[keep].mean() if keep.any() else np.nan]
if __name__=='__main__':
    kind=sys.argv[1]
    for name in sys.argv[2:]:
        data=json.load(gzip.open(name))
        for model in (['pro','model'] if name==sys.argv[2] else ['model']):
            rows=[r for q in data for r in measure(q,model,kind)]
            for group,sel in [('transition',lambda r:r[1]!='team' and r[0]<1000),('settled',lambda r:r[1]!='team' and r[0]>=1000),('team',lambda r:r[1]=='team')]:
                a=np.array([r[3:] for r in rows if sel(r)])
                if len(a): print(Path(name).stem,model,group,len(a),np.nanmean(a,axis=0).round(3))
            with open(Path(name).stem+'-'+model+'.csv','w') as out:
                csv.writer(out,lineterminator='\n').writerows(rows)
