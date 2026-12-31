# Reuse sampler utilities, no fresh/pass repeat. Existing selected starts, systematic 1/4 subset.
from pathlib import Path
import sys
exec(Path('../sample.py').read_text().split("if len(sys.argv)<3 or sys.argv[2]=='steady':")[0])
L.forecast_audit_after.argtypes=[C.c_float];L.forecast_audit_current.argtypes=[P];L.forecast_audit_current.restype=C.c_int
perfect=(len(sys.argv)>2 and sys.argv[2]=='perfect')
selected=collections.defaultdict(list)
for r in map(json.loads,open('../raw.jsonl')):
 if r['type']=='steady' and abs(r['h']-.9)<.01:selected[r['stretch']].append(r)
# Equal deterministic systematic sub-sample; not selected by measured errors.
for stretch,z in selected.items():selected[stretch]=z[::4]
for stretch,(game,Q,b,own,opp,live,_) in enumerate(replay.matches(folder)):
 for ref in selected.get(stretch,[]):
    counts['warm_requested']+=1;i=ref['i'];holder_side=ref['holder']//11;car=own if holder_side==0 else opp
    if i<8 or i+11>=len(b) or not live[i-4:i+11].all() or not (car[i-4:i+11]==car[i]).all():counts['warm_condition_missing']+=1;continue
    slots=[replay.eleven(Q[:,t],i) for t in (0,1)]
    if any(k is None for k in slots):continue
    pos=np.concatenate([Q[i-8:i+12,t,k] for t,k in enumerate(slots)],axis=1);ball=b[i-8:i+12];holder=list(slots[holder_side]).index(car[i])+11*holder_side
    if not(np.isfinite(pos).all() and np.isfinite(ball).all()):continue
    # Same placement mapping as fresh comparison, determined from the anchor state only for slot numbering.
    v_anchor=_velocity(pos,8);labelled=np.c_[pos[8],v_anchor,np.arange(22)];placed,nh,_=replay.placed(labelled,holder,holder);order=placed[:,4].astype(int);pos=pos[:,order];observer=5 if nh!=5 else 6
    # Start four tracking frames before anchor, use only causal history and observed frames through anchor.
    v=np.ascontiguousarray(_velocity(pos,4),dtype=np.float64);trajectory=pos[4:9].copy();balls=ball[4:9].copy();trajectory=np.concatenate([trajectory,(pos[8]+_velocity(pos,8)/real.HZ)[None]]);lastball=ball[8].copy();lastball[:2]+=(ball[8,:2]-ball[7,:2]);balls=np.concatenate([balls,lastball[None]])
    carrier=(nh+11)%22;t=np.ascontiguousarray(np.c_[trajectory[:,11:].reshape(len(trajectory),22),balls,np.full(len(balls),carrier),np.zeros(len(balls))],dtype=np.float32);mates=np.ascontiguousarray(trajectory[:,:11].reshape(len(trajectory),22),dtype=np.float32)
    L.forecast_audit_start(observer,1);L.forecast_audit_after(.8);r=lab.Run(A,A,8500001+i,lab.start(trajectory[0].tolist(),tuple(balls[0,:2]),nh),sees_all=perfect);r._lib();replay.lib().pitch_track(r.w,t.ctypes.data,len(t),v.ctypes.data,mates.ctypes.data,observer);r.go(1.)
    data0=np.empty(1+22*13,np.float32); got=L.forecast_audit_current(data0.ctypes.data); cur=data0[1:].reshape(22,13).astype(float); t0=float(data0[0]); actual0=at(pos,ball,4+t0*real.HZ) if got else None
    for idx in range(L.forecast_audit_count()):
        data=np.empty(126,np.float32);L.forecast_audit_read(idx,data.ctypes.data);meta=data[:16].astype(float);row=(idx,meta,data[16:].reshape(22,5).astype(float));now=meta[4];h=meta[5]
        if int(meta[0])!=nh//11 or int(meta[3])!=nh%11:continue
        a=at(pos,ball,4+(now+h)*real.HZ)
        if a is None:continue
        near=np.linalg.norm(pos[8]-ball[8,:2],axis=1)<=20;z=value(row,*a,observer,near);z.update(type='warm',game=game,stretch=stretch,i=int(i),holder=nh,observer=observer,now=now,pressure=ref['pressure']);
        if actual0 is not None:
            act,_=actual0;mask=near.copy();mask[[0,11,observer,nh]]=False;mask&=(cur[:,2]>0)&(cur[:,5]>0);e=np.linalg.norm(cur[:,:2]-act[:,:2],axis=1);ep=np.linalg.norm(cur[:,3:5]-act[:,:2],axis=1);z.update(current_error=e[mask].tolist(),current_var=cur[mask,2].tolist(),preprior_error=ep[mask].tolist(),preprior_var=cur[mask,5].tolist(),clear_age=cur[mask,6].tolist(),sight=cur[mask,7].tolist(),teammate=(np.arange(22)[mask]<11).tolist())
            ve=np.linalg.norm(cur[:,8:10]-act[:,2:4],axis=1);z.update(velocity_error=ve[mask].tolist(),velocity_var=cur[mask,10].tolist())
            c=4*(-np.expm1(-h/4));shift=np.divide(cur[:,2],cur[:,12],out=np.ones(22),where=cur[:,12]>0);added=2*c*cur[:,11]*shift+c*c*cur[:,10]
            # Diagnostic of existing covariance propagation; match the geometry mask and orientation of the recorded scene.
            k=np.r_[11:22,0:11] if int(meta[0]) else np.arange(22);nmask=near[k].copy();j=(observer+11)%22 if int(meta[0]) else observer;nmask[[0,11,j,int(meta[3])]]=False;nmask &= row[2][:,4]>0
            z['covariance_extra']=added[k][nmask].tolist()
        print(json.dumps(z),flush=True);counts['warm_forecasts']+=1
print('WARM',dict(counts),file=sys.stderr,flush=True)
