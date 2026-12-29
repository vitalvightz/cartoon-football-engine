"""The same questions asked of real matches and of the practice pitch, so the two can be put side by side.

python3 -m practice.real                # the practice pitch beside the real numbers in real.json: about a minute
python3 -m practice.real FOLDER...      # real matches from other folders beside them, with the lowest and highest single match (needs the converted data: see README.md)
python3 -m practice.real FOLDER --save  # measure the seven again and write real.json

Real: seven men's matches, German first and second division, 2022/23. Bassek et al. 2025, doi 10.1038/s41597-025-04505-y, CC BY 4.0.
Numbers to compare with, never a pass mark: real teams differ, and stop for fouls, corners and throw-ins, which are left out here."""
import json, os, sys, warnings
from pathlib import Path
import numpy as np
HERE=Path(__file__).parent; HZ=5; warnings.filterwarnings('ignore')      # moments a second

# A stretch of play: P[moment, side, man, (x, y)] with nan for nobody and the keeper as man 0, B[moment, (x, y, z)], has[moment] 0 or 1, live[moment].
# Side 0 attacks towards x = 105. mine(...) turns it round so that `side` does.
def mine(P,B,side): return (P,B) if side==0 else (np.stack([105-P[...,0],68-P[...,1]],-1)[:,::-1],np.stack([105-B[:,0],68-B[:,1],B[:,2]],-1))
def speed(X): v=np.full_like(X,np.nan); v[1:-1]=(X[2:]-X[:-2])*HZ/2; return v
def carrier(P,B,has,side):
    """Who has the ball at his feet, or -1."""
    d=np.linalg.norm(P[:,side]-B[:,None,:2],axis=-1); d=np.where(np.isnan(d),99,d); k=d.argmin(1); v,b=speed(P[:,side]),speed(B[:,:2]); rel=np.linalg.norm(v[np.arange(len(k)),k]-b,axis=-1)
    c=np.where((d.min(1)<1.8)&(B[:,2]<1)&(has==side)&(rel<4),k,-1); at=np.where(c>=0)[0]
    for a,b in zip(at,at[1:]):              # between two touches it is still his
        if 1<b-a<=6 and c[a]==c[b] and (has[a:b]==side).all(): c[a:b]=c[a]
    return c
def steady(ok,n):
    """Moments after which ok holds for n more."""
    c=np.concatenate([[0],np.cumsum(~ok)]); i=np.arange(len(ok)); return (c[np.minimum(i+n+1,len(ok))]-c[i]==0)&(i+n<len(ok))

def open_way(ball,mates,opponents):
    """Whether a pass along the ground to each mate is open, and how long it is. An opponent beside its way shuts it if he can be there: 1 m, and 3.5 m/s from .3 s on, for a ball at 11 m/s (estimates)."""
    d=mates-ball[:,None]; far=np.linalg.norm(d,axis=-1)+1e-6; u=d/far[...,None]; r=opponents-ball[:,None]; along=np.einsum('nmk,nok->nmo',u,r); off=np.abs(u[...,0][:,:,None]*r[:,None,:,1]-u[...,1][:,:,None]*r[:,None,:,0])
    return ~((along>.5)&(along<far[...,None])&(off<1+3.5*np.maximum(0,along/11-.3))).any(-1),far
def offers(us,them,ball,me):
    """For each moment, how each mate of the man on the ball offers himself: m from the ball, and whether he is free to pass to (4 to 20 m off, an open way, no opponent within 2.5 m)."""
    us=np.where(np.isfinite(us),us,900.); us[np.arange(len(me)),me]=900; us[:,0]=900; them=np.where(np.isfinite(them),them,-500.); clear,far=open_way(ball,us,them)
    return far,clear&(far>4)&(far<=20)&(np.linalg.norm(us[:,:,None]-them[:,None],axis=-1).min(-1)>2.5)

def measure(stretches):
    """stretches: [(P, B, has, live)]. Returns {name: number}. Means are over moments, unless it says a share or a rate."""
    G={}; add=lambda k,v: G.setdefault(k,[]).append(np.atleast_1d(np.asarray(v,float))); minutes=0; runs=[]
    for P,B,has,live in stretches:
        held=np.zeros(len(has))                             # s since the ball changed sides
        for i in range(1,len(has)): held[i]=held[i-1]+1/HZ if has[i]==has[i-1] and live[i] else 0
        live=live.astype(bool); minutes+=live.sum()/HZ/60; own=[carrier(P,B,has,s) for s in (0,1)]
        for s in (0,1):
            Q,b=mine(P,B,s); us,them=Q[:,0],Q[:,1]; vu,vt=speed(us),speed(them); vb=speed(b[:,:2]); c=own[s]; o=own[1-s]; idx=np.arange(len(b)); out=us[:,1:]
            wide=np.nanmax(out[...,1],1)-np.nanmin(out[...,1],1); long_=np.nanmax(out[...,0],1)-np.nanmin(out[...,0],1); mid=np.nanmean(out,1); xs=np.sort(np.where(np.isnan(out[...,0]),999,out[...,0]),1); back=xs[:,1]
            off,on=live&(has==1-s),live&(has==s); near=(b[:,0]>35)&(b[:,0]<75)
            add('wide without the ball',wide[off]); add('wide with the ball',wide[on]); add('long without the ball',long_[off]); add('long with the ball',long_[on]); add('back line, ball in the middle third',back[off&near])
            lag=2*HZ; two=steady(off,lag); add('_slide_x',b[two,1]-34); add('_slide_y',mid[np.where(two)[0]+lag,1]-34)
            # how far people go on the way they are already going
            for name,T in (('.9',.9),('2.4',2.4)):
                n=round(T*HZ); ok=steady(live,n); i=np.where(ok)[0]; v=vu[i,1:]; sp=np.linalg.norm(v,axis=-1); step=us[i+n,1:]-us[i,1:]; along=(step*v).sum(-1)/np.maximum(sp,1e-6)
                for lo,hi in ((1,3),(3,5),(5,7),(7,9)): m=(sp>=lo)&(sp<hi); add(f'goes on for {name} s at {lo*3.6:.0f}-{hi*3.6:.0f} km/h, m',along[m]); add(f'_v{name}{lo}',sp[m])
                k=c[i]; h=k>0; ii,kk=i[h],k[h]; v=vu[ii,kk]; sp=np.linalg.norm(v,axis=-1); ok2=np.array([(c[a:a+n+1]==q).mean()>.6 for a,q in zip(ii,kk)],bool) if len(ii) else np.zeros(0,bool)
                along=((us[ii+n,kk]-us[ii,kk])*v).sum(-1)/np.maximum(sp,1e-6)
                for lo,hi in ((3,5),(5,9)): m=(sp>=lo)&(sp<hi); add(f'the man with the ball goes on for {name} s at {lo*3.6:.0f}-{hi*3.6:.0f} km/h, m',along[m&ok2])
            # what defenders do about a man running at them with it (seen by the side without the ball)
            t=np.where(o>0)[0]; k=o[t]; hx=them[t,k]; hv=vt[t,k]; at=(hv[:,0]<-4)&(hx[:,0]<70); t,hx,hv=t[at],hx[at],hv[at]; d=np.linalg.norm(us[t,1:]-hx[:,None],axis=-1); goal=np.array([0,34.])
            u=goal-hx; far=np.linalg.norm(u,axis=-1); rel=us[t,1:]-hx[:,None]; ahead=(rel*u[:,None]).sum(-1)/far[:,None]; side=np.abs(rel[...,0]*u[:,None,1]-rel[...,1]*u[:,None,0])/far[:,None]
            add('carried at over 14 km/h: nearest defender, m',np.nanmin(d,1)); add('carried at over 14 km/h: share with a man in the way within 8 m',np.any((ahead>.5)&(ahead<8)&(side<2.5),1)); add('carried at over 14 km/h: defenders goal side',np.nansum(us[t,1:,0]<hx[:,None,0],1))
            i=np.where((o>0)&live)[0]; add('nearest defender to the ball, m',np.nanmin(np.linalg.norm(us[i,1:]-b[i,None,:2],axis=-1),1))
            # delay: does anybody get in front of him, and does that slow the ball? (seen by the side without it)
            i=np.where((o>0)&live&(b[:,0]>15)&(b[:,0]<75))[0]; i=i[i+2*HZ<len(b)]; far=np.linalg.norm(goal-b[i,:2],axis=1); u=(goal-b[i,:2])/far[:,None]; rel=us[i,1:]-b[i,None,:2]; ahead=(rel*u[:,None]).sum(-1); side=np.abs(rel[...,0]*u[:,None,1]-rel[...,1]*u[:,None,0])
            near=np.where(np.isnan(ahead),99,np.hypot(ahead,side)).argmin(1); front=np.where((ahead>0)&(side<np.maximum(2.5,.35*ahead)),ahead,99).min(1); deep=b[i,0]<35; more=i+2*HZ
            keeps=np.array([(has[k:k+2*HZ+1]==1-s).all() and live[k:k+2*HZ+1].all() for k in i],bool); comes=(far-np.linalg.norm(goal-b[more,:2],axis=1))/2*3.6
            add('nearest defender is goal side of the ball, share',ahead[np.arange(len(i)),near]>0); add('somebody in front of him within 5 m, ball 15-35 m out, share',front[deep]<5); add('ball comes on with somebody in front within 5 m, km/h',comes[keeps&(front<5)]); add('ball comes on with nobody in front within 10 m, km/h',comes[keeps&(front>=10)])
            t=off&(b[:,0]>20)&(b[:,0]<45); add('defenders goal side, ball 20-45 m out',np.nansum(out[t][...,0]<b[t,None,0],1)); t&=held>=6; add('defenders goal side, ball 20-45 m out, 6 s and more after losing it',np.nansum(out[t][...,0]<b[t,None,0],1))
            i=np.where((c>0)&live)[0]; near,free=offers(us[i],them[i],b[i,:2],c[i]); far=np.sort(near,1); pace=np.linalg.norm(vu[i],axis=-1)*3.6
            for n,k in (('nearest',0),('second',1),('third',2)): add(f'{n} mate to the man on the ball, m',far[:,k])
            add('mates he could play it to within 20 m',free.sum(1)); add('nobody he could play it to within 20 m, share',free.sum(1)==0); add('mates within 20 m, km/h',pace[near<=20])
            j=0
            while j<len(c):                                 # carries
                if c[j]<=0 or not live[j]: j+=1; continue
                e=j
                while e+1<len(c) and c[e+1]==c[j] and live[e+1]: e+=1
                runs.append((us[e,c[j],0]-us[j,c[j],0],(e-j)/HZ)); j=e+1
            sp=np.linalg.norm(vu[:,1:],axis=-1); add('_km',np.nansum(np.where(live[:,None],np.minimum(sp,12),0))/HZ/1000/10); add('_fast',np.nansum(np.where(live[:,None]&(sp>5.5),np.minimum(sp,12),0))/HZ/1000/10)
        turn=has[1:]!=has[:-1]; i=np.where(turn&live[1:]&live[:-1])[0]+1; add('_turn',sum(a+2*HZ<len(has) and (has[a:a+2*HZ]==has[a]).all() for a in i))
    g={k:np.concatenate(v) for k,v in G.items()}; R={k:float(np.nanmean(v)) for k,v in g.items() if k[0]!='_'}
    x,y=g['_slide_x'],g['_slide_y']; R['slides across, m for each m the ball is']=float(np.polyfit(x,y,1)[0]); games=2*len(stretches)
    per=90/minutes/2; R['km for 90 minutes of play']=float(g['_km'].sum()*per); R['km over 20 km/h for 90 minutes of play']=float(g['_fast'].sum()*per)
    r=np.array(runs); per=60/minutes/2; R['forward carries over 10 m, a side an hour of play']=float((r[:,0]>10).sum()*per); R['forward carries over 25 m, a side an hour of play']=float((r[:,0]>25).sum()*per); R['seconds on the ball']=float(r[r[:,1]>0,1].mean())
    R['changes of side that last 2 s, an hour of play']=float(g['_turn'].sum()*60/minutes); return R

def phases(stretches):
    """Layer 2's pieces that need watching one at a time, 2.3 to 2.8. Returns {name: [every case]}. A case the whistle or the end cuts short is left out."""
    R={}; add=lambda k,v: R.setdefault(k,[]).append(float(v)); S=lambda s: int(s*HZ)
    for P,B,has,live in stretches:
        live=live.astype(bool); n=len(has); cut=[0,*(np.where(has[1:]!=has[:-1])[0]+1),n]; spells=[(a,b,int(has[a])) for a,b in zip(cut,cut[1:]) if b-a>=S(1) and has[a] in (0,1)]      # a second at least, or it was only a touch
        whole=lambda a,s: a+S(s)<n and live[a:a+S(s)+1].all()
        for q,(a,b,s) in enumerate(spells):
            Q,ball=mine(P,B,s); us,them=Q[:,0,1:],Q[:,1,1:]; x=ball[:,0]; gone=lambda i,T: b<=i+S(T)
            for i in range(a,b-1):                          # 2.3: the first moment it is settled at the back, 2 s in
                if i<a+S(2) or x[i]>=35: continue
                if whole(i,10): pressed='with a man within 5 m' if np.nanmin(np.linalg.norm(them[i]-ball[i,:2],axis=-1))<5 else 'left alone'; add(f'2.3 at the back, {pressed}: over halfway in 10 s, share',(x[i:min(b,i+S(10))]>52.5).any()); add(f'2.3 at the back, {pressed}: lost in 10 s, share',gone(i,10))
                break
            for i in range(a+S(1),b,S(5)):                  # 2.4: every 5 s of having it in the middle third
                if 35<=x[i]<70 and whole(i,5): add('2.4 middle third: into the last third in 5 s, share',(x[i:min(b,i+S(5))]>=70).any()); add('2.4 middle third: lost in 5 s, share',gone(i,5)); add('2.4 middle third: ball goes 25 m across in 5 s, share',np.ptp(ball[i:min(b,i+S(5)),1])>25)
            for i in range(a,b):                            # 2.5: the first moment in the last third
                if x[i]<75 or i<a+S(1): continue
                if whole(i,8): box=(x>88.5)&(np.abs(ball[:,1]-34)<20.2); add('2.5 last third: into the box in 8 s, share',box[i:min(b,i+S(8))].any()); add('2.5 last third: still have it 8 s on, share',not gone(i,8)); add('2.5 last third: opponents behind the ball',np.nansum(them[i,:,0]>x[i]))
                break
            if q==0: continue
            a0,b0,s0=spells[q-1]
            if s0==s or a-b0>S(1) or b0-a0<S(3): continue   # won off a side that had had it for 3 s
            if whole(a,5):                                  # 2.7, seen by the side that lost it. 2.8, by the side that won it
                where='in their half' if x[a]<52.5 else 'in our half'; add(f'2.7 lost it {where}: have it back in 5 s, share',gone(a,5))
                near=np.argsort(np.linalg.norm(them[a]-ball[a,:2],axis=-1))[:3]; add('2.7 the three nearest: nearer the ball after 2 s, m',np.nanmean(np.linalg.norm(them[a,near]-ball[a,:2],axis=-1)-np.linalg.norm(them[a+S(2),near]-ball[a+S(2),:2],axis=-1)))
                far=np.argsort(np.linalg.norm(them[a]-ball[a,:2],axis=-1))[3:10]; add('2.7 the other seven: run back in 4 s, m',np.nanmean(them[a+S(4),far,0]-them[a,far,0]))
            if whole(a,10) and x[a]<70:
                behind=np.nansum(them[a,:,0]>x[a]); kind='few (5 or less)' if behind<=5 else 'many (6 or more)'; end=min(b,a+S(10)); add(f'2.8 won it with {kind} behind the ball: last 35 m in 10 s, share',(x[a:end]>=70).any()); add('2.8 won it: few men behind the ball, share',behind<=5); add('2.8 won it: ball is further up after 5 s if we still have it, m',x[a+S(5)]-x[a] if not gone(a,5) else np.nan); add('2.8 won it: still have it after 5 s, share',not gone(a,5))
    return R

def real(folder):
    """Every half in a folder. The unseen matches stay shut until a version is finished: REAL_OPEN="step 3, commit abc1234" opens them, and that is written down in matches.json."""
    if Path(folder).resolve().name=='reserved':
        why=os.environ.get('REAL_OPEN'); f=HERE/'matches.json'; kept=json.loads(f.read_text(encoding='utf8'))
        if not why: raise SystemExit('These matches are kept unseen, for the last check of a finished version. Tune on the others. To open them set REAL_OPEN to the step and commit: practice/README.md')
        if why not in kept['opened']: kept['opened'].append(why); f.write_text(json.dumps(kept,indent=1)+'\n',encoding='utf8',newline='\n')
    out=[]
    for f in sorted(Path(folder).glob('*.npz')):
        z=np.load(f)
        for h in (0,1):
            P=z[f'P{h}'].copy(); pos=z[f'pos{h}']
            for t in (0,1): k=list(pos[t]).index('TW'); P[:,t,[0,k]]=P[:,t,[k,0]]
            out.append((P,z[f'B{h}'],z[f'has{h}'],z[f'live{h}']==1))
    return out
def settles(folder,having=False,least=12):
    """Where the middle of a side without the ball (having: with it) is, for where the ball is, once it has been so for `least` s: every moment, and only while the ball hardly moves (under 5 m in 3 s). think.cpp has it with the ball for least=3."""
    R=[]
    for P,B,has,live in real(folder):
        live=live.astype(bool); since=np.zeros(len(has))
        for i in range(1,len(has)): since[i]=0 if has[i]!=has[i-1] or not live[i] else since[i-1]+1/HZ
        for s in (0,1):
            Q,b=mine(P,B,s); x=Q[:,0,1:,0]; n=int(3*HZ); w=live&(has==(s if having else 1-s))&(since>=least)&(np.isfinite(x).sum(1)>=10); w[:n]=False; i=np.where(w)[0]; R.append(np.stack([b[i,0],np.nanmean(x[i],1),abs(b[i,0]-b[i-n,0])],1))
    R=np.concatenate(R); R=R[np.isfinite(R).all(1)]; still=R[R[:,2]<5]; zone=lambda r: (np.clip(r[:,0],0,104)//10).astype(int); weight=lambda r: 1/np.sqrt(np.bincount(zone(r))[zone(r)])      # each 10 m of pitch counts the same
    return {n:np.polyfit(r[:,0],r[:,1],1,w=weight(r)) for n,r in (('every moment',R),('ball hardly moving',still))}
def strays(folder):
    """How far men end up from where they were heading, m, by how near the ball was and s later: what forgetting is made of (wanders in mind/sight.hpp)."""
    R={}; matches=real(folder)
    for near,to in ((0,5),(5,10),(10,20),(20,99)):
        for s in (1,2,3):
            got=[]
            for P,B,has,live in matches:
                X=P.reshape(len(P),-1,2); n=s*HZ; v=np.gradient(X,1/HZ,axis=0)[:-n]; d=np.linalg.norm(X-B[:,None,:2],axis=-1)[:-n]; off=np.linalg.norm(X[n:]-X[:-n]-v*4*(1-np.exp(-s/4)),axis=-1); m=(live[:-n]&live[n:])[:,None]&(d>=near)&(d<to)&np.isfinite(off); got.append(off[m])
            R[f'ball {near}-{to} m away, {s} s']=round(float(np.median(np.concatenate(got))),2)
    return R
def _run(seed,seconds,a,b,weights):
    from practice import lab
    F,T,E,c=lab.play(lab.side(**a),lab.side(**b),seconds,seed,weights=weights); q=np.frombuffer(F,dtype=lab.Frame)[::2]; P=np.stack([np.stack([q['x'][:,:11],q['x'][:,11:]],1),np.stack([q['y'][:,:11],q['y'][:,11:]],1)],-1).astype(np.float32); s=q['side'].astype(int)
    still=np.linalg.norm(np.diff(np.stack([q['bx'],q['by']],-1),axis=0,append=np.nan),axis=-1)*HZ<.05; return P,np.stack([q['bx'],q['by'],q['bz']],-1),s,(s>=0)&~still&(q['t']>15)
def pitch(n=24,seconds=120,first=5001,a={},b={},weights={}):
    from practice import lab
    A=dict(level=75,formation='4-3-3'); return measure(lab.many([(_run,first+s,seconds,{**A,**a},{**A,**b},weights) for s in range(n)]))
GUESSED=('wide','long','back line','goes on','slides','km','defenders goal side','carried at over 14 km/h: defenders goal side')      # rest on men far from the ball, whom the television picture often misses
def show(cols,guessed=False):
    for k in next(iter(cols.values())): print(f'{("~ " if k.startswith(GUESSED) else "  ")*guessed+k:78}'+''.join(f'{c.get(k,float("nan")):10.2f}' for c in cols.values()))
if __name__=='__main__':
    folders=[a for a in sys.argv[1:] if a!='--save']
    if '--save' in sys.argv: R=measure(real(folders[0])); (HERE/'real.json').write_text(json.dumps({k:round(v,3) for k,v in R.items()},indent=0)+'\n'); print(json.dumps(R,indent=0)); sys.exit()
    R=json.loads((HERE/'real.json').read_text()); cols={'real':R}; guessed=False
    for f in folders:
        S=real(f); guessed|=any('seen0' in np.load(q) for q in Path(f).glob('*.npz')); each=[measure(S[i:i+2]) for i in range(0,len(S),2)]; cols.update({Path(f).name[:9]:measure(S),'lowest':{k:min(e.get(k,np.inf) for e in each) for k in R},'highest':{k:max(e.get(k,-np.inf) for e in each) for k in R}})
    if not folders: cols['pitch']=pitch()
    print(' '*78+''.join(f'{c:>10}' for c in cols)); show(cols,guessed)
    if guessed: print('~ rests partly on estimated positions: weak evidence (README.md, The real matches)')
