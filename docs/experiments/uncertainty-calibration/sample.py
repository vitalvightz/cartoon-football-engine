from practice import lab,replay
import numpy as np,sys,ctypes as C,os,pathlib,tempfile,hashlib
out=sys.stderr
A=dict(level=75,formation='4-3-3');a=lab.side(**A);b=lab.side(**A)
def case(kind,group,scene,me=-1,to=-1):print('CASE',kind,group,scene,me,to,sep=',',file=out,flush=True)
for seed in range(91007,91023):
 case('sim',str(seed),str(seed));f,t,e,c=lab.play(a,b,15,seed);print('sim',seed,len(f),len(t),len(e),hashlib.sha256(bytes(f)+bytes(t)+bytes(e)).hexdigest(),flush=True)
# Existing converted German learning matches, independently sample each match by chronological pass index.
folder=pathlib.Path(sys.argv[1]); assert folder.resolve().name=='german', 'Use only the seven German learning matches'
for m,file in enumerate(sorted(folder.glob('*.npz'))):
 with tempfile.TemporaryDirectory() as td:
  pathlib.Path(td,file.name).symlink_to(file);p=replay.passes(td)
  for i in np.linspace(0,len(p)-1,16,dtype=int):
   men,me,ball,to,ok,air,dist=p[i];men,me,to=replay.placed(men,me,to);case('real',str(m),str(i),me,to)
   start=lab.start([tuple(map(float,x[:2])) for x in men],tuple(map(float,ball)),me);r=lab.Run(a,b,52001+m*1000+int(i),start);r._lib();vel=np.ascontiguousarray(men[:,2:],dtype=np.float64);replay.lib().pitch_moving(r.w,vel.ctypes.data);r.go(.2)
 print('real',m,file.name,len(p),'sampled16',flush=True)
# Exact existing pressure contrast controls; only initial thought of player 1 used.
for name,x,y,press,open_outlet in [('central_box_trapped',11,34,True,False),('central_box_open',11,34,False,True),('edge_trapped',21,34,True,False),('wide_trapped',11,7,True,False),('box_safe_outlet',11,34,True,True)]:
 for seed in range(1701,1709):
  ours=[(3,34),(x,y),(16,15),(16,48),(22,60),(30,14),(30,34),(30,54),(46,12),(44,34),(46,56)]
  them=[(100,34),(x+(1.35 if press else 14),y),*((u+1.4,v) if not open_outlet or j!=2 else (u+14,v+5) for j,(u,v) in enumerate(ours) if j not in (0,1,10)),(6,34) if press and not open_outlet else (75,34)];case('pressure',name,str(seed),1,-1);lab.Run(lab.side(level=75),lab.side(level=75),seed,lab.start([*ours,*them],(x+.40,y),1)).go(.35)
# Same previously used incoming pressure contrast. No actual clearance branch.
for mirror in [False,True]:
 for gap in (1.,15.):
  for seed in range(3101,3109):
   ours=[(5,34),(12,10),(12,34),(12,48),(12,60),(30,14),(30,34),(30,54),(46,12),(44,34),(46,56)]
   theirs=[(100,34),(12-gap,34),(16,11),(16,49),(16,61),(31,14),(31,34),(31,54),(47,12),(47,34),(47,56)]
   if mirror: ours=[(x,68-y) for x,y in ours];theirs=[(x,68-y) for x,y in theirs]
   case('incoming',f'{gap}:{mirror}',str(seed),2,-1);r=lab.Run(lab.side(level=75),lab.side(level=75),seed,lab.start([*ours,*theirs],(30,34),6));r._lib();still=(C.c_double*44)();replay.lib().pitch_strike(r.w,6,2,12.,34.,False,C.addressof(still));r.go(3)
