"""How the Python engine behaves, written down for the C++ one to be held to.  Run from the repository root.

    python3 tools/checks/baseline.py record              # single ticks and one-second movements, to tests/data/
    python3 tools/checks/baseline.py check               # how far this engine is from them: position (mm), speed (km/h)
    python3 tools/checks/baseline.py outcomes A|B OUT.json [SCENE ...]   # who falls, how far and how fast, over 12 starts a scene
    python3 tools/checks/baseline.py compare ONE.json TWO.json           # the two against the limits

Limits and what each check is for: docs/superpowers/plans/2026-12-23-cpp-migration.md. ``record`` and ``check``
take about two minutes on four cores, ``outcomes`` about ten for all scenes: name some to split it."""
import copy,json,lzma,math,os,pickle,random,statistics as st,sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
ARGV=sys.argv[1:]; sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),'tools','viz')]
import physics as pc, scenes as sc
DATA='tests/data/baseline_{}.pickle.xz'
TICK_LIMIT=.1,.1        # mm, km/h: one tick
MOVE_LIMIT=10.,.1       # mm, km/h: a second alone
STARTS=12
TOGETHER=('shield_rear','shield_side','shield_run_in','bump_side','bump_run','tackle_ball','slide','slide_high','trip_over','pile','arm_shove','arm_shirt',
          'header','headon_both6','sprint_clip','av_stand','round_run','knock_getup')
ALONE=('lone_run5','lone_sprint','lone_stop','lone_start','lone_turn90','lone_turn180','lone_cut60','lone_cut90','lone_curve','lone_jump','lone_jumprun',
       'lone_header_left','lone_trip7','lone_trip9','slip_cut','slip_stop','lone_touch_40','lone_touch_95')
OUTCOMES=TOGETHER+('lone_stop','lone_cut90','lone_trip7','slip_cut')
real=pc.advance_tick

def ticks(name):
    """About 60 ticks spread over a scene: everything each was given and gave."""
    kept=[]
    def watch(ball,players,**how):
        given=copy.deepcopy(how); got=real(ball,players,**how); kept.append((ball,players,given,got[:2])); return got      # (scenes change what they pass)
    pc.advance_tick=watch
    try: sc.SCN[name][3]()
    finally: pc.advance_tick=real
    # Moments when somebody goes down, leaves the turf or lands are never left out.
    def state(players): return [(p.dive is None,p.jump is None,bool(p.gait and p.gait.hop),p.sway is None) for p in players.values()]
    turns=[i for i,(_,players,_,(_,after)) in enumerate(kept) if state(players)!=state(after)][:20]
    return [(name,*kept[i]) for i in sorted({*turns,*range(0,len(kept),max(1,len(kept)//56))})]

def second(ball,players,how):
    for _ in range(240): ball,players,_=real(ball,players,**how)
    return ball,players

def movements(name):
    """The second that follows, left alone, from four moments of a scene with one player."""
    kept=[]
    def watch(ball,players,**how):
        kept.append((ball,players,copy.deepcopy(how))); return real(ball,players,**how)
    pc.advance_tick=watch
    try: sc.SCN[name][3]()
    finally: pc.advance_tick=real
    return [(name,*kept[i],second(*kept[i])) for i in (len(kept)*k//4 for k in range(4))]

def apart(got,meant):
    """(mm, km/h, who changed state) between two outcomes."""
    (ball,players),(was,then)=got,meant
    far=[1e3*math.dist(ball.position,was.position)]+[1e3*math.dist(p.position,then[k].position) for k,p in players.items()]
    fast=[3.6*math.dist(ball.velocity,was.velocity)]+[3.6*math.dist(p.state[2:],then[k].state[2:]) for k,p in players.items()]
    return max(far),max(fast),any((p.dive is None)!=(then[k].dive is None) for k,p in players.items())
def tick_apart(row): name,ball,players,how,meant=row; return name,*apart(real(ball,players,**how)[:2],meant)
def move_apart(row): name,ball,players,how,meant=row; return name,*apart(second(ball,players,how),meant)

def outcome(job):
    """One start of a scene, a little off its usual one: what became of each player."""
    name,which,n=job; r=random.Random(f'{name}:{which}:{n}'); rows=[]
    def off(p):
        x,y,u,v=p.state; share=1+r.gauss(0,.05)
        return replace(p,state=(x+r.gauss(0,.04),y+r.gauss(0,.04),u*share,v*share),facing=p.facing+r.gauss(0,.05),mass=p.mass*(1+r.gauss(0,.05)),luck=r.getrandbits(32))
    def watch(ball,players,**how):
        if not rows: players={k:off(p) for k,p in players.items()}
        got=real(ball,players,**how); rows.append(got[:2]); return got
    pc.advance_tick=watch
    try: sc.SCN[name][3]()
    finally: pc.advance_tick=real
    out={}
    for k in rows[0][1]:
        ps=[players[k] for _,players in rows]; speeds=[3.6*math.hypot(*p.state[2:]) for p in ps]
        out[k]=dict(fell=float(any(p.dive is not None and p.dive.fall for p in ps)),moved_m=math.dist(ps[0].position,ps[-1].position),fastest_kmh=max(speeds),mean_kmh=st.mean(speeds),
                    down_s=sum(p.dive is not None for p in ps)/240)
    return name,out

def summary(values): return st.mean(values),(st.stdev(values) if len(values)>1 else 0.),len(values)
def allowed(a,b,what):
    """Three standard errors of the difference; for counting falls, no less than one run's worth."""
    (_,s,n),(_,t,m)=a,b; wide=3*math.sqrt(s*s/n+t*t/m)
    return max(wide,dict(fell=1.5/min(n,m),moved_m=.02,down_s=.1).get(what,.3))

if __name__=='__main__':
    mode,*rest=ARGV
    with ProcessPoolExecutor(4) as pool:
        if mode=='record':
            for kind,make,names in (('ticks',ticks,TOGETHER+ALONE),('seconds',movements,[n for n in ALONE if 'touch' not in n])):
                rows=[row for some in pool.map(make,names) for row in some]
                with lzma.open(DATA.format(kind),'wb') as f: pickle.dump(rows,f)
                print(len(rows),kind,os.path.getsize(DATA.format(kind))//1024,'KB')
        elif mode=='check':
            bad=0
            for kind,off,(mm,kmh) in (('ticks',tick_apart,TICK_LIMIT),('seconds',move_apart,MOVE_LIMIT)):
                with lzma.open(DATA.format(kind),'rb') as f: rows=pickle.load(f)
                got=list(pool.map(off,rows,chunksize=8)); over=[g for g in got if g[1]>mm or g[2]>kmh or g[3]]; bad+=len(over)
                print(f'{len(got)} {kind}: {len(over)} over the limits; furthest {max(g[1] for g in got):.4f} mm, {max(g[2] for g in got):.4f} km/h')
                for g in over[:10]: print('  ',*g)
            sys.exit(bool(bad))
        elif mode=='outcomes':
            which,path,*names=rest; runs={}
            for name,out in pool.map(outcome,[(name,which,n) for name in names or OUTCOMES for n in range(STARTS)]):
                for who,what in out.items():
                    for key,value in what.items(): runs.setdefault(f'{name} {who} {key}',[]).append(value)
            json.dump({k:[round(x,4) for x in summary(v)] for k,v in runs.items()},open(path,'w'),indent=0); print(len(runs),'figures')
        elif mode=='compare':
            one,two=(json.load(open(p)) for p in rest); over=0
            for key in one:
                wide=allowed(one[key],two[key],key.split()[-1])
                if abs(one[key][0]-two[key][0])>wide: over+=1; print(f'OVER {key}: {one[key][0]:.3f} against {two[key][0]:.3f}, limit {wide:.3f}')
            print(f'{over} of {len(one)} over the limits')
