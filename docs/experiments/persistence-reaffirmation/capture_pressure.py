from practice import lab,replay
import ctypes as C, os, pathlib,json
p=pathlib.Path(__file__).resolve().parent/'pressure'
L=lab.lib();L.audit_capture.argtypes=[C.c_char_p,C.c_char_p];L.audit_capture.restype=None
def capture(name,seed,team,positions,ball,holder,duration,receiver=None):
 stem=p/f'{name}-{seed}';L.audit_capture(os.fsencode(str(stem)+'.bin'),os.fsencode(str(stem)+'.events'))
 r=lab.Run(team,team,seed,lab.start(positions,ball,holder));r._lib()
 if receiver is not None:
  still=(C.c_double*44)();replay.lib().pitch_strike(r.w,6,2,12.,34.,False,C.addressof(still))
 r.go(duration);L.audit_capture(None,None)
for name,x,y,press,open_outlet in [('central_box_trapped',11,34,True,False),('central_box_open',11,34,False,True),('edge_trapped',21,34,True,False),('wide_trapped',11,7,True,False),('box_safe_outlet',11,34,True,True)]:
 for seed in range(1701,1709):
  ours=[(3,34),(x,y),(16,15),(16,48),(22,60),(30,14),(30,34),(30,54),(46,12),(44,34),(46,56)]
  them=[(100,34),(x+(1.35 if press else 14),y),*((u+1.4,v) if not open_outlet or j!=2 else (u+14,v+5) for j,(u,v) in enumerate(ours) if j not in (0,1,10)),(6,34) if press and not open_outlet else (75,34)]
  capture(name,seed,lab.side(level=75),[*ours,*them],(x+.40,y),1,.35)
for mirror in [False,True]:
 for gap in (1.,15.):
  for seed in range(3101,3109):
   ours=[(5,34),(12,10),(12,34),(12,48),(12,60),(30,14),(30,34),(30,54),(46,12),(44,34),(46,56)]
   theirs=[(100,34),(12-gap,34),(16,11),(16,49),(16,61),(31,14),(31,34),(31,54),(47,12),(47,34),(47,56)]
   if mirror:ours=[(x,68-y) for x,y in ours];theirs=[(x,68-y) for x,y in theirs]
   capture(f'incoming_{gap}_{mirror}',seed,lab.side(level=75),[*ours,*theirs],(30,34),6,3,2)
