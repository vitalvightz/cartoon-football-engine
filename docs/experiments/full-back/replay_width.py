"""Historical learning-only clips: actual original-run capture, no look_into."""
import ctypes as C,json,pathlib,sys
import numpy as np
from practice import lab,replay
from practice.movement_replay import TEAM
from probe import describe,diagnostic,capture,DIAG

def select(folder):
    S=replay.spells(folder,least=6,most=14);selected=[(745,4),(1039,4)];counts={0:0,1:0}
    for i,q in enumerate(S):
        if i in (745,1039) or len(q[2])<=30:continue
        x=q[0][15];b=q[2][15];g=0 if b[0]<35 else (1 if b[0]<70 else -1)
        if g<0 or counts[g]>=2:continue
        who=int(np.argmax(x[1:,1])+1) if b[1]<34 else int(np.argmin(x[1:,1])+1)
        if who not in (1,4) or abs(x[who,1]-34)<12 or q[3][15]<=0 or who in q[3][15:31] or q[3][30]<=0:continue
        sign=1 if x[who,1]>34 else -1
        if (q[0][30,who,1]-x[who,1])*sign<.5:continue
        selected.append((i,who));counts[g]+=1
        if min(counts.values())>=2:break
    return [(i,k,S[i]) for i,k in selected]

def run(i,k,q):
    cut=15;end=cut+16;us,them,b,has,hit=(x[cut:end] for x in q);n=len(b);assert n==16
    v=np.ascontiguousarray(np.concatenate([np.nan_to_num((q[s][cut+1]-q[s][cut-1])*2.5) for s in (0,1)]),dtype=np.float64)
    track=np.ascontiguousarray(np.c_[them.reshape(n,22),b,np.where(has<0,-1,has+11),hit],dtype=np.float32)
    mates=np.ascontiguousarray(us.reshape(n,22),dtype=np.float32);a=lab.side(**TEAM);out=[]
    initial=np.r_[us[0],them[0]].clip([0,0],[105,68])
    def make():
        r=lab.Run(a,a,8200001+i,lab.start(initial.tolist(),tuple(b[0,:2])),sees_all=False)
        r._lib();replay.lib().pitch_track(r.w,track.ctypes.data,n,v.ctypes.data,mates.ctypes.data,k);return r
    r=make();F=r.go(3.05).told()[0];path=[[f.t,f.x[k],f.y[k],f.holder] for f in F]
    # Fresh exact original track per query; no copied checkpoint losing pointers.
    for t in (0,.6,1.2,1.8,2.4):
        r=make();info=lab.Inside();actual=np.zeros(47,dtype=np.float32)
        if not capture().capture(r.w,t,366,C.byref(info),actual.ctypes.data):out.append(None);continue
        qt=min(info.t*5,n-1);j=min(int(qt+1e-6),n-2);f=qt-j;expected=np.r_[us[j],them[j]]*(1-f)+np.r_[us[j+1],them[j+1]]*f;observed=actual[3:].reshape(22,2)
        mask=np.arange(22)!=k
        assert np.max(abs(observed[mask]-expected[mask]))<.002 and np.max(abs(actual[1:3]-(b[j,:2]*(1-f)+b[j+1,:2]*f)))<.002
        assert int(actual[0])==int(has[j])
        row=describe(info,False,int(info.notes.holder)) if 0<=info.notes.holder<11 and info.notes.holder!=k else None
        if row:row['actual_fb']=observed[k].tolist(); row['actual_holder']=int(actual[0])
        out.append(row)
    return dict(spell=i,slot=k,seed=8200001+i,ball=b[0,:2].tolist(),real=us[:,k].tolist(),actual_path=path,traces=out)

if __name__=='__main__':
    # Explicit folder of the seven already used German learning matches.
    # Do not pass learn/reserved/spare directories.
    supplied=pathlib.Path(sys.argv[1]);folder=supplied.resolve()
    files=list(folder.glob('*.npz'))
    # Refuse mixed data folders or aliases to other datasets before loading any file.
    assert folder.name=='german' and not supplied.is_symlink()
    assert not any(p.lower() in ('reserved','spare') for p in folder.parts)
    assert len(files)==7 and all(p.name.startswith('DFL-MAT-') and p.is_file() and not p.is_symlink() for p in files)
    if DIAG:diagnostic()
    selected=select(folder)
    assert [(i,k) for i,k,q in selected][:2]==[(745,4),(1039,4)]
    assert [i for i,k,q in selected][2:]==[67,270,301,1028], 'Not the recorded learning sample'
    print(json.dumps([run(i,k,q) for i,k,q in selected],separators=(',',':')))
