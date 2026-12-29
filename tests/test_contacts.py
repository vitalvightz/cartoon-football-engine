"""Player against player: pushes, falls, slides, trips."""
import math
import os
import physics
import unittest
from ball import room, thick
from body import FOREARM, UPPER_ARM, arm_joints
from dataclasses import replace
from discipline import arm_challenge
from movement import ARM_PUSH, Reach
from physics import CAUGHT, arm_contacts, body_zones, meeting
from tests.body_helpers import _bone, _boot, _gait_run, _lowest, foresees, knows, one_player, steps_clear, sure_of, swung
from tests.swap import swap
from unittest.mock import patch


class PlayerContactTests(unittest.TestCase):
    """Bodies that press, knock, trip and fall on the live clock."""
    limits=dict(top=8.5,accel=5.5,brake=7.,lateral_accel=6.,turn_rate=7.,side_speed=4.5,back_speed=5.5)

    def player(self, x, y, vx, vy, target, facing=0., mass=76., strength=75, balance=75, **more):
        from movement import PhysicalPlayer, PlayerIntent
        return PhysicalPlayer((x,y,vx,vy),facing,PlayerIntent(target,facing,0.,0.),mass=mass,strength=strength,balance=balance,**more)

    def run_pair(self, a, b, seconds, change=None):
        """[(time, players, pushes on a in N)] of two players on the shared clock,
        with their intentions as ``change`` (tick, players) leaves them."""
        from unittest.mock import patch
        from ball import BallState, BALL_RADIUS
        from physics import advance_tick, last_pushes, with_gait
        ball,players,rows=BallState((80.,10.,BALL_RADIUS)),{'a':a,'b':b},[]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for tick in range(round(seconds*240)):
                if change: players=change(tick,players)
                start=ball.elapsed; before={key:with_gait(key,p,start) for key,p in players.items()}
                ball,players,_=advance_tick(ball,players,limits=self.limits,body_contacts=True)
                # Each as it moved by itself, before anything pushed it.
                alone={key:p.advance(start,ball.elapsed,**self.limits) for key,p in before.items()}
                rows.append((ball.elapsed,players,[(tuple(sum(i[k] for i,*_ in pushes)/(ball.elapsed-start) for k in (0,1)),players[key],alone[key])
                                                   for key,pushes in last_pushes(players).items() if pushes or alone[key].sway]))
        return rows

    def falls(self, rows, key):
        return [t for t,p,_ in rows if p[key].dive is not None][:1]

    def test_nobody_is_lifted_by_one_getting_up_under_him(self):
        # Universal rule: on top of a lying body one is held up no higher than
        # that is thick (.6 m: on its side, shoulders about .5 m broad, limbs
        # between), and what holds him up does not vanish in a tick.
        for v,gap in ((6.1,-.05),(4.6,.05)):
            rows=self.run_pair(self.player(17.,34.+gap,v,0.,(60.,34.+gap)),self.player(20.,34.,0.,0.,(20.,34.)),6.5)
            for key in 'ab':
                dives=[p[key].dive for _,p,_ in rows]
                self.assertLess(max(d.over for d in dives if d),.6,(v,gap,key))
                for was,now in zip(dives,dives[1:]):
                    if was and now and now.launched_at!=was.launched_at: self.assertGreater(now.over,was.over-.03,(v,gap,key))

    def test_contact_matches_measured_shoulder_tackles(self):
        # Seminati et al. (2016): a 50 kg bag at 3.7 m/s gives the tackler
        # 2.4-3.4 kN and 160-180 N s over .095-.111 s.
        from physics import CONTACT_STIFFNESS as k, CONTACT_DAMPING as c, SETTLED_DEPTH as settled
        dt,mass=1/240,50*80/130
        speed,depth,peak,impulse,time=3.74,0.,0.,0.,0.  # s above 100 N, a sensor's threshold
        while True:
            depth+=speed*dt
            if depth<=0: break
            force=max(0.,k*depth+c*speed*min(1.,depth/settled))
            speed-=force/mass*dt; peak=max(peak,force); impulse+=force*dt; time+=dt*(force>100)
        self.assertTrue(2400<peak<3400,peak)
        self.assertTrue(140<impulse<190,impulse)
        self.assertTrue(.085<time<.125,time)

    def test_trunks_bend_rather_than_sink_into_each_other(self):
        # Flesh gives about 3.5 cm on each side; what a hard hit presses past
        # that the trunks give at the waist, and come back when it is over.
        # From 120 starts over one whole stride, how deep from every third: a start
        # alone proves little. (Over 480 others 97.5-99% were straight again.)
        from unittest.mock import patch
        from physics import body_zones
        depths,straight=[],0
        for i in range(120):
            back=3.2*i/120
            rows=self.run_pair(self.player(17.-back,34.,6.5,0.,(60.,34.)),self.player(20.,34.,0.,0.,(20.,34.)),1.8+back/6.5)
            deepest,bent=0.,sum(any(p.bent for p in players.values()) for _,players,_ in rows[::2])
            for t,players,_ in rows[::2] if i%3==0 else ():
                with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                    a,b=([z for z in body_zones(k,p,t) if z.zone in ('chest','torso')] for k,p in players.items())
                deepest=max([deepest,*(thick(x,m[0])+thick(y,m[1])-m[3] for x in a for y in b for m in meeting(x,y))])
            self.assertGreater(bent,3,back)
            if i%3==0: depths.append(deepest)
            left=[math.hypot(*p.bent) for p in rows[-1][1].values() if p.bent is not None]
            straight+=not left; self.assertLess(max(left,default=0.),math.radians(1),back)      # what is left cannot be seen
        self.assertLess(depths[0],.075); self.assertLess(sum(depths)/len(depths),.075,depths)
        self.assertGreaterEqual(straight,.95*120)

    def test_a_stronger_shielder_who_is_set_loses_no_more_ground(self):
        # The same 24 starts for both (one alone sways by tens of cm): it was 17 cm more.
        from unittest.mock import patch
        from tools.checks.shielding import shielded
        root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        def lost(strength):
            # (Whichever test loaded the sandbox first may have left the setting off.)
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True): return [shielded((root,(strength,78),5.,True,seed)) for seed in range(24)]
        pairs=[(b[1]-a[1]) for a,b in zip(lost(50),lost(78)) if a and b]
        self.assertGreater(len(pairs),20); self.assertLess(sum(pairs)/len(pairs),.08)

    def test_a_leg_pushed_aside_is_not_snapped_back_once_its_player_is_up(self):
        from dataclasses import replace
        from unittest.mock import patch
        from physics import body_zones
        t,players,_=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.)),self.player(30.,34.,0.,0.,(30.,34.)),.1)[-1]
        up=players['a']
        def foot(player): return next(z.centre for z in body_zones('a',player,t) if z.zone=='left_foot')
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            moved=math.dist(foot(up),foot(replace(up,aside=(None,None,(0.,.05,.03),None))))
        self.assertGreater(moved,.03); self.assertLess(moved,.09)

    def test_pushes_are_equal_and_opposite(self):
        rows=self.run_pair(self.player(20.,33.6,6.,.8,(80.,33.6),mass=90.),self.player(20.,34.4,6.,-.8,(80.,34.4),mass=65.),.5)
        touching=0
        for _,_,force in rows:
            if len(force)<2 or not any(map(any,(f for f,_,_ in force))): continue
            touching+=1
            for k in (0,1):
                self.assertAlmostEqual(sum(f[k] for f,_,_ in force),0.,delta=1e-6)
                self.assertAlmostEqual(sum(p.mass*(p.state[2+k]-q.state[2+k]) for _,p,q in force),0.,delta=1e-9)
        self.assertGreater(touching,12)     # sustained over many ticks, not one impulse

    def tripped(self, rows, key, other):
        """Whether ``key`` went down over a leg of ``other``'s: one of its own pressed into it deep enough to be stopped,
        less than .2 s before, and it was well off balance, more than when the leg was stopped."""
        fell=next(i for i,(_,p,_) in enumerate(rows) if p[key].dive is not None); last=rows[fell-1][1][key]
        stopped=lambda p: {side for side in ('left','right') if getattr(p.gait,side).caught is not None}
        since=next((i for i in range(fell-1,-1,-1) if not stopped(rows[i][1][key])),fell-1)+1       # the first tick of it
        if not stopped(last): return False
        t,players,_=rows[since]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            mine,theirs=([z for z in body_zones(k,players[k],t) if z.zone.endswith(('_foot','_shin','_thigh'))] for k in (key,other))
        legs=tuple(stopped(players[key]))
        deep=max((thick(x,m[0])+thick(y,m[1])-m[3] for x in mine if x.zone.startswith(legs) for y in theirs for m in meeting(x,y)),default=0.)
        return deep>=CAUGHT and rows[fell][0]-t<.2 and last.imbalance>max(.5,players[key].imbalance)

    def test_a_shoulder_bump_staggers_the_lighter_player_more(self):
        # Where in its stride each is hit sways a single bump, so the two are
        # compared over the stride and from either side. At 26 km/h shoulder to
        # shoulder legs can tangle, so one of the 16 may end in a trip, if a leg
        # was really stopped by the other's and balance went after it. The Python
        # engine had none only by a fault in physics/solid.py that moved bodies
        # the wrong way once a push reached its limit; corrected, it trips here
        # too (docs/superpowers/plans/2026-12-23-cpp-migration.md, phase 6d).
        from body import steady_gait
        heavy=light=0.; trips=0
        for n in range(8):
            gaits=[steady_gait((20.,y),(6.,vy),0.,1.8,phase,0.) for y,vy,phase in ((33.67,1.,n/8),(34.33,-1.,n*3/8%1))]
            for first,second in ((90.,65.),(65.,90.)):
                rows=self.run_pair(self.player(20.,33.67,6.,1.,(80.,33.67),mass=first,gait=gaits[0]),self.player(20.,34.33,6.,-1.,(80.,34.33),mass=second,gait=gaits[1]),.5)
                one,two=(max(p[k].imbalance for _,p,_ in rows) for k in 'ab')
                heavy+=one if first==90. else two; light+=two if first==90. else one
                for key,other in ('ab','ba'):
                    if self.falls(rows,key): trips+=1; self.assertTrue(self.tripped(rows,key,other),(n,first,key))
        self.assertLessEqual(trips,1)
        self.assertLess(heavy,light)

    def test_a_player_knows_who_is_behind_it_by_memory_and_touch(self):
        from movement import Reach
        back,runner=self.player(20.,34.,0.,0.,(20.,34.)),self.player(19.2,34.,3.,0.,(25.,34.))
        self.assertIsNone(foresees(back,runner,sure_of(back,'a',1.)))
        seen=knows(back,('a',0.,.7))
        just,later=(foresees(seen,runner,sure_of(seen,'a',t))[0] for t in (.8,2.))
        self.assertGreater(just,later)                  # it fades
        self.assertGreater(later,0.)
        self.assertEqual(sure_of(seen,'a',4.),0.)
        self.assertEqual(sure_of(knows(back,('a',1.,1.)),'a',1.1),0.)      # no quicker than it reacts
        # Someone it looked at just before moves it less than one it never saw.
        def shifted(player):
            capacity=dict(self.limits,top=2.5,side_speed=2.5,back_speed=2.5)
            return sum(self.run_pair(self.player(x,34.,2.5,0.,(20.4,34.),capacity=capacity),player,1.3)[-1][1]['b'].position[0] for x in (18.,18.1,18.2,18.3))/4
        self.assertLess(shifted(knows(back,('a',-.4,-.3))),shifted(back)-.05)
        # A hand on its back tells it too.
        rows=self.run_pair(self.player(19.,34.,.8,0.,(20.6,34.),arms=(Reach('b',.1),None)),back,.7)
        first=next(t for t,p,_ in rows if any(h and h.held for h in p['a'].hands))
        felt=next(t for t,p,_ in rows if p['b'].aware)
        from physics import body_zones, meeting, thick
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            def gap(t,p):
                arm=[z for z in body_zones('a',p['a'],t) if z.zone in ('left_arm','left_hand')]
                return min(m[3]-thick(own,m[0])-thick(z,m[1]) for own in arm for z in body_zones('b',p['b'],t) for m in meeting(own,z,9.))
            gaps=[(t,gap(t,p)) for t,p,_ in rows if .05<t<=felt]
        # As the arm comes onto it, its fingers about 1 cm ahead of the hand, not before
        # or after: touching, both give way, so a tick before it was as near as that.
        self.assertLess(gaps[-2][1],.012); self.assertGreater(min(g for t,g in gaps if t<felt-.02),.006); self.assertLessEqual(felt,first+1e-9)
        self.assertGreater(sure_of(rows[-1][1]['b'],'a',rows[-1][0]),.9)

    def test_leaning_into_a_push_holds_more_ground(self):
        from movement import BodyPose
        def gave(lean):
            # Over 1.2 s from when they touch, on average from every 3 cm of a whole stride of the
            # one who pushes: met with a foot in the air, it is driven back however it leans.
            total=0.; starts=[20.66+.03*n for n in range(24)]
            for x in starts:
                a=replace(self.player(20.,34.,0.,0.,(20.,34.),math.pi/2),pose=BodyPose(math.pi/2,(.1,lean),(.2,.25),((0.,.55),(0.,-.25)),.12))
                rows=self.run_pair(a,self.player(x,34.,0.,0.,(x-3,34.),math.pi),2.6)
                met=next(i for i,(_,_,forces) in enumerate(rows) if any(forces))
                total+=rows[met][1]['a'].position[0]-rows[met+288][1]['a'].position[0]
            return total/len(starts)
        self.assertGreater(gave(-.2),gave(.3)+.1)

    def test_a_knock_is_answered_once_felt_and_as_fast_as_legs_swing(self):
        def knocked(speed,**more):
            """(when the near foot leaves the turf and lands, s after a sideways
            knock of ``speed`` m/s over .1 s; whether it falls)"""
            def knock(tick,players):
                a=players['a']
                return {**players,'a':a.pushed((((0.,a.mass*speed/24),a.centre,0.),),tick/240,1/240)} if 48<=tick<72 else players
            rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),**more),self.player(60.,10.,0.,0.,(60.,10.)),1.2,knock)
            up=[p['a'].gait.left.lift is not None for t,p,_ in rows if t>=.2] if not self.falls(rows,'a') else []
            off=up.index(True) if True in up else None
            return (off/240,(off+up[off:].index(False))/240,False) if off is not None else (None,None,bool(self.falls(rows,'a')))
        clumsy=dict(height=.4,recovery=.8,agility=.45,balance=.75)
        # B6 of docs/TESTING_STANDARD.md: young adults, not footballers.
        lift,land,_=knocked(1.2,balance=30,strength=30)
        self.assertGreater(lift,.1); self.assertLess(lift,.18)          # young adults: .13 s
        self.assertGreater(land-lift,.22); self.assertLess(land-lift,.34)     # and .27 s sideways
        self.assertGreater(knocked(1.2,reaction=.36)[0],lift+.02)
        slow=knocked(1.2,leap=clumsy); self.assertGreater(slow[1]-slow[0],land-lift+.01)
        # Neither saves it from everything, nor is any knock too much for all.
        self.assertFalse(knocked(1.9,reaction=.2,leap={**clumsy,'agility':.95},balance=95,strength=95)[2])
        self.assertTrue(knocked(1.9,reaction=.34,leap=clumsy,balance=45,strength=45)[2])

    BRACED=dict(lean=.4,low=.12,feet=((0.,.55),(0.,-.25))); UPRIGHT=dict(lean=0.,low=0.,feet=((0.,.12),(0.,-.12)))
    def shielded(self, lean, low, feet, speed=0., starts=((20.7,33.95),(20.76,34.05),(20.84,33.95)), **defender):
        """(Metres a shielder is driven back in 1.4 s, on average over ``starts``, and how often it falls.)"""
        from movement import BodyPose
        ground=falls=0
        for x,y in starts:
            shielder=replace(self.player(20.,34.,0.,0.,(20.,34.),math.pi/2),pose=BodyPose(math.pi/2,(.1,lean),(.2,.25),feet,low))
            rows=self.run_pair(shielder,self.player(x+.3*(speed>0),y,-speed,0.,(x-3.,34.),math.pi,**defender),1.4)
            ground+=(20.-rows[-1][1]['a'].position[0])/len(starts); falls+=bool(self.falls(rows,'a'))
        return ground,falls

    def test_one_who_sees_a_push_coming_from_its_side_sets_low_and_apart_along_it(self):
        from ball import BallState, BALL_RADIUS
        from body import HIP
        from physics import advance_tick, with_gait
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for facing in (math.pi/2,-math.pi/2):
                p=with_gait('a',self.player(20.,34.,0.,0.,(20.,34.),facing),0.); ball=BallState((80.,10.,BALL_RADIUS)); stood=p.lowered
                for _ in range(200):
                    ball,out,_=advance_tick(ball,{'a':replace(p,awaited=(-4.,0.))},limits=self.limits,body_contacts=True); p=out['a']
                feet=[f.anchor[0]-p.position[0] for f in (p.gait.left,p.gait.right)]
                self.assertLess(p.lowered,stood-.05,facing)
                self.assertGreater(abs(feet[0]-feet[1]),.15,facing)     # one foot further out along the push
                self.assertGreater(min(feet),-HIP*p.height,facing)      # neither beyond its leg
                self.assertFalse(p.dive)

    def test_a_foot_about_to_come_down_on_something_lands_clear_of_it(self):
        from body import SIDES, landing_point, _rate, steady_gait
        p=self.player(20.,34.,1.5,0.,(30.,34.),gait=steady_gait((20.,34.),(1.5,0.),0.,1.8,.7,0.))
        side=next(s for s,_ in SIDES if getattr(p.gait,s).lift is not None); foot=getattr(p.gait,side)
        def lands(q): return landing_point(q.gait,side,q.position,q.state[2:],q.facing,q.height,(foot.land-q.gait.phase)/_rate(q.gait,1.5,q.height,side))
        at=lands(p); after=steps_clear(p,(at,at,.06))
        self.assertNotEqual(getattr(after.gait,side).aside,(0.,0.))
        self.assertEqual(steps_clear(p).gait,p.gait)       # nothing there: it steps as it would

    def test_an_overpowered_shielder_gives_ground_on_its_feet(self):
        # (over many starts: now and then the defender slips past, and the one he drove back steps up again)
        # About one in four goes over, so it takes this many to tell that from one in three.
        starts=tuple((x,y) for x in (20.7,20.73,20.76,20.78,20.8,20.82,20.84,20.86) for y in (33.95,34.,34.05))
        (held,_),(given,fell)=self.shielded(**self.BRACED,starts=starts[::3]),self.shielded(**self.UPRIGHT,starts=starts)
        self.assertGreater(given,held+.5)               # walked back
        self.assertLessEqual(fell,len(starts)/3)        # and as a rule not over, though their knees can catch

    def test_a_shielder_gives_more_ground_to_a_heavier_or_faster_opponent(self):
        self.assertGreater(self.shielded(**self.BRACED,mass=95.)[0],self.shielded(**self.BRACED,mass=62.)[0])
        self.assertGreater(self.shielded(**self.UPRIGHT,speed=5.)[1],0)       # run into, it can still go down

    def test_a_swinging_thigh_does_not_sink_through_a_standing_one(self):
        # Run into from behind: near its hip a thigh cannot give way, so it
        # holds as firm as the trunk does.
        from physics import body_zones, thick, meeting
        # (From 40 starts over one whole stride.)
        worst=[]
        for gap in (1.4*i/40 for i in range(40)):
            rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),math.pi),self.player(21.9+gap,34.,-2.,0.,(17.,34.),math.pi),1.4)
            deep=0.
            for t,players,_ in rows[::4]:
                with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                    zones={k:[z for z in body_zones(k,p,t) if z.zone.endswith('_thigh')] for k,p in players.items()}
                deep=max([deep]+[thick(x,m[0])+thick(y,m[1])-m[3] for x in zones['a'] for y in zones['b'] for m in meeting(x,y,math.inf)])
            worst.append(deep)
        self.assertLess(sum(worst)/len(worst),.07,worst)

    def test_wet_players_hold_each_other_a_little_more(self):
        def past(wet):
            # (over several overlaps: whether the one brushed falls moves a single one more than its kit does)
            total=0.
            for x,y in ((x,y) for x in (18.92,18.96,19.,19.04,19.08) for y in (34.36,34.38,34.4,34.42,34.44,34.46)):
                rows=self.run_pair(self.player(x,y,4.,0.,(26.,y),wet=wet),self.player(20.,34.,0.,0.,(20.,34.),math.pi,wet=wet),.6)
                total+=rows[-1][1]['a'].position[0]-rows[-1][1]['b'].position[0]
            return total/30
        dry,soaked=past(0.),past(1.)
        self.assertLess(soaked,dry); self.assertGreater(soaked,.7*dry)
        # Nothing slides when they push straight at each other.
        def push(wet): return self.run_pair(self.player(20.,34.,0.,0.,(23.,34.),wet=wet),self.player(20.6,34.,0.,0.,(17.6,34.),math.pi,wet=wet),.8)[-1][1]['a'].position[0]
        self.assertAlmostEqual(push(0.),push(1.),delta=.05)

    def test_kit_gets_wet_with_work_heat_and_rain_and_dries(self):
        from ball import Atmosphere
        from movement import wetness
        cool=Atmosphere(); hours=[wetness(0.,m/60,1.,cool) for m in (0,5,15,45)]
        self.assertEqual(hours,sorted(hours)); self.assertEqual(hours[0],0.); self.assertLess(hours[-1],.9)
        self.assertAlmostEqual(wetness(wetness(.2,.25,1.,cool),.5,1.,cool),wetness(.2,.75,1.,cool))
        self.assertGreater(wetness(0.,.5,1.,Atmosphere(temperature_c=30.)),hours[2])
        self.assertGreater(hours[-1],wetness(0.,.75,.5,cool))
        self.assertLess(wetness(.7,.25,0.,cool),.7)                 # half-time
        rain=[wetness(0.,.1,.0,Atmosphere(rain=r)) for r in (0.,1.,5.)]
        self.assertEqual(rain,sorted(rain)); self.assertLess(rain[-1],.5)   # 6 min of it
        self.assertEqual(wetness(0.,.5,1.,Atmosphere(rain=20.)),1.)

    def test_bodies_drag_on_each_other_as_they_slide_past(self):
        from unittest.mock import patch
        def round_the_back(grip,x,y):  # the same for skin and cloth
            with swap(physics,SKIN_GRIP=(grip,)*2,CLOTH_GRIP=(grip,)*2):
                rows=self.run_pair(self.player(x,34.+y,1.,0.,(21.6,34.+y/2)),self.player(20.,34.,0.,0.,(20.,34.)),1.4)
            for _,_,forces in rows:
                pushed=[f[0] for f in forces]
                if len(pushed)==2: self.assertLess(math.hypot(*map(sum,zip(*pushed))),1e-6)
            return rows[-1][1]['a'].position[0]-rows[-1][1]['b'].position[0]
        # Which strides they meet in sways a single pass, so it is on average
        # over how squarely they meet, on either side.
        starts=[(x,y) for y in (-.25,-.2,.2,.25) for x in (19.2,19.3)]
        ahead={grip:[round_the_back(grip,*start) for start in starts] for grip in (0.,.5)}
        each='; '.join(f'{start}: slick {a:.2f}, real {b:.2f}' for start,a,b in zip(starts,ahead[0.],ahead[.5]))
        slick,real=(sum(v)/len(v) for v in ahead.values())
        self.assertGreater(slick,real+.2,each)

    def test_the_stronger_player_wins_a_sustained_push(self):
        # They walk into each other, get their feet back and lean in; one that
        # does so harder, or weighs more, gains ground. How the strides happen
        # to meet sways a single contest, so each is held from both ends and
        # from several starts, until they part.
        def gained(one,two,masses):
            total=[]
            for gap,y in ((.58,34.),(.62,34.02),(.6,34.04)):
                for near in (True,False):
                    (a,b),(m,n)=((one,two),masses) if near else ((two,one),masses[::-1])
                    rows=self.run_pair(self.player(20.,34.,0.,0.,(23.,34.),strength=a,mass=m),self.player(20.+gap,y,0.,0.,(17.+gap,y),math.pi,strength=b,mass=n),1.6)
                    self.assertEqual(self.falls(rows,'a' if near else 'b'),[])
                    moved=sum(p.position[0] for p in rows[-1][1].values())/2-20-gap/2
                    total.append(moved if near else -moved)
            return sum(total)/len(total)
        self.assertLess(abs(gained(75,75,(76.,76.))),.12)
        self.assertGreater(gained(99,20,(76.,76.)),.1)
        self.assertGreater(gained(75,75,(90.,65.)),.2)

    def test_feet_push_only_from_where_they_stand(self):
        from body import steady_gait, footing
        gait=steady_gait((20.,34.),(0.,0.),0.,1.8,0.,0.)
        # Upright, a sole reaches a little ahead of the ankle, less behind it.
        self.assertTrue(.1<footing(gait,(1.,0.),(20.,34.),0.,1.8)<.25)
        self.assertLess(footing(gait,(-1.,0.),(20.,34.),0.,1.8),footing(gait,(1.,0.),(20.,34.),0.,1.8))
        # A foot set back meets a push from the front.
        back=replace(gait,left=replace(gait.left,anchor=(gait.left.anchor[0]-.4,gait.left.anchor[1])))
        self.assertGreater(footing(back,(-1.,0.),(20.,34.),0.,1.8),.35)
        air=replace(gait,**{s:replace(getattr(gait,s),lift=0.,land=.5) for s in ('left','right')})
        self.assertEqual(footing(air,(1.,0.),(20.,34.),0.,1.8),0.)

    def test_only_a_collision_seen_coming_is_got_ready_for(self):
        still=self.player(20.,34.,0.,0.,(20.,34.))
        far,near,behind=(self.player(x,34.,v,0.,(20.,34.)) for x,v in ((26.,-4.),(21.2,-4.),(18.8,4.)))
        self.assertIsNone(foresees(still,far,1.))
        self.assertIsNone(foresees(still,behind))
        self.assertLess(foresees(still,near,1.)[0],0.)
        # In view but not noticed yet, it is not known; noticed and in view, it is known for certain.
        self.assertIsNone(foresees(still,near))
        self.assertEqual(foresees(still,near,.5),foresees(still,near,1.))
        passing=self.player(21.2,35.5,-4.,0.,(10.,35.5))
        self.assertIsNone(foresees(still,passing,1.))
        # Half a second off there is time to set the feet; slower reactions leave less of it.
        soon=self.player(22.5,34.,-4.,0.,(20.,34.))
        self.assertLess(foresees(still,soon,1.)[0],0.)
        self.assertIsNone(foresees(replace(still,reaction=.45),soon,1.))

    def test_getting_set_for_a_hit_takes_noticing_first(self):
        tick=1/240; comes=72*tick
        def braced(lead,reaction,seen=()):
            """How long after a runner comes into view, `lead` s from touching it, a player gets set for him, and when they
            touch. Until then he is behind it, but for the ticks in ``seen``."""
            still=replace(self.player(20.,34.,0.,0.,(20.,34.)),reaction=reaction)
            def runner(x): return self.player(x,34.05,-5.,0.,(0.,34.05),math.pi,capacity=dict(self.limits,top=9.))
            def change(n,players): return {**players,'b':runner(35. if n in seen else 5.)} if n<72 else {**players,'b':runner(20.5+5*lead)} if n==72 else players
            rows=self.run_pair(still,runner(5.),.8,change)
            return (next((t-comes for t,p,_ in rows if any(p['a'].awaited) and not p['a'].sway),None),
                    next((t-comes for t,p,_ in rows if p['a'].sway),None))
        for reaction in (.18,.23,.28):
            for lead in (.35,.25,.15,.08):
                with self.subTest(reaction=reaction,lead=lead):
                    set_at,touched=braced(lead,reaction); self.assertIsNotNone(touched)
                    if set_at is None: self.assertLess(touched,reaction+2*tick)
                    else: self.assertGreaterEqual(set_at,reaction-1e-9); self.assertLess(set_at,reaction+2*tick)
        # One it had noticed, lost from view and sees again is no surprise: the wait is not counted twice.
        self.assertLess(braced(.35,.23,range(1,20))[0],2*tick)
        # Nor is one who was before it from the start.
        rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.)),self.player(21.6,34.,-5.,0.,(5.,34.),math.pi),.1)
        self.assertTrue(any(rows[0][1]['a'].awaited))

    def test_an_off_centre_hit_turns_a_player_and_boots_stop_it(self):
        from body import steady_gait
        def turned(across):
            # On average over a whole stride of the one who walks: the arms and
            # legs of any one point of it add a turn of their own.
            peaks=[]
            for step in range(64):
                still,walk=(steady_gait(at,(v,0.),facing,1.8,phase,0.) for at,v,facing,phase in (((20.,34.),0.,math.pi,step%8/8),((18.9,34.+across),1.6,0.,step/64)))
                rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),math.pi,gait=still),self.player(18.9,34.+across,1.6,0.,(20.1,34.+across),grip=.1,gait=walk),1.)
                self.assertEqual(self.falls(rows,'a'),[])
                peaks.append(max((p['a'].spin for _,p,_ in rows),key=abs))
            each[across]=[round(p,2) for p in peaks]
            return sum(peaks)/len(peaks)
        each={}; right,middle,left=(turned(y) for y in (-.2,0.,.2))
        # Hit on one side or the other, it turns one way or the other.
        self.assertGreater(right,.5,each); self.assertLess(left,-.5,each)
        self.assertLess(abs(middle),min(right,-left)/2,each)
        # Its boots stop a turn within a fraction of a second.
        spun=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),spin=5.),self.player(30.,34.,0.,0.,(30.,34.)),.4)
        self.assertGreater(max(p['a'].facing for _,p,_ in spun),math.radians(10))
        self.assertEqual(spun[-1][1]['a'].spin,0.)

    def test_a_player_with_no_grip_loses_ground(self):
        rows=self.run_pair(self.player(20.,34.,0.,0.,(23.,34.)),self.player(20.6,34.,0.,0.,(17.6,34.),math.pi,grip=.3),1.5)
        self.assertGreater(sum(p.position[0] for p in rows[-1][1].values())/2-20.3,.1)

    def test_a_ready_player_sets_a_foot_and_a_balanced_one_is_steadier(self):
        def hit(off=18.73,**more):
            return self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),math.pi/2,**more),self.player(off,34.,1.6,0.,(20.1,34.),grip=.1),.9)
        def stepped(rows):
            return any(None in (p['a'].gait.left.lift,p['a'].gait.right.lift) and p['a'].gait.left.lift!=p['a'].gait.right.lift for _,p,_ in rows if p['a'].sway is None and any(p['a'].awaited))
        self.assertTrue(stepped(hit()))
        self.assertFalse(stepped(hit(reaction=9.)))
        # However the two of them happen to meet.
        self.assertLess(*(sum(max(p['a'].imbalance for _,p,_ in hit(off,balance=b)) for off in (18.7,18.73,18.76,18.85)) for b in (95,40)))

    def reaching(self,push,grip=0.,runs=0.,other=(20.6,0.),target=20.6,seconds=1.4,start=0.,**more):
        both=(Reach('b',push,grip),)*2
        a=self.player(20.6-.6-runs*.7,34.,runs,0.,(20.6 if runs else 20.,34.),arms=both,**more)
        return self.run_pair(a,self.player(other[0],34.,other[1],0.,(target,34.)),seconds)

    def test_hands_push_no_harder_than_arms_and_feet_can(self):
        for strength in (40,95):
            for runs in (0.,2.5):
                rows=self.reaching(1.,runs=runs,strength=strength)
                forces=[h.force for _,p,_ in rows for h in p['a'].hands if h]
                a=rows[0][1]['a']
                self.assertGreater(max(forces),30.)
                self.assertLessEqual(max(forces),1.3*ARM_PUSH*a.bracing*a.mass)
        # A body moving in shoves harder than one standing: how far, .6 s after it touches.
        def moves(runs):
            rows=self.reaching(1.,runs=runs,seconds=1.6)
            touch=next(i for i,(_,p,_) in enumerate(rows) if any(h and h.force for h in p['a'].hands))
            return rows[touch+144][1]['b'].position[0]-20.6
        moved=[moves(runs) for runs in (0.,2.5)]
        self.assertGreater(moved[1],moved[0]+.1)

    def test_a_pushed_arm_does_not_snap_at_the_end_of_its_range(self):
        """Universal: pushed a centimetre further, a runner's hand goes about that much further, also where its shoulder turns no more."""
        from body import arm_joints
        from physics import body_zones
        from unittest.mock import patch
        runner=self.run_pair(self.player(20.,34.,0.,0.,(60.,34.)),self.player(20.,60.,0.,0.,(20.,60.)),1.2)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for t,players,_ in runner[120::12]:
                for ahead in (-.25,-.2,-.15,-.1,-.05,0.):
                    row=[arm_joints(body_zones('a',replace(players['a'],aside=((ahead,.01*i,0.),None,None,None)),t),'left') for i in range(-25,26)]
                    self.assertLess(max(math.dist(p[n],q[n]) for p,q in zip(row,row[1:]) for n in (1,2)),.06,(t,ahead))

    def test_a_held_player_is_slowed_until_let_go(self):
        def went(arms,let_go=None):
            def change(tick,players):
                if tick==120: players={**players,'b':players['b'].target((30.,34.),0.,tick/240,0.)}
                return {k:replace(p,arms=(None,None)) for k,p in players.items()} if tick==let_go else players
            rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),arms=arms),self.player(20.55,34.,0.,0.,(20.55,34.)),1.6,change)
            taken=[e['held_back'] for t,p,_ in rows for e in arm_contacts(p,t,(80.,10.,.1))]
            return rows[-1][1]['b'].position[0]-20.55,max(taken,default=0.)
        (free,_),(held,taken),(released,_)=went((None,None)),went((Reach('b',0.,1.),)*2),went((Reach('b',0.,1.),)*2,120)
        self.assertLess(held,free/2)
        self.assertGreater(taken,.3)
        self.assertGreater(released,free*.8)

    def test_a_weak_grip_tears_loose(self):
        def change(tick,players):
            return {**players,'b':players['b'].target((30.,34.),0.,tick/240,0.)} if tick==120 else players
        for grip,holds in ((.05,False),(1.,True)):
            rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),arms=(Reach('b',0.,grip),)*2),self.player(20.55,34.,0.,0.,(20.55,34.)),1.4,change)
            self.assertTrue(rows[119][1]['a'].hands[0].held)
            # Held to the end, or until the runner has pulled it over.
            end=next((p for _,p,_ in rows if p['a'].dive is not None),rows[-1][1])
            self.assertEqual(any(h and h.held for h in end['a'].hands),holds)

    def test_a_shove_comes_from_a_leg_set_back_and_a_lean(self):
        from movement import Reach
        both=lambda push: (Reach('b',push),Reach('b',push))
        def shove(push=1.,strength=75,walk=0.,gap=.6,fixed=False,**body):
            stands={}; a=self.player(20.,34.,0.,0.,(20.+walk,34.),strength=strength,arms=both(push),**body)
            rows=self.run_pair(a,self.player(20.+gap,34.,0.,0.,(20.+gap,34.)),1.2,(lambda tick,players: {**players,'b':stands.setdefault('b',players['b'])}) if fixed else None)
            pusher=[p['a'] for _,p,_ in rows]
            force=[sum(h.force for h in p.hands if h) for p in pusher]
            back=max(p.position[0]-min(p.gait.left.anchor[0],p.gait.right.anchor[0]) for p in pusher)
            return max(force),back,max(p.gait.lean[0] for p in pusher),max(p['b'].position[0] for _,p,_ in rows)-20.-gap     # how far it drives it (which then steps back up)
        hard,light=shove(),shove(.3)
        # N, 24 young men pushing at elbow height, 233 +- 57 (Halim et al. 2022):
        # B4 of docs/TESTING_STANDARD.md, an average healthy adult's strength. Their
        # handle was fixed, so the body pushed is held where it stands.
        young=shove(strength=30,mass=73.3,height=1.7,fixed=True)[0]
        self.assertTrue(233.<=young<=291.,young)
        self.assertLess(hard[0],10.1*76)        # N, footballers against a fixed bar
        self.assertGreater(hard[1],.35)         # m, a foot well behind it
        # (Its lean is what its foot, .45 m back, gives: about 5 m/s^2 while it lasts.)
        self.assertGreater(math.degrees(hard[2]),12)
        self.assertGreater(hard[3],light[3]+.1)
        # Walking in, the hands meet the body before the chest does the work,
        # and the stronger pusher moves the same opponent further, on average
        # (either can lean its weight in, and neither pushes harder than its feet hold).
        weak,strong=([sum(v)/4 for v in zip(*(shove(strength=s,walk=2.,gap=gap) for gap in (.57,.6,.63,.65)))] for s in (35,95))
        self.assertGreater(weak[0],150.); self.assertGreater(strong[0],weak[0]+30.)
        self.assertGreater(strong[3],weak[3]+.03)

    @patch('physics.settings.CONNECTED_LEG_GEOMETRY',True)
    def test_arms_keep_heads_apart_and_move_like_arms(self):
        def heads(p,t): return [next(z for z in body_zones(k,p[k],t) if z.zone=='head') for k in 'ab']
        before=None
        for time,players,_ in self.reaching(1.,runs=2.5,seconds=.7):
            one,two=heads(players,time)
            self.assertGreater(math.dist(one.centre,two.centre),one.radius+two.radius)
            zones=body_zones('a',players['a'],time)
            joints=[j for side in ('left','right') for j in arm_joints(zones,side)]
            for side in (0,3):
                self.assertAlmostEqual(math.dist(joints[side],joints[side+1]),UPPER_ARM*1.8,places=4)
                self.assertAlmostEqual(math.dist(joints[side+1],joints[side+2]),FOREARM*1.8,places=4)
            if before: self.assertLess(max(math.dist(a,b) for a,b in zip(joints,before))*240,15.)
            before=joints

    def test_the_referee_judges_hands_from_what_they_did(self):
        def foul(**what):
            return arm_challenge(dict(dict(time=1.,player='a',victim='b',pushed_off=0.,held_back=0.,position=(50.,34.,0.),ball_position=(50.,34.,.1)),**what),time_origin=0.,defending_team=1)
        self.assertIsNone(foul(pushed_off=.2,held_back=.1))
        self.assertEqual(foul(held_back=.6)['offence'],'holding')
        self.assertEqual([foul(pushed_off=v)['card'] for v in (1.,3.5,6.)],[None,'yellow','red'])

    def test_tired_players_brace_and_balance_less(self):
        fresh,tired=(replace(self.player(20.,34.,0.,0.,(20.,34.)),freshness=f) for f in (1.,.88))
        self.assertAlmostEqual(tired.bracing/fresh.bracing,.88)
        self.assertAlmostEqual(tired.balance_limit((1.,0.))/fresh.balance_limit((1.,0.)),.88)

    def test_balance_goes_from_old_men_to_the_best_athletes(self):
        # Of what untrained young adults (rated 30) recover: older men's share at the bottom (Wojcik 1999), and an
        # estimate at the top (docs/TESTING_STANDARD.md, "Collisions between players").
        bears=lambda **rated: self.player(20.,34.,0.,0.,(20.,34.),**rated).balance_limit((1.,0.))
        young=bears(balance=30,strength=30)
        for rating,share in ((0,.73),(99,1.35)): self.assertAlmostEqual(bears(balance=rating,strength=rating)/young,share,places=2)
        self.assertGreater(bears(balance=99,strength=30),bears(balance=30,strength=99))
        self.assertGreater(bears(balance=30,strength=99),young)

    def test_a_runner_in_the_air_bears_more_from_where_he_leans(self):
        from body import steady_gait
        gait=next(g for g in (steady_gait((20.,34.),(6.,0.),0.,1.8,n/40,0.) for n in range(40)) if None not in (g.left.lift,g.right.lift))
        def bears(way,*lean): return self.player(20.,34.,6.,0.,(80.,34.),gait=replace(gait,lean=lean)).balance_limit(way)
        ahead=(math.radians(20.),0.)
        self.assertGreater(bears((-1.,0.),*ahead),1.2*bears((-1.,0.),0.,0.))
        # Not against one from behind, nor more from either side.
        for way in ((1.,0.),(0.,1.),(0.,-1.)): self.assertAlmostEqual(bears(way,*ahead),bears(way,0.,0.))

    def test_a_hard_hit_topples_and_a_soft_one_does_not(self):
        for speed,down in ((1.,False),(5.,True)):
            with self.subTest(speed=speed):
                rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.)),self.player(19.4,34.,speed,0.,(25.,34.) if down else (19.6,34.)),.8)
                self.assertEqual(bool(self.falls(rows,'a')),down)

    def test_a_fall_and_getting_up_are_continuous(self):
        from physics import body_zones, on_bone
        from unittest.mock import patch
        rows=self.run_pair(self.player(17.,34.,5.,0.,(60.,34.)),self.player(20.,34.,0.,0.,(20.,34.)),6.5)
        self.assertTrue(self.falls(rows,'a')+self.falls(rows,'b'))
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for key in 'ab':
                before=None; lowest=9.
                for t,players,_ in rows:
                    player=players[key]
                    zones=body_zones(key,player,t)
                    self.assertGreater(min(_lowest(z) for z in zones),-1e-6)
                    # One that lands on the other lies that much higher.
                    held_up=player.dive.over if player.dive else 0.
                    lowest=min(lowest,next(z.centre[2] for z in zones if z.zone=='head')-held_up)
                    down=player.dive is not None
                    if down and before is not None:
                        # No part of a falling body outruns a sprinter's foot; a hand is
                        # taken at the wrist, as it swings on that by itself.
                        at=lambda z: on_bone(z,1.) if z.zone.endswith('_hand') else z.centre
                        self.assertLess(max(math.dist(at(p),at(q)) for p,q in zip(before,zones))*240,20.)
                    before=zones
                if self.falls(rows,key):
                    self.assertLess(lowest,.4)
                    # Up again (they may well run into each other once more).
                    self.assertTrue(any(p[key].dive is None for t,p,_ in rows if t>self.falls(rows,key)[0]))

    def test_a_fallen_player_draws_up_a_hurt_leg_but_no_leg_for_a_hurt_arm(self):
        from physics import lying_leg
        down=replace(self.player(20.,34.,3.,0.,(60.,34.))._fall((1.,0.),0.),theatre=1.)
        late=down.dive.rising_at-.3
        lies={part:[lying_leg(replace(down,hurt=(part,1.,0.)),side,late) for side in ('left','right')]
              for part in ('head','left_arm','right_hand','left_shin','right_foot')}
        self.assertEqual(lies['left_arm'],lies['head']); self.assertEqual(lies['right_hand'],lies['head'])
        self.assertNotEqual(lies['left_shin'][0],lies['head'][0]); self.assertNotEqual(lies['right_foot'][1],lies['head'][1])

    def test_a_player_hurt_while_down_takes_time_to_draw_the_leg_up(self):
        from physics import lying_leg
        down=replace(self.player(20.,34.,3.,0.,(60.,34.))._fall((1.,0.),0.),theatre=1.); hit=down.dive.settled_at+.5
        lies=[lying_leg(down if t<=0 else replace(down,hurt=('left_shin',1.,hit)),'left',hit+t) for t in (n/240 for n in range(-2,200))]
        self.assertLess(max(math.dist(p,q) for p,q in zip(lies,lies[1:]))*240,20.)
        self.assertGreater(max(math.dist(lies[0],p) for p in lies),.1)

    def test_a_fast_fall_rolls_on_and_a_slow_one_does_not(self):
        import math as m
        from physics import body_zones
        from unittest.mock import patch
        def fall(speed,at,theatre=0.):
            """Turns made, sideways and end over end, once its legs are taken; and where it lay down."""
            me=replace(self.player(20.,34.,speed,0.,(20.+20*speed,34.)),theatre=theatre)
            me=replace(me,capacity=dict(self.limits,top=speed,**{k:min(speed,self.limits[k]) for k in ('side_speed','back_speed')}))
            def trip(tick,players): return {**players,'a':players['a']._fall((1.,0.),tick/240)} if tick==at else players
            rows=self.run_pair(me,self.player(60.,10.,0.,0.,(60.,10.)),8.,trip); turned=0.
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                for t,players,_ in rows:
                    p=players['a']; d=p.dive
                    if d and d.landing_at<=t<d.rising_at: turned+=(abs(p.spin)+abs(d.tip_rate))/240; place=p.position
                    if d: self.assertGreater(min(_lowest(z) for z in body_zones('a',p,t)),-1e-6)
            self.assertIsNone(rows[-1][1]['a'].dive)
            return turned/m.tau,place
        falls=[fall(8.5,at) for at in (110,130,150)]
        self.assertLess(fall(3.5,120)[0],.5)
        for turns,_ in falls: self.assertGreater(turns,.75); self.assertLess(turns,5.5)
        # One who makes the most of it adds to that, and no two are the same.
        self.assertGreater(fall(6.,120,1.)[0],fall(6.,120)[0]+.4)
        self.assertEqual(len({(round(turns,2),*(round(c,1) for c in place)) for turns,place in falls}),3)

    def test_a_body_falling_free_turns_against_the_swing_of_its_limbs(self):
        # With nothing to hold on to, trunk and limbs together turn no more than they did.
        me=self.player(20.,34.,6.,0.,(80.,34.)); free=[]
        def trip(tick,players):
            p=players['a']
            if not free and tick>120 and p.gait.left.lift is not None and p.gait.right.lift is not None and p.gait.rise[1]>0:
                free.append(tick); return {**players,'a':p._fall((1.,0.),tick/240)}
            return players
        rows=self.run_pair(me,self.player(60.,10.,0.,0.,(60.,10.)),1.6,trip); limbs=whole=trunk=0.; most=0.
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            down=[(t,p['a']) for t,p,_ in rows if p['a'].dive]; land=down[0][1].dive.landing_at
            for (t,p),(u,q) in zip(down,down[1:]):
                if u>=land: break
                turn=math.remainder(q.facing-p.facing,math.tau)
                limbs-=swung(p,t,q,u,turn); trunk+=turn-(p.spin+q.spin)/480
                most=max(most,abs(limbs)); self.assertLess(abs(trunk+limbs),.02+.05*abs(limbs),u)
        self.assertGreater(most,.03)

    def test_a_body_with_no_foot_down_falls_rather_than_sinking(self):
        # Pushing on over a man it has knocked down, it finds no footing.
        from physics import body_zones
        from body import THIGH, LOWEST_HIPS
        from unittest.mock import patch
        rows=self.run_pair(self.player(20.,34.,0.,0.,(40.,34.),strength=95),self.player(20.5,34.,0.,0.,(0.,34.),math.pi,strength=40),2.)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for t,players,_ in rows[::4]:
                for key,player in players.items():
                    self.assertGreater(min(_lowest(z) for z in body_zones(key,player,t)),-1e-6)
                    # Hips below the knees with nothing under them: it is down.
                    if player.dive is None: self.assertGreater(player.gait.rise[0],-THIGH*player.height)
            for key in 'ab':
                # Nor does it hang low in the air: a foot finds the turf or it falls.
                low=longest=0
                for _,players,_ in rows:
                    p=players[key]
                    low=low+1 if p.dive is None and p.gait.rise[0]<-LOWEST_HIPS*p.height and None not in (p.gait.left.lift,p.gait.right.lift) else 0
                    longest=max(longest,low)
                self.assertLess(longest/240,.25,key)

    def test_a_sprinter_knocked_low_pushes_itself_back_up(self):
        # Clipped, it lands low with both feet at once and pushes off both,
        # rather than running on in a crouch.
        from body import steady_gait
        a=self.player(20.,34.,9.,0.,(120.,34.)); gait=steady_gait(a.position,(9.,0.),0.,a.height,0.,0.)
        right=replace(gait.right,anchor=(20.1,33.9),lift=None,land=0.,yaw=0.,landed=0.)
        a=replace(a,gait=replace(gait,right=right,rise=(-.25,-1.5,1.,-.25)),capacity=dict(self.limits,top=9.))
        rows=self.run_pair(a,self.player(20.,60.,0.,0.,(20.,60.)),1.)
        self.assertFalse(any(players['a'].dive for _,players,_ in rows))
        # (Still at 8.5 m/s, its short contacts take a step more to raise it.)
        self.assertLess(sum(players['a'].gait.rise[0]<-.15 for _,players,_ in rows)/240,.55)
        self.assertGreater(rows[-1][1]['a'].gait.rise[0],-.15)

    def test_a_foot_slides_only_when_asked_for_more_than_the_turf_holds(self):
        # A hard stop from 5 m/s: on turf that holds it no boot moves; on turf
        # that gives, the foot goes ahead of him, he stops later and tips back.
        from ball import BallState, BALL_RADIUS
        from movement import PlayerIntent
        from physics import advance_tick, with_gait
        def stop(grip):
            runner=self.player(40.,34.,5.,0.,(60.,34.),turf=(0.,0),judgement=0.); feet=[]; ran=[]; ball=BallState((90.,5.,BALL_RADIUS))
            players={'a':with_gait('a',runner,0.)}
            for tick in range(290):
                if tick==60:
                    # He trusts the pitch as he found it; here it holds less.
                    x=players['a'].position[0]; uneven=1e-9
                    players={'a':replace(players['a'],active=PlayerIntent((x+.01,34.),0.,tick/240,0.),grip=grip,turf=(uneven,1),judgement=(1-runner.grip/grip)/uneven)}
                    self.assertAlmostEqual(players['a'].trusts,runner.grip,places=6)
                with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                    ball,players,_=advance_tick(ball,players,limits=self.limits,body_contacts=True)
                now=players['a']; ran.append(now); feet+=[foot.slip for foot in (now.gait.left,now.gait.right) if foot.slip]
            return ran,feet
        held,still=stop(.97); gone,slid=stop(.4)
        self.assertFalse(still)
        far=max(slip[3] for slip in slid); quick=max(math.hypot(*slip[1:3]) for slip in slid)
        self.assertGreater(far,.03); self.assertLess(far,1.); self.assertLess(quick,5.)
        self.assertGreater(gone[-1].position[0]-gone[60].position[0],held[-1].position[0]-held[60].position[0])
        self.assertLess(min(p.sway[0] for p in gone if p.sway),-.05)

    def test_turf_is_uneven_by_the_spot_and_alike_from_day_to_day(self):
        from movement import turf_grip
        spots=[turf_grip((x*.9,y*1.1),1.,(.1,3)) for x in range(60) for y in range(40)]
        mean=sum(spots)/len(spots); sd=math.sqrt(sum((s-mean)**2 for s in spots)/len(spots))
        self.assertAlmostEqual(mean,1.,delta=.02); self.assertAlmostEqual(sd,.1,delta=.02)
        self.assertEqual(spots[7],turf_grip((0.,7*1.1),1.,(.1,3)))
        self.assertLess(abs(turf_grip((10.,10.),1.,(.1,3))-turf_grip((10.01,10.),1.,(.1,3))),.02)

    def test_a_runner_whose_legs_are_swept_steps_and_throws_its_arms_out(self):
        # Both legs taken along by a body on the turf: one reaches ahead to
        # land and the other follows, rather than both together, and the arms
        # come out, the one away from a single caught leg furthest.
        import ctypes
        from body import arm_swing, catch_foot, steady_gait
        from movement.player_row import results
        from native import library
        for phase in (.1,.3,.6,.8):
            gait=steady_gait((20.,34.),(8.,0.),0.,1.8,phase,0.)
            for _ in range(6):
                for side in ('left','right'): gait=catch_foot(gait,side,(1.,0.),(20.,34.),(8.,0.),0.,1.8,0.,swept=.01)
            self.assertGreaterEqual(abs(gait.left.land-gait.right.land),.3,phase)
        runner=self.player(20.,34.,8.,0.,(60.,34.)); gait=steady_gait(runner.position,(8.,0.),0.,runner.height,.6,0.)
        def out(gait,sway):
            player=replace(runner,gait=gait,sway=sway,upset_at=-1.)
            for n in range(60): player=results('throw_arms',player,(n,),lambda row,out: library().movement_throw_arms(row,ctypes.c_double(n/240),ctypes.c_double((n+1)/240),out))[0]
            arms=arm_swing(player.gait,runner.height); return arms['left'][3],arms['right'][3]
        little=(.1,0.,0.,0.,0.,0.); swinging=[s for s in ('left','right') if getattr(gait,s).lift is not None][0]
        caught=catch_foot(gait,swinging,(1.,0.),runner.position,(8.,0.),0.,runner.height,0.,swept=.01)
        self.assertGreater(min(out(caught,little)),max(out(gait,little))+math.radians(10))
        near,far=out(caught,little) if swinging=='left' else out(caught,little)[::-1]
        self.assertGreater(far,near)

    def test_a_foot_stopped_in_its_swing_stays_where_it_is(self):
        from body import catch_foot, gait_foot, pelvis_drop, steady_gait
        worst=0.; tried=0
        for speed in (1.5,3.,5.,7.):
            for n in range(24):
                g=steady_gait((20.,34.),(speed,0.),0.,1.8,n/24,0.); pose=(20.,34.),(speed,0.),0.,1.8,0.
                for side in ('left','right'):
                    if getattr(g,side).lift is None: continue
                    for normal,swept in (((-1.,0.),None),((0.,1.),0.),((-1.,0.),0.)):
                        after=catch_foot(g,side,normal,*pose,swept=swept)
                        if after is g: continue
                        a,b=(gait_foot(x,side,*pose,pelvis_drop(x,*pose))[0] for x in (g,after)); tried+=1; worst=max(worst,math.dist(a,b))
        self.assertGreater(tried,100)
        self.assertLess(worst,.02)

    def test_a_fall_starts_from_where_the_legs_are(self):
        # Low on bent legs with its feet turned out, a player who starts to go
        # over has not moved a leg yet.
        from physics import body_zones, with_gait
        from movement import BodyPose
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for low in (.12,.3):
                player,t=with_gait('a',replace(self.player(20.,34.,0.,0.,(20.,34.)),pose=BodyPose(0.,(0.,.2),(.2,.25),low=low)),0.),0.
                for _ in range(120): player,t=player.advance(t,t+1/240,**self.limits),t+1/240
                for out in (0,25,45):
                    feet={side:replace(getattr(player.gait,side),yaw=sign*math.radians(out)) for side,sign in (('left',1),('right',-1))}
                    stands=replace(player,gait=replace(player.gait,**feet))
                    for p,q in zip(*(body_zones('a',one,t) for one in (stands,stands._fall((1.,0.),t)))):
                        self.assertLess(math.dist(p.centre,q.centre),.001,(low,out,p.zone))

    def test_limbs_tangled_in_a_pile_come_free_no_faster_than_limbs_move(self):
        # Trapped feet keep the way they point as they are caught and lift
        # from where the leg has them; a rolling man's hands travel.
        from physics import body_zones
        from unittest.mock import patch
        from movement import BodyPose
        for speed,aside,seconds in ((4.5,-.04,1.3),(6.,.12,1.4)):
            still=replace(self.player(20.,34.,0.,0.,(20.,34.),math.pi/2),pose=BodyPose(math.pi/2,(.1,.35),(.2,.25),((.05,.25),(.05,-.25)),.12))
            runner=self.player(20.62+speed*.7,34.+aside,-speed,0.,(12.,34.+aside),math.pi,mass=76.01)
            runner=replace(runner,capacity=dict(self.limits,accel=5.5,top=speed,side_speed=min(speed,self.limits['side_speed']),back_speed=min(speed,self.limits['back_speed'])))
            rows=self.run_pair(still,runner,seconds)
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                for key in 'ab':
                    was=None
                    for t,players,_ in rows:
                        zones=body_zones(key,players[key],t)
                        if was: self.assertLess(max(math.dist(x.centre,y.centre) for x,y in zip(was,zones))*240,35.,(speed,key,round(t,3)))
                        was=zones

    def test_slides_go_along_the_turf_each_in_its_own_way(self):
        # Seat and folded thigh on the ground and the feet low; the further
        # the ball, the further back the body lies, and either leg leads.
        from ball import BallState, BALL_RADIUS, DEFAULT_SURFACE
        from physics import plan_ground_touch, body_zones, with_gait
        from unittest.mock import patch
        limits=dict(top=8.,accel=5.,brake=7.,turn_rate=math.radians(400),side_speed=4.5,back_speed=6.)
        lies,leads=[],set()
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for away in (1.2,2.,2.8):
                player=with_gait('a',self.player(20.-away,34.,4.5,0.,(20.,34.),0.),0.)
                slider=plan_ground_touch(BallState((20.,34.,BALL_RADIUS)),player,'a',(0.,1.),action='tackle_contact',quality=.75,
                                         delay=.02,limits=limits,time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding')
                dive,command=slider.dive,slider.control
                self.assertIsNotNone(dive)
                self.assertEqual(command.sweep.zone,dive.lead+'_foot')
                lies.append(dive.recline); leads.add(dive.lead)
                met,last=9.,None
                for n in range(int(dive.ready_at*240)):
                    time=(n+1)/240
                    slider=slider.advance(n/240,time,**limits)
                    zones=body_zones('a',slider,time)
                    met=min([met,*(room(z,(20.,34.,BALL_RADIUS)) for z in zones if z.zone==command.sweep.zone and time<command.end_at)])
                    if dive.landing_at<time<dive.ready_at-dive.rising:
                        self.assertLess(min(_lowest(z) for z in zones if z.zone=='torso'),.05)
                        self.assertLess(max(z.centre[2] for z in zones if z.zone.endswith('_foot')),.45)
                    # No part of it jumps, going down, landing or getting up.
                    if last: self.assertLess(max(math.dist(a.centre,b.centre) for a,b in zip(last,zones))*240,16.)
                    last=zones
                self.assertLess(met,BALL_RADIUS+.01)
            # Too slow to slide that far, it stays on its feet.
            slow=with_gait('a',self.player(16.8,34.,3.,0.,(20.,34.),0.),0.)
            self.assertIs(plan_ground_touch(BallState((20.,34.,BALL_RADIUS)),slow,'a',(0.,1.),action='tackle_contact',quality=.75,
                                            delay=.02,limits=limits,time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding'),slow)
            # Part of a stride later the other leg is the one in the air.
            later=with_gait('a',self.player(18.,34.,4.5,0.,(20.,34.),0.),0.)
            leads.add(plan_ground_touch(BallState((20.,34.,BALL_RADIUS)),later,'a',(0.,1.),action='tackle_contact',quality=.75,
                                        delay=.2,limits=limits,time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding').dive.lead)
        self.assertEqual(lies,sorted(lies))
        self.assertGreater(lies[-1],lies[0]+.3)
        self.assertEqual(leads,{'left','right'})

    def slide_into(self, trail, across, drive=0., speed=6.):
        """(opponent fell, neither leg was left to stand on, slider's entry speed)
        of a slide at a ball beside a standing opponent's legs."""
        from ball import BallState, BALL_RADIUS, DEFAULT_SURFACE
        from physics import plan_ground_touch, with_gait
        from unittest.mock import patch
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            slider=with_gait('a',self.player(17.6,34.,speed,0.,(20.3,33.9),0.),0.)
            other=with_gait('b',self.player(20.65,across,0.,0.,(20.65,across),math.pi/2),0.)
            slider=plan_ground_touch(BallState((20.3,33.9,BALL_RADIUS)),slider,'a',(1.,0.),action='tackle_contact',quality=.75,delay=.02,
                                     limits=self.limits,time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding',trail=trail,drive=drive)
        self.assertIsNotNone(slider.dive)
        rows=self.run_pair(slider,other,1.4)
        # (Both swept at once, it is down before either counts as caught.)
        return (any(p['b'].dive for _,p,_ in rows),any(all(f.lift is not None or f.caught is not None for f in legs) and (p['b'].dive or any(f.caught is not None for f in legs))
                    for _,p,_ in rows for legs in [(p['b'].gait.left,p['b'].gait.right)]),
                max(math.hypot(*p['a'].state[2:]) for _,p,_ in rows))

    def test_a_slide_fells_a_player_only_by_taking_both_legs(self):
        # Neither the kind of slide nor a chance decides it: a body through
        # both legs, or through one with the other in the air, leaves nothing to
        # stand on; a brush past one does not.
        for trail in ('fold','along','apart'):
            fell,both,_=self.slide_into(trail,33.9)
            self.assertTrue(both and fell,trail)
            fell,both,_=self.slide_into(trail,34.4)
            self.assertFalse(both or fell,trail)

    def test_a_slide_seen_in_time_is_hopped_and_one_from_behind_is_not(self):
        from ball import BallState, BALL_RADIUS, DEFAULT_SURFACE
        from physics import plan_ground_touch, with_gait, body_zones
        from unittest.mock import patch
        def meet(angle,speed,reaction):
            """(hopped, a leg was caught, fell) of a runner a slide crosses .55 s on."""
            c,s=math.cos(angle),math.sin(angle); mx,my=33.85,34.; back=speed*.55+.75
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                runner=with_gait('b',replace(self.player(30.,34.,7.,0.,(60.,34.)),reaction=reaction,capacity=dict(self.limits,top=7.)),0.)
                slider=with_gait('a',self.player(mx-c*back,my-s*back,speed*c,speed*s,(mx+c,my+s),angle),0.)
                slider=plan_ground_touch(BallState((mx+.25*c,my+.25*s,BALL_RADIUS)),slider,'a',(c,s),action='tackle_contact',quality=.75,delay=.02,
                                         limits=self.limits,time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding')
            self.assertIsNotNone(slider.dive)
            rows=self.run_pair(slider,runner,1.1)
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                for t,p,_ in rows[::4]: self.assertGreater(min(_lowest(z) for z in body_zones('b',p['b'],t)),-1e-6)
            legs=[(p['b'].gait.left,p['b'].gait.right) for _,p,_ in rows]
            return any(p['b'].gait.hop for _,p,_ in rows),any(f.caught is not None for pair in legs for f in pair),bool(self.falls(rows,'b'))
        self.assertEqual(meet(math.pi/2,6.,.2),(True,False,False))
        # Seen too late, there is no push left in the step it is on.
        # Its leg is taken: caught, or it is down at once.
        hopped,caught,fell=meet(math.pi/2,6.,.45)
        self.assertFalse(hopped); self.assertTrue(caught or fell)
        self.assertFalse(meet(math.radians(20),8.,.2)[0])

    def test_a_chest_or_thigh_control_goes_on_beside_somebody(self):
        """Software behaviour: feet are minded, and legs may meet, while the ball is taken on the body."""
        from ball import BodyControl
        for zone in ('chest','left_thigh','right_thigh'):
            a=replace(self.player(20.,34.,2.,0.,(24.,34.)),control=BodyControl(zone,.1,.5,.8,(.1,0.)))
            rows=self.run_pair(a,self.player(20.7,34.1,0.,0.,(20.7,34.1),math.pi),.7)
            self.assertEqual(len(rows),168)

    def test_a_foot_reaching_for_the_ball_as_its_owner_falls(self):
        """Software behaviour: a body is drawn whatever its foot was doing; this once stopped full-body matches."""
        from physics import body_zones, with_gait
        from physics.reach import foot_out_and_back
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            p=with_gait('a',self.player(20.,34.,3.,0.,(60.,34.)),0.)
            p=replace(p,control=foot_out_and_back('a',p,'right_foot',(.2,0.,.1),(.2,0.,.1),0.,.1,8.,'foot_control'))._fall((1.,0.),0.)
            for n in range(1,60):
                p=p.advance((n-1)/240,n/240,**self.limits)
                self.assertTrue(all(math.isfinite(v) for z in body_zones('a',p,n/240) for v in z.centre))

    def test_somebody_it_knows_of_may_be_left_out(self):
        """Software behaviour: a plan plays on with only some of the players; this once stopped full-body matches."""
        a=self.player(20.,34.,2.,0.,(24.,34.)); a=replace(a,active=replace(a.active,yields=True),aware=(('gone',-1.,0.),))
        self.assertEqual(len(self.run_pair(a,self.player(26.,40.,0.,0.,(26.,40.)),.1)),24)

    def test_those_not_out_to_challenge_run_round_each_other(self):
        """Software behaviour: two running straight at each other (11 and 25
        km/h) pass on their feet if both mean to; one out for a challenge
        still goes in."""
        from dataclasses import replace
        def meet(speed, yields):
            half=1.1*speed+1
            one,two=self.player(20.,34.,speed,0.,(24+half,34.)),self.player(20+2*half,34.,-speed,0.,(16.,34.),math.pi)
            return self.run_pair(*(replace(p,active=replace(p.active,yields=yields)) for p in (one,two)),(2*half+2)/speed/1.4)
        for speed in (3.,7.):
            with self.subTest(speed=speed):
                rows=meet(speed,True); a,b=(rows[-1][1][k] for k in 'ab')
                self.assertFalse(self.falls(rows,'a')+self.falls(rows,'b'))
                self.assertGreater(a.position[0],b.position[0])
        self.assertTrue(any(p['a'].sway is not None for _,p,_ in meet(3.,False)))

    def test_a_slide_seen_early_enough_is_stepped_out_of_the_way_of(self):
        from ball import BallState, BALL_RADIUS, DEFAULT_SURFACE
        from physics import plan_ground_touch, with_gait
        from unittest.mock import patch
        def meet(speed,arrives,late,reaction,**mind):
            """(what it meant to change, its legs, fell, where it got to) of a
            player at ``speed`` a slide crosses ``late`` m short of."""
            angle=math.radians(130); c,s=math.cos(angle),math.sin(angle); mx,my=30+speed*arrives-late,34.; back=6*arrives+.75
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                there=(30+speed*10,34.) if speed else (30.,34.)
                one=replace(self.player(30.,34.,speed,0.,there,0.),reaction=reaction,**mind)
                if speed: one=replace(one,active=replace(one.active,arrival=(speed,0.),expected_at=10.))
                one=with_gait('b',one,0.)
                slider=with_gait('a',self.player(mx-c*back,my-s*back,6*c,6*s,(mx+c,my+s),angle),0.)
                slider=plan_ground_touch(BallState((mx+.25*c,my+.25*s,BALL_RADIUS)),slider,'a',(c,s),action='tackle_contact',quality=.75,delay=.02,
                                         limits=self.limits,time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding')
            rows=self.run_pair(slider,one,1.2); bodies=[p['b'] for _,p,_ in rows]
            meant=next((q.swerve[0] for q in bodies if q.swerve),None)
            caught=any(f.caught is not None for q in bodies for f in (q.gait.left,q.gait.right))
            return meant and meant.arrival,caught,bool(self.falls(rows,'b')),bodies[-1].position
        # Standing, it steps aside; seen too late, it is caught where it stands.
        # (Shifting its weight and swinging a leg out takes it about half a second.)
        meant,caught,fell,(x,y)=meet(0.,.9,0.,.2)
        self.assertIsNotNone(meant); self.assertEqual((caught,fell),(False,False)); self.assertGreater(math.dist((x,y),(30.,34.)),.4)
        meant,caught,_,_=meet(0.,.55,0.,.35)
        self.assertIsNone(meant); self.assertTrue(caught)
        # Walking, it holds back and lets the slide go by in front.
        # (Its next foot has to land before it slows at all.)
        _,caught,fell,(x,_)=meet(1.5,1.,-.3,.2)
        self.assertEqual((caught,fell),(False,False)); self.assertLess(x,31.8)
        # The same slide: the timid one means to get out of its way (whether or
        # not its legs still can), the bravest rides it.
        meant,_,_,_=meet(0.,.7,.05,.2,bravery=0.)
        self.assertIsNotNone(meant)
        meant,caught,_,_=meet(0.,.7,.05,.2,bravery=1.)
        self.assertIsNone(meant); self.assertTrue(caught)

    def slide_alone(self, ball, speed=5., still=None, secs=2.4, **how):
        """The planned slider of a slide at ``ball`` and the clock's
        (time, slider, ball) of it."""
        import physics as pc
        from ball import DEFAULT_SURFACE
        with unittest.mock.patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            slider=pc.with_gait('a',self.player(20.,34.,speed,0.,still or (60.,34.),0.),0.)
            slider=pc.plan_ground_touch(ball,slider,'a',(1.,0.),action='tackle_contact',quality=.75,delay=.02,limits=self.limits,
                                        time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding',**how)
            players,rows,struck,used={'a':slider},[],{},{}
            while slider.dive and ball.elapsed<secs:
                struck=pc.still_struck(ball,players,struck,ball.elapsed,self.limits)
                ball,players,events=pc.advance_tick(ball,players,limits=self.limits,body_contacts=True,exclude_zones=struck)
                for event in events:
                    if event['kind']=='player_contact':
                        ball=pc.resolve_contact(ball,pc.consume_deliberate(event,players,used),'mid_mass',DEFAULT_SURFACE); struck['a',event['zone']]=ball.elapsed
                rows.append((ball.elapsed,pc.body_zones('a',players['a'],ball.elapsed),players['a'],ball))
        return slider,rows

    def test_a_hook_slide_comes_up_with_a_ball_that_ran_with_it(self):
        from ball import BallState, BALL_RADIUS
        ends={}
        for keep in (True,False):
            slider,rows=self.slide_alone(BallState((21.2,33.5,BALL_RADIUS),(4.5,0.,0.)),keep=keep)
            self.assertIsNotNone(slider.dive)
            rising=next(r for r in rows if r[0]>=slider.dive.ready_at-slider.dive.rising)
            ends[keep]=math.dist(rising[3].position[:2],rising[2].position)
            for (_,was,_,_),(at,now,_,_) in zip(rows,rows[1:]):
                self.assertLess(max(math.dist(a.centre,b.centre) for a,b in zip(was,now))*240,30,at)
        self.assertLess(ends[True],1.83)        # a step away; played on, it is gone
        self.assertGreater(ends[False],3.)

    def test_a_hook_is_not_forced(self):
        from ball import BallState, BALL_RADIUS
        # A ball it cannot get a foot in front of is played as any slide would.
        slider,_=self.slide_alone(BallState((22.,34.,BALL_RADIUS)),keep=True,secs=0.)
        self.assertTrue(slider.dive is None or not slider.dive.turn)

    def test_toes_and_height_of_a_slide_are_the_players_own(self):
        from ball import BallState, BALL_RADIUS
        def slide(**how):
            slider,rows=self.slide_alone(BallState((22.8,34.,BALL_RADIUS)),speed=6.,still=(22.8,34.),secs=1.,**how)
            lead=slider.dive.lead
            clear=sum(min(_lowest(z) for z in zones)>.03 for at,zones,_,_ in rows if at<slider.dive.landing_at)/240
            lying=next(zones for at,zones,_,_ in rows if at>slider.dive.landing_at+.2)
            foot=[c for c,_ in _boot(lying,lead)]; shin=_bone(lying,lead+'_shin')
            leg=max(((a,b) for a in shin for b in shin),key=lambda p: math.dist(*p)); leg=leg if leg[0][0]<leg[1][0] else leg[::-1]
            boot=max(((a,b) for a in foot for b in foot),key=lambda p: math.dist(*p)); boot=boot if boot[0][2]<boot[1][2] else boot[::-1]
            u,v=(tuple((b-a)/math.dist(*p) for a,b in zip(*p)) for p in (leg,boot))
            return clear,math.degrees(math.acos(min(1.,abs(sum(a*b for a,b in zip(u,v))))))
        clean,rash=slide(),slide(leap=1.5,studs=1.)
        self.assertGreater(rash[0],clean[0]+.15)        # s off the floor
        self.assertGreater(rash[1],clean[1]+25)         # deg, boot to shin

    def test_a_lunge_adds_only_what_the_leg_can_push(self):
        slow,fast=(self.slide_into('fold',34.6,1.,v)[2]-v for v in (4.5,6.5))
        self.assertGreater(slow,fast)
        self.assertGreater(fast,.1)
        self.assertLess(slow,1.2)

    def test_a_runner_left_alone_does_not_fall(self):
        # A curve carries the hips low and the feet wide: that is no fall.
        from movement import PhysicalPlayer
        from unittest.mock import patch
        went,on=PhysicalPlayer.advance,[]
        with patch.object(PhysicalPlayer,'advance',lambda *asked,**limits: (on.append(went(*asked,**limits)),on[-1])[1]):
            for target in ((40.,60.),(40.,45.)): _gait_run(turn=(2.,target),seconds=5.2)
        self.assertGreater(len(on),2400); self.assertTrue(all(player.dive is None for player in on))

    def test_a_leg_stepped_across_a_runner_moves_without_jumps(self):
        # A late hazard step meets the runner's legs: feet are stopped, not
        # moved, and near standstill they still go where they were going.
        from physics import body_zones
        from movement import BodyPose
        from body import steady_gait
        from unittest.mock import patch
        for speed in (2.,6.):
            still=replace(self.player(20.,34.,0.,0.,(20.,34.1),math.pi/2),pose=BodyPose(math.pi/2,(0.,0.),(.2,.25),((.55,.05),None),.15))
            start=(20.2+speed*.75,34.55)
            runner=self.player(*start,-speed,0.,(5.,34.55),math.pi,gait=steady_gait(start,(-speed,0.),math.pi,1.8,.2,0.))
            rows=self.run_pair(still,runner,1.2)
            before={}
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                for t,players,_ in rows:
                    for key,player in players.items():
                        zones=body_zones(key,player,t)
                        for side in ('left','right'):
                            foot=[z.centre for z in zones if z.zone==side+'_foot'][0]
                            if (key,side) in before: self.assertLess(math.dist(foot,before[key,side]),.13,(speed,t,key,side))
                            before[key,side]=foot

    def test_the_referee_judges_stepping_across(self):
        from discipline import physical_challenge
        def judged(**what):
            return physical_challenge(dict(dict(kind='challenge_contact',time=1.,player='b',victim='a',zone='body',technique='shoulder',relative_speed=2.,closing_speed=1.,
                position=(20.,34.),normal=(1.,0.,0.),swing_start=.9,moved_in=True,lateral=1.),**what),(),time_origin=0.,defending_team=0)
        # Between an opponent and a ball in playing distance it may stand; far
        # from it, moving into their way is an offence.
        self.assertIsNone(judged(ball_position=(20.8,34.)))
        self.assertEqual(judged(ball_position=(35.,34.))['offence'],'impeding')

    def test_a_stopped_foot_takes_the_support_with_it(self):
        from body import steady_gait, catch_foot, gait_foot, pelvis_drop
        def snagged(speed,**more):
            gait=steady_gait((20.,34.),(speed,0.),0.,1.8,.7,0.)  # left in mid-swing
            def snag(tick,players):
                return players if tick else {**players,'a':players['a'].pushed((),0.,1/240,(('left',(-1.,0.),None),))}
            rows=self.run_pair(self.player(20.,34.,speed,0.,(80.,34.),gait=gait,**more),self.player(60.,10.,0.,0.,(60.,10.)),.6,snag)
            return 1. if self.falls(rows,'a') else max(p['a'].imbalance for _,p,_ in rows)
        walk,sprint=snagged(1.4),snagged(8.5)
        # A walker brings the foot on and lands it nearly under the body; a
        # sprinter is thrown much further off, and one poor all round falls.
        self.assertLess(walk,.4); self.assertGreater(sprint,2*walk)
        unsteady=snagged(8.5,strength=20,balance=20)
        self.assertGreater(unsteady,sprint)
        # Slow to notice and to bring its legs through as well, it goes down.
        self.assertEqual(snagged(8.5,strength=20,balance=20,reaction=.34,leap=dict(height=.4,recovery=.8,agility=.2,balance=.2)),1.)
        pose=(20.,34.),(7.,0.),0.,1.8
        gait=steady_gait(*pose,.7,1.)
        self.assertIsNotNone(gait.left.lift)
        caught=catch_foot(gait,'left',(-1.,0.),*pose,1.)
        self.assertIsNotNone(caught.left.caught)
        # Its ankle stops where it was, without a jump.
        was,now=(gait_foot(g,'left',*pose,1.,pelvis_drop(g,*pose,1.))[0] for g in (gait,caught))
        self.assertLess(math.dist(was,now),.01)
        # A foot swinging away from the obstacle is not stopped.
        self.assertIs(catch_foot(gait,'left',(1.,0.),*pose,1.),gait)


class SolidTests(unittest.TestCase):
    """No body goes through another, a goalpost or itself (native/physics/solid.cpp)."""
    def meet(self, speed, up=None, seconds=1.1, gap=2.6, **heavy):
        from movement import Jump
        t=PlayerContactTests(); half=gap/2
        fast=dict(t.limits,top=max(8.5,speed))
        a,b=(replace(t.player(30+s*half,30.,-s*speed,0.,(30-s*40,30.),math.pi if s>0 else 0.,**(heavy if s<0 else {})),capacity=fast) for s in (-1,1))
        if up is not None: a,b=(replace(p,jump=Jump(up,2.8,.25,(0.,0.))) for p in (a,b))
        return t.run_pair(a,b,seconds)

    def depth(self, players, time, parts=('torso','chest')):
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            a,b=([z for z in body_zones(k,players[k],time) if parts is None or z.zone in parts] for k in 'ab')
        return max((thick(x,m[0])+thick(y,m[1])-m[3] for x in a for y in b for m in meeting(x,y)),default=0.)

    def test_no_trunk_goes_through_another_on_the_ground_or_in_the_air(self):
        from physics.constants import FLESH
        gives=0.
        for speed,up,gap,more in ((8.,None,2.6,{}),(6.,.5,7.8,{}),(8.,.5,10.3,{}),(6.,.5,7.8,dict(mass=95.))):
            rows=self.meet(speed,up,gap=gap,seconds=1.3,**more); deepest=0.
            for t,p,_ in rows:
                # (Once one is down, the other may step or hop over it.)
                if p['a'].dive is None and p['b'].dive is None: self.assertLess(p['a'].position[0],p['b'].position[0],(speed,up,t))
                deepest=max(deepest,self.depth(p,t))
            self.assertLess(deepest,2*FLESH['chest']+.005,(speed,up))
            gives=max(gives,deepest)
        self.assertGreater(gives,.02)      # flesh still does

    def test_a_head_on_crash_keeps_momentum_and_makes_no_energy(self):
        rows=self.meet(6.,.5,gap=7.8,mass=90.); hit=0
        for _,_,force in rows:
            if len(force)<2: continue
            self.assertAlmostEqual(sum(f[0] for f,_,_ in force),0.,delta=1e-6); hit+=any(f[0] for f,_,_ in force)
            def energy(p): return p.mass/2*(math.hypot(*p.state[2:])**2+p.turn_inertia*(p.spin if p.dive is None else p.dive.turning)**2)
            self.assertLess(sum(energy(after)-energy(was) for _,after,was in force),30.)
        self.assertGreater(hit,3)

    def test_no_body_is_moved_further_in_a_tick_than_it_was_going(self):
        rows=self.meet(8.); fastest=16.+6.       # both at 8 m/s, and what a push itself may give
        for (_,p,_),(_,q,_) in zip(rows,rows[1:]):
            for k in 'ab': self.assertLess(math.dist(p[k].position,q[k].position)*240,fastest)

    def test_a_goalpost_stops_a_runner(self):
        from ball import POST_RADIUS
        from ball import MovingContact
        t=PlayerContactTests(); post=MovingContact('post',(105+POST_RADIUS,34+3.66+POST_RADIUS,1.25),(0.,0.,0.),POST_RADIUS,axis=(0.,0.,1.25))
        rows=t.run_pair(t.player(102.6,post.centre[1]+.1,6.,0.,(140.,post.centre[1]+.1)),t.player(60.,10.,0.,0.,(60.,10.)),.9)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for tm,p,_ in rows[::2]:
                trunk=[z for z in body_zones('a',p['a'],tm) if z.zone in ('torso','chest','head')]
                self.assertLess(max((thick(z,m[0])+POST_RADIUS-m[3] for z in trunk for m in meeting(z,post)),default=0.),.045,tm)

    def test_a_second_knock_does_not_snap_a_nursed_leg_straight(self):
        from ctypes import c_double
        from native import library
        t=PlayerContactTests(); down=replace(t.player(20.,34.,3.,0.,(60.,34.))._fall((1.,0.),0.),theatre=1.); hit=down.dive.settled_at
        held=replace(down,hurt=('left_shin',.6,hit)); chest=35
        def feels(p): return one_player(lambda row,out: library().physics_feel(row,c_double(hit+.4),chest,c_double(50.),out),p).hurt
        self.assertEqual(feels(held),held.hurt); self.assertEqual(feels(down)[0],'chest')


class ZeroTickTests(unittest.TestCase):
    def test_a_touch_at_the_start_of_a_tick_takes_no_time(self):
        # The ball met a body as the tick began: every player advances by 0 s.
        import physics as pc
        from movement import PhysicalPlayer
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',PhysicalPlayer.stationary(0,0,20/105,0.,1.8).target((40.,34.),0.,0.),0.)
            same=player.advance(.1,.1,top=8.,accel=4.,brake=5.)
        self.assertEqual((same.state,same.gait),(player.state,player.gait))
