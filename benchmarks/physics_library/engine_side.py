"""What the engine itself does in each experiment.  Run from the repository root; nothing in the engine is changed.

    py -3.12 benchmarks/physics_library/engine_side.py          -> results/engine.json

The body measured here (1.80 m, 76 kg) is the one reference_side.py rebuilds joint by joint, so both see the same
lengths, masses and starting speeds. docs/PHYSICS_LIBRARY_INVESTIGATION.md says what each experiment is for."""
import json,math,os,sys,time
from dataclasses import replace
from pathlib import Path
ARGV=sys.argv[1:]     # (importing scenes overwrites it)
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]),str(HERE.parents[1]/'tools'/'viz')]
import scenes as sc, physics as pc
from ball import BallState
from body.shape import FOOT_MASS,HAND_MASS,HEAD_MASS,LIMBS,TRUNK_MASS
from movement.hands import Swung,Wrist
HZ=240; HEIGHT,MASS=1.80,76.
sub=lambda a,b: tuple(x-y for x,y in zip(a,b))
add=lambda a,b: tuple(x+y for x,y in zip(a,b))
mid=lambda *v: tuple(sum(c)/len(v) for c in zip(*v))
cross=lambda a,b: (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def run(players,seconds,change=None):
    """[(time, players, pushes of that tick)] of the engine's own clock."""
    ball=BallState((80.,10.,.11)); rows=[]
    for n in range(round(seconds*HZ)):
        if change: players=change(n/HZ,players)
        ball,players,_=pc.advance_tick(ball,players,limits=sc.L,body_contacts=True); rows.append((ball.elapsed,players,pc.last_pushes(players)))
    return rows


def parts(player,time):
    out={}
    for z in pc.body_zones('a',player,time): out.setdefault(z.zone,[]).append(z)
    return out


def segments(player,time):
    """{segment: (mass share, centre, inertia about its long (trunk: upright) axis's square (per kg of body), that axis's way)}, from the engine's capsules and de Leva's shares."""
    z=parts(player,time); h2=HEIGHT**2; out={'head':(HEAD_MASS,mid(z['head'][0].centre),0.)}
    for part,(share,upright,_),at in zip(('low','mid','top'),TRUNK_MASS,(z['torso'][0],z['torso'][1],z['chest'][1])): out[part]=(share,at.centre,share*upright**2*h2,at.axis)
    for side in ('left','right'):
        upper,fore=z[side+'_arm']; thigh,shin=z[side+'_thigh'][0],z[side+'_shin'][0]
        for name,part,bone in (('upper',upper,'upper'),('fore',fore,'fore'),('thigh',thigh,'thigh'),('shin',shin,'shin')):
            share,down,across,_=LIMBS[bone]; long=2*math.hypot(*part.axis)      # its axis points at its upper end
            out[f'{side}_{name}']=(share,add(part.centre,tuple(c*(1-2*down) for c in part.axis)),share*(across*long)**2,part.axis)
        out[side+'_hand']=(HAND_MASS,z[side+'_hand'][0].centre,0.); out[side+'_foot']=(FOOT_MASS,mid(*(b.centre for b in z[side+'_foot'])),0.)
    return out


def body(vx=0.,to=None,facing=0.,**q): return sc.body(sc.ath(**q),20.,34.,vx,0.,to or (20.,34.),facing)


def held_to(p,top): return replace(p,capacity={**p.capacity,'top':top,**{k:min(top,p.capacity[k]) for k in ('side_speed','back_speed')}})


def size_of_body():
    rows=run(dict(a=body()),1.); z=parts(rows[-1][1]['a'],rows[-1][0]); end=lambda p,s: add(p.centre,tuple(s*c for c in p.axis))
    upper,fore=z['left_arm']; return dict(height=HEIGHT,mass=MASS,limbs=LIMBS,head=HEAD_MASS,hand=HAND_MASS,foot=FOOT_MASS,trunk=TRUNK_MASS,
        shoulder=end(upper,1),elbow=end(upper,-1),wrist=end(fore,-1),hip=end(z['left_thigh'][0],1),knee=end(z['left_thigh'][0],-1),ankle=end(z['left_shin'][0],-1),
        neck=end(z['neck'][0],-1),head_centre=z['head'][0].centre,head_radius=z['head'][0].radius,chest=z['chest'][1].centre,
        radii=dict(upper=upper.radius,fore=fore.radius,thigh=z['left_thigh'][0].radius,shin=z['left_shin'][0].radius,chest=z['chest'][1].radius,torso=z['torso'][0].radius))


def free_response():
    """The same hand, and the same chest, let go from 10 cm and 8 cm out of place: does being strong, weak or tense change how it comes back?"""
    kinds=dict(norm={},weak=dict(s=30,b=30),strong=dict(s=99,b=99),tense=dict(tense=True)); out={}
    for name,q in kinds.items():
        q=dict(q); tense=q.pop('tense',False)
        def go(do):
            def change(t,pl):
                p=pl['a']
                if tense: p=replace(p,wrists=(Wrist(tense=1.),)*2)
                return dict(a=do(p) if round(t*HZ)==HZ else p)
            return run(dict(a=body(**q)),2.,change)[HZ:]
        still=go(lambda p:p); hand=go(lambda p:replace(p,swung=(Swung(turn=(.2,0.,0.)),None))); chest=go(lambda p:replace(p,bent=(0.,.08)))
        far=lambda rows,part,i: [math.dist(parts(a[1]['a'],a[0])[part][i].centre,parts(b[1]['a'],b[0])[part][i].centre) for a,b in zip(still,rows)]
        out[name]=dict(hand=far(hand,'left_hand',0),chest=far(chest,'chest',0),aside=[math.hypot(*(r[1]['a'].swung[0].turn if r[1]['a'].swung[0] else (0.,0.,0.))) for r in hand])
    return out


def head_push(impulse=10.):
    """10 N s sideways at head height, relaxed and braced: how far the head goes beside the chest."""
    out={}
    for name,q in dict(norm={},weak=dict(s=30,b=30),strong=dict(s=99,b=99)).items():
        go=lambda do: run(dict(a=body(**q)),1.6,lambda t,pl: dict(a=do(pl['a'],t)) if round(t*HZ)==HZ else pl)[HZ:]
        still=go(lambda p,t:p); hit=go(lambda p,t:p.pushed((((0.,impulse),1.65,0.),),t,1/HZ)); rel=[]
        for a,b in zip(still,hit):
            u,v=parts(a[1]['a'],a[0]),parts(b[1]['a'],b[0]); rel.append((v['head'][0].centre[1]-u['head'][0].centre[1])-(v['chest'][1].centre[1]-u['chest'][1].centre[1]))
        out[name]=dict(head_beside_chest=rel,most=max(map(abs,rel)))
    return out


def contact_alone(speed,rate,seconds=.6,facing=(0.,math.pi),apart=(1.,0.)):
    """Two bodies coasting into each other with nothing but the engine's contact between them (press_players), at a chosen rate."""
    dt=1/rate; gap=.8; a=replace(body(facing=facing[0]),state=(20.,34.,speed*apart[0],speed*apart[1])); b=replace(body(facing=facing[1]),state=(20.+gap*apart[0],34.+gap*apart[1],0.,0.),mass=MASS+.01)
    pl={k:pc.with_gait(k,p,0.) for k,p in dict(a=a,b=b).items()}; force=[]; energy=[]; along=lambda p: p.state[2]*apart[0]+p.state[3]*apart[1]
    begun=sum(p.mass*along(p) for p in pl.values())
    for n in range(round(seconds*rate)):
        before=pl; pl={k:replace(p,state=(p.state[0]+dt*p.state[2],p.state[1]+dt*p.state[3],*p.state[2:]),sway=None) for k,p in pl.items()}
        was=pl; pl=pc.press_players(pl,n*dt,dt,before,sc.L); push=pc.last_pushes(pl)['a']
        force.append(math.hypot(sum(i[0][0] for i in push),sum(i[0][1] for i in push))/dt); energy.append(sum(.5*p.mass*math.hypot(*p.state[2:])**2 for p in pl.values()))
    touching=[n for n,f in enumerate(force) if f>50]
    return dict(rate=rate,speed=speed,peak_n=max(force),impulse_ns=sum(force)*dt,contact_ms=(touching[-1]-touching[0]+1)*dt*1e3 if touching else 0.,
        restitution=(along(pl['b'])-along(pl['a']))/speed,momentum_error=sum(p.mass*along(p) for p in pl.values())/begun-1,energy_left=energy[-1]/(.5*MASS*speed**2),energy_rose=max([y-x for x,y in zip(energy,energy[1:])]+[0.]))


def barge(speed,q=None):
    """The whole engine: A runs into B's side, who stands and expects nothing, B strong or weak."""
    a=sc.ph(sc.body(sc.ath(),20-.9,34.,speed,0.,(26.,34.),0.),.35,'a'); a=held_to(a,speed); b=sc.body(sc.ath(**(q or {})),20.,34.,0.,0.,(20.,34.),math.pi/2)
    with sc.heedless(a=3,b=3): rows=run(dict(a=a,b=b),1.6)
    force=[math.hypot(sum(i[0][0] for i in r[2]['b']),sum(i[0][1] for i in r[2]['b']))*HZ for r in rows]; first=next(n for n,f in enumerate(force) if f>50)
    at=lambda n,part,i=0: parts(rows[n][1]['b'],rows[n][0])[part][i].centre[0]; went=lambda part,i=0: [at(first-1+n,part,i)-at(first-1,part,i) for n in range(0,73,6)]
    return dict(speed=speed,peak_n=max(force),impulse_ns={f'{ms}ms':sum(force[first:first+round(ms*HZ/1e3)])/HZ for ms in (50,100,300)},fell=rows[-1][1]['b'].dive is not None,moved=dict(chest=went('chest',1),head=went('head'),hips=went('torso')))


def running(speed,seconds=5.):
    """Steady at ``speed``: the body's turning about its own centre, limb by limb, and what its head does."""
    p=body(speed,(20.+20*speed,34.)); p=held_to(p,speed); rows=run(dict(a=p),seconds)[-round(2*HZ):]
    seg=[segments(r[1]['a'],r[0]) for r in rows]; total=sum(s[0] for s in seg[0].values()); names=list(seg[0]); H={n:[] for n in names}; dt=1/HZ
    com=[tuple(sum(s[n][0]*s[n][1][i] for n in names)/total for i in range(3)) for s in seg]
    for k in range(1,len(seg)-1):
        vc=tuple((x-y)/(2*dt) for x,y in zip(com[k+1],com[k-1]))
        for n in names:
            share,at,*own=seg[k][n]; v=tuple((x-y)/(2*dt)-c for x,y,c in zip(seg[k+1][n][1],seg[k-1][n][1],vc)); h=list(cross(sub(at,com[k]),v)); h=[share/total*c for c in h]
            if len(own)>1:
                way=lambda s: tuple(c/math.hypot(*s[n][3]) for c in s[n][3]); turn=cross(way(seg[k]),tuple((x-y)/(2*dt) for x,y in zip(way(seg[k+1]),way(seg[k-1])))); h=[a+own[0]/total*b for a,b in zip(h,turn)]
            H[n].append(h)
    whole=[[MASS*sum(H[n][k][i] for n in names) for k in range(len(seg)-2)] for i in range(3)]
    parts_=lambda pick,i: [MASS*sum(H[n][k][i] for n in names if pick(n)) for k in range(len(seg)-2)]
    arm=lambda n: n.split('_')[-1] in ('upper','fore','hand'); leg=lambda n: n.split('_')[-1] in ('thigh','shin','foot'); trunk=lambda n: not arm(n) and not leg(n)
    cancelled=[1-sum(map(abs,whole[i]))/sum(sum(abs(MASS*H[n][k][i]) for n in names) for k in range(len(seg)-2)) for i in range(3)]
    moment=[(b-a)/(2*dt) for a,b in zip(whole[2],whole[2][2:])]
    up=[all(getattr(r[1]['a'].gait,s).lift is not None for s in ('left','right')) for r in rows][1:-1]; flights=[]; k=0
    while k<len(up):
        end=k
        while end<len(up) and up[end]: end+=1
        if end-k>=8 and k and end<len(up): flights.append([whole[i][end-2]-whole[i][k+1] for i in range(3)])
        k=max(end,k)+1
    ahead=lambda part: [parts(r[1]['a'],r[0])[part][0].centre[0]-r[1]['a'].position[0] for r in rows]; late=[]      # how long after the other foot lands each hand is furthest forward
    for hand,foot in (('left_hand','right'),('right_hand','left')):
        x=ahead(hand); air=[getattr(r[1]['a'].gait,foot).lift is not None for r in rows]; lands=[k for k in range(1,len(rows)) if air[k-1] and not air[k]]; tops=[k for k in range(6,len(x)-6) if x[k]==max(x[k-6:k+7]) and x[k]>sum(x)/len(x)]
        late+=[min((t-k for t in tops),key=abs)/HZ*1e3 for k in lands[1:-1]]
    head=[parts(r[1]['a'],r[0])['head'][0].centre for r in rows]; tilt=[math.degrees(r[1]['a'].gaze[1]) for r in rows]; high=[h[2] for h in head]
    now=[math.hypot(*r[1]['a'].state[2:]) for r in rows]; span=lambda v: max(v)-min(v)
    return dict(asked=speed,speed=sum(now)/len(now),peak=[max(map(abs,w)) for w in whole],cancelled=dict(zip(('roll','pitch','yaw'),cancelled)),
        yaw=dict(arms=parts_(arm,2),legs=parts_(leg,2),trunk=parts_(trunk,2),whole=whole[2]),yaw_moment_rms=math.sqrt(sum(m*m for m in moment)/len(moment)),hand_forward_after_other_foot_lands_ms=late,flights=len(flights),gained_in_flight=[sum(abs(f[i]) for f in flights)/len(flights) for i in range(3)] if flights else None,
        swing={k:max(map(abs,parts_(pick,2))) for k,pick in dict(arms=arm,legs=leg,trunk=trunk).items()},
        head=dict(up_down_m=span(high),pitch_deg=span(tilt),pitch_rate_dps=max(abs(b-a)*HZ for a,b in zip(tilt,tilt[1:])),trunk_deg=span([math.degrees(math.atan2(head[k][0]-parts(r[1]['a'],r[0])['torso'][0].centre[0],head[k][2]-parts(r[1]['a'],r[0])['torso'][0].centre[2])) for k,r in enumerate(rows)])))


def steps(rows):
    """Every contact of the feet: (side, lands, leaves, where)."""
    out=[]; down={s:None for s in ('left','right')}
    for t,pl,_ in rows:
        for s in down:
            foot=getattr(pl['a'].gait,s); on=foot.lift is None
            if on and down[s] is None: down[s]=(t,foot.anchor[0])
            if not on and down[s] is not None: out.append((s,down[s][0],t,down[s][1])); down[s]=None
    return sorted(out,key=lambda c: c[1])


def sprint(**q):
    p=body(0.,(75.,34.),**q); rows=run(dict(a=p),4.); x0=rows[0][1]['a'].position[0]; c=steps(rows); pushes=[s for s in c if s[1]>rows[0][0]+1e-6 or s[3]]
    split=lambda d: next((t for t,pl,_ in rows if pl['a'].position[0]-x0>=d),None)
    # The feet it stands on do not count: step 1 is the first foot to land after setting off.
    landed=[s for s in c if s[1]>.05]; first=[dict(contact_ms=(s[2]-s[1])*1e3,flight_ms=(n[1]-s[2])*1e3,length_m=n[3]-s[3],hz=1/(n[1]-s[1])) for s,n in zip(landed,landed[1:])][:6]
    v=[pl['a'].state[2] for _,pl,_ in rows]
    return dict(splits={d:split(d) for d in (5,10,20)},speed_kmh={f'{t:g}':v[round(t*HZ)-1]*3.6 for t in (.25,.5,1.,2.,3.)},steps=first,first_landing_s=landed[0][1] if landed else None)


def joltiest(track): return [HZ*HZ*math.dist(add(a,c),tuple(2*x for x in b)) for a,b,c in zip(track,track[1:],track[2:])]


def steady_jolts(speed):
    p=held_to(body(speed,(20.+20*speed,34.)),speed); rows=run(dict(a=p),4.)[-2*HZ:]
    return {n:max(joltiest([parts(r[1]['a'],r[0])[n][0].centre for r in rows])) for n in ('left_hand','right_hand','left_foot','left_shin','head')}


def transition():
    """Speed raised evenly from 1 to 4 m/s, and back: where it starts and stops running, and whether any limb jumps."""
    out={}
    for name,(lo,hi) in dict(up=(1.,4.),down=(4.,1.)).items():
        T=10.; p=body(lo,(100.,34.)); speed=lambda t: lo+(hi-lo)*min(1.,max(0.,(t-2)/T))
        def change(t,pl): q=pl['a']; return dict(a=held_to(q,speed(t)))
        rows=run(dict(a=p),2+T+1,change); air=[(t,math.hypot(*pl['a'].state[2:])) for t,pl,_ in rows if pl['a'].gait.left.lift is not None and pl['a'].gait.right.lift is not None]
        track={n:[parts(r[1]['a'],r[0])[n][0].centre for r in rows] for n in ('left_hand','right_hand','left_foot','left_shin','head')}
        speeds=[math.hypot(*r[1]['a'].state[2:]) for r in rows]
        out[name]=dict(flight_speed=(air[0] if name=='up' else air[-1])[1] if air else None,
            worst={n:dict(most=max(j),at_speed=speeds[max(range(len(j)),key=j.__getitem__)],p99=sorted(j)[int(.99*len(j))]) for n,j in ((n,joltiest(v)) for n,v in track.items())})
    out['steady']={v:steady_jolts(v) for v in (1.4,2.,2.4,2.9,3.4,4.)}; return out


def fall():
    """A stiff push over: how long from the push till the trunk is down, and how fast the hips come down."""
    out={}
    for push in (90.,130.,170.):
        rows=run(dict(a=body()),2.6,lambda t,pl: dict(a=pl['a'].pushed((((0.,push),1.35,0.),),t,1/HZ)) if round(t*HZ)==HZ else pl)[HZ:]
        hips=[parts(r[1]['a'],r[0])['torso'][0].centre[2] for r in rows]; low=next((n for n,h in enumerate(hips) if h<.25),None)
        out[f'{push:g}']=dict(down_s=None if low is None else low/HZ,hip_speed=max((a-b)*HZ for a,b in zip(hips,hips[1:])),hips=hips[::4])
    return out


EXPERIMENTS=dict(body=size_of_body,free_response=free_response,head_push=head_push,contact_alone=lambda: [contact_alone(v,r) for v in (2.,3.7,5.) for r in (120,240,480,960)],
    barge=lambda: {k:[barge(v,q) for v in (2.,4.,6.)] for k,q in dict(strong=dict(s=99,b=99),weak=dict(s=30,b=30)).items()},running=lambda: [running(v) for v in (1.4,2.5,3.8,6.,8.)],
    sprint=lambda: dict(pro=sprint(acc=80,pace=80),elite=sprint(acc=95,pace=95)),transition=transition,fall=fall)
def one(name): began=time.perf_counter(); out=EXPERIMENTS[name](); return name,out,round(time.perf_counter()-began,1)

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    names=ARGV or list(EXPERIMENTS); path=HERE/'results'/'engine.json'; found=json.loads(path.read_text()) if path.exists() else {}
    with ProcessPoolExecutor(min(4,len(names))) as pool:
        for name,out,took in pool.map(one,names): found[name]=out; print(name,took,'s',flush=True)
    path.write_text(json.dumps(found,default=lambda v: list(v)))
