from practice import lab,replay
import ctypes as C,collections,math
# Same pressure contrast as PlaysItAsItComes, in the defensive half; no change to physical ball.
for mirror in [False,True]:
 for gap in (1.,15.):
  counts=collections.Counter();
  for seed in range(3101,3109):
   ours=[(5,34),(12,10),(12,34),(12,48),(12,60),(30,14),(30,34),(30,54),(46,12),(44,34),(46,56)]
   theirs=[(100,34),(12-gap,34),(16,11),(16,49),(16,61),(31,14),(31,34),(31,54),(47,12),(47,34),(47,56)]
   if mirror: ours=[(x,68-y) for x,y in ours];theirs=[(x,68-y) for x,y in theirs]
   r=lab.Run(lab.side(level=75),lab.side(level=75),seed,lab.start([*ours,*theirs],(30,34),6));r._lib();still=(C.c_double*44)();replay.lib().pitch_strike(r.w,6,2,12.,34.,False,C.addressof(still)); F,T,E,_=r.go(5).told(); ev=list(E)
   counts['starts']+=1
   for i,e in enumerate(ev):
    if e.t<.05 or e.what!=2 or e.who!=2:continue
    counts['receptions']+=1
    kick=ev[i+1] if i+1<len(ev) else None
    if kick and kick.what==1 and kick.who==2 and kick.t==e.t:
     counts['first_time']+=1;counts['first_time_clearance']+=kick.to==-1 and kick.kind==2
    else:counts['control']+=1
    break
  print(mirror,gap,dict(counts),flush=True)
