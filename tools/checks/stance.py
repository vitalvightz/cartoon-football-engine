"""How players stand up to a hit and use their arms.  stance.py [-only TEXT]

Stood into at several speeds from in front, beside and behind, seen coming or
not: height of the centre of mass (share of stature, .56 standing), feet apart
along the push and across it, knee and hip bend, as they meet; then ground given,
steps and whether it falls. For the arms: how far out and forward each upper arm
goes at most, and how much of the time off balance the two do the same."""
import sys,os,math
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE))
sys.path[:0]=[ROOT,HERE,ROOT+'/tools/viz']
ARGS=sys.argv[1:]; sys.argv=['x']
ONLY=ARGS[ARGS.index('-only')+1] if '-only' in ARGS else ''
import scenes,physics as pc
from dataclasses import replace
from concurrent.futures import ProcessPoolExecutor
from scenes import SCN,D,ath,body,still,TEST
pi=math.pi
def ends(z): return [tuple(c+s*a for c,a in zip(z.centre,z.axis)) for s in (-1,1)]
def bend(u,v):
    dot=sum(a*b for a,b in zip(u,v))/math.hypot(*u)/math.hypot(*v)
    return math.degrees(math.acos(max(-1.,min(1.,dot))))
def limbs(key,p,t):
    """{part: way along it, hip to foot or shoulder to hand}, and where the feet are."""
    way,feet={},{}
    for z in pc.body_zones(key,p,t):
        if z.zone.endswith(('_thigh','_shin','_arm')) and z.axis and z.zone not in way:
            a,b=ends(z); way[z.zone]=tuple(y-x for x,y in zip(a,b)) if a[2]>b[2] else tuple(x-y for x,y in zip(a,b))
        if z.zone.endswith('_foot'): feet.setdefault(z.zone[:-5],[]).append(z.centre)
    return way,{k:[sum(c[n] for c in v)/len(v) for n in (0,1,2)] for k,v in feet.items()}
def arms_at(way,p):
    f=(math.cos(p.facing),math.sin(p.facing)); out=[]
    for sign,side in ((1,'left'),(-1,'right')):
        x,y,z=way[side+'_arm']; n=math.hypot(x,y,z)
        out+=[math.degrees(math.asin(sign*(-x*f[1]+y*f[0])/n)),math.degrees(math.atan2(x*f[0]+y*f[1],-z))]
    return out      # left out, left forward, right out, right forward
def hit(v,face,sure=True,q=D,w=D):
    """A stands facing ``face`` (0: towards B); B runs into it at v m/s from +x."""
    a=still(q,20,34,face); b=body(w,20.6+v*.8,34.03,-v,0,(0,34.),pi)
    b=replace(b,capacity={**(b.capacity or TEST.limits),'top':max(v,2.),'side_speed':2.,'back_speed':2.,'accel':3.})
    if not sure: a=replace(a,reaction=9.)
    return TEST.run_pair(a,b,1.8)
JOBS={f'{n} at {v}{"" if s else ", unseen"}':(lambda v=v,f=f,s=s:hit(v,f,s)) for n,f in (('front',0.),('side',pi/2),('behind',pi)) for v in (1.5,3.,4.5) for s in ((True,False) if v==3. else (True,)) }
JOBS['strong, side at 4.5']=lambda: hit(4.5,pi/2,q=ath(85,95,90,1.88))
JOBS['weak, side at 3']=lambda: hit(3.,pi/2,q=ath(65,40,40,1.72))
ALONE=[n for n in SCN if n in ('lone_side','lone_back','lone_run5','lone_cut_front','lone_trip4','lone_curve','slip_brake','slip_cut','lone_jump')]
def job(name):
    alone=name in ALONE; rows=(SCN[name][3] if alone else JOBS[name])(); out=[]; steps=0; was=None; met=None; same=busy=0; most=[0.]*4; worst=0.
    for n,(t,pl,*_) in enumerate(rows):
        p=pl.get('a') or next(iter(pl.values()))
        if p.dive is not None: break
        down=tuple(getattr(p.gait,s).lift is None for s in ('left','right'))
        steps+=was is not None and sum(was)>sum(down); was=down; worst=max(worst,p.imbalance)
        if n%4 and (met is not None or p.sway is None): continue        # 60 looks a second are enough
        way,feet=limbs('a',p,t); arms=arms_at(way,p); most=[max(m,a,key=abs) for m,a in zip(most,arms)]
        if p.sway is not None or any(p.gait.thrown):
            busy+=1; same+=abs(arms[0]-arms[2])<5 and abs(arms[1]-arms[3])<5 and max(map(abs,arms))>25
        if met is None and p.sway is not None and not alone:
            apart=[abs(a-b) for a,b in zip(feet['left'],feet['right'])]
            trunk=(math.cos(p.facing)*math.sin(p.gait.lean[0]+p.gait.posture[0]),0.,0.)
            up=next(z for z in pc.body_zones('a',p,t) if z.zone=='chest').centre; mid=(*p.position,.53*p.height+p.lowered)
            met=(t,p.centre/p.height,apart[0],apart[1],[bend(way[s+'_thigh'],way[s+'_shin']) for s in ('left','right')],[bend(way[s+'_thigh'],tuple(m-u for m,u in zip(mid,up))) for s in ('left','right')],p.position)
    fell=p.dive is not None; end=p.position
    text=f'{name:22s}'
    if met: text+=f" mass at {met[1]:.3f}  feet {met[2]:.2f} m along, {met[3]:.2f} across  knees {met[4][0]:3.0f} {met[4][1]:3.0f}  hips {met[5][0]:3.0f} {met[5][1]:3.0f}  gives {math.dist(end,met[6]):.2f} m, {steps} steps, "
    return text+f"{'FELL' if fell else 'stood'} (worst {worst:.2f})  arms out L{most[0]:4.0f} R{most[2]:4.0f} forward L{most[1]:4.0f} R{most[3]:4.0f}, alike {100*same/max(1,busy):3.0f}% of {busy/60:.2f} s"
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(job,[n for n in [*JOBS,*ALONE] if ONLY in n]): print(line,flush=True)
