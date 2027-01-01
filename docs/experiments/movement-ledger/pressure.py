"""Count actual exposed frames rather than weighting a two-frame episode the same as a long attack."""
import gzip,json,sys,csv
import numpy as np
def pressure(q,model):
    ball=np.array(q['ball'])[:,:2]
    x=np.array(q[model])
    other=np.array(q['opposition'])
    who=np.array(q['holder'])
    active=(who>=0)&(who<11)
    norm=lambda z:np.linalg.norm(z,axis=-1)
    d=norm(x[:,1:]-ball[:,None]).min(axis=1)
    ids=norm(other-[0,34]).argsort(axis=1)[:,:2]
    gap=norm(x[:,1:,None]-other[np.arange(len(x))[:,None],ids][:,None]).min(axis=1).mean(axis=1)
    deeper=(x[:,1:,0]<ball[:,0,None]).sum(axis=1)
    for idx in np.flatnonzero(active):
        yield (q['case'],idx,ball[idx,0],d[idx],gap[idx],deeper[idx])
if __name__=='__main__':
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['source','model','case','frame','ball_x','nearest','threat','goal_side'])
    for file in sys.argv[1:]:
        qs=json.load(gzip.open(file))
        for model in (['pro','model'] if file==sys.argv[1] else ['model']):
            rows=[r for q in qs for r in pressure(q,model)]
            writer.writerows([[file.split('/')[-1],model,*r] for r in rows])
            a=np.array(rows)
            for limit in (105,52.5,35):
                m=a[a[:,2]<=limit,3:]
                print(file,model,limit,len(m),m.mean(axis=0).round(3),file=sys.stderr)
