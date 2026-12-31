"""Read-only full-pitch forecast audit, using the disposable diagnostic build."""
from practice import lab, replay, real
from practice.movement_replay import TEAM, HORIZONS, _full_tracking, _velocity
import ctypes as C, numpy as np, math, sys, json, collections, pathlib
F= C.c_float; P=C.c_void_p
L=lab.lib();replay.lib();L.forecast_audit_start.argtypes=[C.c_int,C.c_int];L.forecast_audit_count.restype=C.c_int;L.forecast_audit_read.argtypes=[C.c_int,P];L.forecast_audit_score.argtypes=[C.c_int,P,P];L.forecast_audit_score.restype=F
folder=_full_tracking(sys.argv[1]); counts=collections.Counter(); A=lab.side(**TEAM)

def initiate(current,vel,ball,holder,observer,seed,mode):
    v=np.ascontiguousarray(vel,dtype=np.float64); following=current+v/real.HZ; carrier=(holder+11)%22
    tracks=np.ascontiguousarray([[*current[11:].ravel(),*ball,.11,carrier,0],[*following[11:].ravel(),*(ball+v[holder]/real.HZ),.11,carrier,0]],dtype=np.float32)
    mates=np.ascontiguousarray([current[:11].ravel(),following[:11].ravel()],dtype=np.float32)
    L.forecast_audit_start(observer,mode);r=lab.Run(A,A,seed,lab.start(current.tolist(),tuple(ball),holder),sees_all=True);r._lib();replay.lib().pitch_track(r.w,tracks.ctypes.data,len(tracks),v.ctypes.data,mates.ctypes.data,observer);r.go(.1)
    rows=[]
    for i in range(L.forecast_audit_count()):
        data=np.empty(126,np.float32);L.forecast_audit_read(i,data.ctypes.data); rows.append((i,data[:16].astype(float),data[16:].reshape(22,5).astype(float)))
    return rows

def at(pos,ball,frame):
    j=int(frame);f=frame-j
    if j<2 or j+1>=len(pos):return None
    if not np.isfinite(pos[j-2:j+2]).all() or not np.isfinite(ball[j:j+2,:2]).all():return None
    x=pos[j]+(pos[j+1]-pos[j])*f;v=_velocity(pos,j)*(1-f)+_velocity(pos,j+1)*f; b=ball[j,:2]*(1-f)+ball[j+1,:2]*f
    return np.c_[x,v],b

def orient(geo,ball,side):
    if not side:return geo.copy(),ball.copy()
    order=np.r_[11:22,0:11];g=geo[order].copy();g[:,:2]=[105,68]-g[:,:2];g[:,2:]*=-1;return g,np.array([105,68])-ball

def score(index,geo,ball):
    g=np.ascontiguousarray(geo,np.float32);b=np.ascontiguousarray(ball,np.float32);return float(L.forecast_audit_score(index,g.ctypes.data,b.ctypes.data))

def value(row,actual,actual_ball,observer,near):
    index,meta,pred=row;side,slot,me,holder=map(int,meta[:4]);now,h,orig,prev,trust,ch,bx,by=meta[4:12]
    act,ab=orient(actual,actual_ball,side);obs=observer if not side else (observer+11)%22
    raw=pred[:,:4].copy();pb=np.array([bx,by]);reconstructed=score(index,raw,pb)
    if abs(reconstructed-orig)>2e-6:counts['value_reconstruction_mismatch']+=1
    # Model convention: the possessor is at the ball. Same for truth and prediction.
    act[holder,:2]=ab;actual_value=score(index,act,ab)
    only_own=raw.copy();only_own[obs]=act[obs];conditioned=score(index,only_own,pb)
    both=only_own.copy();both[holder]=act[holder];other_only=score(index,both,ab)
    spatial=raw[:,:2]-act[:,:2];variance=pred[:,4]; near=near if side==0 else near[np.r_[11:22,0:11]]; mask=near.copy();mask[[0,11,obs,holder]]=False;mask &= variance>0
    dist=np.linalg.norm(spatial,axis=1); ratio=dist[mask]**2/(2*variance[mask]);
    return dict(raw=orig,reconstructed=reconstructed,obs=actual_value,cond=conditioned,others=other_only,prev=prev,trust=trust,blend=trust*orig+(1-trust)*prev,ball_error=float(np.linalg.norm(pb-ab)),position=dist[mask].tolist(),variance=variance[mask].tolist(),ratio=ratio.tolist(),n=int(mask.sum()),h=h,side=side,slot=slot,since=meta[12],chance=ch)

def steady_samples():
    for stretch,(game,Q,b,own,opp,live,_) in enumerate(replay.matches(folder)):
        for side,carriers in enumerate((own,opp)):
            cand=[]
            # Exact existing movement_replay._samples selection, adding ball outcomes only.
            for i in np.flatnonzero(real.steady(live & (carriers > 0),9))[::3]:
                if i<4 or not 35<=b[i,0]<70 or not(live[i-4:i+10].all() and (carriers[i-2:i+10]==carriers[i]).all()):continue
                slots=[replay.eleven(Q[:,t],i) for t in (0,1)]
                if any(k is None for k in slots):continue
                pos=np.concatenate([Q[i-4:i+10,t,k] for t,k in enumerate(slots)],axis=1); holder=list(slots[side]).index(carriers[i])+11*side
                if not(np.isfinite(pos).all() and np.isfinite(b[i-4:i+10,:2]).all()) or np.linalg.norm(pos[4,holder]-b[i,:2])>1.1:continue
                v=_velocity(pos,4)
                if np.linalg.norm(v,axis=1).max()<=10:cand.append((i,pos,b[i-4:i+10],holder))
            for j in np.linspace(0,len(cand)-1,min(12,len(cand)),dtype=int):
                i,pos,ball,holder=cand[j];yield game,stretch,i,pos,ball,holder

def steady():
    for game,stretch,i,pos,ball,holder in steady_samples():
        counts['steady_starts']+=1;v=_velocity(pos,4); labeled=np.c_[pos[4],v,np.arange(22)]; placed,nh,_=replay.placed(labeled,holder,holder);order=placed[:,4].astype(int);current=placed[:,:2];ob=5 if nh!=5 else 6
        rows=initiate(current,placed[:,2:4],ball[4,:2],nh,ob,8500001+i,1)
        near=np.linalg.norm(current-ball[4,:2],axis=1)<=20
        for row in rows:
            meta=row[1];side=int(meta[0]);horizon=meta[5]
            if side!=nh//11 or int(meta[3])!=nh%11:continue
            now=meta[4];a=at(pos[:,order],ball,4+(now+horizon)*real.HZ)
            if a is None:continue
            z=value(row,*a,ob,near);z.update(type='steady',game=game,stretch=stretch,i=int(i),holder=nh,observer=ob,pressure=float(np.min(np.linalg.norm(current[11 if nh<11 else 0:22 if nh<11 else 11]-ball[4,:2],axis=1))))
            print(json.dumps(z),flush=True);counts['steady_forecasts']+=1

def pass_samples():
    for stretch,(game,Q,b,own,opp,live,_) in enumerate(replay.matches(folder)):
        who=np.where(own>=0,own,np.where(opp>=0,100+opp,-1)); at_idx=np.where(who>=0)[0]; V=[real.speed(Q[:,q]) for q in (0,1)];cand=[]
        for i,j in zip(at_idx,at_idx[1:]):
            if i<4 or who[i]>=100 or who[j]==who[i] or not 2<=j-i<=25 or not live[i:j+1].all() or np.linalg.norm(b[j,:2]-b[i,:2])<6:continue
            way=b[min(i+3,j),:2]-b[i,:2];k=[replay.eleven(Q[:,q],i) for q in (0,1)]
            if np.linalg.norm(way)<2.5 or any(q is None for q in k):continue
            # Existing replay.passes receiver labelling uses observed trajectory; centred V used only for the label, never brain input.
            men=np.concatenate([np.c_[Q[i,q,k[q]],np.nan_to_num(V[q][i,k[q]])] for q in (0,1)]); me=list(k[0]).index(own[i]); to=men[:11,:2]+men[:11,2:]*.8-b[i,:2];far=np.linalg.norm(to,axis=1);off=np.abs(np.angle(np.exp(1j*(np.arctan2(to[:,1],to[:,0])-np.arctan2(way[1],way[0])))));off[me]=9;off[far<4]=9;m=int(np.argmin(off*far**.5))
            if off[m]>.3 or np.abs(b[i,:2]-men[me,:2]).max()>2:continue
            hi=min(len(b),max(j+12,i+31));pos=np.concatenate([Q[i-4:hi,q][:,k[q]] for q in (0,1)],axis=1);bb=b[i-4:hi]
            if not np.isfinite(pos[:5]).all() or not np.isfinite(bb[:5,:2]).all():continue
            vel=_velocity(pos,4)
            if np.linalg.norm(vel,axis=1).max()>10:continue
            cand.append((int(i),int(j),pos,bb,me,m,who[j]<100,bool(b[i:j,2].max()>1.5),way,who[i-4:hi],live[i-4:hi],k[0]))
        counts['eligible_passes']+=len(cand)
        for a in np.linspace(0,len(cand)-1,min(12,len(cand)),dtype=int): yield game,stretch,*cand[a]

def passes():
    for game,stretch,i,j,pos,ball,me,to,ok,air,way,control,live,slots in pass_samples():
        counts['pass_starts']+=1;v=_velocity(pos,4);placed,nm,nt=replay.placed(np.c_[pos[4],v,np.arange(22)],me,to);order=placed[:,4].astype(int);current=placed[:,:2];rows=initiate(current,placed[:,2:4],ball[4,:2],nm,nm,52001+stretch*10000+i,2);cands=[]
        for row in rows:
            meta=row[1];w=int(meta[1]);
            if w<0 or w//4!=nt or bool(w%4>=2)!=air:continue
            dx=meta[10:12]-ball[4,:2];angle=abs(np.angle(np.exp(1j*(np.arctan2(dx[1],dx[0])-np.arctan2(way[1],way[0])))));cands.append((angle,w,row))
        if not cands:
            counts['pass_not_offered']+=1;print(json.dumps(dict(type='pass_missing',game=game,stretch=stretch,i=i,ok=bool(ok),air=bool(air))),flush=True);continue
        angle,w,row=min(cands,key=lambda v:(v[0],v[1]));meta=row[1];h=meta[5];now=meta[4];frame=4+(now+h)*real.HZ;end=4+j-i; actual_label=control[end] if end<len(control) else -1;actual_receiver=bool(ok and actual_label==slots[to]);
        r=dict(type='pass',game=game,stretch=stretch,i=i,j=j,ok=bool(ok),air=bool(air),wr=bool(actual_receiver),chance=float(meta[9]),h=h,actual_time=(j-i)/real.HZ-now,timing_err=h-((j-i)/real.HZ-now),angle=float(angle),endpoint_at_reception=float(np.linalg.norm(meta[10:12]-ball[end,:2])) if end<len(ball) else None)
        counts['pass_offered']+=1
        # Same actual receiver controlling at predicted horizon and valid play: matched action AND timestamp.
        lo=int(frame);hi=int(math.ceil(frame));
        if actual_receiver and not air and 0<=lo<=hi<len(control) and live[4:hi+1].all() and control[lo]==slots[to] and control[hi]==slots[to]:
            a=at(pos[:,order],ball,frame);near=np.linalg.norm(current-ball[4,:2],axis=1)<=20
            if a is not None:r.update(value(row,*a,nm,near));counts['pass_same_horizon_value']+=1
        print(json.dumps(r),flush=True)

if len(sys.argv)<3 or sys.argv[2]=='steady': steady()
if len(sys.argv)<3 or sys.argv[2]=='pass': passes()
print('FINAL',dict(counts),file=sys.stderr,flush=True)
