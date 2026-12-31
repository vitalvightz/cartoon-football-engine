"""Same tracking questions for German learning matches and frozen practice pitch."""
from pathlib import Path
from collections import defaultdict,Counter
import csv,json,os
import numpy as np
from practice import lab,real
from matches import ROOT,FIRST,COUNT
GERMAN=Path(os.environ.get('GERMAN_LEARNING_FOLDER',str(ROOT.parent/'transition-data/german'))).resolve()
FILES={'DFL-MAT-J03WMX.npz','DFL-MAT-J03WN1.npz','DFL-MAT-J03WOH.npz','DFL-MAT-J03WOY.npz','DFL-MAT-J03WPY.npz','DFL-MAT-J03WQQ.npz','DFL-MAT-J03WR9.npz'}
if GERMAN.name!='german' or any(p.lower() in ('reserved','spare') for p in GERMAN.parts) or {p.name for p in GERMAN.glob('*.npz')}!=FILES or any(p.is_symlink() for p in GERMAN.glob('*.npz')):
    raise ValueError('Only the exact seven previously used German public learning matches are allowed')
def practice():
    for seed in range(FIRST,FIRST+COUNT):
        with np.load(ROOT/f'game-{seed}.npz') as z:
            f=z['frames'][::2]; P=np.stack([np.stack([f['x'][:,:11],f['x'][:,11:]],1),np.stack([f['y'][:,:11],f['y'][:,11:]],1)],-1)
            B=np.stack([f['bx'],f['by'],f['bz']],-1);has=f['side'].astype(int)
            still=np.linalg.norm(np.diff(B[:,:2],axis=0,append=np.nan),axis=1)*5<.05
            yield str(seed),P,B,has,(has>=0)&~still&(f['t']>15),z['frames'],z['events']
def reference():
    for i,(p,b,h,l) in enumerate(real.real(GERMAN)):
        yield f'german-{i//2+1}-h{i%2+1}',p,b,h,l,None,None
def runs(flag):
    edges=np.flatnonzero(np.diff(np.r_[False,flag,False].astype(int)))
    return zip(edges[::2],edges[1::2])
def inspect_set(source,items):
    positions=[];dist=[];loose=[];events=[]; exposure=0
    for match,P,B,has,live,full,E in items:
        live=live.astype(bool);exposure+=live.sum()/300
        for s in (0,1):
            Q,b=real.mine(P,B,s);us,them=Q[:,0],Q[:,1];g=us[:,0];c=real.carrier(P,B,has,s);o=real.carrier(P,B,has,1-s); n=len(b)
            cover=((us[:,1:,0]<b[:,None,0])&np.isfinite(us[:,1:,0])).sum(1)
            # Require all 22 present and opponent controlled in current/recent frames.
            ok=live&(np.isfinite(us[...,0]).sum(1)==11)&(np.isfinite(them[...,0]).sum(1)==11)&np.isfinite(b).all(1)
            phase=np.zeros(n)
            for i in range(1,n):phase[i]=phase[i-1]+.2 if has[i]==has[i-1] and live[i] and live[i-1] else 0
            goal=np.array([0.,34.]);w=b[:,:2]-goal;rad=np.linalg.norm(w,axis=1);speed=np.r_[0,np.diff(rad)]*5
            ray=np.abs((g[:,0])*w[:,1]-(g[:,1]-34)*w[:,0])/np.maximum(rad,.1)
            near=np.nanmin(np.linalg.norm(us[:,1:]-b[:,None,:2],axis=-1),axis=1)
            line=np.nanmin(us[:,1:,0],axis=1)
            for i in range(5,n-5,5):
                if not ok[i] or not np.isfinite(g[i]).all() or b[i,2]>1:continue
                possession='off' if o[i]>0 and o[i-1]>0 else 'own' if c[i]>0 and c[i-1]>0 else None
                if not possession:continue
                d=int(np.digitize(b[i,0],[12,20,35,50,70]));lat=int(np.digitize(abs(b[i,1]-34),[10,20]));cv=int(np.digitize(cover[i],[2,5]));approach=int(rad[i]-rad[i-2]<-.8)
                ph='transition' if phase[i]<=3 else 'settled' if phase[i]>=6 else 'middle'
                delta=g[i+5,0]-g[i,0] if ok[i:i+6].all() and has[i]==has[i+5] else np.nan
                positions.append(dict(source=source,match=match,side=s,i=i,mode=possession,depth=d,lateral=lat,cover=cv,approach=approach,phase=ph,ballx=b[i,0],bally=b[i,1],kx=g[i,0],ky=g[i,1],ray=ray[i],line_gap=line[i]-g[i,0],near=near[i],dx1=delta))
            # Same proxy: keeper holds at least 0.4s, then first other controlled player within 5s.
            for a,z in runs((c==0)&live):
                if z-a<2 or z>=n-1 or not ok[a] or not ok[z-1]:continue
                end=min(n,z+25);after=np.flatnonzero((c[z:end]>0)|(o[z:end]>=0)|~live[z:end])
                if not len(after):out='unresolved';j=end-1
                else:
                    j=z+int(after[0]);out='stopped' if not live[j] else 'own' if c[j]>0 else 'opponent'
                dist.append(dict(source=source,match=match,side=s,start=a,release=z,ballx=b[z-1,0],pressure=np.nanmin(np.linalg.norm(them[z-1,1:]-b[z-1,:2],axis=1)),duration=(z-a)/5,outcome=out,dx=b[j,0]-b[z-1,0],travel=np.linalg.norm(b[j,:2]-b[z-1,:2]),time=(j-z)/5))
            # Loose ground ball going towards goal just behind the last outfielder.
            cond=ok&(has==1-s)&(o<0)&(c<0)&(b[:,2]<1)&(b[:,0]>0)&(b[:,0]<35)&(b[:,0]<line)&(speed<-2)&(abs(b[:,1]-34)<18)
            until=0
            for a,z in runs(cond):
                if a<until or a<2 or z-a<2:continue
                end=min(n,a+15);until=end
                after=np.flatnonzero((c[a:end]>=0)|(o[a:end]>=0)|~live[a:end])
                if not len(after):j=end-1;out='unresolved'
                else:
                    j=a+int(after[0]);out='stopped' if not live[j] else 'keeper' if c[j]==0 else 'defender' if c[j]>0 else 'opponent'
                loose.append(dict(source=source,match=match,side=s,i=a,ballx=b[a,0],bally=b[a,1],keeperx=g[a,0],keeper_distance=np.linalg.norm(g[a]-b[a,:2]),line=line[a],outcome=out,closest=np.nanmin(np.linalg.norm(g[a:j+1]-b[a:j+1,:2],axis=1))))
        if E is not None:
            for j,e in enumerate(E):
                if e['t']<=15:continue
                what,who,kind=int(e['what']),int(e['who']),int(e['kind']);name=lab.EVENTS[what]
                if what==1 and who>=0 and who%11==0:
                    # Link only actual distribution events; last own catch since last kick.
                    previous=[v for v in E[:j] if v['who']==who and v['what'] in (1,7)]
                    hands=bool(previous and previous[-1]['what']==7 and not any(v['what'] in (8,10,11) for v in E[:j] if v['t']>previous[-1]['t']))
                    after=next((v for v in E[j+1:] if v['t']<=e['t']+5 and v['what'] in (2,4,7,8,10,11)),None)
                    out='unresolved' if after is None else 'own' if after['what'] in (2,7) and after['who']//11==who//11 else 'opponent' if after['what'] in (2,4,7) and after['who']//11!=who//11 else 'stopped/other'
                    events.append(dict(match=match,t=float(e['t']),what='distribution',who=who,kind=kind,hands=hands,outcome=out,x=float(e['x']),y=float(e['y']),tx=float(e['tx']),ty=float(e['ty']),to=int(e['to'])))
                elif (what==1 and kind==5) or what in (6,7,8):
                    events.append(dict(match=match,t=float(e['t']),what='shot' if what==1 else name,who=who,kind=kind,hands='',outcome='',x=float(e['x']),y=float(e['y']),tx=float(e['tx']),ty=float(e['ty']),to=int(e['to'])))
    print(source,'live minutes',round(exposure,2),'position',len(positions),'distribution proxy',len(dist),'loose',len(loose),'events',len(events),flush=True)
    return positions,dist,loose,events
def save(name,rows):
    if not rows:return
    with open(ROOT/name,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
    a=inspect_set('real',reference());b=inspect_set('practice',practice())
    for name,x,y in zip(('POSITION.csv','DISTRIBUTION.csv','LOOSE.csv','EVENTS.csv'),a,b):save(name,x+y)
