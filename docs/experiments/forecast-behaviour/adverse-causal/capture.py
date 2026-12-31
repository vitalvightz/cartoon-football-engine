"""Reproduce only the three adverse 75-rated live cases and one positive contrast."""
from practice import lab,replay,moving_receiver
from practice.movement_replay import TEAM
import ctypes as C,json,sys,os
from pathlib import Path
CASES=[
 (74101,(0,0),False,True,True,True,False),   # opponent/opponent, retention lost
 (74101,(0,-5),False,False,False,True,False),# other mate/opponent
 (74102,(0,0),False,False,False,False,False),# unresolved/opponent, different eventual target
 (74102,(5,0),False,False,False,True,False),# unresolved/receiver, favourable
]
def action(o):return [int(o.kind),int(o.who),float(o.x),float(o.y),float(o.pace),float(o.worth)]
def case(c,stem):
 seed,motion,wide,pressure,deep,mirror,focus=c
 p,v=moving_receiver.setup(motion,wide,pressure,deep,mirror,focus)
 lib=lab.lib();lib.audit_capture.argtypes=[C.c_char_p,C.c_char_p];lib.audit_capture.restype=None
 lib.audit_capture(os.fsencode(stem+'.bin'),os.fsencode(stem+'.events'))
 r=lab.Run(lab.side(**TEAM),lab.side(**TEAM),seed,lab.start(p.tolist(),tuple(p[6]),6))
 r._lib();replay.lib().pitch_moving(r.w,v.ctypes.data);r.go(3.5)
 lib.audit_capture(None,None)
 F,T,E,_=r.told();return dict(case=c,retained=bool(F[-1].side==0),thoughts=[[float(t.t),int(t.who),int(t.holder),action(t.chose)] for t in T],events=[[float(e.t),int(e.what),int(e.who),int(e.to),int(e.kind),float(e.x),float(e.y),float(e.tx),float(e.ty)] for e in E])
if __name__=='__main__':
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
 for i,c in enumerate(CASES): (out/f'{i}.json').write_text(json.dumps(case(c,str(out/str(i)))))
