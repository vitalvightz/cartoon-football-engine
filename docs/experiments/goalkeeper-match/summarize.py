"""Compact match/replay tables; resample whole matches rather than correlated frames."""
import csv,collections,json
import numpy as np
from matches import ROOT
def read(n):return list(csv.DictReader(open(ROOT/n)))
def group(r):return r['match'].split('-h')[0]
def matched(rows,key,fields,eligible=lambda r:True,minreal=5,boot=0):
    real=[r for r in rows if r['source']=='real' and eligible(r)]
    sim=[r for r in rows if r['source']=='practice' and eligible(r)]
    keys={k:i for i,k in enumerate(sorted({key(r) for r in real+sim}))};m=len(fields)
    def matrix(a):
        matches={k:i for i,k in enumerate(sorted({group(r) for r in a}))};M=np.zeros((len(matches),len(keys),m,2))
        for r in a:
            i,j=matches[group(r)],keys[key(r)]
            for k,(_,fn) in enumerate(fields):
                v=fn(r)
                if np.isfinite(v):M[i,j,k]+=[v,1]
        return M
    A,B=matrix(real),matrix(sim)
    def means(a,b):
        aa=a.sum(axis=0);bb=b.sum(axis=0);valid=(aa[:,0,1]>=minreal)&(bb[:,0,1]>0)
        # Match practice exposure to real cell mean, per-metric finite denominators.
        a,b=aa[valid],bb[valid];rc=np.divide(a[...,0],a[...,1],out=np.full_like(a[...,0],np.nan),where=a[...,1]>0)
        mask=np.isfinite(rc)&(b[...,1]>0);w=np.where(mask,b[...,1],0)
        pr=np.divide(np.where(mask,b[...,0],0).sum(axis=0),w.sum(axis=0),out=np.full(m,np.nan),where=w.sum(axis=0)>0)
        re=np.divide(np.nansum(rc*w,axis=0),w.sum(axis=0),out=np.full(m,np.nan),where=w.sum(axis=0)>0)
        return int(bb[valid,0,1].sum()),pr,re
    count,p,r=means(A,B);out=dict(nreal=len(real),npractice=len(sim),matched=count,practice=dict(zip([x[0] for x in fields],p)),real=dict(zip([x[0] for x in fields],r)))
    if boot and len(A)>1 and len(B)>1:
        rng=np.random.default_rng(8920100);D=[]
        for i in range(boot):
            _,x,y=means(A[rng.integers(0,len(A),len(A))],B[rng.integers(0,len(B),len(B))]);D.append(x-y)
        lo,hi=np.nanpercentile(D,[2.5,97.5],axis=0);out['delta_interval']=dict(zip([x[0] for x in fields],zip(lo,hi)))
    return out
def fn(k):return lambda r:float(r[k])
def pos():
    data=read('POSITION.csv');out=[]
    key=lambda r:(r['lateral'],r['cover'],r['approach'],r['phase'])
    for mode in ('off','own'):
        for depth in range(6):
            q=[r for r in data if r['mode']==mode and int(r['depth'])==depth]
            a=matched(q,key,[(k,fn(k)) for k in ('kx','ray','line_gap','dx1')],boot=500 if (mode,depth) in [('off',2),('off',3),('own',3),('own',5)] else 0)
            out.append(dict(mode=mode,depth=depth,**a))
    return out
def other():
    d=matched(read('DISTRIBUTION.csv'),lambda r:(int(np.digitize(float(r['ballx']),[5,12,18])),int(np.digitize(float(r['pressure']),[4,8,15]))), [('own',lambda r:float(r['outcome']=='own')),('dx',fn('dx')),('travel',fn('travel'))],eligible=lambda r:r['outcome'] in ('own','opponent'),boot=500)
    l=matched(read('LOOSE.csv'),lambda r:(int(np.digitize(float(r['ballx']),[10,20,30])),int(np.digitize(float(r['keeper_distance']),[5,10,15]))), [('keeper',lambda r:float(r['outcome']=='keeper')),('own',lambda r:float(r['outcome'] in ('keeper','defender')))],eligible=lambda r:r['outcome'] in ('keeper','defender','opponent'))
    rc=matched(read('RECOVERY.csv'),lambda r:(int(np.digitize(float(r['start']),[18,25])),int(np.digitize(float(r['ballx']),[35,50])),int(np.digitize(float(r['cover']),[3,6]))),[(k,fn(k)) for k in ('start','retreat1','retreat2','retreat3')])
    return dict(distribution=d,loose=l,recovery=rc)
def clips():
    rows=json.loads((ROOT/'REPLAYS.json').read_text());out=[]
    for r in rows:
        a=np.array(r['real']);b=np.array(r['ours']);p=np.array(r['ball']);assert np.max(abs(a[0]-b[0]))<.001
        out.append(dict(mode=r['mode'],lo=r['lo'],hi=r['hi'],spell=r['spell'],cut=r['cut'],seed=r['seed'],ballx1=p[5,0],bally1=p[5,1],start_x=a[0,0],real1=a[5,0],ours1=b[5,0],real2=a[10,0],ours2=b[10,0],real3=a[15,0],ours3=b[15,0],real4=a[-1,0],ours4=b[-1,0],distance4=np.linalg.norm(a[-1]-b[-1])))
    with open(ROOT/'REPLAY_SUMMARY.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
    p=json.loads((ROOT/'PERFECT.json').read_text())
    return [dict(mode=m,label=l,n=len(q),normal=float(np.mean([x['normal'][-1][0]-x['real'][-1][0] for x in q])),perfect=float(np.mean([x['perfect'][-1][0]-x['real'][-1][0] for x in q])),still_abs_over3=sum(abs(x['perfect'][-1][0]-x['real'][-1][0])>3 for x in q)) for m in ('off','own') for l in ('discrepant','near-match') for q in [[x for x in p if x['mode']==m and x['label']==l]] if q]
if __name__=='__main__':
    summary=dict(positions=pos(),**other(),perfect=clips());(ROOT/'SUMMARY.json').write_text(json.dumps(summary,indent=1,default=float));print(json.dumps(summary,indent=1,default=float))
