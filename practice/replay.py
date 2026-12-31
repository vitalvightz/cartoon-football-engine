"""Real football played back on our pitch, so that one thing at a time can be judged. Needs the real matches (convert.py).

    python3 -m practice.replay FOLDER passes     # real passes, struck again with everyone where he was: do they come off, and what did our player expect?
    python3 -m practice.replay FOLDER closing    # the same attacks: do ours close down, cover, hold and mark like the real ones?
    python3 -m practice.replay FOLDER line       # the same attacks: does the back line stand and move like the real one? And in our own matches: who stays back, and where is the ball when it changes sides?
    python3 -m practice.replay FOLDER alone      # one of ours among 21 real men
    python3 -m practice.replay FOLDER offering   # a side with the ball: one of ours among 21 real men again. Does he offer himself like the real one? (needs scipy)
    python3 -m practice.replay FOLDER onball     # from the moment a real man gets it, all 22 are ours: how long, how far, and where next? (needs scipy)
    python3 -m practice.replay GERMAN_FOLDER intent   # test existing pass values as clues for an emerging run
    python3 -m practice.replay GERMAN_FOLDER changes  # forecast movement before passes and turnovers
    python3 -m practice.replay GERMAN_FOLDER movement # compare short movement forecasts with full-pitch tracking
    python3 -m practice.replay FOLDER attacks    # real attackers and the real ball against our defenders: do ours get back like the real ones? (needs scipy)

Read across a row. Real players chose these passes, so they are easier than average. Checks, never targets."""
import ctypes as C, sys, numpy as np
from practice import lab, real
HZ=5; F=C.c_float; D=C.c_double; P=C.c_void_p
def lib():
    L=lab.lib(); L.pitch_strike.argtypes=[P,C.c_int,C.c_int,D,D,C.c_bool,P]; L.pitch_track.argtypes=[P,P,C.c_int,P,P,C.c_int]; L.moment_ways.argtypes=[P,C.c_int,F,F,F,P]; L.pitch_moving.argtypes=[P,P]; return L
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
def placed(men,me,to,first_with_ball=True):
    """The same men, each side numbered so that everyone starts in the 4-3-3 place he is nearest to, whatever his number in the data. Without it they start 26 m from where they think they belong, not 8, and leave a pass alone to run home."""
    from scipy.optimize import linear_sum_assignment as match
    order=[]; plan=lab.side(level=75,formation='4-3-3').plan
    for q,shape in ((0,plan.with_ball if first_with_ball else plan.without),(11,plan.without if first_with_ball else plan.with_ball)):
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
def defend(q,seed=1,ratings={},weights={},only=None, inspect=False, **switches):
    """Where our eleven were, five times a second: (n,11,2). only: one of ours by number, among the ten real mates of the man he stands in for."""
    us,them,b,has,hit,v=q; n=len(b); t=np.c_[them.reshape(n,22),b,has,hit].astype(np.float32).copy(order='C'); a=dict(level=75,formation='4-3-3',**ratings); v=np.r_[v,np.zeros((11,2))].astype(np.float64).copy(order='C')
    r=lab.Run(lab.side(**a),lab.side(**a),seed,lab.start([tuple(map(float,p)) for p in np.r_[us[0],them[0]].clip([0,0],[105,68])],tuple(map(float,b[0,:2]))),weights,(),inspect,**switches); r._lib(); m=us.reshape(n,22).astype(np.float32).copy(order='C'); lib().pitch_track(r.w,t.ctypes.data,n,v.ctypes.data,None if only is None else m.ctypes.data,only or 0)
    r.go((n-1)/HZ+.05)
    if inspect:
        return r
    f=np.frombuffer(r.told()[0],dtype=lab.Frame)[::2]
    return np.stack([f['x'][:n,:11],f['y'][:n,:11]],-1)
def show_attacks(folder):
    K=attacks(folder); O=lab.many([(defend,q,7+i) for i,q in enumerate(K)]); print(f'{len(K)} attacks. Men goal side, ball 20 to 45 m out:'); A=[]
    for t in (2,4,6,8,10,12):
        got=[((q[0][t*HZ,1:,0]<q[2][t*HZ,0]).sum(),(o[t*HZ,1:,0]<q[2][t*HZ,0]).sum()) for q,o in zip(K,O) if len(o)>t*HZ and len(q[2])>t*HZ and 20<q[2][t*HZ,0]<45]; A+=got*(t>=6); print(f'  {t:2} s after losing it: real {np.mean([x for x,_ in got]):.2f}, ours {np.mean([x for _,x in got]):.2f}  ({len(got)})')
    print(f'  6 s and more: real {np.mean([x for x,_ in A]):.2f}, ours {np.mean([x for _,x in A]):.2f}')

def spells(folder,least=4,most=14):
    """(the eleven with the ball in the 4-3-3's places, theirs, ball, which of ours has it, touched, our speeds) while one side keeps it, that side attacking x = 105."""
    from scipy.optimize import linear_sum_assignment as match
    out=[]; q=lab.side(level=75,formation='4-3-3').plan.with_ball; places=np.c_[np.array(q.dx)[1:],np.array(q.dy)[1:]]
    for _,Q,b,own,_,live,theirs in matches(folder):
        ours=live&~theirs; cut=[0,*(np.where(np.diff(ours))[0]+1),len(ours)]; vb=np.gradient(b[:,:2],1/HZ,axis=0)
        for a,e in zip(cut,cut[1:]):
            if not ours[a] or e-a<least*HZ: continue
            for a in range(a,e-least*HZ+1,most*HZ):
                z=min(e,a+most*HZ); k=[np.where(np.isfinite(Q[a:z,s]).all((0,2)))[0] for s in (0,1)]
                if any(len(x)!=11 or x[0] for x in k): continue
                mid=np.nanmean(Q[max(0,a-3000):a+3000,0][:,k[0][1:]],0); mid-=mid.mean(0); r,c=match(((mid[:,None]-places[None])**2).sum(-1)); o=np.empty(10,int); o[c]=r; o=np.r_[0,k[0][1:][o]]
                has=np.array([list(o).index(x) if x in o else -1 for x in own[a:z]]); hit=np.r_[0,np.linalg.norm(np.diff(vb[a:z],axis=0),axis=1)]>3; hit|=np.r_[False,np.diff(has)!=0]
                out.append((Q[a:z,0][:,o],Q[a:z,1][:,k[1]],b[a:z],has,hit))
    return out
def offer(q,cut,k,seed=1,seconds=8,inspect=None,**on):
    """One of ours in the shoes of number k, whose side has the ball, among 21 real men and the real ball from `cut` on: where he was, five times a second."""
    us,them,b,has,hit=(x[cut:cut+seconds*HZ+1] for x in q); n=len(b); v=[np.nan_to_num((q[s][min(cut+1,len(q[2])-1)]-q[s][max(cut-1,0)])*HZ/(1+(0<cut<len(q[2])-1))) for s in (0,1)]
    t=np.c_[them.reshape(n,22),b,np.where(has<0,-1,has+11),hit].astype(np.float32).copy(order='C'); v=np.concatenate(v).astype(np.float64).copy(order='C'); m=us.reshape(n,22).astype(np.float32).copy(order='C'); a=dict(level=75,formation='4-3-3',**on.pop('ratings',{})); w=on.pop('weights',{})
    r=lab.Run(lab.side(**a),lab.side(**a),seed,lab.start([tuple(map(float,p)) for p in np.r_[us[0],them[0]].clip([0,0],[105,68])],tuple(map(float,b[0,:2]))),w,(),inspect is not None,**on); r._lib(); lib().pitch_track(r.w,t.ctypes.data,n,v.ctypes.data,m.ctypes.data,k)
    f=np.frombuffer(r.go((n-1)/HZ+.05).told()[0],dtype=lab.Frame)[::2]; pos=np.stack([f['x'][:n,k],f['y'][:n,k]],-1)
    return pos if inspect is None else (pos,inspect(r))

def _offering(i,cut,k,rank,q,on={}):
    o=offer(q,cut,k,7+i,**on); us,them,b,has,_=(x[cut:cut+len(o)] for x in q); out=[]; last=np.where(has==k)[0]; end=min(len(o),last[0]-3 if len(last) else len(o)); at=np.array([j for j in range(5,end,5) if has[j]>=0],int)      # not once the ball is on its way to him: it goes to where the real one was
    if not len(at): return out
    for w,X in ((us[:,k],us),(o,np.concatenate([us[:,:k],o[:,None],us[:,k+1:]],1))): far,free=real.offers(X[at],them[at],b[at,:2],has[at]); out.append(np.c_[far[:,k],free[:,k],np.linalg.norm(w[at]-w[at-1],axis=-1)*HZ*3.6])
    return np.c_[np.full(len(at),rank),out[0],out[1]].tolist()
def show_offering(folder,on={}):
    """O1 to O3 of docs/TESTING_STANDARD.md, on every second spell and on the others."""
    S=spells(folder); T=[]
    for half in (0,1):
        J=[]
        for i,q in enumerate(S[half::2]):
            for cut in range(0,len(q[2])-15,15):
                h=q[3][cut]
                if h>0: d=np.linalg.norm(q[0][cut]-q[2][cut,:2],axis=1); d[0]=d[h]=99; r=(i+cut//15)%5; J.append((_offering,i,cut,int(d.argsort()[r]),r+1,q,on))
        T.append(np.array([x for z in lab.many(J) for x in z],float))
    print(f'{"":10}{"moments":>8}{"m from the ball: real":>24}{"ours":>7}{"free to pass to: real":>24}{"ours":>7}{"km/h: real":>13}{"ours":>7}')
    for half,R in zip(('','kept: '),T):
        for n,k in (('all',R[:,0]>0),('nearest',R[:,0]==1),('second',R[:,0]==2),('third',R[:,0]==3)): m=R[k].mean(0); print(f'{half+n:14}{k.sum():4}{m[1]:24.1f}{m[4]:7.1f}{m[2]:24.2f}{m[5]:7.2f}{m[3]:13.1f}{m[6]:7.1f}')

def _onball(i,cut,q,on={}):
    us,them,b,has,_=q; n=min(41,len(b)-cut); v=np.nan_to_num(np.concatenate([(x[cut+1]-x[cut-1])*HZ/2 for x in (us,them)])).astype(np.float64).copy(order='C'); a=dict(level=75,formation='4-3-3')
    r=lab.Run(lab.side(**a),lab.side(**a),i+1,lab.start([tuple(map(float,p)) for p in np.r_[us[cut],them[cut]].clip([0,0],[105,68])],tuple(map(float,b[cut,:2])),int(has[cut])),on.get('weights',{}),(),False); r._lib(); lib().pitch_moving(r.w,v.ctypes.data); f=np.frombuffer(r.go(8.05).told()[0],dtype=lab.Frame)[::2][:n]
    def then(ball,who,ours):
        keeps=0
        for j in range(len(ball)):
            if not ours[j]: return keeps/HZ,ball[keeps,0]-ball[0,0],0,np.nan
            if who[j]==has[cut]: keeps=j
            elif 0<=who[j]<11: return keeps/HZ,ball[keeps,0]-ball[0,0],1,ball[j,0]-ball[keeps,0]
        return keeps/HZ,ball[keeps,0]-ball[0,0],np.nan,np.nan
    return (b[cut,0],np.linalg.norm(them[cut,1:]-b[cut,:2],axis=1).min(),*then(b[cut:cut+n],has[cut:cut+n],np.ones(n,bool)),*then(np.stack([f['bx'],f['by']],-1),f['holder'],f['side']==0))
def show_onball(folder,most=1000):
    """Real spells are taken only while the side keeps it, so how often it is lost can't be compared."""
    J=[(_onball,i,j,q) for i,q in enumerate(spells(folder,2,60)) for j in range(1,len(q[2])-1) if q[3][j]>0 and q[3][j]!=next((h for h in q[3][:j][::-1] if h>=0),-1)]; R=np.array(lab.many(J[::max(1,len(J)//most)]),float)
    print(f'{"":26}{"men":>5}{"s he keeps it: real":>22}{"ours":>7}{"m he takes it forward: real":>29}{"ours":>7}{"m the pass goes forward: real":>31}{"ours":>7}')
    for n,k in (('own third',R[:,0]<35),('middle third',abs(R[:,0]-52.5)<=17.5),('last third',R[:,0]>70),('nobody within 8 m',R[:,1]>8),('a man within 4 m',R[:,1]<4)): m=np.nanmean(R[k],0); print(f'{n:26}{k.sum():5}{m[2]:22.2f}{m[6]:7.2f}{m[3]:29.1f}{m[7]:7.1f}{m[5]:31.1f}{m[9]:7.1f}')

GOAL=np.array([0,34.])
CLOSING='nearest man, m|he is goal side|somebody in front within 5 m|second man, m|he is goal side|men goal side|men within 5 m|how long the side is, m|attackers in the last 40 m: nearest man, m|men within 5 m on the wrong side of it|two within 12 m of it and 2.5 m of each other'.split('|')
def _closing(q,us):
    """A row every .4 s from 1.6 s on, while one of them other than the keeper has the ball on the ground."""
    _,them,b,has,*_=q; out=[]
    for i in range(8,min(len(us),len(b)),2):
        if has[i]<=0 or b[i,2]>1: continue
        ball=b[i,:2]; d=np.linalg.norm(us[i,1:]-ball,axis=1); o=d.argsort(); u=(GOAL-ball)/np.linalg.norm(GOAL-ball); on=(us[i,1:]-ball)@u; aside=np.abs((us[i,1:]-ball)@np.array([-u[1],u[0]])); near=(them[i,1:,0]<40)&(np.linalg.norm(them[i,1:]-ball,axis=1)>3)
        out.append((d[o[0]],on[o[0]]>0,((on>0)&(on<5)&(aside<np.maximum(2.5,.35*on))).any(),d[o[1]],on[o[1]]>0,(us[i,1:,0]<b[i,0]).sum(),(d<5).sum(),np.ptp(us[i,1:,0]),np.linalg.norm(them[i,1:][near][:,None]-us[i,None,1:],axis=2).min(1).mean() if near.any() else np.nan,((d<5)&(on<=0)).sum(),any(d[x]<12 and d[y]<12 and np.linalg.norm(us[i,1+x]-us[i,1+y])<2.5 for x in range(10) for y in range(x))))
    return out
def _marking(q,us):
    """A row for each attacker away from the ball, every .4 s: m from our goal, how far off the nearest of us is, goal side, where that man goes in 2 s, where the attacker and the ball go, and the way to him."""
    _,them,b,has,*_=q; out=[]
    for i in range(8,min(len(us),len(b))-10,2):
        if has[i]<0: continue
        for a in range(1,11):
            A,A2=them[i,a],them[i+10,a]
            if a==has[i] or not np.isfinite([A,A2]).all(): continue
            d=np.linalg.norm(us[i,1:]-A,axis=1); k=1+int(np.nanargmin(d)); p=us[i,k]; out.append((np.linalg.norm(A-GOAL),d[k-1],(p-A)@(GOAL-A)>0,*(us[i+10,k]-p),*(A2-A),*(b[i+10,:2]-b[i,:2]),*(A-p),np.linalg.norm(p-b[i,:2])))
    return out
def _goes_with(r):
    """How much of the attacker's way the man beside him goes, over and above what the ball and the gap between them account for."""
    r=r[(r[:,1]<10)&(r[:,11]>5)&np.isfinite(r).all(1)]; n=len(r); one=np.r_[np.ones(n),np.zeros(n)]; return np.linalg.lstsq(np.stack([np.r_[r[:,c],r[:,c+1]] for c in (5,7,9)]+[one,1-one],1),np.r_[r[:,3],r[:,4]],rcond=None)[0][0]
def _both(i,q): o=defend(q,7+i); return _closing(q,q[0]),_closing(q,o),_marking(q,q[0]),_marking(q,o)
def show_closing(folder):
    """D1 to D8 and M1 to M3 of docs/TESTING_STANDARD.md, on every second attack and on the others."""
    K=attacks(folder); T=[]; M=[]
    for k in (0,1): Z=lab.many([(_both,i,q) for i,q in enumerate(K[k::2])]); T+=[np.nanmean(np.array([x for z in Z for x in z[s]],float),0) for s in (0,1)]; M+=[np.array([x for z in Z for x in z[s]],float).reshape(-1,12) for s in (2,3)]
    print(f'{"":42}{"real":>8}{"ours":>8}{"real":>10}{"ours":>8}  (the last two: kept aside)'); [print(f'{n:42}{T[0][j]:8.2f}{T[1][j]:8.2f}{T[2][j]:10.2f}{T[3][j]:8.2f}') for j,n in enumerate(CLOSING)]
    for lo,hi in ((0,25),(25,50),(50,80)):
        B=[r[(r[:,0]>=lo)&(r[:,0]<hi)] for r in M]
        for n,f in (('nearest man, median m',lambda r: np.median(r[:,1])),('he is goal side',lambda r: r[:,2].mean()),('goes with him, share of his way',_goes_with)): v=[f(r) for r in B]; print(f'{f"attackers {lo}-{hi} m out: "+n:56}{v[0]:7.2f}{v[1]:7.2f}{v[2]:8.2f}{v[3]:7.2f}')
def _line(q,us):
    """A row every .4 s: the ball's m from our goal and km/h away from it, where our last, second and fourth man are, and how far the second to last line moves in the next second."""
    b=q[2]; x=np.sort(us[:,1:,0],1); return [(b[i,0],(b[i+1,0]-b[i-1,0])*HZ/2*3.6,*x[i,[0,1,3]],x[i+HZ,1]-x[i,1]) for i in range(8,min(len(us),len(b))-HZ,2) if q[3][i]>=0]
def _lines(i,q): return _line(q,q[0]),_line(q,defend(q,7+i))
def _back(P,B,has,live):
    """Rows for a side with the ball in their half: (the ball, our last man, our men no further up than 2 m beyond their second highest). And from winning it 15 to 45 m from our goal: (seconds on, the ball, our middle, men behind the ball), and from losing it there: men behind the ball."""
    live=np.asarray(live,bool); W=[]; A=[]; L=[]; n=len(has)
    for s in (0,1):
        Q,b=real.mine(P,B,s); u,t=Q[:,0,1:,0],Q[:,1,1:,0]; ok=live&(np.isfinite(u).sum(1)==10)&(np.isfinite(t).sum(1)==10); behind=(u<b[:,None,0]).sum(1)
        W+=[(b[i,0],np.nanmin(u[i]),(u[i]<=np.sort(t[i])[1]+2).sum()) for i in np.where(ok&(has==s)&(b[:,0]>=60)&(b[:,0]<90))[0][::HZ]]
        for i in np.where((has[1:]!=has[:-1])&ok[1:]&ok[:-1]&(b[1:,0]>15)&(b[1:,0]<45))[0]+1:
            if has[i]==1-s: L.append(behind[i])
            else: A+=[(T,b[j,0],np.nanmean(u[j]),behind[j]) for T in (0,1,2,3,5) for j in [i+T*HZ] if j<n and ok[i:j+1].all() and (has[i:j+1]==s).all()]
    return W,A,L
def show_line(folder,games=64,first=890001):
    """L1 to L6 of docs/TESTING_STANDARD.md."""
    K=attacks(folder); T=[]
    for k in (0,1): Z=lab.many([(_lines,i,q) for i,q in enumerate(K[k::2])]); T+=[np.array([x for z in Z for x in z[s]],float) for s in (0,1)]
    print(f'{"":52}{"real":>8}{"ours":>8}{"real":>10}{"ours":>8}  (the last two: kept aside)'); row=lambda n,f: print(f'{n:52}{f(T[0]):8.2f}{f(T[1]):8.2f}{f(T[2]):10.2f}{f(T[3]):8.2f}')
    for lo,hi in ((20,35),(35,50),(50,70)):
        for n,c in (('last man',2),('second',3),('fourth',4)): row(f'ball {lo}-{hi} m out: {n}, m from our goal',lambda r: r[(r[:,0]>=lo)&(r[:,0]<hi),c].mean())
    mid=lambda r: (r[:,0]>=30)&(r[:,0]<70)
    row('ball comes at over 10 km/h: the line, m in 1 s',lambda r: r[mid(r)&(r[:,1]<-10),5].mean()); row('ball goes away at over 10 km/h',lambda r: r[mid(r)&(r[:,1]>10),5].mean()); row('last man over 3 m behind the next, share',lambda r: (r[mid(r),3]-r[mid(r),2]>3).mean())
    a=dict(level=75,formation='4-3-3'); G=[real.real(folder),lab.many([(real._run,first+s,120,a,a,{}) for s in range(games)])]; R=[]
    for g in G: Z=lab.many([(_back,*x) for x in g]); R.append([np.array([r for z in Z for r in z[k]],float) for k in range(3)])
    print(f'{"our own matches":60}{"real":>8}{"ours":>8}'); two=lambda n,f: print(f'{n:60}{f(R[0]):8.2f}{f(R[1]):8.2f}')
    for lo,hi in ((60,75),(75,90)):
        for n,c in (('last man, m from our goal',1),('men staying back',2)): two(f'with it, {lo}-{hi} m from our goal: {n}',lambda r: r[0][(r[0][:,0]>=lo)&(r[0][:,0]<hi),c].mean())
    for t in (0,1,2,3,5):
        for n,c in (('our middle, m',2),('the ball, m',1),('men behind it',3)): two(f'won it 15-45 m out, {t} s on: {n}',lambda r: r[1][r[1][:,0]==t,c].mean())
    two('lost it 15-45 m out: men behind it',lambda r: r[2].mean())
def _alone(i,k,cut,q):
    us,them,b,has,hit,_=q; c=slice(cut,cut+41); real=us[c]; ours=defend((real,them[c],b[c],has[c],hit[c],np.gradient(us,1/HZ,axis=0)[cut]),7+i,only=k); at=b[c][:,:2]; out=[]
    for j in range(5,min(len(ours),len(real))-1):
        if has[c][j]<0: continue
        out.append([v for w in (real,ours) for v in (np.linalg.norm(w[j+1,k]-w[j-1,k])*HZ/2*3.6,np.linalg.norm(w[j,k]-at[j]),(w[j,k]-at[j])@(GOAL-at[j])>0)])
    return out
def show_alone(folder):
    """One of ours among 21 real men and the real ball for 8 s, in the shoes of the man nearest the ball, the next, or one far away. The price of running is set by how fast he goes."""
    jobs={n:[] for n in ('nearest','second','far away')}
    for i,q in enumerate(attacks(folder)[::2]):
        for cut in range(5,len(q[2])-26,30):
            if q[3][cut]<0: continue
            o=np.linalg.norm(q[0][cut,1:]-q[2][cut,:2],axis=1).argsort()
            for n,rank in (('nearest',0),('second',1) if (i+cut)%2 else ('far away',4+i%5)): jobs[n].append((_alone,i,1+int(o[rank]),cut,q))
    print(f'{"":10}{"km/h: real":>12}{"ours":>8}{"m from the ball: real":>24}{"ours":>8}{"goal side: real":>18}{"ours":>8}')
    for n,J in jobs.items(): m=np.mean([x for z in lab.many(J) for x in z],0); print(f'{n:10}{m[0]:12.1f}{m[3]:8.1f}{m[1]:24.1f}{m[4]:8.1f}{m[2]:18.2f}{m[5]:8.2f}')

if __name__=='__main__':
    lib(); folder=sys.argv[1]
    commands = {'passes':show_passes,'attacks':show_attacks,'closing':show_closing,'line':show_line,
                'alone':show_alone,'offering':show_offering,'onball':show_onball}
    for name in sys.argv[2:] or ('passes','attacks'):
        if name == 'movement':
            from practice.movement_replay import show
            show(folder)
        elif name == 'changes':
            from practice.movement_changes import show
            show(folder)
        elif name == 'intent':
            from practice.movement_intent import show
            show(folder)
        else:
            commands[name](folder)
