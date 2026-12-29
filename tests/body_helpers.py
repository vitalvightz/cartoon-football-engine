"""Measuring a running body: shared by the body tests."""
import math


def _gait_run(height=1.8, target=(80.,34.), top=8., stop_at=None, turn=None, seconds=6., style=None):
    """Drive one player on the live movement model; pose feet every tick."""
    import physics as pc
    from unittest.mock import patch
    from movement import PhysicalPlayer
    limits=dict(top=top,accel=4.,brake=5.,turn_rate=4.,side_speed=min(4.,top),back_speed=min(3.,top))
    dt=1/240
    player=pc.with_gait('k',PhysicalPlayer.stationary(0,0,20/105,0.,height).target(target,0.,0.),0.)
    from dataclasses import replace
    from body import STYLE
    # The published norm unless a test asks for a player's own style.
    player=replace(player,gait=replace(player.gait,style=style or STYLE))
    rows=[]
    with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
        for i in range(round(seconds/dt)):
            t=i*dt
            if stop_at is not None and abs(t-stop_at)<dt/2: player=player.target(player.position,player.facing,t)
            if turn is not None and abs(t-turn[0])<dt/2:
                x,y=turn[1]; player=player.target(turn[1],math.atan2(y-player.position[1],x-player.position[0]),t)
            zones=pc.body_zones('k',player,t)
            feet={s:_boot(zones,s) for s in ('left','right')}
            rows.append((t,math.hypot(*player.state[2:]),player.gait,feet,zones))
            player=player.advance(t,t+dt,**limits)
    return rows


def footballer(rating, **ratings):
    """The game's own limits for a fresh player rated ``rating`` in everything not named."""
    from match.players import Players
    who=Players(); who.reserve={}; who.sprint_load={}
    who.players={'k':{**{a:rating for a in ('pace','acceleration','agility','balance','stamina','jumping_reach')},'fitness':100,**ratings}}
    return who.capacity('k')


def keeper_abilities(rating):
    """What a match gives its keeper's plan (reaction, hands, dive speed), all at ``rating``."""
    from unittest.mock import Mock, patch
    from match.physical import Physical
    # Only the ratings matter: the match around them is a stand-in, and the plan is caught.
    who=Mock(line=({'k':0},{'g':0}),physical_states={'k':0,'g':0},clock=0.,role=lambda k:'GK',eff=lambda k,a:rating)
    who.players_after_launch.return_value={'k':0,'g':0}
    class Planned(Exception): pass
    with patch('match.physical.plan_keeper',side_effect=Planned) as plan:
        try: Physical.shadow_execution(who,None,'k',0)
        except Planned: pass
    return {k:plan.call_args.kwargs[k] for k in ('delay','quality','dive_speed')}


def ball_arriving(start,point,after):
    """A ball leaving ``start`` that is at ``point`` ``after`` s later, by the game's own flight."""
    from ball import BallState, forecast_ball
    speed=[(b-a)/after for a,b in zip(start,point)]; speed[2]+=4.905*after
    for _ in range(12):
        there=forecast_ball(BallState(start,tuple(speed)),math.ceil(after*240)).position_at(after)
        speed=[v+(want-got)/after for v,want,got in zip(speed,point,there)]
    return BallState(start,tuple(speed))


def sprint_splits(limits, run_in, marks, connected=False, **body):
    """s from a gate ``run_in`` m ahead of a standing start to each of ``marks`` m past it."""
    from dataclasses import replace
    from unittest.mock import patch
    import physics as pc
    from movement import PhysicalPlayer, PlayerIntent
    times,start,dt=[],None,1/240
    with patch('physics.settings.CONNECTED_LEG_GEOMETRY',connected):
        p=replace(PhysicalPlayer((10.,34.,0.,0.),0.,PlayerIntent((100.,34.),0.,0.,0.)),**body)
        if connected: p=pc.with_gait('k',p,0.)
        for i in range(2400):
            was=p.position[0]
            p=p.advance(i*dt,(i+1)*dt,**limits); now=p.position[0]
            # A beam is broken between ticks, not on one.
            when=lambda gate: (i+(gate-was)/(now-was))*dt
            if start is None and now>=10.+run_in: start=when(10.+run_in)
            while len(times)<len(marks) and now>=10.+run_in+marks[len(times)]: times.append(when(10.+run_in+marks[len(times)])-start)
            if len(times)==len(marks): return times


def standing(height=1.8, facing=0., reach=None, gait=None, style=None):
    """The parts of a body that stands still, in the middle of an action that has one of
    them, ``reach`` ('left_foot', (ahead, right, up)), so far from where it would be."""
    from dataclasses import replace
    from unittest.mock import patch
    from ball import FootControl, LimbSweep
    from body import STYLE
    from movement import PhysicalPlayer, PlayerIntent
    import physics as pc
    player=pc.with_gait('p',PhysicalPlayer((20.,34.,0.,0.),facing,PlayerIntent((20.,34.),facing,0.,0.),height=height),0.)
    player=replace(player,gait=replace(player.gait,style=STYLE,**gait or {}))
    if reach:
        part,by=reach; still=(0.,0.,0.)
        player=replace(player,control=FootControl(LimbSweep(part,still,still,1.,1e3,(by,by)),0.,1.,'hand_save' if part.endswith('hand') else 'foot_control'))
    with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True): return pc.body_zones('p',player,.5)


def trunk_axis(zones):
    """Unit vector up the ribs of a posed body, from the waist to the chest."""
    waist=[z.centre for z in zones if z.zone=='torso'][1]; chest=[z.centre for z in zones if z.zone=='chest']
    up=[sum(c[k] for c in chest)/len(chest)-waist[k] for k in range(3)]
    return [v/math.hypot(*up) for v in up]


def _steady(top, ticks=240):
    rows=_gait_run(top=top,target=(90.,34.),seconds=9.)
    return [r for r in rows if abs(r[1]-top)<1e-3][-ticks:]


def _bone(zones,name,n=0):
    """[lower end, upper end] of a posed body's ``n``th bone of that name."""
    from physics import on_bone
    zone=[z for z in zones if z.zone==name][n]
    return [on_bone(zone,-1.),on_bone(zone,1.)]


def _lowest(zone):
    """How high a part's lowest point is, if it is one that rests on the turf rather than a stud, which sinks in."""
    from body import rests_at
    return min(zone.centre[2]+s*(zone.axis[2] if zone.axis else 0.)-rests_at(zone,s) for s in (-1.,1.))


def _pelvis(row):
    return next(z.centre[2] for z in row[4] if z.zone=='torso')


def _support(row):
    down=sum(getattr(row[2],s).lift is None for s in ('left','right'))
    return ('flight','single','double')[down]


def _thigh(zones,side,height=1.8):
    """[knee, hip joint] of a posed body. A thigh's bar starts further
    in than the joint it swings on, along the line between the two."""
    from body import HIP_JOINT
    tops=[_bone(zones,s+'_thigh')[1] for s in ('left','right')]; knee,top=_bone(zones,side+'_thigh')
    middle=[(p+q)/2 for p,q in zip(*tops)]; out=HIP_JOINT*height/math.dist(top,middle)
    return [knee,tuple(m+out*(t-m) for t,m in zip(top,middle))]


def _knee_flexion(zones,side):
    thigh,shin=_thigh(zones,side),_bone(zones,side+'_shin')
    a=[k-h for k,h in zip(thigh[0],thigh[1])]; b=[x-k for x,k in zip(shin[0],shin[1])]
    return math.degrees(math.acos(max(-1.,min(1.,sum(x*y for x,y in zip(a,b))/math.hypot(*a)/math.hypot(*b)))))

# Which ends of the boot's parts lie at the balls of the big and little toe,
# the tip, the roots of those toes and the heel, in the order _boot gives them.
BALL_IN, BALL_OUT, TIP, TOE_IN, TOE_OUT, HEEL = 0, 2, 4, 5, 7, 11


def _ends(parts):
    """[(centre, radius)] of the two ends of each part of a posed boot."""
    return tuple((end,r) for *ends,r in parts for end in ends)


def _boot(zones,side):
    from physics import on_bone
    return tuple((on_bone(z,s),z.radius) for z in zones if z.zone==side+'_foot' for s in (1.,-1.))


def _boot_pitch(ends):
    heel,ball=ends[HEEL][0],ends[BALL_IN][0]
    return math.degrees(math.atan2(ball[2]-heel[2],math.hypot(ball[0]-heel[0],ball[1]-heel[1])))


def _ankle_angles(zones,side):
    """(dorsiflexion, turn of the boot to the left of the knee's plane) of a posed leg, degrees."""
    from body import pose_boot
    unit=lambda v: [x/math.hypot(*v) for x in v]
    sole=lambda boot: unit([(p+q)/2-h for p,q,h in zip(boot[BALL_IN],boot[BALL_OUT],boot[HEEL])])     # heel to ball
    shin,thigh=_bone(zones,side+'_shin'),_thigh(zones,side); boot=[c for c,_ in _boot(zones,side)]
    flat=sole([c for c,_ in _ends(pose_boot((0.,0.,.1),(1.,0.,0.),0.,0.,0.,1.8,side))]); toes=sole(boot)
    up=unit([b-a for a,b in zip(*shin)]); down=[a-b for a,b in zip(*thigh)]
    # Thigh x shin points along the knee's hinge, to the body's left.
    hinge=(down[2]*up[1]-down[1]*up[2],down[0]*up[2]-down[2]*up[0])
    turn=math.atan2(toes[1],toes[0])-math.atan2(flat[1],flat[0])-math.atan2(-hinge[0],hinge[1])
    return (math.degrees(math.asin(sum(t*u for t,u in zip(toes,up)))-math.asin(flat[2])),
            math.degrees(math.remainder(turn,math.pi)))


def rows(*players):
    from movement.player_row import player_row
    return [player_row(p) for p in players]


def one_player(ask, player):
    """The player that comes of asking the C++ something (rows, numbers, out) about one."""
    from movement.player_row import together
    row,=rows(player)
    return together(lambda many,_,who,out: ask(row,out) and 0,{'k':player})['k']


def knows(player, *others):
    """The player with those in mind: (key, first noticed, last)."""
    from dataclasses import replace
    return replace(player,aware=others)


def sure_of(player, key, time):
    """How surely (0-1) it knows, unseen, where that one is."""
    from ctypes import c_double
    from movement.player_row import number
    from native import library
    return library().movement_sure_of(*rows(player),c_double(number(key)),c_double(time))


def foresees(player, other, sure=0.):
    """The push it gets ready for from another about to collide with it that it is ``sure`` of (0-1; 0: has not noticed), or None."""
    from ctypes import c_double
    from native import library
    push=(c_double*2)()
    return tuple(push) if library().movement_foresees(*rows(player,other),c_double(sure),push) else None


def steps_clear(player, *things):
    """The player with a foot about to land on one of ``things`` ((from, to, radius) on the turf) going clear of it."""
    from ctypes import c_double
    from native import library
    flat=[v for one,other,radius in things for v in (*one,*other,radius)]
    return one_player(lambda row,out: library().movement_steps_clear(row,len(things),(c_double*len(flat))(*flat),out),player)


def swung(was, then, now, time, turned):
    """How far (rad) a body with nothing to hold on to turns as its limbs go from one pose to the next while its trunk turned that far (as physics/contacts.cpp has it)."""
    from ctypes import c_double
    from native import library
    return library().physics_swung(*(v for p,t in ((was,then),(now,time)) for v in (*rows(p),c_double(t))),c_double(turned))
