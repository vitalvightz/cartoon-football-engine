"""Real football played back on our pitch, so that one thing at a time can be judged. Needs the real matches (convert.py).

    python3 -m practice.replay FOLDER passes     # real passes, struck again with everyone where he was: do they come off, and what did our player expect?
    python3 -m practice.replay FOLDER attacks    # real attackers and the real ball against our defenders: do ours get back like the real ones? (needs scipy)

Read across a row. Real players chose these passes, so they are easier than average. Checks, never targets."""
import ctypes as C, sys, numpy as np
from practice import lab, real
HZ=5; F=C.c_float; D=C.c_double; P=C.c_void_p
def lib():
    L=lab.lib(); L.pitch_strike.argtypes=[P,C.c_int,C.c_int,D,D,C.c_bool,P]; L.pitch_track.argtypes=[P,P,C.c_int,P,P,C.c_int]; L.moment_ways.argtypes=[P,C.c_int,F,F,F,P]; return L
def eleven(Q,i): k=np.where(np.isfinite(Q[i,:,0]))[0]; return k if len(k)==11 and k[0]==0 else None       # the keeper is first
def matches(folder):
    """Each half seen from each side, that side attacking x = 105."""
    for h,(X,B,has,live) in enumerate(real.real(folder)):
        for s in (0,1): Q,b=real.mine(X,B,s); yield h//2,Q,b,real.carrier(X,B,has,s),real.carrier(X,B,has,1-s),live.astype(bool),has==1-s

def passes(folder):
    """(everyone (22,4), who, ball, meant for, came off, in the air, m). Meant for: the mate nearest to the way it set off."""
    out=[]
    for _,Q,b,own,opp,live,_ in matches(folder):
        who=np.where(own>=0,own,np.where(opp>=0,100+opp,-1)); at=np.where(who>=0)[0]; V=[real.speed(Q[:,q]) for q in (0,1)]
        for i,j in zip(at,at[1:]):
            if who[i]>=100 or who[j]==who[i] or not 2<=j-i<=25 or not live[i:j+1].all() or np.linalg.norm(b[j,:2]-b[i,:2])<6: continue
            way=b[min(i+3,j),:2]-b[i,:2]; k=[eleven(Q[:,q],i) for q in (0,1)]
            if np.linalg.norm(way)<2.5 or any(q is None for q in k): continue
            men=np.concatenate([np.c_[Q[i,q,k[q]],np.nan_to_num(V[q][i,k[q]])] for q in (0,1)]).astype(np.float32); me=list(k[0]).index(own[i])
            to=men[:11,:2]+men[:11,2:]*.8-b[i,:2]; far=np.linalg.norm(to,axis=1); off=np.abs(np.angle(np.exp(1j*(np.arctan2(to[:,1],to[:,0])-np.arctan2(way[1],way[0]))))); off[me]=9; off[far<4]=9; m=int(np.argmin(off*far**.5))
            if off[m]<=.3 and np.abs(b[i,:2]-men[me,:2]).max()<=2: out.append((men,me,b[i,:2],m,who[j]<100,b[i:j,2].max()>1.5,far[m]))
    return out
def ways(men,me,ball,passing=.75):
    o=np.zeros((44,6),np.float32); men=np.ascontiguousarray(men,np.float32); lib().moment_ways(men.ctypes.data,me,*map(float,ball),passing,o.ctypes.data); return o
def placed(men,me,to):
    """The same men, each side numbered so that everyone starts in the 4-3-3 place he is nearest to, whatever his number in the data. Without it they start 26 m from where they think they belong, not 8, and leave a pass alone to run home."""
    from scipy.optimize import linear_sum_assignment as match
    order=[]; plan=lab.side(level=75,formation='4-3-3').plan
    for q,shape in ((0,plan.with_ball),(11,plan.without)):
        p=men[q+1:q+11,:2] if not q else np.array([105,68])-men[q+1:q+11,:2]; d=np.c_[np.array(shape.dx)[1:],np.array(shape.dy)[1:]]; c=((p-p.mean(0))[:,None]-(d-d.mean(0))[None])**2
        i,j=match(c.sum(2)); k=np.zeros(10,int); k[j]=i; order+=[q,*(q+1+k)]
    return men[order],order.index(me),order.index(to)
def strike(q,seeds=(1,2),ratings={},**switches):
    """(in the air, came off, he expects, then on our pitch: comes off, goes out, an opponent gets it, nobody within 4 s), or None if he wouldn't think it was on."""
    men,me,ball,to,ok,air,_=q; men,me,to=placed(men,me,to); w=ways(men,me,ball)[4*to+2*air]; v=np.ascontiguousarray(men[:,2:],np.float64); o=np.zeros(4); a=dict(level=75,formation='4-3-3',**ratings)
    if not w[0]: return None
    for s in seeds:
        r=lab.Run(lab.side(**a),lab.side(**a),s,lab.start([tuple(map(float,p[:2])) for p in men],tuple(map(float,ball)),me),**switches); r._lib(); lib().pitch_strike(r.w,me,to,float(w[1]),float(w[2]),air,v.ctypes.data)
        e=next((e for e in r.go(4).told()[2] if e.t>.05 and e.what in (2,4,7,8,10,11)),None); o+=[bool(e and e.what in (2,7) and e.who<11),bool(e and e.what==10),bool(e and e.what in (2,4,7) and e.who>10),e is None]
    return (air,ok,w[3],*(o/len(seeds)))
def show_passes(folder):
    Z=passes(folder); A=[q for q in Z if q[5]]; G=[q for q in Z if not q[5]]; G=G[::max(1,len(G)//300)]; R=np.array([r for r in lab.many([(strike,q) for q in A+G]) if r],float)
    print(f'{"":18}{"passes":>7}{"really":>8}{"he expects":>12}{"our pitch":>11}   of those that stay in play     lost to: out, opponent, nobody')
    for n,k in (('along the ground',R[:,0]==0),('in the air',R[:,0]==1)): m=R[k].mean(0); print(f'{n:18}{k.sum():7}{m[1]:8.2f}{m[2]:12.2f}{m[3]:11.2f}   {m[3]/(1-m[4]):.2f}{"":26}{m[4]:.2f}, {m[5]:.2f}, {m[6]:.2f}')

def attacks(folder,most=14):
    """(our eleven in the 4-3-3's places, theirs, ball, who has it, touched, our speeds) from the moment a side lost it, seen by that side. 4 to 14 s."""
    from scipy.optimize import linear_sum_assignment as match
    out=[]; q=lab.side(level=75,formation='4-3-3').plan.without; places=np.c_[np.array(q.dx)[1:],np.array(q.dy)[1:]]
    for _,Q,b,_,his,live,theirs in matches(folder):
        cut=[*(np.where(np.diff(theirs))[0]+1),len(theirs)]; vb=np.gradient(b[:,:2],1/HZ,axis=0)
        for a,e in zip(cut,cut[1:]):
            if not theirs[a] or a<1: continue
            e=min(e,a+most*HZ); stop=np.where(~live[a:e])[0]; e=a+stop[0] if len(stop) else e
            if e-a<4*HZ: continue
            k=[np.where(np.isfinite(Q[a:e,s]).all((0,2)))[0] for s in (0,1)]
            if any(len(x)!=11 or x[0] for x in k): continue
            mid=np.nanmean(Q[max(0,a-3000):a+3000,0][:,k[0][1:]],0); mid-=mid.mean(0); r,c=match(((mid[:,None]-places[None])**2).sum(-1)); o=np.empty(10,int); o[c]=r; o=np.r_[0,k[0][1:][o]]
            has=np.array([list(k[1]).index(x) if x in k[1] else -1 for x in his[a:e]]); hit=np.r_[0,np.linalg.norm(np.diff(vb[a:e],axis=0),axis=1)]>3; hit|=np.r_[False,np.diff(has)!=0]
            out.append((Q[a:e,0][:,o],Q[a:e,1][:,k[1]],b[a:e],has,hit,np.nan_to_num((Q[a+1,0,o]-Q[a-1,0,o])*HZ/2)))
    return out
def defend(q,seed=1,ratings={},weights={},only=None,**switches):
    """Where our eleven were, five times a second: (n,11,2). only: one of ours by number, among the ten real mates of the man he stands in for."""
    us,them,b,has,hit,v=q; n=len(b); t=np.c_[them.reshape(n,22),b,has,hit].astype(np.float32).copy(order='C'); a=dict(level=75,formation='4-3-3',**ratings); v=np.r_[v,np.zeros((11,2))].astype(np.float64).copy(order='C')
    r=lab.Run(lab.side(**a),lab.side(**a),seed,lab.start([tuple(map(float,p)) for p in np.r_[us[0],them[0]].clip([0,0],[105,68])],tuple(map(float,b[0,:2]))),weights,(),False,**switches); r._lib(); m=us.reshape(n,22).astype(np.float32).copy(order='C'); lib().pitch_track(r.w,t.ctypes.data,n,v.ctypes.data,None if only is None else m.ctypes.data,only or 0)
    f=np.frombuffer(r.go((n-1)/HZ+.05).told()[0],dtype=lab.Frame)[::2]; return np.stack([f['x'][:n,:11],f['y'][:n,:11]],-1)
def show_attacks(folder):
    K=attacks(folder); O=lab.many([(defend,q,7+i) for i,q in enumerate(K)]); print(f'{len(K)} attacks. Men goal side, ball 20 to 45 m out:'); A=[]
    for t in (2,4,6,8,10,12):
        got=[((q[0][t*HZ,1:,0]<q[2][t*HZ,0]).sum(),(o[t*HZ,1:,0]<q[2][t*HZ,0]).sum()) for q,o in zip(K,O) if len(o)>t*HZ and len(q[2])>t*HZ and 20<q[2][t*HZ,0]<45]; A+=got*(t>=6); print(f'  {t:2} s after losing it: real {np.mean([x for x,_ in got]):.2f}, ours {np.mean([x for _,x in got]):.2f}  ({len(got)})')
    print(f'  6 s and more: real {np.mean([x for x,_ in A]):.2f}, ours {np.mean([x for _,x in A]):.2f}')

if __name__=='__main__':
    lib(); folder=sys.argv[1]
    for n in sys.argv[2:] or ('passes','attacks'): {'passes':show_passes,'attacks':show_attacks}[n](folder)
