"""How the Python engine behaves, written down for the C++ one to be held to.  Run from the repository root.

    python3 tools/checks/baseline.py record [KIND ...]   # forecasts, balls, (single) ticks and (one-)seconds of movement, to tests/data/
    python3 tools/checks/baseline.py record own_drift    # the Python engine only: how far it is from itself, started a hair to one side
    python3 tools/checks/baseline.py check               # how far this engine is from them: position (mm), speed (km/h)
    python3 tools/checks/baseline.py outcomes A|B OUT.json [SCENE ...]   # who falls, how far and how fast, over 12 starts a scene
    python3 tools/checks/baseline.py compare ONE.json TWO.json           # the two against the limits
    python3 tools/checks/baseline.py passages SEED [PHASE ...]           # full-body match passages: how each ends, and what it costs

Limits and what each check is for: docs/superpowers/plans/2026-12-23-cpp-migration.md. ``record`` and ``check``
take about two minutes on four cores with the Python engine; name scenes to split ``outcomes``, which takes far longer."""
import copy,json,lzma,math,os,pickle,random,statistics as st,sys,time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
ARGV=sys.argv[1:]; sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),'tools','viz')]
import physics as pc, scenes as sc
DATA='tests/data/baseline_{}.pickle.xz'
OWN='tests/data/baseline_own_drift.json'
TICK_LIMIT=.1,.1        # mm, km/h: one tick
MOVE_LIMIT=10.,.1       # mm, km/h: a second alone
STARTS=12
TOGETHER=('shield_rear','shield_side','shield_run_in','bump_side','bump_run','tackle_ball','slide','slide_high','trip_over','pile','arm_shove','arm_shirt',
          'header','headon_both6','sprint_clip','av_stand','round_run','knock_getup')
ALONE=('lone_run5','lone_sprint','lone_stop','lone_start','lone_turn90','lone_turn180','lone_cut60','lone_cut90','lone_curve','lone_jump','lone_jumprun',
       'lone_header_left','lone_trip7','lone_trip9','slip_cut','slip_stop','lone_touch_40','lone_touch_95')
OUTCOMES=TOGETHER+('lone_stop','lone_cut90','lone_trip7','slip_cut')
PHASES=('midfield_possession','deep_build_up','box_possession','attacking_third','high_press')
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
def move_apart(row):
    """``apart`` after a second alone, and how much further (mm) and faster (km/h) than meant they went."""
    name,ball,players,how,meant=row; got=second(ball,players,how)
    further=[1e3*(math.dist(p.position,players[k].position)-math.dist(meant[1][k].position,players[k].position)) for k,p in got[1].items()]
    faster=[3.6*(math.hypot(*p.state[2:])-math.hypot(*meant[1][k].state[2:])) for k,p in got[1].items()]
    return name,*apart(got,meant),st.mean(further),st.mean(faster)
HAIRS=(1e-9,-1e-9,1e-12,-1e-12)      # m and m/s
def own_drift(row):
    name,ball,players,how,meant=row
    return [move_apart((name,ball,{k:replace(p,state=tuple(v+hair for v in p.state)) for k,p in players.items()},how,meant)) for hair in HAIRS]

def judge_drift(got,own):
    """Why a second alone may not pass, though over its limits: it must stray no more often, and no more than twice as far,
    as Python started a hair to one side, and lean neither way. Single ticks are held to their own limit first."""
    mm,kmh=MOVE_LIMIT; astray=lambda rows: sum(g[1]>mm or g[2]>kmh for g in rows); runs=list(zip(*own)); wrong=[]
    if astray(got)>max(map(astray,runs)): wrong.append(f'{astray(got)} over the limits, Python itself at most {max(map(astray,runs))}')
    for k,limit,unit in ((1,mm,'mm'),(2,kmh,'km/h')):
        far,most=max(g[k] for g in got),max(g[k] for run in runs for g in run)
        if far>max(limit,2*most): wrong.append(f'{far:.2f} {unit} at the furthest, Python itself {most:.2f}')
    for g,rows in zip(got,own):
        if g[3] and not any(r[3] for r in rows): wrong.append(f'{g[0]}: one falls and the other does not')
    for k,limit,unit in ((4,mm,'mm further'),(5,kmh,'km/h faster')):
        lean=[g[k] for g in got]; mean=st.mean(lean)
        if abs(mean)>max(limit/100,3*st.stdev(lean)/len(lean)**.5): wrong.append(f'all in all {mean:+.3f} {unit}')
    return wrong

def forecasts(count=400):
    """Where a player will be, from varied starts and orders: (what was asked, every tenth of a second, when it first gets there, or the refusal)."""
    from movement import PlayerIntent,_movement_samples,player_arrival_time
    r=random.Random('forecasts'); rows=[]
    def some(share,make): return make() if r.random()<share else None
    def spot(near=None,far=25.): return (r.uniform(0,105),r.uniform(0,68)) if near is None else (near[0]+r.uniform(-far,far),near[1]+r.uniform(-far,far))
    def pace(most): size,way=r.uniform(0,most),r.uniform(-math.pi,math.pi); return size*math.cos(way),size*math.sin(way)
    def intent(at,seen,delay):
        target=at if r.random()<.05 else spot(at,r.choice((.5,5.,25.)))
        return PlayerIntent(target,r.uniform(-math.pi,math.pi),seen,delay,expected_at=some(.2,lambda: seen+r.uniform(0,3)),arrival=some(.25,lambda: pace(8)),watch=some(.4,spot))
    for n in range(count):
        top=r.uniform(7,10.5); at=spot() if r.random()<.8 else (r.choice((0.,.05,105.)),r.choice((0.,30.,68.)))
        going=(0.,0.) if r.random()<.2 else pace(top); start=r.uniform(0,50)
        active=intent(at,start-1,r.uniform(0,.9)); pending=some(.4,lambda: intent(at,start-.1,r.uniform(.1,.8)))
        if r.random()<.1: active=replace(active,target=(at[0]-going[0]*3,at[1]-going[1]*3),arrival=None)     # straight back
        limits=dict(top=top,accel=r.uniform(3,8),brake=r.uniform(4,10),turn_rate=some(.8,lambda: r.uniform(3,9)),side_speed=.5*top,back_speed=.7*top,lateral_accel=some(.7,lambda: r.uniform(4,10)),
                    falloff=some(.8,lambda: r.choice((1.,2.,2.,1.7))),turn_slow=some(.7,lambda: r.uniform(.2,1)),brake_taper=some(.6,lambda: r.uniform(.05,.5)),load=some(.3,lambda: r.choice((0.,.4,1.,2.2))),
                    coast=some(.3,lambda: r.uniform(0,.15)) or 0.,stops=some(.4,lambda: r.uniform(3,8)))
        if n%25==0: limits['side_speed']=2*top                 # refused
        if n%25==1: active=replace(active,observed_at=start+1,expected_at=None)     # an order from the future: refused
        if n%25==2: going=(math.nan,0.)
        asked=((*at,*going),r.uniform(-math.pi,math.pi),active,pending,start,start+r.uniform(.05,2.5)); near=spot(at),.3
        try:
            goes=list(_movement_samples(*asked,**limits)); near=spot(r.choice(goes)[1][:2],.4),.3      # somewhere about its way
            rows.append((asked,limits,near,goes[::-24][::-1],player_arrival_time(*asked,*near,**limits)))
        except ValueError as error: rows.append((asked,limits,near,None,str(error)))
    return rows

def forecast_apart(row):
    """(mm, km/h, whether anything else differs): facing within a hundredth of a degree, arrival within a millisecond, orders and refusals the same."""
    from movement import _movement_samples,player_arrival_time
    asked,limits,near,meant,arrives=row
    try: got,at=list(_movement_samples(*asked,**limits))[::-24][::-1],player_arrival_time(*asked,*near,**limits)
    except ValueError as error: return 'forecast',0.,0.,meant is not None or str(error)!=arrives
    if meant is None or len(got)!=len(meant): return 'forecast',0.,0.,True
    other=(at is None)!=(arrives is None) or at is not None and abs(at-arrives)>1e-3 or any(a[3]!=b[3] or abs(math.remainder(a[2]-b[2],math.tau))>1.7e-4 for a,b in zip(got,meant))
    return 'forecast',max(1e3*math.dist(a[1][:2],b[1][:2]) for a,b in zip(got,meant)),max(3.6*math.dist(a[1][2:],b[1][2:]) for a,b in zip(got,meant)),other

def balls(count=400):
    """The ball alone: (how it starts, the state every tenth of a second for two and the one a tick after each, all it met), over all sorts of
    turf, air and ball; meeting parts of bodies within a tick; what comes of being touched by several; and how hard it is struck to get somewhere."""
    import ball as b
    r=random.Random('balls'); rows=[]
    def some(share,make): return make() if r.random()<share else None
    def vector(most): return tuple(r.uniform(-most,most) for _ in range(3))
    def unit(): v=vector(1); return tuple(x/math.hypot(*v) for x in v)
    def start():
        at=r.choice(((r.uniform(0,105),r.uniform(0,68)),(r.choice((.5,104.5)),34+r.choice((-3.72,0.,3.72))+r.uniform(-.2,.2)))); high=r.choice((b.BALL_RADIUS,b.BALL_RADIUS+r.uniform(0,.05),r.uniform(.11,3)))
        x,y,z=vector(r.choice((1,8,32))); return b.BallState((*at,high),(x,y,0. if high==b.BALL_RADIUS and r.random()<.6 else z/2),r.choice(((0.,0.,0.),vector(10),vector(60))))
    for n in range(count):
        how=dict(surface=r.choice((b.DEFAULT_SURFACE,b.Surface(sliding=True),b.Surface(rolling_decel=r.uniform(.3,1.5),restitution=r.uniform(.4,.7),friction=r.uniform(.1,.6),grip=r.uniform(.2,1),sliding=r.random()<.5,spin_decay=r.uniform(0,2)),
                                   b.Surface(restitution_table=((2,.8),(10,.6))))),
                 atmosphere=some(.3,lambda: b.Atmosphere(wind=vector(6),gust=vector(3),temperature_c=r.uniform(0,35),pressure_pa=r.uniform(85000,103000))) or b.DEFAULT_ATMOSPHERE,
                 properties=some(.2,lambda: b.BallProperties(fill_gauge_pa=r.uniform(60000,80000),drag_coefficient=r.choice((None,.2)))))
        state=start(); states,met=[state],[]
        for tick in range(480):
            state,events=b.step_ball_with_events(state,**how); met+=[(e['kind'],e['time']) for e in events]
            if tick%24==0 or tick%24==23 or events and events[-1]['kind'] not in ('ground','goal_frame'): states.append(state)
            if events and events[-1]['kind'] not in ('ground','goal_frame'): break
        rows.append(('alone',how,states,met))
    for n in range(count):
        state=start(); near=lambda: tuple(x+r.uniform(-.45,.45) for x in state.position)
        zones=[b.MovingContact('p',near(),vector(8),r.uniform(.04,.12),'left_foot',active_until=r.choice((math.inf,b.PHYSICS_DT*.7)),swing_velocity=vector(5),**(some(.6,lambda: dict(axis=tuple(.2*v for v in unit()),turn=vector(2),taper=r.uniform(-.02,.02))) or {})) for _ in range(r.randint(1,6))]
        got,events=b.step_ball_with_events(state,players=zones); rows.append(('met',state,zones,got,[(e['kind'],e['time'],e.get('normal'),e.get('surface_velocity')) for e in events]))
        touch=lambda: dict(normal=unit(),surface_velocity=vector(r.choice((0,4,15))),body_mass_range=r.choice(((1.,5.),(25.,40.))),action=None)
        event=dict(touch(),companions=tuple(touch() for _ in range(r.choice((0,1,1,2,4))))); mass=r.uniform(*event['body_mass_range'])
        rows.append(('touched',state,event,mass,b.player_contact_response(state,event,mass)))
    for n in range(count//4):
        ground=r.uniform(1,45),r.uniform(1,9); air=r.uniform(5,55),r.uniform(-3,3),math.radians(r.uniform(15,45)),r.choice((b.BALL_RADIUS,1.6)),r.choice(((0.,0.,0.),(0.,0.,18.)))
        rows.append(('aimed',ground,air,b.ground_launch_speed(*ground,b.DEFAULT_SURFACE),b.aim_speed(*air,b.DEFAULT_ATMOSPHERE,None),b.flight_at(air[0],25.,air[2],20.,5.)))
    return rows

def ball_apart(row):
    """(mm, km/h within a tick, the same over two seconds, whether anything else differs: what it met, or when by a millisecond)."""
    import ball as b
    kind,*row=row; far=lambda one,two: (1e3*math.dist(one.position,two.position),3.6*max(math.dist(one.velocity,two.velocity),b.BALL_RADIUS*math.dist(one.spin,two.spin)))
    if kind=='alone':
        how,states,met=row; state=states[0]; got,seen=[state],[]
        steps=[far(b.step_ball_with_events(one,**how)[0],two) for one,two in zip(states[::2],states[1::2]) if two.ticks==one.ticks+1]
        for tick in range(480):
            state,events=b.step_ball_with_events(state,**how); seen+=[(e['kind'],e['time']) for e in events]
            ends=events and events[-1]['kind'] not in ('ground','goal_frame')
            if tick%24==0 or tick%24==23 or ends: got.append(state)
            if ends: break
        # (A dying bounce may come a hair sooner or later, or not at all.)
        other=[k for k,_ in seen if k!='ground']!=[k for k,_ in met if k!='ground'] or len(got)!=len(states)
        return kind,max(s[0] for s in steps),max(s[1] for s in steps),*map(max,zip(*map(far,got,states))),other
    if kind=='met':
        state,zones,meant,met=row; got,events=b.step_ball_with_events(state,players=zones); seen=[(e['kind'],e['time'],e.get('normal'),e.get('surface_velocity')) for e in events]
        same=len(seen)==len(met) and all(a[0]==c[0] and abs(a[1]-c[1])<1e-6 and (c[2] is None or math.dist(a[2],c[2])<1e-4 and math.dist(a[3],c[3])<1e-4) for a,c in zip(seen,met))
        return kind,*far(got,meant),0.,0.,not same
    if kind=='touched':
        state,event,mass,(velocity,spin)=row; v,w=b.player_contact_response(state,event,mass)
        return kind,0.,3.6*max(math.dist(v,velocity),b.BALL_RADIUS*math.dist(w,spin)),0.,0.,False
    ground,air,*meant=row; got=b.ground_launch_speed(*ground,b.DEFAULT_SURFACE),b.aim_speed(*air,b.DEFAULT_ATMOSPHERE,None),b.flight_at(air[0],25.,air[2],20.,5.)
    return kind,0. if None in (got[2],meant[2]) else 1e3*math.dist(got[2],meant[2]),3.6*max(abs(got[0]-meant[0]),abs(got[1]-meant[1])),0.,0.,(got[2] is None)!=(meant[2] is None)

def passage(job):
    """One full-body passage of a match, played until it stops of itself or with an error."""
    import engine
    name,seed=job; pc.settings.CONNECTED_LEG_GEOMETRY=True; home,away=engine.fixtures()[0][seed%5]; began=time.process_time()
    try: got=engine.match(engine.new(),home,away,random.Random(seed),physical_pass_limit=1,physical_mixed_actions=True,physical_scenario=name); ends=f"{got['stop_reason']} at {got['clock']:.2f} s"
    except Exception as error: ends=f'STOPPED {type(error).__name__}: {error}'
    return f'{name} {seed}: {ends}, {time.process_time()-began:.0f} CPU s'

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

def save(kind,rows):
    with lzma.open(DATA.format(kind),'wb') as f: pickle.dump(rows,f)
    print(len(rows),kind,os.path.getsize(DATA.format(kind))//1024,'KB')
def load(kind):
    with lzma.open(DATA.format(kind),'rb') as f: return pickle.load(f)

def summary(values): return st.mean(values),(st.stdev(values) if len(values)>1 else 0.),len(values)
def allowed(a,b,what):
    """Three standard errors of the difference; for counting falls, no less than one run's worth."""
    (_,s,n),(_,t,m)=a,b; wide=3*math.sqrt(s*s/n+t*t/m)
    return max(wide,dict(fell=1.5/min(n,m),moved_m=.02,down_s=.1).get(what,.3))

if __name__=='__main__':
    mode,*rest=ARGV; os.makedirs('tests/data',exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        if mode=='record':
            for kind,make,names in (('ticks',ticks,TOGETHER+ALONE),('seconds',movements,[n for n in ALONE if 'touch' not in n])):
                if rest and kind not in rest: continue
                rows=[row for some in pool.map(make,names) for row in some]
                save(kind,rows)
            if not rest or 'forecasts' in rest: save('forecasts',forecasts())
            if not rest or 'balls' in rest: save('balls',balls())
            if 'own_drift' in rest: json.dump(list(pool.map(own_drift,load('seconds'))),open(OWN,'w'))
        elif mode=='check':
            bad=0; got=list(pool.map(ball_apart,load('balls'),chunksize=8)); over=[g for g in got if g[1]>TICK_LIMIT[0] or g[2]>TICK_LIMIT[1] or g[3]>MOVE_LIMIT[0] or g[4]>MOVE_LIMIT[1] or g[5]]; bad+=len(over)
            print(f'{len(got)} balls: {len(over)} over the limits; furthest in a tick {max(g[1] for g in got):.4f} mm, {max(g[2] for g in got):.4f} km/h; in two seconds {max(g[3] for g in got):.4f} mm, {max(g[4] for g in got):.4f} km/h')
            for g in over: print('  ',g[0],*(f'{v:.4f}' for v in g[1:5]),g[5])
            for kind,off,(mm,kmh) in (('forecasts',forecast_apart,MOVE_LIMIT),('ticks',tick_apart,TICK_LIMIT),('seconds',move_apart,MOVE_LIMIT)):
                got=list(pool.map(off,load(kind),chunksize=8)); over=[g for g in got if g[1]>mm or g[2]>kmh or g[3]]; wrong=judge_drift(got,json.load(open(OWN))) if kind=='seconds' else over; bad+=len(wrong)
                print(f'{len(got)} {kind}: {len(over)} over the limits; furthest {max(g[1] for g in got):.4f} mm, {max(g[2] for g in got):.4f} km/h')
                for g in over: print('  ',g[0],*(f'{v:.4f}' for v in g[1:3]),*g[3:4])
                if kind=='seconds': print('  drift not as Python\'s own: '+'; '.join(wrong) if wrong else '  no more drift than Python\'s own, started a hair to one side')
            sys.exit(bool(bad))
        elif mode=='outcomes':
            which,path,*names=rest; runs={}
            for name,out in pool.map(outcome,[(name,which,n) for name in names or OUTCOMES for n in range(STARTS)]):
                for who,what in out.items():
                    for key,value in what.items(): runs.setdefault(f'{name} {who} {key}',[]).append(value)
            json.dump({k:[round(x,4) for x in summary(v)] for k,v in runs.items()},open(path,'w'),indent=0); print(len(runs),'figures')
        elif mode=='passages':
            for line in pool.map(passage,[(name,int(rest[0])) for name in rest[1:] or PHASES]): print(line,flush=True)
        elif mode=='compare':
            one,two=(json.load(open(p)) for p in rest); over=0
            both=[key for key in one if key in two]
            for key in both:
                wide=allowed(one[key],two[key],key.split()[-1])
                if abs(one[key][0]-two[key][0])>wide: over+=1; print(f'OVER {key}: {one[key][0]:.3f} against {two[key][0]:.3f}, limit {wide:.3f}')
            print(f'{over} of {len(both)} over the limits ({len({*one}^{*two})} in only one of the files)')
