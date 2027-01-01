"""Same ball + 21 observed paths, then the whole defensive unit. User recordings
and already generated ordinary match captures only; no reserved data."""
import json,sys
from pathlib import Path
import numpy as np
from practice import lab,replay
from coaching import ROOT,OLD
SOURCES=[
 ('wasm-base',13.2,6,1,13,'3-5-2'),
 ('wasm-long',103.8,6,1,14,'3-5-2'),
 ('base:8970171',29.0,6,1,15,'4-3-3'),
 ('candidate:8970171',29.0,6,1,15,'4-3-3'),
 ('candidate:8970070',27.7,6,1,15,'4-3-3'),
 ('candidate:8970108',19.0,6,1,14,'4-3-3'),
]
def passage(src,t,seconds,side,who,formation):
    if src.startswith('wasm'):
        f=np.fromfile(OLD/(src+'.F'),dtype=lab.Frame)
    else:
        label,seed=src.split(':');f=np.load(OLD/label/f'game-{seed}.npz')['frames']
    j=int(np.argmin(abs(f['t']-t)));idx=j+np.arange(int(seconds*5)+1)*2
    if idx[-1]>=len(f):return None
    a=f[idx];p=np.stack([a['x'],a['y']],axis=-1);ball=np.c_[a['bx'],a['by'],a['bz']]
    holder=a['holder'].astype(int);v=(p[1]-p[0])*5
    if side:
        p=p[:,np.r_[11:22,0:11]];p[...,0]=105-p[...,0];p[...,1]=68-p[...,1];v=-v[np.r_[11:22,0:11]];ball[:,0]=105-ball[:,0];ball[:,1]=68-ball[:,1];holder=np.where(holder>=0,(holder+11)%22,-1);who=(who+11)%22
    return p,ball,holder,v,who,formation
def one(spec,k,only,inspect=False):
    src,t,seconds,side,who,formation=spec; p,b,holder,v,me,formation=passage(*spec)
    if k%2:p=p.copy();b=b.copy();v=v.copy();p[...,1]=68-p[...,1];b[:,1]=68-b[:,1];v[:,1]*=-1
    hit=np.r_[False,holder[1:]!=holder[:-1]];track=np.c_[p[:,11:].reshape(len(p),22),b,np.where(holder>=0,(holder+11)%22,-1),hit].astype(np.float32).copy(order='C')
    mates=p[:,:11].reshape(len(p),22).astype(np.float32).copy(order='C');v=np.ascontiguousarray(v,dtype=np.float64)
    if src.startswith('wasm'):home=lab.side('Titans','counter');away=lab.side('Omnitrix','balanced')
    else:home=lab.side(level=75,formation=formation,keeping=75);away=lab.side(level=75,formation=formation,keeping=75)
    r=lab.Run(home,away,766100+k,lab.start(p[0].tolist(),tuple(b[0,:2]),int(holder[0])),keeps=inspect,sees_all=False)
    r._lib();replay.lib().pitch_track(r.w,track.ctypes.data,len(p),v.ctypes.data,mates.ctypes.data if only else None,me)
    r.go(seconds);F,T,E,_=r.told();f=np.frombuffer(F,dtype=lab.Frame)[::5]
    notes=[]
    if inspect:
        for at in (0,1,2,3,4,5):
            z=r.inside(me,at)
            if z:
                n=z.notes;o=n.options[n.chosen];notes.append([z.t,n.holder,n.future_holder,n.future_weight,o.x,o.y,o.gain,o.price,o.effort])
    return dict(source=src,t=t,k=k,player=me,only=only,frames=[[float(z['t']),z['x'].tolist(),z['y'].tolist(),float(z['bx']),float(z['by']),int(z['holder'])] for z in f],
      choices=[[float(z.t),int(z.holder),float(z.chose.x),float(z.chose.y),float(z.chose.gain),float(z.chose.price),float(z.chose.effort)] for z in T if z.who==me],notes=notes)
if __name__=='__main__':
    lab.lib(); rows=lab.many([(one,s,k,only,False) for s in SOURCES for k in range(4) for only in (True,False)])
    (ROOT/(sys.argv[1]+'-shadow.json')).write_text(json.dumps(rows,separators=(',',':')));print(sys.argv[1],len(rows),'6s shadow passages')
