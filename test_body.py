import math
import unittest
import unittest.mock
from dataclasses import replace
from unittest.mock import patch
from body import solve_limb, arm_joints, UPPER_ARM, FOREARM
from discipline import arm_challenge
from movement import Reach, ARM_PUSH
from physics_clock import arm_contacts, body_zones, meeting
from ball import room, thick

class BodyGeometryTests(unittest.TestCase):
    def test_lengths_and_reach(self):
        root=(0.,0.,1.)
        for x in range(-10,11):
            for z in range(-10,11):
                knee,ankle=solve_limb(root,(x/10,0.,z/10),(1.,0.,0.),.5,.4,max_bend=2.4)
                self.assertAlmostEqual(math.dist(root,knee),.5)
                self.assertAlmostEqual(math.dist(knee,ankle),.4)
                self.assertLessEqual(math.dist(root,ankle),.9+1e-12)
                self.assertGreaterEqual(math.dist(root,ankle),math.sqrt(.41+.4*math.cos(2.4))-1e-12)

    def test_reachable_target(self):
        target=(.2,.1,.3)
        _,end=solve_limb((0.,0.,1.),target,(1.,0.,0.),.5,.4)
        self.assertLess(math.dist(end,target),1e-12)

    def test_bend_direction(self):
        knee,_=solve_limb((0.,0.,1.),(0.,0.,.3),(1.,0.,0.),.5,.4)
        self.assertGreater(knee[0],0)

    def test_folded_equal_segments(self):
        knee,end=solve_limb((0.,0.,0.),(0.,0.,0.),(1.,0.,0.),.5,.5)
        self.assertAlmostEqual(math.dist(knee,end),.5)

    def test_invalid_lengths(self):
        with self.assertRaises(ValueError):
            solve_limb((0,0,0),(0,0,0),(1,0,0),0,.5)

    def test_connected_collision_geometry(self):
        from ball import standing_contact_zones
        from dataclasses import replace
        from body import connected_leg
        neutral=standing_contact_zones('p',(0.,0.,0.),(0.,0.,0.),0.)
        moved=tuple(replace(z,centre=(z.centre[0]+.2,z.centre[1],z.centre[2]+.2)) if z.zone=='left_foot' else z for z in neutral)
        posed=connected_leg(moved,neutral,'left',(1.,0.))
        # The two layout foot spheres become the boot's parts.
        from body import boot_parts
        self.assertEqual(len(posed),len(neutral)-2+len(boot_parts(1.8,'left')))
        self.assertTrue(all(z.axis for z in posed if z.zone=='left_foot'))
        baseline=connected_leg(neutral,neutral,'left',(1.,0.))
        tiny=tuple(replace(z,centre=(z.centre[0]+1e-7,*z.centre[1:])) if z.zone=='left_foot' else z for z in neutral)
        self.assertLess(max(math.dist(a.centre,b.centre) for a,b in zip(baseline,connected_leg(tiny,neutral,'left',(1.,0.)))),1e-5)
        others=[z for z in posed if z.zone!='left_foot']
        for a,b in zip(others,[z for z in neutral if z.zone!='left_foot']):
            if a.zone in ('left_shin','left_thigh'):
                self.assertNotEqual(a.centre,b.centre)
            else:
                self.assertEqual(a,b)

    def test_stature_scaled_leg_proportions(self):
        from ball import standing_contact_zones
        from body import connected_leg
        from dataclasses import replace
        for height in (1.55,1.8,2.0):
            neutral=standing_contact_zones('p',(0.,0.,0.),(0.,0.,0.),0.,height=height)
            moved=tuple(replace(z,centre=(z.centre[0]+.1,z.centre[1],z.centre[2]+.2)) if z.zone=='left_foot' else z for z in neutral)
            posed=connected_leg(moved,neutral,'left',(1.,0.))
            for zone,ratio,spacing in [('left_thigh',.245,.43),('left_shin',.246,.43)]:
                a,b=[z.centre for z in posed if z.zone==zone]
                self.assertAlmostEqual(math.dist(a,b),height*ratio*spacing)

    def test_upper_body_reference_lengths(self):
        from body import segment_lengths
        for height in (1.55, 1.8, 2.0):
            lengths = segment_lengths(height)
            # Drillis and Contini via Winter (2009) Fig. 4.1: landmark differences.
            for name, ratio in (('upper_arm', .818-.630), ('forearm', .630-.485), ('trunk', .818-.530)):
                self.assertAlmostEqual(lengths[name], height * ratio)
            elbow, wrist = solve_limb((0,0,0), (.1,0,-.3), (0,1,0),
                                      lengths['upper_arm'], lengths['forearm'])
            self.assertAlmostEqual(math.dist((0,0,0), elbow), lengths['upper_arm'])
            self.assertAlmostEqual(math.dist(elbow, wrist), lengths['forearm'])
        with self.assertRaises(ValueError):
            segment_lengths(0)

    def test_connected_arms(self):
        from ball import standing_contact_zones
        from body import connected_arms, trunk_axis, UPPER_ARM, FOREARM, SHOULDER, ARM_SPHERE, LAYOUT_SHOULDER, SHOULDER_JOINT
        from dataclasses import replace
        for height in (1.55,1.8,2.):
            neutral=standing_contact_zones('p',(0.,0.,0.),(0.,0.,0.),0.,height=height)
            top=[z.centre for z in neutral if z.zone=='left_arm'][0]
            joint=tuple(c+(SHOULDER-ARM_SPHERE)*height*u+(LAYOUT_SHOULDER-SHOULDER_JOINT)*height*i for c,u,i in zip(top,trunk_axis(neutral),(0.,-1.,0.)))
            for offset in (0.,.000001,.15,.4,1.):
                moved=tuple(replace(z,centre=(z.centre[0]+offset,*z.centre[1:])) if z.zone=='left_hand' else z for z in neutral)
                posed=connected_arms(moved,(1.,0.,0.))
                self.assertEqual([(z.zone,z.radius) for z in posed],[(z.zone,z.radius) for z in neutral])
                collider,mid,lower=[z.centre for z in posed if z.zone=='left_arm']
                # The shoulder collider stays put; the joint is above it, and nearer the midline.
                self.assertEqual(collider,top)
                shoulder=joint
                wrist=next(z.centre for z in posed if z.zone=='left_hand')
                elbow=tuple(2*b-a for a,b in zip(shoulder,mid))
                self.assertAlmostEqual(math.dist(shoulder,elbow),height*UPPER_ARM)
                self.assertAlmostEqual(math.dist(elbow,wrist),height*FOREARM)
                self.assertLess(math.dist(lower,tuple((a+b)/2 for a,b in zip(elbow,wrist))),1e-12)
                if offset==0: baseline=posed
                if offset==.000001:
                    self.assertLess(max(math.dist(a.centre,b.centre) for a,b in zip(baseline,posed)),.0001)

    def test_arm_integration_flag(self):
        from unittest.mock import patch
        from movement import PhysicalPlayer
        from physics_clock import body_zones
        player=PhysicalPlayer.stationary(0,0,10/105,0)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',False):
            legacy=body_zones('p',player,0.)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            connected=body_zones('p',player,0.)
        from body import BOOT_SOLE
        arms=lambda zones:[z for z in zones if z.zone.endswith('_arm')]
        self.assertTrue(any(a.centre!=b.centre for a,b in zip(arms(legacy),arms(connected))))
        # Standing in boots lifts the body by the sole; it stays over its feet.
        crown=max(z.centre[2]+z.axis[2]+z.radius for z in connected if z.zone=='head')
        self.assertAlmostEqual(crown,1.8+BOOT_SOLE,delta=.002)
        for z in connected:
            if z.zone in ('head','neck','torso','chest'): self.assertAlmostEqual(math.dist(z.centre[:2],player.position),0.)

    def test_foot_rotation_preserves_geometry(self):
        from ball import standing_contact_zones
        from body import connected_leg, boot_parts
        from dataclasses import replace
        neutral=standing_contact_zones('p',(0.,0.,0.),(0.,0.,0.),0.)
        for x in (-.6,-.3,0.,.3,.6):
            moved=tuple(replace(z,centre=(z.centre[0]+x,z.centre[1],z.centre[2]+.3)) if z.zone=='left_foot' else z for z in neutral)
            posed=connected_leg(moved,neutral,'left',(1.,0.))
            rest=[(end,toe) for *ends,_,toe,_ in boot_parts(1.8,'left') for end in ends]
            b=[c for c,_ in _boot(posed,'left')]
            # The boot is rigid, and the toes bend as one piece.
            for i in range(len(b)):
                for j in range(i):
                    if rest[i][1]==rest[j][1]:
                        self.assertAlmostEqual(math.dist(rest[i][0],rest[j][0]),math.dist(b[i],b[j]))

    def test_foot_clearance_at_workspace_edges(self):
        from ball import standing_contact_zones
        from body import connected_leg
        from dataclasses import replace
        for height in (1.55, 1.8, 2.0):
            for heading in (0., .77, 2.4):
                neutral = standing_contact_zones('p', (0., 0., 0.), (0., 0., 0.),
                                                 heading, height=height)
                forward = math.cos(heading), math.sin(heading)
                for x in (-1., -.2, 0., .2, 1.):
                    for y in (-.6, 0., .6):
                        for z in (-.2, 0., .1, .7):
                            desired = tuple(
                                replace(zone, centre=tuple(a+b for a,b in zip(zone.centre,(x,y,z))))
                                if zone.zone == 'left_foot' else zone
                                for zone in neutral)
                            posed = connected_leg(desired, neutral, 'left', forward)
                            for zone in posed:
                                if zone.zone.startswith('left_') and zone.zone.endswith(('foot','shin','thigh')):
                                    self.assertGreaterEqual(_lowest(zone), -1e-12)

    def test_coupled_trunk_lean_limits(self):
        from body import bounded_lean
        for forward in (-1., 1.):
            for sideways in (-1., 1.):
                x,y = bounded_lean((forward,sideways))
                self.assertAlmostEqual(math.hypot(
                    x/math.radians(45 if forward > 0 else 20), y/math.radians(25)), 1.)
        self.assertEqual(bounded_lean((.1,.1)), (.1,.1))

    def test_hip_limits_keep_connected_segments(self):
        from body import HIP_ABDUCTION, HIP_FLEXION, hip_angles, solve_leg
        hip = (0.,0.,.86)
        for side in ('left','right'):
            for z in (-.1,.07,.45,.75,1.):
                for x in (-1.,-.3,0.,.3,1.):
                    for y in (-1.,-.3,0.,.3,1.):
                        knee,ankle=solve_leg(hip,(x,y,z),.07,.42,.45,(1.,0.),side)
                        flex,abduction=hip_angles(hip,knee,(1.,0.),side)
                        self.assertTrue(HIP_FLEXION[0]<=flex<=HIP_FLEXION[1])
                        self.assertTrue(HIP_ABDUCTION[0]<=abduction<=HIP_ABDUCTION[1])
                        self.assertAlmostEqual(math.dist(hip,knee),.42)
                        self.assertAlmostEqual(math.dist(knee,ankle),.45)
                        self.assertGreaterEqual(ankle[2]+1e-12,.07)

    def test_a_thigh_at_its_limit_turns_the_knee_before_it_gives_up_the_foot(self):
        # A foot trapped under a falling body as the body goes over it.
        from body import HIP_ABDUCTION, HIP_FLEXION, hip_angles, solve_leg
        hip=(0.,0.,.759); was=None
        for n in range(61):
            target=(-.104,.187-.135*n/60,.131-.03*n/60); tilt=.259+.026*n/60; way=-.708+.09*n/60
            knee,ankle=solve_leg(hip,target,.07,.441,.443,(1.,0.),'left',(math.cos(way),math.sin(way)),tilt)
            flex,abduction=hip_angles(hip,knee,(1.,0.),'left',tilt)
            self.assertTrue(HIP_FLEXION[0]-1e-9<=flex<=HIP_FLEXION[1]+1e-9 and HIP_ABDUCTION[0]-1e-9<=abduction<=HIP_ABDUCTION[1]+1e-9)
            self.assertLess(math.dist(ankle,target),1e-6,n)
            if was: self.assertLess(math.dist(was,knee),.03,n)
            was=knee

    def test_the_hip_turns_from_the_pelvis_not_from_upright(self):
        # A whole body leaning 25 degrees has not moved its hips.
        from body import hip_angles
        lean=math.radians(25)
        for side in ('left','right'):
            flex,abduction=hip_angles((0.,0.,1.),(0.,-.4*math.sin(lean),1-.4*math.cos(lean)),(1.,0.),side,-lean)
            self.assertAlmostEqual(flex,0.); self.assertAlmostEqual(abduction,0.)

    def test_ankle_roll_mirrors_inversion_and_eversion(self):
        from body import ankle_tilt
        _, left = ankle_tilt((0.,-1.,1.),(1.,0.),.1,.06,'left')
        _, right = ankle_tilt((0.,1.,1.),(1.,0.),.1,.06,'right')
        self.assertAlmostEqual(left,math.radians(45-23))
        self.assertAlmostEqual(right,-left)
        _, left = ankle_tilt((0.,1.,1.),(1.,0.),.1,.06,'left')
        self.assertAlmostEqual(left,-math.radians(45-12))

    def test_connected_dive_keeps_rigid_distances_through_landing(self):
        from dataclasses import replace
        from itertools import combinations
        from unittest.mock import patch
        from movement import PhysicalPlayer
        from physics_clock import body_zones, build_dive
        player=PhysicalPlayer.stationary(0,0,50/105,0)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            dive=build_dive('p',player,0.,2.8,(0.,1.),5.)
            self.assertIsNotNone(dive)
            diving=replace(player,dive=dive)
            for time in (dive.landing_at-.00001,dive.landing_at,dive.landing_at+.00001,
                         (dive.landing_at+dive.ready_at)/2):
                upright=body_zones('p',player,time)
                posed=body_zones('p',diving,time)
                for zone in posed:
                    self.assertGreaterEqual(_lowest(zone),-1e-12)
                # Its hands may bend at the wrist where they meet the turf.
                upright,posed=([z for z in zones if not z.zone.endswith('_hand')] for zones in (upright,posed))
                for (a,b),(c,d) in zip(combinations(upright,2),combinations(posed,2)):
                    self.assertAlmostEqual(math.dist(a.centre,b.centre),math.dist(c.centre,d.centre))
            before=body_zones('p',diving,dive.landing_at-.00001)
            after=body_zones('p',diving,dive.landing_at+.00001)
            self.assertLess(max(math.dist(a.centre,b.centre) for a,b in zip(before,after)),.001)

    def test_arm_continuity_crosses_the_old_pole_and_shoulder(self):
        from dataclasses import replace
        from ball import standing_contact_zones
        from body import connected_arms

        for heading in (0., .7, 2.9):
            forward = (math.cos(heading), math.sin(heading))
            neutral = standing_contact_zones('p',(0.,0.,0.),(0.,0.,0.),heading)
            for side in ('left','right'):
                shoulder, upper, _ = [zone.centre for zone in neutral if zone.zone == side+'_arm']
                pole = tuple(b-a for a,b in zip(shoulder,upper))
                for distance in (-.45, 0., .45):
                    target = tuple(a+b*distance/math.hypot(*pole) for a,b in zip(shoulder,pole))
                    poses = []
                    for epsilon in (-1e-5,1e-5):
                        desired = (target[0]+epsilon*forward[0],target[1]+epsilon*forward[1],target[2])
                        zones = tuple(replace(zone,centre=desired) if zone.zone == side+'_hand'
                                      else zone for zone in neutral)
                        poses.append(connected_arms(zones,forward))
                    displacement = max(math.dist(a.centre,b.centre) for a,b in zip(*poses))
                    self.assertLess(displacement,.00025)

    def test_normal_contact_conserves_momentum_across_effective_masses(self):
        from dataclasses import replace
        from movement import PhysicalPlayer, resolve_player_normal_contact

        a=PhysicalPlayer.stationary(0,0,.4,0)
        b=PhysicalPlayer.stationary(0,0,.41,0)
        a=replace(a,state=(*a.position,3.,1.))
        b=replace(b,state=(*b.position,-1.,-.5))
        for ma,mb in ((55.,95.),(95.,55.),(75.,75.)):
            c,d=resolve_player_normal_contact(a,b,(-1.,0.),ma,mb)
            self.assertEqual((c.position,d.position),(a.position,b.position))
            self.assertAlmostEqual(c.state[2],d.state[2])
            self.assertEqual((c.state[3],d.state[3]),(a.state[3],b.state[3]))
            self.assertAlmostEqual(ma*c.state[2]+mb*d.state[2],ma*3-mb)
            loss=(ma*math.hypot(*a.state[2:])**2+mb*math.hypot(*b.state[2:])**2
                  -ma*math.hypot(*c.state[2:])**2-mb*math.hypot(*d.state[2:])**2)/2
            self.assertAlmostEqual(loss,.5*(ma*mb/(ma+mb))*4**2)
            self.assertEqual(resolve_player_normal_contact(b,a,(-1.,0.),mb,ma),(b,a))


class PlayerContactTests(unittest.TestCase):
    """Bodies that press, knock, trip and fall on the live clock."""
    limits=dict(top=8.5,accel=5.5,brake=7.,lateral_accel=6.,turn_rate=7.,side_speed=4.5,back_speed=5.5)

    def player(self, x, y, vx, vy, target, facing=0., mass=76., strength=75, balance=75, **more):
        from movement import PhysicalPlayer, PlayerIntent
        return PhysicalPlayer((x,y,vx,vy),facing,PlayerIntent(target,facing,0.,0.),mass=mass,strength=strength,balance=balance,**more)

    def run_pair(self, a, b, seconds, change=None, watch=(80.,10.)):
        """[(time, players, pushes on a in N)] of two players on the shared clock,
        with their intentions as ``change`` (tick, players) leaves them, and
        the ball they look at lying at ``watch``."""
        from unittest.mock import patch
        from ball import BallState, BALL_RADIUS
        from movement import PhysicalPlayer
        from physics_clock import advance_tick
        ball,players,rows,pushed=BallState((*watch,BALL_RADIUS)),{'a':a,'b':b},[],PhysicalPlayer.pushed
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            for tick in range(round(seconds*240)):
                force={}
                if change: players=change(tick,players)
                def spy(player, pushes, time, dt, caught=None):
                    after=pushed(player,pushes,time,dt,caught)
                    force[player.mass,player.position]=tuple(sum(i[k] for i,*_ in pushes)/dt for k in (0,1)),after,player
                    return after
                with patch.object(PhysicalPlayer,'pushed',spy):
                    ball,players,_=advance_tick(ball,players,limits=self.limits,body_contacts=True)
                rows.append((ball.elapsed,players,list(force.values())))
        return rows

    def falls(self, rows, key):
        return [t for t,p,_ in rows if p[key].dive is not None][:1]

    def test_contact_matches_measured_shoulder_tackles(self):
        # Seminati et al. (2016): a 50 kg bag at 3.7 m/s gives the tackler
        # 2.4-3.4 kN and 160-180 N s over .095-.111 s.
        from physics_clock import CONTACT_STIFFNESS as k, CONTACT_DAMPING as c, SETTLED_DEPTH as settled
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
        from unittest.mock import patch
        from physics_clock import body_zones
        rows=self.run_pair(self.player(17.,34.,6.5,0.,(60.,34.)),self.player(20.,34.,0.,0.,(20.,34.)),1.2)
        deepest,bent=0.,0
        for t,players,_ in rows[::2]:
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
                a,b=([z for z in body_zones(k,p,t) if z.zone in ('chest','torso')] for k,p in players.items())
            deepest=max([deepest,*(thick(x,m[0])+thick(y,m[1])-m[3] for x in a for y in b for m in meeting(x,y))])
            bent+=any(p.bent for p in players.values())
        self.assertGreater(bent,3)
        self.assertLess(deepest,.13)
        self.assertTrue(all(p.bent is None for p in rows[-1][1].values()))

    def test_a_leg_pushed_aside_is_not_snapped_back_once_its_player_is_up(self):
        from dataclasses import replace
        from unittest.mock import patch
        from physics_clock import body_zones
        t,players,_=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.)),self.player(30.,34.,0.,0.,(30.,34.)),.1)[-1]
        up=players['a']
        def foot(player): return next(z.centre for z in body_zones('a',player,t) if z.zone=='left_foot')
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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

    def test_a_shoulder_bump_staggers_the_lighter_player_more(self):
        # Where in its stride each is hit sways a single bump, so the two are
        # compared over the stride and from either side.
        from body import steady_gait
        heavy=light=0.
        for n in range(8):
            gaits=[steady_gait((20.,y),(6.,vy),0.,1.8,phase,0.) for y,vy,phase in ((33.67,1.,n/8),(34.33,-1.,n*3/8%1))]
            for first,second in ((90.,65.),(65.,90.)):
                rows=self.run_pair(self.player(20.,33.67,6.,1.,(80.,33.67),mass=first,gait=gaits[0]),self.player(20.,34.33,6.,-1.,(80.,34.33),mass=second,gait=gaits[1]),.5)
                one,two=(max(p[k].imbalance for _,p,_ in rows) for k in 'ab')
                heavy+=one if first==90. else two; light+=two if first==90. else one
                self.assertEqual(self.falls(rows,'a')+self.falls(rows,'b'),[])
        self.assertLess(heavy,light)

    def test_a_player_knows_who_is_behind_it_by_memory_and_touch(self):
        from movement import Reach
        back,runner=self.player(20.,34.,0.,0.,(20.,34.)),self.player(19.2,34.,3.,0.,(25.,34.))
        self.assertIsNone(back.foresees(runner,back.sure_of('a',1.)))
        seen=back.notices('a',0.,runner.state).notices('a',.7,runner.state)
        just,later=(seen.foresees(runner,seen.sure_of('a',t))[0] for t in (.8,2.))
        self.assertGreater(just,later)                  # it fades
        self.assertGreater(later,0.)
        self.assertEqual(seen.sure_of('a',4.),0.)
        self.assertEqual(back.notices('a',1.,runner.state).sure_of('a',1.1),0.)      # no quicker than it reacts
        # Someone it looked at just before moves it less than one it never saw.
        def shifted(back,looks=()):
            capacity=dict(self.limits,top=2.5,side_speed=2.5,back_speed=2.5)
            return sum(self.run_pair(self.player(x,34.,2.5,0.,(20.4,34.),capacity=capacity),looked(back,x,looks),1.3)[-1][1]['b'].position[0] for x in (18.,18.1,18.2,18.3))/4
        def looked(back,x,looks):
            for t in looks: back=back.notices('a',t,(x+2.5*t,34.,2.5,0.))
            return back
        self.assertLess(shifted(back,(-.4,-.3)),shifted(back)-.05)
        # A hand on its back tells it too.
        rows=self.run_pair(self.player(19.,34.,.8,0.,(20.6,34.),arms=(Reach('b',.1),None)),back,.7)
        first=next(t for t,p,_ in rows if any(h and h.held for h in p['a'].hands))
        felt=next(t for t,p,_ in rows if p['b'].aware)
        from physics_clock import body_zones, meeting, thick
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            def gap(t,p):
                arm=[z for z in body_zones('a',p['a'],t) if z.zone in ('left_arm','left_hand')]
                return min(m[3]-thick(own,m[0])-thick(z,m[1]) for own in arm for z in body_zones('b',p['b'],t) for m in meeting(own,z,9.))
            gaps=[(t,gap(t,p)) for t,p,_ in rows if .05<t<=felt]
        # As the arm comes onto it, its fingers about 1 cm ahead of the hand, not before
        # or after: touching, both give way, so a tick before it was as near as that.
        self.assertLess(gaps[-2][1],.012); self.assertGreater(min(g for t,g in gaps if t<felt-.02),.006); self.assertLessEqual(felt,first+1e-9)
        self.assertGreater(rows[-1][1]['b'].sure_of('a',rows[-1][0]),.9)

    def test_a_player_sees_where_its_head_is_turned(self):
        ahead=self.player(20.,34.,0.,0.,(20.,34.)); left=replace(ahead,gaze=(math.radians(70),0.,0.,0.))
        at=lambda degrees: self.player(20.+5*math.cos(math.radians(degrees)),34.+5*math.sin(math.radians(degrees)),0.,0.,(20.,34.))
        for degrees,facing,turned in ((0,True,True),(95,True,True),(140,False,True),(-60,True,False),(180,False,False)):
            self.assertEqual((ahead.sees(at(degrees)),left.sees(at(degrees))),(facing,turned),degrees)

    def test_out_of_sight_a_player_is_where_it_was_last_seen_going(self):
        one,went=self.player(20.,34.,0.,0.,(20.,34.)),self.player(17.,34.,2.,0.,(30.,34.))
        self.assertIsNone(one.pictures('a',went,0.))
        knows=one.notices('a',0.,(16.,34.,2.,0.))
        self.assertEqual(knows.pictures('a',went,.5).state,(17.,34.,2.,0.))
        # Wherever it really went since, unseen, changes nothing.
        for x,y,vx,vy in ((10.,34.,-6.,0.),(19.3,34.6,3.,-3.),(17.,20.,0.,-5.)):
            really=self.player(x,y,vx,vy,(30.,34.))
            self.assertEqual(knows.pictures('a',really,.5).state,(17.,34.,2.,0.))
        # In sight it is as it is; forgotten, or looked for and not there, it is nowhere.
        self.assertEqual(knows.pictures('a',self.player(24.,34.,1.,0.,(30.,34.)),.5).state,(24.,34.,1.,0.))
        self.assertIsNone(knows.pictures('a',went,3.)); self.assertIsNone(knows.pictures('a',went,2.1))

    def test_a_player_braces_for_the_run_it_saw_not_the_one_made_since(self):
        # Seen coming, then unseen: it readies itself just the same if the runner has since stopped.
        def readied(runner):
            back=self.player(20.,34.,0.,0.,(20.,34.)).notices('a',-.5,(16.6,34.,4.,0.)).notices('a',-.1,(18.2,34.,4.,0.))
            return [p['b'].awaited for _,p,_ in self.run_pair(runner,back,.12)]
        came,stopped=readied(self.player(18.6,34.,4.,0.,(30.,34.))),readied(self.player(17.,34.,0.,0.,(17.,34.)))
        self.assertTrue(any(map(any,came))); self.assertEqual(came,stopped)

    def test_a_player_watching_the_ball_is_readier_for_a_bump_from_that_side(self):
        def readied(watch):
            capacity=dict(self.limits,top=2.4,side_speed=2.4,back_speed=2.4)
            rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),math.pi/2),self.player(22.06,34.05,-2.4,0.,(19.9,34.05),math.pi,capacity=capacity),.6,watch=watch)
            return max(math.hypot(*p['a'].awaited) for _,p,_ in rows)
        self.assertGreater(readied((35.,40.)),1.1*readied((5.,40.)))

    def test_leaning_into_a_push_holds_more_ground(self):
        from movement import BodyPose
        def gave(lean):
            total=0.
            for x in (20.7,20.75,20.85):
                a=replace(self.player(20.,34.,0.,0.,(20.,34.),math.pi/2),pose=BodyPose(math.pi/2,(.1,lean),(.2,.25),((0.,.55),(0.,-.25)),.12))
                total+=20-self.run_pair(a,self.player(x,34.,0.,0.,(x-3,34.),math.pi),.9)[-1][1]['a'].position[0]
            return total/3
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
        lift,land,_=knocked(1.2)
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
        def round_the_back(grip):  # the same for skin and cloth
            with patch.multiple('physics_clock',SKIN_GRIP=(grip,)*2,CLOTH_GRIP=(grip,)*2):
                rows=self.run_pair(self.player(19.3,34.2,1.,0.,(21.6,34.1)),self.player(20.,34.,0.,0.,(20.,34.)),1.4)
            for _,_,forces in rows:
                pushed=[f[0] for f in forces]
                if len(pushed)==2: self.assertLess(math.hypot(*map(sum,zip(*pushed))),1e-6)
            return rows[-1][1]
        slick,real=round_the_back(0.),round_the_back(.5)
        ahead=lambda p: p['a'].position[0]-p['b'].position[0]
        self.assertGreater(ahead(slick),ahead(real)+.2)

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
                    rows=self.run_pair(self.player(20.,34.,0.,0.,(23.,34.),strength=a,mass=m),self.player(20.+gap,y,0.,0.,(17.+gap,y),math.pi,strength=b,mass=n),1.2)
                    self.assertEqual(self.falls(rows,'a' if near else 'b'),[])
                    moved=sum(p.position[0] for p in rows[-1][1].values())/2-20-gap/2
                    total.append(moved if near else -moved)
            return sum(total)/len(total)
        self.assertLess(abs(gained(75,75,(76.,76.))),.12)
        self.assertGreater(gained(95,40,(76.,76.)),.05)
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
        self.assertIsNone(still.foresees(far))
        self.assertIsNone(still.foresees(behind))
        self.assertLess(still.foresees(near)[0],0.)
        passing=self.player(21.2,35.5,-4.,0.,(10.,35.5))
        self.assertIsNone(still.foresees(passing))
        # Slower reactions leave less time for it.
        self.assertIsNone(replace(still,reaction=.45).foresees(near))

    def test_an_off_centre_hit_turns_a_player_and_boots_stop_it(self):
        from body import steady_gait
        def turned(across):
            # On average over the strides they meet in: the arms and legs of
            # any one of them add a turn of their own.
            peaks=[]
            for step in range(4):
                still,walk=(steady_gait(at,(v,0.),facing,1.8,phase/4,0.) for at,v,facing,phase in (((20.,34.),0.,math.pi,step),((18.9,34.+across),1.6,0.,step*3%4)))
                rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.),math.pi,gait=still),self.player(18.9,34.+across,1.6,0.,(20.1,34.+across),grip=.1,gait=walk),1.)
                self.assertEqual(self.falls(rows,'a'),[])
                peaks.append(max((p['a'].spin for _,p,_ in rows),key=abs))
            return sum(peaks)/len(peaks)
        right,middle,left=(turned(y) for y in (-.2,0.,.2))
        # Hit on one side or the other, it turns one way or the other.
        self.assertGreater(right,.5); self.assertLess(left,-.5)
        self.assertLess(abs(middle),min(right,-left)/2)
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
        # A body moving in shoves harder than one standing.
        moved=[self.reaching(1.,runs=runs,seconds=1.)[-1][1]['b'].position[0]-20.6 for runs in (0.,2.5)]
        self.assertGreater(moved[1],moved[0]+.1)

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
        def shove(push=1.,strength=75,walk=0.):
            a=self.player(20.,34.,0.,0.,(20.+walk,34.),strength=strength,arms=both(push))
            rows=self.run_pair(a,self.player(20.6,34.,0.,0.,(20.6,34.)),1.2)
            pusher=[p['a'] for _,p,_ in rows]
            force=[sum(h.force for h in p.hands if h) for p in pusher]
            back=max(p.position[0]-min(p.gait.left.anchor[0],p.gait.right.anchor[0]) for p in pusher)
            return max(force),back,max(p.gait.lean[0] for p in pusher),rows[-1][1]['b'].position[0]-20.6
        hard,light=shove(),shove(.3)
        self.assertGreater(hard[0],233.)        # N, young men pushing at elbow height (Halim et al. 2022)
        self.assertLess(hard[0],10.1*76)        # N, footballers against a fixed bar
        self.assertGreater(hard[1],.35)         # m, a foot well behind it
        self.assertGreater(math.degrees(hard[2]),15)
        self.assertGreater(hard[3],light[3]+.1)
        # Walking in, the hands meet the body before the chest does the work,
        # and the stronger pusher moves the same opponent further.
        weak,strong=(shove(strength=s,walk=2.) for s in (35,95))
        self.assertGreater(min(weak[0],strong[0]),150.)
        self.assertGreater(strong[3],weak[3]+.2)

    @patch('physics_clock.CONNECTED_LEG_GEOMETRY',True)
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

    def test_a_hard_hit_topples_and_a_soft_one_does_not(self):
        for speed,down in ((1.,False),(5.,True)):
            with self.subTest(speed=speed):
                rows=self.run_pair(self.player(20.,34.,0.,0.,(20.,34.)),self.player(19.4,34.,speed,0.,(25.,34.) if down else (19.6,34.)),.8)
                self.assertEqual(bool(self.falls(rows,'a')),down)

    def test_a_fall_and_getting_up_are_continuous(self):
        from physics_clock import body_zones, on_bone
        from unittest.mock import patch
        rows=self.run_pair(self.player(17.,34.,5.,0.,(60.,34.)),self.player(20.,34.,0.,0.,(20.,34.)),5.2)
        self.assertTrue(self.falls(rows,'a')+self.falls(rows,'b'))
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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
        from physics_clock import lying_leg
        down=replace(self.player(20.,34.,3.,0.,(60.,34.))._fall((1.,0.),0.),theatre=1.)
        late=down.dive.rising_at-.3
        lies={part:[lying_leg(replace(down,hurt=(part,1.,0.)),side,late) for side in ('left','right')]
              for part in ('head','left_arm','right_hand','left_shin','right_foot')}
        self.assertEqual(lies['left_arm'],lies['head']); self.assertEqual(lies['right_hand'],lies['head'])
        self.assertNotEqual(lies['left_shin'][0],lies['head'][0]); self.assertNotEqual(lies['right_foot'][1],lies['head'][1])

    def test_a_player_hurt_while_down_takes_time_to_draw_the_leg_up(self):
        from physics_clock import lying_leg
        down=replace(self.player(20.,34.,3.,0.,(60.,34.))._fall((1.,0.),0.),theatre=1.); hit=down.dive.settled_at+.5
        lies=[lying_leg(down if t<=0 else replace(down,hurt=('left_shin',1.,hit)),'left',hit+t) for t in (n/240 for n in range(-2,200))]
        self.assertLess(max(math.dist(p,q) for p,q in zip(lies,lies[1:]))*240,20.)
        self.assertGreater(max(math.dist(lies[0],p) for p in lies),.1)

    def test_a_fast_fall_rolls_on_and_a_slow_one_does_not(self):
        import math as m
        from physics_clock import body_zones
        from unittest.mock import patch
        def fall(speed,at,theatre=0.):
            """Turns made, sideways and end over end, once its legs are taken; and where it lay down."""
            me=replace(self.player(20.,34.,speed,0.,(20.+20*speed,34.)),theatre=theatre)
            me=replace(me,capacity=dict(self.limits,top=speed,**{k:min(speed,self.limits[k]) for k in ('side_speed','back_speed')}))
            def trip(tick,players): return {**players,'a':players['a']._fall((1.,0.),tick/240)} if tick==at else players
            rows=self.run_pair(me,self.player(60.,10.,0.,0.,(60.,10.)),8.,trip); turned=0.
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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
        from body import swung
        from physics_clock import body_zones
        me=self.player(20.,34.,6.,0.,(80.,34.)); free=[]
        def trip(tick,players):
            p=players['a']
            if not free and tick>120 and p.gait.left.lift is not None and p.gait.right.lift is not None and p.gait.rise[1]>0:
                free.append(tick); return {**players,'a':p._fall((1.,0.),tick/240)}
            return players
        rows=self.run_pair(me,self.player(60.,10.,0.,0.,(60.,10.)),1.6,trip); limbs=whole=trunk=0.; most=0.
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            down=[(t,p['a']) for t,p,_ in rows if p['a'].dive]; land=down[0][1].dive.landing_at
            for (t,p),(u,q) in zip(down,down[1:]):
                if u>=land: break
                one,two=(body_zones('a',b,at,turned=False) for b,at in ((p,t),(q,u))); turn=math.remainder(q.facing-p.facing,math.tau)
                limbs-=swung(one,two,p.height,turn); trunk+=turn-(p.spin+q.spin)/480
                most=max(most,abs(limbs)); self.assertLess(abs(trunk+limbs),.02+.05*abs(limbs),u)
        self.assertGreater(most,.03)

    def test_a_body_with_no_foot_down_falls_rather_than_sinking(self):
        # Pushing on over a man it has knocked down, it finds no footing.
        from physics_clock import body_zones
        from body import THIGH, LOWEST_HIPS
        from unittest.mock import patch
        rows=self.run_pair(self.player(20.,34.,0.,0.,(40.,34.),strength=95),self.player(20.5,34.,0.,0.,(0.,34.),math.pi,strength=40),2.)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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
        self.assertLess(sum(players['a'].gait.rise[0]<-.15 for _,players,_ in rows)/240,.5)

    def test_a_foot_slides_only_when_asked_for_more_than_the_turf_holds(self):
        # A hard stop from 5 m/s: on turf that holds it no boot moves; on turf
        # that gives, the foot goes ahead of him, he stops later and tips back.
        from ball import BallState, BALL_RADIUS
        from movement import PlayerIntent
        from physics_clock import advance_tick, with_gait
        def stop(grip):
            runner=self.player(40.,34.,5.,0.,(60.,34.),turf=(0.,0),judgement=0.); feet=[]; ran=[]; ball=BallState((90.,5.,BALL_RADIUS))
            players={'a':with_gait('a',runner,0.)}
            for tick in range(290):
                if tick==60:
                    # He trusts the pitch as he found it; here it holds less.
                    x=players['a'].position[0]; players={'a':replace(players['a'],active=PlayerIntent((x+.01,34.),0.,tick/240,0.),turf=(.3,1))}
                with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True), patch('movement.turf_grip',lambda point,has,turf: grip if turf[1] else has):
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
        from body import arm_swing, catch_foot, steady_gait
        for phase in (.1,.3,.6,.8):
            gait=steady_gait((20.,34.),(8.,0.),0.,1.8,phase,0.)
            for _ in range(6):
                for side in ('left','right'): gait=catch_foot(gait,side,(1.,0.),(20.,34.),(8.,0.),0.,1.8,0.,swept=.01)
            self.assertGreaterEqual(abs(gait.left.land-gait.right.land),.3,phase)
        runner=self.player(20.,34.,8.,0.,(60.,34.)); gait=steady_gait(runner.position,(8.,0.),0.,runner.height,.6,0.)
        def out(gait,sway):
            player=replace(runner,gait=gait,sway=sway,upset_at=-1.)
            for n in range(60): player=replace(player,gait=player._throw_arms(player.gait,n/240,(n+1)/240))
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
        from physics_clock import body_zones, with_gait
        from movement import BodyPose
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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
        from physics_clock import body_zones
        from unittest.mock import patch
        from movement import BodyPose
        for speed,aside,seconds in ((4.5,-.04,1.3),(6.,.12,1.4)):
            still=replace(self.player(20.,34.,0.,0.,(20.,34.),math.pi/2),pose=BodyPose(math.pi/2,(.1,.35),(.2,.25),((.05,.25),(.05,-.25)),.12))
            runner=self.player(20.62+speed*.7,34.+aside,-speed,0.,(12.,34.+aside),math.pi,mass=76.01)
            runner=replace(runner,capacity=dict(self.limits,accel=5.5,top=speed,side_speed=min(speed,self.limits['side_speed']),back_speed=min(speed,self.limits['back_speed'])))
            rows=self.run_pair(still,runner,seconds)
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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
        from physics_clock import plan_ground_touch, body_zones, with_gait
        from unittest.mock import patch
        limits=dict(top=8.,accel=5.,brake=7.,turn_rate=math.radians(400),side_speed=4.5,back_speed=6.)
        lies,leads=[],set()
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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
        from physics_clock import plan_ground_touch, with_gait
        from unittest.mock import patch
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            slider=with_gait('a',self.player(17.6,34.,speed,0.,(20.3,33.9),0.),0.)
            other=with_gait('b',self.player(20.65,across,0.,0.,(20.65,across),math.pi/2),0.)
            slider=plan_ground_touch(BallState((20.3,33.9,BALL_RADIUS)),slider,'a',(1.,0.),action='tackle_contact',quality=.75,delay=.02,
                                     limits=self.limits,time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding',trail=trail,drive=drive)
        self.assertIsNotNone(slider.dive)
        # (It sees the slide come: that is where the ball is.)
        rows=self.run_pair(slider,other,1.4,watch=(10.,34.))
        return (any(p['b'].dive for _,p,_ in rows),any(all(f.lift is not None or f.caught is not None for f in legs) and any(f.caught is not None for f in legs)
                    for _,p,_ in rows for legs in [(p['b'].gait.left,p['b'].gait.right)]),
                max(math.hypot(*p['a'].state[2:]) for _,p,_ in rows))

    def test_a_slide_fells_a_player_only_by_taking_both_legs(self):
        # Neither the kind of slide nor a chance decides it: a body through
        # both legs, or through one with the other in the air, leaves nothing to
        # stand on; a brush past one does not.
        for trail in ('fold','along','apart'):
            fell,both,_=self.slide_into(trail,33.9)
            self.assertTrue(both and fell,trail)
            fell,both,_=self.slide_into(trail,34.35)
            self.assertFalse(both or fell,trail)

    def test_a_slide_seen_in_time_is_hopped_and_one_from_behind_is_not(self):
        from ball import BallState, BALL_RADIUS, DEFAULT_SURFACE
        from physics_clock import plan_ground_touch, with_gait, body_zones
        from unittest.mock import patch
        def meet(angle,speed,reaction):
            """(hopped, a leg was caught, fell) of a runner a slide crosses .55 s on."""
            c,s=math.cos(angle),math.sin(angle); mx,my=33.85,34.; back=speed*.55+.75
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
                runner=with_gait('b',replace(self.player(30.,34.,7.,0.,(60.,34.)),reaction=reaction,capacity=dict(self.limits,top=7.)),0.)
                slider=with_gait('a',self.player(mx-c*back,my-s*back,speed*c,speed*s,(mx+c,my+s),angle),0.)
                slider=plan_ground_touch(BallState((mx+.25*c,my+.25*s,BALL_RADIUS)),slider,'a',(c,s),action='tackle_contact',quality=.75,delay=.02,
                                         limits=self.limits,time_origin=0.,surface=DEFAULT_SURFACE,technique='sliding')
            self.assertIsNotNone(slider.dive)
            rows=self.run_pair(slider,runner,1.1)
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
                for t,p,_ in rows[::4]: self.assertGreater(min(_lowest(z) for z in body_zones('b',p['b'],t)),-1e-6)
            legs=[(p['b'].gait.left,p['b'].gait.right) for _,p,_ in rows]
            return any(p['b'].gait.hop for _,p,_ in rows),any(f.caught is not None for pair in legs for f in pair),bool(self.falls(rows,'b'))
        self.assertEqual(meet(math.pi/2,6.,.2),(True,False,False))
        # Seen too late, there is no push left in the step it is on.
        # Its leg is taken: caught, or it is down at once.
        hopped,caught,fell=meet(math.pi/2,6.,.4)
        self.assertFalse(hopped); self.assertTrue(caught or fell)
        self.assertFalse(meet(math.radians(20),8.,.2)[0])

    def test_a_slide_seen_early_enough_is_stepped_out_of_the_way_of(self):
        from ball import BallState, BALL_RADIUS, DEFAULT_SURFACE
        from physics_clock import plan_ground_touch, with_gait
        from unittest.mock import patch
        def meet(speed,arrives,late,reaction,**mind):
            """(what it meant to change, its legs, fell, where it got to) of a
            player at ``speed`` a slide crosses ``late`` m short of."""
            angle=math.radians(130); c,s=math.cos(angle),math.sin(angle); mx,my=30+speed*arrives-late,34.; back=6*arrives+.75
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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
        meant,caught,fell,(x,y)=meet(0.,.7,0.,.2)
        self.assertIsNotNone(meant); self.assertEqual((caught,fell),(False,False)); self.assertGreater(math.dist((x,y),(30.,34.)),.4)
        meant,caught,_,_=meet(0.,.55,0.,.35)
        self.assertIsNone(meant); self.assertTrue(caught)
        # Walking, it holds back and lets the slide go by in front.
        _,caught,fell,(x,_)=meet(1.5,.65,-.3,.2)
        self.assertEqual((caught,fell),(False,False)); self.assertLess(x,31.5)
        # The same slide: the timid one goes out of its way, the bravest rides it.
        meant,caught,_,_=meet(0.,.7,.05,.2,bravery=0.)
        self.assertIsNotNone(meant); self.assertFalse(caught)
        meant,caught,_,_=meet(0.,.7,.05,.2,bravery=1.)
        self.assertIsNone(meant); self.assertTrue(caught)

    def slide_alone(self, ball, speed=5., still=None, secs=2.4, **how):
        """The planned slider of a slide at ``ball`` and the clock's
        (time, slider, ball) of it."""
        import physics_clock as pc
        from ball import DEFAULT_SURFACE
        with unittest.mock.patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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
        fallen,fall=[],PhysicalPlayer._fall
        with patch.object(PhysicalPlayer,'_fall',lambda player,direction,time:(fallen.append(time),fall(player,direction,time))[1]):
            for target in ((40.,60.),(40.,45.)): _gait_run(turn=(2.,target),seconds=5.2)
        self.assertEqual(fallen,[])

    def test_a_leg_stepped_across_a_runner_moves_without_jumps(self):
        # A late hazard step meets the runner's legs: feet are stopped, not
        # moved, and near standstill they still go where they were going.
        from physics_clock import body_zones
        from movement import BodyPose
        from body import steady_gait
        from unittest.mock import patch
        for speed in (2.,6.):
            still=replace(self.player(20.,34.,0.,0.,(20.,34.1),math.pi/2),pose=BodyPose(math.pi/2,(0.,0.),(.2,.25),((.55,.05),None),.15))
            start=(20.2+speed*.75,34.55)
            runner=self.player(*start,-speed,0.,(5.,34.55),math.pi,gait=steady_gait(start,(-speed,0.),math.pi,1.8,.2,0.))
            rows=self.run_pair(still,runner,1.2)
            before={}
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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



class CopyTests(unittest.TestCase):
    """Bodies are copied and remembered cheaply, never differently."""
    def test_a_quick_copy_is_the_ordinary_one_checks_and_all(self):
        import utils
        from ball import MovingContact
        zone=MovingContact('a',(1.,2.,3.),(0.,0.,0.),.1,'torso',axis=(0.,0.,.1))
        self.assertEqual(utils.replace(zone,centre=(1.,2.,4.)),replace(zone,centre=(1.,2.,4.)))
        self.assertEqual(zone.centre,(1.,2.,3.))
        with self.assertRaises(ValueError): utils.replace(zone,radius=math.nan)
        with self.assertRaises(TypeError): utils.replace(zone,middle=(1.,2.,4.))

    @patch('physics_clock.CONNECTED_LEG_GEOMETRY',True)
    def test_a_remembered_body_is_the_one_asked_for(self):
        import physics_clock as pc
        from movement import PhysicalPlayer
        one=pc.with_gait('a',PhysicalPlayer.stationary(0,.1,.5,0.),0.); other=replace(one,facing=one.facing+.5)
        for player in (one,other,one):
            self.assertEqual(pc.body_zones('a',player,0.),pc._body_zones('a',player,0.))


class ZeroTickTests(unittest.TestCase):
    def test_a_touch_at_the_start_of_a_tick_takes_no_time(self):
        # The ball met a body as the tick began: every player advances by 0 s.
        import physics_clock as pc
        from movement import PhysicalPlayer
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',PhysicalPlayer.stationary(0,0,20/105,0.,1.8).target((40.,34.),0.,0.),0.)
            same=player.advance(.1,.1,top=8.,accel=4.,brake=5.)
        self.assertEqual((same.state,same.gait),(player.state,player.gait))


class AnatomyTests(unittest.TestCase):
    def test_landmarks_match_drillis_and_contini(self):
        import body
        for name, value in (('ANKLE',.039),('KNEE',.285),('HIP',.530),('WRIST',.485),('ELBOW',.630),('SHOULDER',.818)):
            self.assertEqual(getattr(body,name),value)
        self.assertAlmostEqual(body.THIGH+body.SHIN,.530-.039)

    def test_resting_joints_sit_at_reference_heights(self):
        from ball import standing_contact_zones
        from body import connected_leg, connected_arms, SHOULDER, ELBOW, HIP
        for height in (1.6,1.8,2.0):
            neutral=standing_contact_zones('p',(0.,0.,0.),(0.,0.,0.),0.,height=height)
            legs=connected_leg(neutral,neutral,'left',(1.,0.))
            upper=[z.centre for z in legs if z.zone=='left_thigh'][-1]
            lower=[z.centre for z in legs if z.zone=='left_thigh'][0]
            # The upper thigh sphere is .61 of the way from knee to hip.
            hip=tuple(l+(u-l)/(.61-.18) * (1-.18) for u,l in zip(upper,lower))
            self.assertAlmostEqual(hip[2]/height,HIP,places=2)
            arms=connected_arms(neutral,(1.,0.))
            _,mid,_=[z.centre for z in arms if z.zone=='left_arm']
            shoulder_z=SHOULDER*height
            elbow_z=2*mid[2]-shoulder_z
            self.assertLess(abs(elbow_z/height-ELBOW),.025)

    def test_shoulder_stays_inside_aaos_range(self):
        from dataclasses import replace
        from ball import standing_contact_zones
        from body import connected_arms, hip_angles, trunk_axis, SHOULDER, ARM_SPHERE, LAYOUT_SHOULDER, SHOULDER_JOINT, SHOULDER_FLEXION, SHOULDER_ABDUCTION
        neutral=standing_contact_zones('p',(0.,0.,0.),(0.,0.,0.),0.)
        forward=(1.,0.)
        for side,sign in (('left',1),('right',-1)):
            top=[z.centre for z in neutral if z.zone==side+'_arm'][0]
            up=trunk_axis(neutral)
            shoulder=tuple(c+(SHOULDER-ARM_SPHERE)*1.8*u+(LAYOUT_SHOULDER-SHOULDER_JOINT)*1.8*i for c,u,i in zip(top,up,(0.,-sign,0.)))
            for x in (-.8,-.4,0.,.4,.8):
                for y in (-.8,-.3,0.,.3,.8):
                    for z in (.2,.9,1.4,2.):
                        zones=tuple(replace(q,centre=(x,y,z)) if q.zone==side+'_hand' else q for q in neutral)
                        posed=connected_arms(zones,forward)
                        _,mid,_=[q.centre for q in posed if q.zone==side+'_arm']
                        elbow=tuple(2*m-s for m,s in zip(mid,shoulder))
                        flexion,abduction=hip_angles(shoulder,elbow,forward,side)
                        self.assertTrue(SHOULDER_FLEXION[0]-1e-9<=flexion<=SHOULDER_FLEXION[1]+1e-9)
                        self.assertGreaterEqual(abduction,SHOULDER_ABDUCTION-1e-9)



class StatureTests(unittest.TestCase):
    def test_squad_heights_match_professional_footballers(self):
        import statistics
        from players import new, STATURE
        players=new()['players'].values()
        heights=[p['height'] for p in players]
        # CIES 2022 overall professional mean 182.3 cm; positional spread a few cm.
        self.assertLess(abs(statistics.mean(heights)-1.823),.02)
        self.assertLess(statistics.pstdev(heights),.09)
        for p in players:
            self.assertLessEqual(abs(p['height']-STATURE[p['pos']]),2.5*.055+1e-9)
        keepers=[p['height'] for p in players if p['pos']=='GK']
        wide=[p['height'] for p in players if p['pos'] in ('LW','RW','LM','RM','AM')]
        self.assertGreater(statistics.mean(keepers)-statistics.mean(wide),.06)
        self.assertGreater(statistics.correlation([p['aerial'] for p in players],heights),.3)

    def test_height_is_fixed_per_player(self):
        from players import estimate_height
        p=dict(pos='CM',aerial=70)
        self.assertEqual(estimate_height(p,'Team/A'),estimate_height(dict(p),'Team/A'))

    def test_physical_body_scales_with_player_height(self):
        from dataclasses import replace
        from unittest.mock import patch
        from movement import PhysicalPlayer
        from physics_clock import body_zones
        from body import BOOT_SOLE
        base=PhysicalPlayer.stationary(0,0,10/105,0)
        self.assertEqual(base.height,1.8)
        for flag in (False,True):
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',flag):
                for height in (1.66,1.8,1.99):
                    zones=body_zones('p',replace(base,height=height),0.)
                    head=next(z for z in zones if z.zone=='head')
                    # Boots lift the connected body by their sole.
                    self.assertAlmostEqual(head.centre[2]+(head.axis[2] if flag else 0.)+head.radius-(BOOT_SOLE if flag else 0.),height)
                    self.assertTrue(all(_lowest(z)>=-1e-9 for z in zones))


def _gait_run(height=1.8, target=(80.,34.), top=8., stop_at=None, turn=None, seconds=6., style=None):
    """Drive one player on the live movement model; pose feet every tick."""
    import physics_clock as pc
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
    with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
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


class GaitTests(unittest.TestCase):
    def test_a_sliver_of_a_tick_moves_a_runner_no_differently(self):
        # A ball met just before a tick ends splits it there.
        from body import step_gait, steady_gait
        for n in range(40):
            gait=steady_gait((20.,34.),(3.,0.),0.,1.8,n/40)
            for past in (0.,.1,.3):         # as far as over a foot at its very end
                after=step_gait(gait,(20.+past,34.),(3.,0.),0.,1.8,1.,1.+2e-11)
                self.assertAlmostEqual(after.rise[0],gait.rise[0],delta=1e-6,msg=n); self.assertAlmostEqual(after.rise[1],gait.rise[1],delta=1e-6,msg=n)

    def test_shorter_players_take_shorter_more_frequent_strides(self):
        from body import gait_timing, Style
        for speed in (1.4, 3., 6., 9.):
            for style in (Style(stride=.92), Style(), Style(stride=1.08)):
                short_stride, short_period, _ = gait_timing(speed, 1.65, style)
                tall_stride, tall_period, _ = gait_timing(speed, 2., style)
                self.assertLess(short_stride, tall_stride)
                self.assertGreater(1/short_period, 1/tall_period)
                self.assertAlmostEqual(short_stride/short_period, speed)
                self.assertAlmostEqual(tall_stride/tall_period, speed)

    def test_timing_matches_published_gait(self):
        from body import gait_timing
        for height in (1.66,1.8,1.99):
            for speed in (3.,4.,6.,8.,9.):
                stride,period,duty=gait_timing(speed,height)
                self.assertAlmostEqual(stride/period,speed)
                # Swing time stays near .37 s at every running speed (Weyand 2000).
                self.assertTrue(.33<(1-duty)*period<.47,(height,speed))
        # Walking at 1.4 m/s keeps a foot down about 60% of the stride.
        self.assertTrue(.55<gait_timing(1.4,1.8)[2]<.68)
        # Professional footballers at top speed: about 4.5 steps/s, 109 ms contact.
        stride,period,duty=gait_timing(9.,1.8)
        self.assertLess(abs(2/period-4.49)/4.49,.06)
        self.assertTrue(.08<duty*period<.13)

    def test_walk_turns_to_run_near_froude_one_half_and_later_when_taller(self):
        from body import gait_timing, HIP
        def transition(height):
            lo,hi=.5,5.
            for _ in range(40):
                mid=(lo+hi)/2
                lo,hi=(mid,hi) if gait_timing(mid,height)[2]>.5 else (lo,mid)
            return lo
        for height in (1.66,1.8,1.99):
            froude=transition(height)**2/(9.81*HIP*height)
            self.assertTrue(.4<froude<.6,froude)
        self.assertGreater(transition(1.99),transition(1.66))

    def test_planted_feet_roll_without_sliding(self):
        from body import STUD_TIP
        for kwargs in (dict(stop_at=4.),dict(turn=(2.,(40.,60.))),dict(height=1.66),dict(height=1.99)):
            rows=_gait_run(**kwargs)
            for (t,_,before,a,_),(_,_,after,b,_) in zip(rows,rows[1:]):
                for side in ('left','right'):
                    first,second=getattr(before,side),getattr(after,side)
                    if second.lift is None:
                        # A planted boot rests on the turf.
                        self.assertAlmostEqual(min(c[2]-r for c,r in b[side] if r!=STUD_TIP),0.,places=9)
                    if first.lift is None and second.lift is None and first.anchor==second.anchor:
                        # It may roll on heel or ball, never slide: a point along
                        # its sole touching the turf before or after stays put.
                        touching=[(p,q) for (h,r),(k,_),(l,_),(m,_) in zip(a[side][::2],a[side][1::2],b[side][::2],b[side][1::2])
                                  for f in range(11) for p,q in [[tuple(u+f/10*(v-u) for u,v in zip(*bar)) for bar in ((h,k),(l,m))]]
                                  if r!=STUD_TIP and min(p[2],q[2])-r<1e-3]
                        self.assertTrue(touching,(kwargs,t,side))
                        # (over the turf: rocking from heel to ball within a tick lifts one as it sets down the other)
                        self.assertLess(min(math.dist(p[:2],q[:2]) for p,q in touching),1e-3,(kwargs,t,side))

    def test_steady_rhythm_matches_timing(self):
        from body import gait_timing
        rows=_gait_run(seconds=5.)
        lands=[t for (t,v,g,_,_),(_,_,h,_,_) in zip(rows,rows[1:]) if v==8. and g.left.lift is not None and h.left.lift is None]
        _,period,_=gait_timing(8.,1.8)
        gaps=[b-a for a,b in zip(lands,lands[1:])]
        self.assertGreaterEqual(len(gaps),3)
        self.assertTrue(all(abs(g-period)<2/240 for g in gaps),(gaps,period))

    def test_walking_always_keeps_a_foot_down(self):
        rows=_gait_run(top=1.4,target=(40.,34.),seconds=8.)
        steady=[g for t,v,g,_,_ in rows if v==1.4]
        self.assertGreater(len(steady),240*3)
        self.assertTrue(all(g.left.lift is None or g.right.lift is None for g in steady))
        self.assertTrue(any(g.left.lift is not None for g in steady) and any(g.right.lift is not None for g in steady))

    def test_feet_move_continuously_and_settle_when_stopped(self):
        rows=_gait_run(target=(30.,34.),seconds=8.)
        for (_,_,_,a,_),(_,_,_,b,_) in zip(rows,rows[1:]):
            for side in ('left','right'):
                # A swinging foot peaks near twice body speed in sprinting.
                for (p,_),(q,_) in zip(a[side],b[side]):
                    self.assertLess(math.dist(p,q)*240,2.5*8.)
        t,v,gait,feet,zones=rows[-1]
        self.assertEqual(v,0.)
        self.assertTrue(gait.left.lift is None and gait.right.lift is None)
        self.assertTrue(all(_lowest(z)>=-1e-9 for z in zones))

    def test_gait_is_off_without_the_connected_body(self):
        from movement import PhysicalPlayer
        limits=dict(top=8.,accel=4.,brake=5.,turn_rate=4.,side_speed=4.,back_speed=3.)
        player=PhysicalPlayer.stationary(0,0,20/105,0.).target((80.,34.),0.,0.)
        self.assertIsNone(player.advance(0.,1.,**limits).gait)
        self.assertIsNone(player.advance_many(0.,[.5,1.],**limits)[-1].gait)


class FootTests(unittest.TestCase):
    def test_boot_matches_foot_anthropometry(self):
        from body import boot_parts, ankle_height, FOOT, TOE_ROOM, BOOT_UPPER, ANKLE
        for height in (1.66,1.8,1.99):
            fl=FOOT*height
            ends=[(*end,r) for *two,r,_,stud in boot_parts(height,'left') if not stud for end in two]
            back=min(x-r for x,y,z,r in ends); front=max(x+r for x,y,z,r in ends)
            wide=max(y+r for x,y,z,r in ends)-min(y-r for x,y,z,r in ends)
            self.assertAlmostEqual(front-back,fl+TOE_ROOM+2*BOOT_UPPER,delta=1e-9)
            self.assertAlmostEqual(wide,.38*fl+2*BOOT_UPPER,delta=.01*fl)
            self.assertAlmostEqual(min(z-r for x,y,z,r in ends),-ankle_height(height),delta=1e-12)
            self.assertAlmostEqual(ankle_height(height)-.012,ANKLE*height)
        # ANSUR II men's medians at a median-height 1.76 m man: foot 27.1 cm,
        # breadth 10.2 cm, lateral malleolus 7.3 cm (the ankle sits just below).
        self.assertAlmostEqual(FOOT*1.76,.271,delta=.005)
        self.assertAlmostEqual(.38*FOOT*1.76,.102,delta=.003)
        self.assertLess(ANKLE*1.76,.073)

    def _probe(self,parts,start,way):
        """Where a line from ``start`` along the unit vector ``way`` meets a posed boot."""
        from ball import MovingContact, room
        zones=[MovingContact('p',tuple((p+q)/2 for p,q in zip(a,b)),(0.,0.,0.),r,'left_foot',1.,axis=tuple((p-q)/2 for p,q in zip(a,b))) for a,b,r in parts]
        gone=0.
        while gone<.6:
            at=tuple(s+gone*w for s,w in zip(start,way)); left=min(room(z,at) for z in zones)
            if left<1e-6: return at
            gone+=left
        return None

    def test_boot_is_as_high_and_as_wide_as_a_foot_along_its_length(self):
        from body import pose_boot, ankle_height, FOOT, BOOT_SOLE, BOOT_UPPER, ANKLE_FROM_HEEL
        height=1.8; fl=FOOT*height
        boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,ankle_height(height)),(1.,0.,0.),0.,0.,0.,height,'left')
        # 91 feet scanned under full body weight (Schuster et al., doi
        # 10.48610/a559c92), as shares of foot length: the mean height, and how
        # far the inner and outer edges lie from the middle. One foot differs
        # from another by about 4 mm. A boot adds its sole and upper; further
        # back than half way the shin stands on it.
        for share,top in ((.50,.273),(.60,.223),(.72,.165),(.80,.130),(.90,.095)):
            tops=[self._probe(boot,(share*fl,y/200,.3),(0.,0.,-1.)) for y in range(-14,15)]
            self.assertAlmostEqual(max(p[2] for p in tops if p),BOOT_SOLE+top*fl+BOOT_UPPER,delta=.006,msg=share)
        for share,inner,outer in ((.13,.122,.126),(.30,.156,.140),(.40,.159,.158),(.50,.162,.179),(.60,.172,.192),(.72,.194,.184),(.80,.191,.173)):
            for out,edge in ((-1,inner),(1,outer)):
                sides=[self._probe(boot,(share*fl,out*.3,z/200),(0.,-out,0.)) for z in range(1,14)]
                self.assertAlmostEqual(max(out*p[1] for p in sides if p),edge*fl+BOOT_UPPER,delta=.005,msg=(share,out))

    def test_the_inside_of_the_boot_leaves_the_sole_for_the_arch(self):
        from body import pose_boot, ankle_height, FOOT, ANKLE_FROM_HEEL
        height=1.8; fl=FOOT*height
        for side,out in (('left',1),('right',-1)):
            boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,ankle_height(height)),(1.,0.,0.),0.,0.,0.,height,side)
            under=lambda share: self._probe(boot,(share*fl,-out*.1*fl,-.1),(0.,0.,1.))[2]
            self.assertGreater(under(.45),under(.72)+.005)

    def _edges(self,share,height=1.8):
        """How far out a left boot reaches (inner, outer; m) at a share of its length."""
        from body import boot_parts
        bars=[row[:3] for row in boot_parts(height,'left') if not row[4]]
        back,front=min(e[0]-r for *two,r in bars for e in two),max(e[0]+r for *two,r in bars for e in two)
        x=back+share*(front-back); out=[]
        for a,b,r in bars:
            for n in range(201):
                c=[p+n/200*(q-p) for p,q in zip(a,b)]; w=r*r-(c[0]-x)**2
                if w>0: out+=[c[1]-math.sqrt(w),c[1]+math.sqrt(w)]
        return min(out),max(out),front-back

    def test_every_stud_grows_out_of_the_sole_inside_its_edge(self):
        import importlib.util, os
        from body import boot_parts
        spec=importlib.util.spec_from_file_location('soles',os.path.join(os.path.dirname(os.path.abspath(__file__)),'tools/viz/soles.py'))
        soles=importlib.util.module_from_spec(spec); spec.loader.exec_module(soles)
        bars=[row[:3] for row in boot_parts(1.8,'left') if not row[4]]; back=min(e[0]-r for *two,r in bars for e in two); long=self._edges(.5)[2]
        own=[(a,b,r,r) for a,b,r,_,stud in boot_parts(1.8,'left') if stud]
        for name in (*soles.SOLES,'the engine'):
            for a,b,r,q in own if name=='the engine' else [bar for _,stud in soles.studs(name,1.8,'left') for bar in stud]:
                for (x,y,_),w in ((a,r),(b,q)):
                    low,high,_=self._edges((x-back)/long); self.assertGreater(min(y-w-low,high-y-w),0.,(name,x,y))

    def test_ten_soles_are_drawn_and_none_plays_differently(self):
        import importlib.util, inspect, os, physics_clock, body, ball
        from body import boot_parts, STUDS, FOOT, ankle_height
        spec=importlib.util.spec_from_file_location('soles',os.path.join(os.path.dirname(os.path.abspath(__file__)),'tools/viz/soles.py'))
        soles=importlib.util.module_from_spec(spec); spec.loader.exec_module(soles)
        self.assertEqual(len(soles.SOLES),10); self.assertEqual({soles.sole_of(f'p{n}') for n in range(200)},set(soles.SOLES))
        fl=FOOT*1.8; sole=-ankle_height(1.8)
        for name,studs in soles.SOLES.items():
            self.assertTrue(10<=len(studs)<=13,name); self.assertEqual(sum(at<.35 for at,*_ in studs),4 if name!='forked' else 5,name)
            for n,(at,across,*_) in enumerate(studs):
                for a,b,*_ in studs[:n]: self.assertGreater(math.hypot(at-a,across-b)*fl,.02,name)
            for side in ('left','right'):
                parts=[bar for _,bars in soles.studs(name,1.8,side) for bar in bars]
                self.assertAlmostEqual(min(min(a[2]-r,b[2]-q) for a,b,r,q in parts),sole-STUDS)       # as long as the engine's own
                self.assertGreater(max(max(a[2],b[2]) for a,b,*_ in parts),sole)                    # and grown out of the plate
        for module in (physics_clock,body,ball): self.assertFalse('sole_of' in inspect.getsource(module))    # the match never asks which

    def test_studs_stand_out_of_the_sole_and_sink_into_the_turf(self):
        from body import fit_boot, boot_parts, ankle_height, STUDS
        for side in ('left','right'):
            studs=[row[4] for row in boot_parts(1.8,side)]
            for lift in (0.,.1):
                boot=fit_boot((0.,0.,ankle_height(1.8)+lift),(1.,0.,0.),0.,0.,0.,1.8,side)
                low={kind:min(end[2]-r for (*ends,r),stud in zip(boot,studs) if stud==kind for end in ends) for kind in (False,True)}
                self.assertAlmostEqual(low[False],lift); self.assertAlmostEqual(low[True],lift-STUDS)

    def _meets(self,parts,swing,ball,speed=15.):
        """How a ball is met by a boot moving at ``speed`` along ``swing``."""
        from ball import MovingContact, BallState, step_ball_with_events
        zones=tuple(MovingContact('p',tuple((p+q)/2 for p,q in zip(a,b)),tuple(speed*w for w in swing),r,'left_foot',1.,
                                  axis=tuple((p-q)/2 for p,q in zip(a,b))) for a,b,r in parts)
        state=BallState(ball)
        for _ in range(24):
            state,events=step_ball_with_events(state,players=zones)
            hit=next((e for e in events if e['kind']=='player_contact'),None)
            if hit: return hit
        return None

    def test_a_flat_side_foot_pass_leaves_as_it_does_off_real_feet(self):
        # A ball on the turf met by the inside of a flat foot, swung square to
        # that edge: the foot's own slopes push it towards the toes and up. How
        # far, in degrees, on the mean of 91 scanned feet in a boot; one foot
        # differs from another by 2-8. Friction then takes up to 11 off that.
        from ball import BALL_RADIUS
        from body import pose_boot, ankle_height, FOOT, ANKLE_FROM_HEEL
        height=1.8; fl=FOOT*height
        for side,out in (('left',1),('right',-1)):
            boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,ankle_height(height)),(1.,0.,0.),0.,0.,0.,height,side)
            inner=[max((p for p in (self._probe(boot,(share*fl,-out*.3,z/200),(0.,out,0.)) for z in range(1,12)) if p),key=lambda p:-out*p[1]) for share in (.13,.72)]
            along=math.atan2(out*(inner[1][1]-inner[0][1]),inner[1][0]-inner[0][0]); swing=(math.sin(along),-out*math.cos(along),0.)
            for share,aside,rise in ((.3,5.7,3.5),(.4,15.6,3.8),(.5,21.2,9.2),(.6,16.3,22.),(.7,4.7,31.9)):
                ball=(share*fl+.3*swing[0],inner[0][1]+.3*swing[1],BALL_RADIUS)
                x,y,z=self._meets(boot,swing,ball)['normal']
                off=math.degrees(math.atan2(out*(y*swing[0]-x*swing[1]),x*swing[0]+y*swing[1]))
                self.assertLess(abs(off-aside),9.,(side,share)); self.assertLess(abs(math.degrees(math.asin(z))-rise),13.,(side,share))

    def test_a_centimetre_along_the_boot_changes_a_strike_only_a_little(self):
        # A foot has no dents a ball can drop into. The sharpest turn a ball
        # takes from one spot to the next a centimetre on is 11 degrees at the
        # median of 91 scanned feet and 18 at nine in ten of them.
        from body import pose_boot, boot_parts, ankle_height, FOOT, ANKLE_FROM_HEEL
        height=1.8; fl=FOOT*height
        flat=pose_boot((ANKLE_FROM_HEEL*fl,0.,1.+ankle_height(height)),(1.,0.,0.),0.,0.,0.,height,'left')
        flat=[part for part,row in zip(flat,boot_parts(height,'left')) if not row[4]]      # studs do stand out
        surfaces=dict(inside=((0.,-1.,0.),lambda s: (s*fl,-.3,1.03)),outside=((0.,1.,0.),lambda s: (s*fl,.3,1.03)),
                      instep=((0.,0.,1.),lambda s: (s*fl,-.02,1.35)))
        for name,(swing,at) in surfaces.items():
            was=None
            for mm in range(round(200*fl),round(650*fl),10):
                normal=self._meets(flat,swing,at(mm/1000/fl))['normal']
                if was: self.assertLess(math.degrees(math.acos(min(1.,sum(a*b for a,b in zip(normal,was))))),15.,(name,mm))
                was=normal

    def test_the_toes_meet_a_ball_as_one_rounded_cap(self):
        # A boot closes round the toes. How far (degrees) a toe poke pushes a
        # ball on the turf to the side of the little toe, by how far across the
        # foot it meets it, on the mean of 91 scanned feet in a boot; scooping
        # under one, a step of 5.5 mm turns the push by 15 at most on nine in ten.
        from ball import BALL_RADIUS
        from body import pose_boot, ankle_height, FOOT, ANKLE_FROM_HEEL
        fl=FOOT*1.8
        for side,out in (('left',1),('right',-1)):
            boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,ankle_height(1.8)),(1.,0.,0.),0.,0.,0.,1.8,side)
            aside=lambda swing,ball: math.degrees(math.asin(out*self._meets(boot,swing,ball)['normal'][1]))
            for across,push in ((-.16,-4.),(-.08,6.),(0.,14.),(.06,18.),(.10,18.),(.14,21.)):
                self.assertLess(abs(aside((1.,0.,0.),(1.6*fl,out*across*fl,BALL_RADIUS))-push),8.,(side,across))
            under=[aside((0.,0.,1.),(1.02*fl,out*n/50*fl,.3)) for n in range(-10,9)]
            self.assertLess(max(abs(p-q) for p,q in zip(under,under[1:])),15.,side)

    def test_a_ball_under_the_ball_of_the_foot_is_not_pushed_sideways(self):
        # The studs reach it first, level from one edge of the sole to the other.
        from body import pose_boot, ankle_height, FOOT, ANKLE_FROM_HEEL
        fl=FOOT*1.8
        for side in ('left','right'):
            boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,1.+ankle_height(1.8)),(1.,0.,0.),0.,0.,0.,1.8,side)
            for share in (.6,.7,.8):
                for across in (-.08,-.04,0.,.04,.08):
                    normal=self._meets(boot,(0.,0.,-1.),(share*fl,across*fl,.7))['normal']
                    self.assertLess(abs(math.degrees(math.asin(normal[1]))),8.,(side,share,across))

    def test_a_touch_is_planned_from_the_tip_of_the_boot_not_its_middle(self):
        # The ball in front of a standing player lies against the boot's toes,
        # not inside the boot.
        import physics_clock as pc
        from ball import BALL_RADIUS, room
        from movement import PhysicalPlayer
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',PhysicalPlayer.stationary(0,0,20/105,0.,1.8),0.)
            x,y=player.position; ahead=pc.ball_goal('k',player,(x,y),0.,0.,(x+2.,y+.15))
            boots=[z for z in pc.body_zones('k',player,0.) if z.zone.endswith('_foot')]
            # Nor from a stud, which is only an edge of the sole.
            self.assertGreater(min(z.radius for z in pc.foot_points(boots)),.01)
            self.assertGreater(min(room(z,(*ahead,z.centre[2])) for z in boots),BALL_RADIUS-.001)

    def test_a_standing_player_can_put_the_sole_on_the_ball(self):
        import physics_clock as pc
        from ball import BallState, BALL_RADIUS
        from movement import PhysicalPlayer, PlayerIntent
        limits=PlayerContactTests.limits
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',PhysicalPlayer((20.,34.,0.,0.),0.,PlayerIntent((20.,34.),0.,0.,0.),mass=76.),0.)
            for ahead,aside in ((.45,-.12),(.45,.05),(.6,-.12),(.6,.05)):
                ball=BallState((20.+ahead,34.+aside,BALL_RADIUS))
                planned,_=pc.plan_sole_touch(ball,player,'k',lambda point:(0.,0.,0.),duration=.4,swing_limit=6.,quality=.8,
                                             delay=.05,limits=limits,time_origin=0.,surface=pc.DEFAULT_SURFACE)
                self.assertIsNotNone(planned.control,(ahead,aside))
                _,_,touch=pc.trace_live_pass(ball,{'k':planned},limits=limits,time_origin=0.,stop_at_rest=False,
                                             surface=pc.DEFAULT_SURFACE,max_ticks=120)
                self.assertEqual(touch['action'],'sole_control'); self.assertLess(touch['normal'][2],-.99)

    def test_left_and_right_boots_mirror(self):
        from body import boot_parts
        for (a,b,*kind),(a2,b2,*kind2) in zip(boot_parts(1.8,'left'),boot_parts(1.8,'right')):
            for (x,y,z),end in ((a,a2),(b,b2)): self.assertEqual((x,-y,z),end)
            self.assertEqual(kind,kind2)

    def test_shoe_size_follows_iso_conversions(self):
        from body import shoe_size
        self.assertEqual(shoe_size(1.8),dict(foot_mm=274,mondopoint=275,uk=9.5,us=10.5,eu=43.))
        sizes=[shoe_size(h/100) for h in range(160,206)]
        for a,b in zip(sizes,sizes[1:]):
            self.assertLessEqual(a['uk'],b['uk']); self.assertLessEqual(a['eu'],b['eu'])
        self.assertEqual((shoe_size(1.66)['uk'],shoe_size(1.99)['uk']),(7.,12.5))

    def test_a_boot_pressed_into_the_turf_is_still_posed(self):
        # A falling body can hold an ankle lower than any boot fits under.
        from body import fit_boot, boot_parts, ankle_height
        for side in ('left','right'):
            for low in (0.,.03,.06):
                for pitch,roll in ((0.,0.),(-.8,.3),(.3,-.3)):
                    boot=fit_boot((0.,0.,low),(1.,0.,0.),pitch,roll,0.,1.8,side)
                    self.assertEqual(len(boot),len(boot_parts(1.8,side)))
                    self.assertTrue(all(math.isfinite(v) for *ends,r in boot for end in ends for v in end))

    def test_standing_boot_rests_flat_and_turned_boot_stays_rigid(self):
        from body import fit_boot, pose_boot, boot_parts, TOE_EXTENSION
        for side in ('left','right'):
            self._boot_on_turf(side)

    def _boot_on_turf(self,side):
        from body import fit_boot, pose_boot, boot_parts, TOE_EXTENSION
        height=1.8; ankle=(0.,0.,.0822)
        toes,studs=([row[n] for row in boot_parts(height,side) for _ in (0,1)] for n in (3,4))
        flat=_ends(fit_boot(ankle,(1.,0.,0.),0.,0.,0.,height,side))
        for end in (BALL_IN,BALL_OUT,TIP,HEEL): self.assertAlmostEqual(flat[end][0][2],flat[end][1])
        lifted=(0.,0.,.2)
        for pitch in (-.8,-.3,.3):
            for roll in (-.3,0.,.3):
                for ankle_at in (ankle,lifted):
                    boot=_ends(fit_boot(ankle_at,(.6,.8,0.),pitch,roll,0.,height,side))
                    self.assertTrue(all(c[2]-r>=-1e-9 for (c,r),stud in zip(boot,studs) if not stud))
                    straight=_ends(pose_boot(ankle,(1.,0.,0.),0.,0.,0.,height,side))
                    rigid,ref=([c for (c,_),toe in zip(ends,toes) if not toe] for ends in (boot,straight))
                    for i in range(len(rigid)):
                        for j in range(i):
                            self.assertAlmostEqual(math.dist(rigid[i],rigid[j]),math.dist(ref[i],ref[j]))
                    # toes turn about the ball of the foot, never past 70°
                    # However far they bend, the toes stay on the foot at their roots.
                    for root,at in ((TOE_IN,BALL_IN),(TOE_IN,HEEL),(TOE_OUT,BALL_OUT),(TOE_OUT,HEEL),(TOE_IN,TIP)):
                        self.assertAlmostEqual(math.dist(boot[root][0],boot[at][0]),math.dist(straight[root][0],straight[at][0]))
        bent=_ends(pose_boot(ankle,(1.,0.,0.),-.8,0.,TOE_EXTENSION,height,side))
        over=_ends(pose_boot(ankle,(1.,0.,0.),-.8,0.,TOE_EXTENSION+.3,height,side))
        self.assertNotEqual(bent[TIP][0],over[TIP][0])
        # Bending the toes lifts them, on either foot.
        level=_ends(pose_boot(ankle,(1.,0.,0.),0.,0.,0.,height,side))
        raised=_ends(pose_boot(ankle,(1.,0.,0.),0.,0.,.5,height,side))
        self.assertGreater(raised[TIP][0][2],level[TIP][0][2]+.01)


def _steady(top, ticks=240):
    rows=_gait_run(top=top,target=(90.,34.),seconds=9.)
    return [r for r in rows if r[1]==top][-ticks:]


def _bone(zones,name,n=0):
    """[lower end, upper end] of a posed body's ``n``th bone of that name."""
    from physics_clock import on_bone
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


def _thigh(zones,side):
    """[knee, hip joint] of a posed body 1.8 m tall. A thigh's bar starts further
    in than the joint it swings on, along the line between the two."""
    from body import HIP_JOINT
    tops=[_bone(zones,s+'_thigh')[1] for s in ('left','right')]; knee,top=_bone(zones,side+'_thigh')
    middle=[(p+q)/2 for p,q in zip(*tops)]; out=HIP_JOINT*1.8/math.dist(top,middle)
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
    from physics_clock import on_bone
    return tuple((on_bone(z,s),z.radius) for z in zones if z.zone==side+'_foot' for s in (1.,-1.))


def _boot_pitch(ends):
    heel,ball=ends[HEEL][0],ends[BALL_IN][0]
    return math.degrees(math.atan2(ball[2]-heel[2],math.hypot(ball[0]-heel[0],ball[1]-heel[1])))


class StanceTests(unittest.TestCase):
    def test_spring_mass_bounce_is_continuous_and_matches_morin(self):
        from body import bounce, gait_timing, Gait, Foot
        foot=Foot((0.,0.))
        for speed in (3.,5.,8.,9.):
            _,period,duty=gait_timing(speed,1.8)
            z=[bounce(Gait(i/2000,foot,foot),speed,1.8) for i in range(2001)]
            self.assertLess(max(abs(a-b) for a,b in zip(z,z[1:])),.002)
            self.assertAlmostEqual(min(z),0.,places=4)          # mid-flight peak
        # Footballers' sprint: 109 ms contact at 4.49 steps/s gives about 4 cm.
        _,period,duty=gait_timing(9.,1.8)
        travel=max(bounce(Gait(i/1000,foot,foot),9.,1.8) for i in range(1000))
        self.assertTrue(.03<travel<.05,travel)

    def test_running_is_highest_in_flight_and_lowest_in_stance(self):
        # Pelvis travel: about 6-10 cm jogging, 4-6 cm sprinting.
        for top,low,high in ((3.5,.05,.09),(8.,.035,.06)):
            rows=_steady(top)
            z=[_pelvis(r) for r in rows]
            self.assertTrue(low<max(z)-min(z)<high,(top,max(z)-min(z)))
            self.assertEqual(_support(rows[z.index(max(z))]),'flight')
            self.assertEqual(_support(rows[z.index(min(z))]),'single')

    def test_walking_vaults_over_the_stance_leg(self):
        rows=_steady(1.4)
        z=[_pelvis(r) for r in rows]
        self.assertEqual(_support(rows[z.index(max(z))]),'single')
        # Measured walking travel is 4-5 cm (COM 4.4-4.8 cm at 1.2-1.6 m/s).
        self.assertTrue(.04<max(z)-min(z)<.055,max(z)-min(z))
        # Lowest around heel strike, when weight passes to the new leg.
        low=rows[z.index(min(z))][2]
        self.assertLess(min(abs(math.remainder(low.phase-at,1.)) for at in (0.,.5)),.1)
        # The weight transfer is smooth: vertical velocity changes gradually,
        # with the knee flexing up to 25° in the loading response.
        v=[(b-a)*240 for a,b in zip(z,z[1:])]
        self.assertLess(max(abs(b-a) for a,b in zip(v,v[1:])),.35)
        # Then, once the other foot bears weight, the trailing knee folds to
        # about 40° before its foot leaves (pre-swing, Perry & Burnfield).
        loading,trailing=[],[]
        for r in rows:
            for s,o in (('left','right'),('right','left')):
                foot,other=getattr(r[2],s),getattr(r[2],o)
                if foot.lift is None:
                    last=other.lift is None and other.landed>foot.landed
                    (trailing if last else loading).append(_knee_flexion(r[4],s))
        self.assertTrue(15<max(loading)<=25.5,max(loading))
        self.assertTrue(35<max(trailing)<45,max(trailing))

    def test_starting_from_standing_has_no_pelvis_jolt(self):
        # The first steps rephase the stride; the pelvis follows the new
        # rhythm smoothly and running takes over from walking without a kink.
        for top in (1.4,8.):
            rows=_gait_run(top=top,target=(90.,34.),seconds=1.5)
            z=[_pelvis(r) for r in rows]
            v=[(b-a)*240 for a,b in zip(z,z[1:])]
            self.assertLess(max(abs(x) for x in v),1.2,top)
            self.assertLess(max(abs(b-a) for a,b in zip(v,v[1:])),.45,top)

    def test_running_knee_bends_in_stance(self):
        rows=_steady(3.5)
        flexion=[_knee_flexion(r[4],s) for r in rows for s in ('left','right') if getattr(r[2],s).lift is None]
        # Runners peak near 45° at mid-stance, landing nearly under the body.
        self.assertTrue(38<max(flexion)<50,max(flexion))

    def test_stance_knee_never_locks_straight(self):
        # About 10° walking; running 17° at 2.78 m/s to 23° at 8.33 m/s at
        # touchdown and 17-20° at push-off (Willer et al. 2024), the same or
        # less at top speed: never straighter than those less a deviation.
        for top,least,most in ((1.4,9.5,12.),(3.5,14.5,21.),(8.,16.,26.2)):
            rows=_steady(top)
            flexion=[_knee_flexion(r[4],s) for r in rows for s in ('left','right') if getattr(r[2],s).lift is None]
            self.assertTrue(least<min(flexion)<most,(top,min(flexion)))

    def test_boot_strikes_on_its_heel_and_pushes_off_its_ball(self):
        from body import pose_boot
        level=_boot_pitch(_ends(pose_boot((0.,0.,.1),(1.,0.,0.),0.,0.,0.,1.8,'left')))
        # Foot-ground angle at touchdown: about 20° walking; joggers landing
        # under the body 5.5 ± 7.6° (Heiderscheit et al. 2011), and rearfoot
        # strikers over 8° (Altman & Davis 2012). The boot now rolls flat over
        # 50 ms, so this is the angle it lands at, not the one it snapped to.
        for top,low,high in ((1.4,10,20.001),(3.5,-2.,14.)):
            rows=_steady(top)
            pairs=list(zip(rows,rows[1:]))
            lands=[_boot_pitch(b[3]['left'])-level for a,b in pairs if a[2].left.lift is not None and b[2].left.lift is None]
            offs=[(_boot_pitch(a[3]['left'])-level,a[3]['left']) for a,b in pairs if a[2].left.lift is None and b[2].left.lift is not None]
            self.assertTrue(lands and offs)
            self.assertTrue(all(low<p<=high for p in lands),lands)
            for pitch,spheres in offs:
                self.assertLess(pitch,-5)
                # The toes stay on the turf, bent up at the ball of the foot.
                self.assertLess(spheres[TIP][0][2]-spheres[TIP][1],1e-4)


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


class AnkleTests(unittest.TestCase):
    """The boot moves on its shin as an ankle lets it, planted or swinging."""

    def test_a_swinging_boot_hangs_from_its_shin(self):
        # Runners' ankles go from about 20 degrees pointed at toe-off to near
        # neutral by mid-swing and stay there (Fukuchi et al. 2017).
        for top in (1.4,3.5,8.):
            for r in _steady(top):
                for side in ('left','right'):
                    foot=getattr(r[2],side)
                    if foot.lift is None: continue
                    s=(r[2].phase-foot.lift)/(foot.land-foot.lift); bend,_=_ankle_angles(r[4],side)
                    self.assertTrue(-50.5<bend<20.5,(top,s,bend))
                    if .5<s<.6: self.assertLess(abs(bend),10,(top,s))

    def test_a_heel_coming_up_to_push_off_does_not_dip(self):
        for kwargs in (dict(seconds=3.),dict(turn=(2.,(40.,60.)),seconds=4.5),dict(top=3.,seconds=4.)):
            highest={'left':0.,'right':0.}; dips=[]
            for t,_,gait,feet,_ in _gait_run(**kwargs):
                for side in highest:
                    foot=getattr(gait,side)
                    # (Landing on its toes it does come down.)
                    if foot.lift is not None or foot.landed is not None and t-foot.landed<.1: highest[side]=0.; continue
                    up=-_boot_pitch(feet[side]); highest[side]=max(highest[side],up)
                    dips.append((highest[side]-up,round(t,3),side))
            self.assertLess(max(dips)[0],1.5,(kwargs,max(dips)))

    def test_a_planted_heel_rises_before_the_ankle_runs_out(self):
        from body import stance_pitch, heel_up, roll_ankle, solve_limb, THIGH, SHIN
        height=1.8
        def bend(hip,pitch):
            ankle=roll_ankle((0.,0.),0.,pitch,height,'left')
            knee,end=solve_limb(hip,ankle,(1.,0.,0.),THIGH*height,SHIN*height)
            return math.degrees(pitch+math.atan2(knee[0]-end[0],knee[2]-end[2]))
        was=0.
        for i in range(60):
            # Deep over the foot, the hip coming forward past it.
            hip=(-.2+.01*i,0.,.62)
            pitch=heel_up(stance_pitch(hip,(0.,0.),0.,height,'left'),hip,(0.,0.),0.,height,'left')
            self.assertLessEqual(bend(hip,pitch),30.1,hip)
            # Its heel stays down while the ankle has range left, and comes up evenly.
            if bend(hip,0.)<30: self.assertEqual(pitch,0.)
            self.assertLess(abs(pitch-was),math.radians(6)); was=pitch
        self.assertLess(pitch,math.radians(-20))
        # A sharp turn at a run bends it no further either.
        rows=_gait_run(top=6.,target=(60.,34.),turn=(2.,(29.,60.)),seconds=3.2)
        for r in rows[430:]:
            for side in ('left','right'):
                if getattr(r[2],side).lift is None: self.assertLess(_ankle_angles(r[4],side)[0],36,r[0])

    def test_the_knee_points_over_the_boot(self):
        from body import connected_leg, bones
        import physics_clock as pc
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            low=pc.standing_contact_zones('p',(0.,0.,-.15),(0.,0.,0.),0.,1.8)
            low=tuple(replace(z,centre=(*z.centre[:2],.1)) if z.zone.endswith('_foot') else z for z in low)
            for side,out in (('left',1),('right',-1)):
                for turn,left in ((0,0),(20,0),(40,0),(70,25),(-30,0)):
                    yaw=math.radians(out*turn)
                    posed=low
                    for leg in ('left','right'):
                        posed=connected_leg(posed,low,leg,(1.,0.,0.),foot_forward=(math.cos(yaw),math.sin(yaw),0.) if leg==side else (1.,0.,0.),foot_pitch=(0.,1.))
                    posed=bones(posed,1.8,76.)
                    # The hip turns 45 degrees each way; the ankle takes the rest.
                    self.assertAlmostEqual(_ankle_angles(posed,side)[1],out*left,delta=3,msg=(side,turn))

    def test_after_a_jump_the_body_runs_on(self):
        import physics_clock as pc
        from movement import Jump, PhysicalPlayer
        limits=dict(top=5.,accel=4.,brake=5.,turn_rate=4.,side_speed=4.,back_speed=3.); dt=1/240
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',replace(PhysicalPlayer.stationary(0,0,20/105,0.,1.8),state=(20.,34.,5.,0.)).target((80.,34.),0.,0.),0.)
            jump=Jump(1.,2.6,.25); player=replace(player,jump=jump)
            knees,hands={'before':[],'after':[]},{'before':[],'after':[]}
            for i in range(480):
                t=i*dt
                # The jump it makes: it leaves off the step nearest the moment meant.
                jump=player.jump or jump
                when='before' if t<jump.launched_at else 'after' if t>=jump.landing_at else None
                # It waits out its recovery before it can jump again.
                self.assertEqual(player.jump is None,t>=jump.ready_at-1e-9,t)
                if when:
                    zones=pc.body_zones('k',player,t)
                    knees[when].append(_knee_flexion(zones,'left'))
                    hands[when].append(next(z.centre[0] for z in zones if z.zone=='left_hand')-player.position[0])
                player=player.advance(t,t+dt,**limits)
        for when in knees:
            self.assertGreater(max(knees[when])-min(knees[when]),60,when)
            self.assertGreater(max(hands[when])-min(hands[when]),.15,when)


class TurnTests(unittest.TestCase):
    """Turning on the spot, the feet step round and the body stays over them."""

    def _turned(self, degrees, rate=420):
        import physics_clock as pc
        from movement import PhysicalPlayer
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(rate),side_speed=4.,back_speed=5.); dt=1/240; rows=[]
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',PhysicalPlayer.stationary(0,0.,.3,0.,1.8),0.); spot=player.position
            for i in range(480):
                t=i*dt
                if i==48: player=player.target(spot,math.radians(degrees),t)
                player=player.advance(t,t+dt,**limits)
                rows.append((t+dt-.2,player,pc.body_zones('k',player,t+dt)))
        return rows

    def test_the_feet_step_round_with_the_body(self):
        # Healthy adults turn 180 degrees in 2-3 steps of about 120 degrees
        # when hurried, the foot on the side they turn to first (Khobkhun et al. 2023).
        for degrees in (90,-90,170,-170):
            rows=self._turned(degrees); first=None; steps=0
            for (_,was,_),(t,now,zones) in zip(rows,rows[1:]):
                for side in ('left','right'):
                    a,b=getattr(was.gait,side),getattr(now.gait,side)
                    if a.lift is None and b.lift is not None: first,steps=first or side,steps+1
                    if b.lift is not None: continue
                    # A planted boot stays as it was put and the hips go no further than they turn.
                    if a.lift is None: self.assertEqual(a.yaw,b.yaw,(degrees,t,side))
                    self.assertLess(abs(math.degrees(math.remainder(now.facing-b.yaw,math.tau))),45.5,(degrees,t,side))
                    # (The plane of a leg all but straight is not to be told.)
                    if _knee_flexion(zones,side)>5: self.assertLess(abs(_ankle_angles(zones,side)[1]),10,(degrees,t,side))
            self.assertEqual(first,'left' if degrees>0 else 'right',degrees)
            self.assertIn(steps,(2,3,4),degrees)
            for t,player,_ in rows:
                off=abs(math.degrees(math.remainder(player.facing-math.radians(degrees),math.tau)))
                if t>1.: self.assertLess(off,1,(degrees,t))
                if t>1.3:
                    for side in ('left','right'):
                        self.assertIsNone(getattr(player.gait,side).lift)
                        self.assertLess(abs(math.degrees(math.remainder(player.facing-getattr(player.gait,side).yaw,math.tau))),23,(degrees,side))

    def test_a_turning_foot_clears_the_turf(self):
        rows=self._turned(170)
        for side in ('left','right'):
            low=[min(_lowest(z) for z in zones if z.zone==side+'_foot') for _,_,zones in rows]
            self.assertGreater(max(low),.03,side)
            self.assertGreater(min(low),-.005,side)

    def test_the_body_turns_evenly_and_its_arms_go_with_it(self):
        from physics_clock import _from_frame
        for degrees in (90,170):
            rows=self._turned(degrees)
            rates=[math.degrees(math.remainder(b[1].facing-a[1].facing,math.tau))*240 for a,b in zip(rows,rows[1:])]
            on=[r for r in rates if r>1]
            self.assertGreater(min(on[5:-5]),60,degrees)      # it does not stop to wait for a foot
            for side in ('left','right'):
                hand=[]
                for _,p,zones in rows:
                    x,y,_=(a-b for a,b in zip(next(z.centre for z in zones if z.zone==side+'_hand'),(*p.position,0.)))
                    c,s=math.cos(p.facing),math.sin(p.facing); hand.append((c*x+s*y,c*y-s*x))
                self.assertGreater(max(math.dist(h,hand[0]) for h in hand),.1,(degrees,side))
                self.assertLess(math.dist(hand[-1],hand[0]),.03,(degrees,side))


class JumpTests(unittest.TestCase):
    """A jumping body springs, flies and lands with its legs and arms."""

    def _jumped(self, speed, up=2.8, ahead=.6, push=(0.,0.)):
        """(s, player, zones) of a jump meant to leave ``ahead`` s after .5 s."""
        import physics_clock as pc
        from movement import Jump, PhysicalPlayer, PlayerIntent
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.); dt=1/240; rows=[]
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            player=PhysicalPlayer((30.,34.,speed,0.),0.,PlayerIntent((90. if speed else 30.,34.),0.,0.,0.))
            player=pc.with_gait('k',replace(player,capacity=dict(top=speed,side_speed=speed/2,back_speed=speed/2)) if speed else player,0.)
            for i in range(480):
                t=i*dt
                if i==120: player=replace(player,jump=Jump(t+ahead,up,.25,push))
                player=player.advance(t,t+dt,**limits)
                rows.append((t+dt,player,pc.body_zones('k',player,t+dt)))
        return rows

    def _flight(self, rows):
        """The rows between the last foot leaving the turf for the jump and the first one back."""
        air=[i for i,(t,p,_) in enumerate(rows) if t>.6 and p.gait.hop and len(p.gait.hop)>2]
        self.assertTrue(air)
        self.assertEqual(air,list(range(air[0],air[-1]+1)))
        return air[0],air[-1]

    def test_a_standing_jump_dips_springs_and_lands_softly(self):
        rows=self._jumped(0.); off,on=self._flight(rows)
        knee=[max(_knee_flexion(z,s) for s in ('left','right')) for _,_,z in rows]
        hips=[p.gait.rise[0] for _,p,_ in rows]
        # Push-offs bend the knee 70-97 degrees at the deepest and all but straighten it.
        self.assertTrue(55<max(knee[:off])<105,max(knee[:off]))
        self.assertLess(knee[off],35)
        # In the air it bends again, and reaches for the turf nearly straight
        # (19-24 degrees at contact, 69-93 at the deepest after headers).
        self.assertGreater(max(knee[off:on]),40)
        self.assertLess(knee[on],40)
        self.assertTrue(50<max(knee[on:on+120])<110,max(knee[on:on+120]))
        # As high as it was meant to go, and a jump's flight long.
        self.assertAlmostEqual(max(hips),2.8**2/2/9.81,delta=.04)
        self.assertTrue(.45<rows[on][0]-rows[off][0]<.65)
        self.assertLess(abs(hips[-1]),.03)

    def test_both_boots_hang_alike_in_a_standing_jump(self):
        rows=self._jumped(0.); off,on=self._flight(rows)
        for _,_,zones in rows[off:on]:
            low=[min(_lowest(z) for z in zones if z.zone==s+'_foot') for s in ('left','right')]
            self.assertAlmostEqual(*low,delta=.01)

    def test_a_jump_swings_the_arms(self):
        # Back as the body dips and up as it leaves the turf (Lees et al. 2004).
        for speed in (0.,5.):
            rows=self._jumped(speed,2.6); off,on=self._flight(rows)
            for side in ('left','right'):
                hand=[tuple(a-b for a,b in zip(next(z.centre for z in zones if z.zone==side+'_hand'),(*p.position,p.gait.rise[0]))) for _,p,zones in rows]
                if not speed: self.assertLess(min(h[0] for h in hand[120:off]),-.12,side)
                self.assertGreater(max(h[2] for h in hand[off:on]),1.05,(speed,side))
                self.assertGreater(max(math.dist(h,hand[off]) for h in hand[off:on]),.1,(speed,side))

    def _elbows(self, zones):
        """(how far the upper arm is up from hanging, how far the elbow is bent), degrees, left and right."""
        from body import arm_joints
        out=[]
        for side in ('left','right'):
            shoulder,elbow,wrist=arm_joints(zones,side)
            upper,fore=(tuple(b-a for a,b in zip(*ends)) for ends in ((shoulder,elbow),(elbow,wrist)))
            out.append((math.degrees(math.acos(-upper[2]/math.hypot(*upper))),math.degrees(math.acos(max(-1.,min(1.,sum(u*f for u,f in zip(upper,fore))/math.hypot(*upper)/math.hypot(*fore)))))))
        return out

    def test_arms_are_up_and_bent_in_the_air(self):
        # For balance and to keep others off (Kristensen et al. 2004; the upper
        # arm at or above the shoulder in most elbows to the head, BJSM 2004).
        for speed in (0.,4.):
            rows=self._jumped(speed,2.8); off,on=self._flight(rows)
            for up,bent in self._elbows(rows[(off+on)//2][2]):
                self.assertGreater(up,35.,speed); self.assertLess(up,125.,speed)
                self.assertGreater(bent,45.,speed); self.assertLess(bent,130.,speed)

    def test_no_two_players_hold_their_arms_alike_in_the_air(self):
        from body import Gait, arm_swing, movement_style, steady_gait
        def held(key):
            gait=replace(steady_gait((0.,0.),(0.,0.),0.,1.8,0.,0.,movement_style(key)),thrown=(1.,0.),aloft=1.,hop=(2.8,0.,1.))
            swing=arm_swing(gait,1.8); return [swing[side][3] for side in ('left','right')]
        players=[held(f'p{n}') for n in range(40)]
        lifts=[l for pair in players for l in pair]
        self.assertGreater(max(lifts)-min(lifts),math.radians(40))
        self.assertGreater(sum(abs(l-r)>math.radians(10) for l,r in players),15)

    def test_the_elbows_drive_back_through_the_flight(self):
        from body import arm_joints
        for speed in (0.,4.):
            rows=self._jumped(speed,2.8); off,on=self._flight(rows)
            for side in ('left','right'):
                early,late=(arm_joints(rows[i][2],side) for i in (off+(on-off)//5,off+(on-off)*4//5))
                self.assertGreater((early[1][0]-early[0][0])-(late[1][0]-late[0][0]),.06,(speed,side))

    def _held_in_the_air(self, at=1., up=2.8, **player):
        """How (lifted, bent) each arm is halfway up a standing jump that leaves about ``at`` s."""
        import physics_clock as pc
        from movement import Jump, PhysicalPlayer, PlayerIntent
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.); dt=1/240
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',PhysicalPlayer((30.,34.,0.,0.),0.,PlayerIntent((30.,34.),0.,0.,0.),**player),0.); top=0.
            for i in range(round((at+.9*up/9.81)*240)):
                if i==round((at-.5)*240): p=replace(p,jump=Jump(at,up,.25,(0.,0.)))
                p=p.advance(i*dt,(i+1)*dt,**limits)
            return self._elbows(pc.body_zones('k',p,(i+1)*dt))

    def test_no_two_jumps_by_one_player_are_the_same(self):
        def spread(**player):
            held=[self._held_in_the_air(at,**player) for at in (.8,.95,1.1,1.25,1.4)]
            return sum(max(h[s][n] for h in held)-min(h[s][n] for h in held) for s in (0,1) for n in (0,1))/4
        clumsy,steady=spread(balance=25,freshness=.7),spread(balance=95)
        self.assertGreater(clumsy,12.)
        self.assertGreater(steady,1.)
        self.assertGreater(clumsy,1.8*steady)       # precise ones are more controlled

    def test_a_harder_jump_swings_the_arms_higher(self):
        # The arms give a jump about a tenth of its speed (Lees et al. 2004).
        little,big=(sum(a[0] for at in (.8,.95,1.1,1.25) for a in self._held_in_the_air(at,up=up,balance=90))/8 for up in (1.4,3.))
        self.assertGreater(big,little+10.)

    def test_a_knock_in_the_air_does_not_drop_the_arms(self):
        rows=self._jumped(0.,2.8); off,on=self._flight(rows); player=rows[off+30][1]; t=rows[off+30][0]
        import physics_clock as pc
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            player=player.pushed([((0.,20.),1.2,0.)],t,1/240)
            self.assertIsNotNone(player.sway)
            for n in range(30): player=player.advance(t+n/240,t+(n+1)/240,**limits)
            for up,_ in self._elbows(pc.body_zones('k',player,t+30/240)): self.assertGreater(up,35.)

    def _pushed_off(self, push, speed=0., **player):
        """(time, player, trunk's lean (ahead, left) degrees) of a jump with that sideways push."""
        import physics_clock as pc
        from body import trunk_axis
        from movement import Jump, PhysicalPlayer, PlayerIntent
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.); rows=[]
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',PhysicalPlayer((30.,34.,speed,0.),0.,PlayerIntent((60.,34.) if speed else (30.,34.),0.,0.,speed),**player),0.)
            for i in range(360):
                if i==96: p=replace(p,jump=Jump(.9,2.8,.25,push))
                p=p.advance(i/240,(i+1)/240,**limits); up=trunk_axis(pc.body_zones('k',p,(i+1)/240))
                rows.append(((i+1)/240,p,[math.degrees(math.atan2(up[n],up[2])) for n in (0,1)]))
        return rows

    def test_the_legs_build_a_push_to_the_side_before_they_leave_the_turf(self):
        for push in ((0.,1.5),(-1.5,0.),(1.,-1.)):
            rows=self._pushed_off(push)
            fly=[n for n,(_,p,_) in enumerate(rows) if p.gait.hop and len(p.gait.hop)>2]
            got=rows[fly[0]+2][1].state[2:]
            for v,w in zip(got,push): self.assertAlmostEqual(v,w,delta=.12*math.hypot(*push),msg=push)
            jolts=[math.dist(b[1].state[2:],a[1].state[2:]) for a,b in zip(rows[:fly[2]],rows[1:])]
            self.assertLess(max(jolts),.15*math.hypot(*push),push)

    def test_a_pushed_jump_goes_where_it_was_foretold(self):
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.)
        for push in ((0.,1.5),(1.5,0.),(-.8,0.)):
            rows=self._pushed_off(push); t,top,_=next(r for r in rows if r[1].gait.hop and len(r[1].gait.hop)>2 and r[1].gait.rise[1]<=0)
            for n in (100,150,172):         # before, in the dip and as it drives
                at,p,_=rows[n]; said=p.advance(at,t,**limits).position
                self.assertLess(math.dist(said,top.position),.06,(push,n))

    def test_the_trunk_leans_the_way_it_jumps(self):
        def lean(push):
            rows=self._pushed_off(push); fly=[r for r in rows if r[1].gait.hop and len(r[1].gait.hop)>2]
            return fly[len(fly)//2][2]
        for push in ((1.5,0.),(-1.5,0.),(0.,1.5),(0.,-1.5)):
            tilt=lean(push); along=sum(t*v for t,v in zip(tilt,push))/1.5; across=abs(tilt[0]*push[1]-tilt[1]*push[0])/1.5
            self.assertTrue(5.<along<25.,(push,tilt)); self.assertLess(across,3.,(push,tilt))
        self.assertLess(math.hypot(*lean((0.,0.))),2.)

    def test_a_running_jump_leaves_off_one_foot_with_its_legs_apart(self):
        for speed in (3.,5.):
            rows=self._jumped(speed,2.6); off,on=self._flight(rows)
            was=rows[off-1][1].gait
            self.assertEqual(sum(f.lift is None for f in (was.left,was.right)),1,speed)
            feet=[[next(z.centre[0] for z in zones if z.zone==s+'_foot') for s in ('left','right')] for _,_,zones in rows[off:on]]
            self.assertGreater(max(abs(a-b) for a,b in feet),.35,speed)
            # The player keeps running once it is down.
            self.assertGreater(rows[-1][1].state[2],.9*speed)

    def test_a_jump_is_as_high_as_meant_when_it_is_meant_to(self):
        # A runner can only leave off a foot it has down, so it goes a little
        # sooner or later than the moment asked for and is still near its top.
        for speed in (0.,3.,5.):
            for ahead in (.5,.7):
                rows=self._jumped(speed,2.6,ahead); top=.5+ahead+2.6/9.81
                then=min(rows,key=lambda r:abs(r[0]-top))[1].gait.rise[0]
                self.assertAlmostEqual(then,2.6**2/2/9.81,delta=.08,msg=(speed,ahead))

    def test_a_walker_fits_its_last_steps_to_the_moment_it_jumps(self):
        # It steps quicker, holds back or stops rather than leaving on
        # whichever step comes round: up to 280 ms and 47 cm off before.
        for speed,ahead in ((.8,.75),(1.2,.75),(1.2,.8),(1.6,1.),(2.,1.2),(2.4,1.3)):
            rows=self._jumped(speed,2.6,ahead); off,_=self._flight(rows); top=.5+ahead+2.6/9.81
            then=min(rows,key=lambda r:abs(r[0]-top))[1].gait.rise[0]
            self.assertLess(abs(rows[off][0]-.5-ahead),.16,(speed,ahead)); self.assertAlmostEqual(then,2.6**2/2/9.81,delta=.16,msg=(speed,ahead))

    def test_only_jumps_there_is_time_and_force_for_are_planned(self):
        # Legs need about half a second to dip and spring from standing, a
        # step to come to it running, and have less of a contact the faster they go.
        import physics_clock as pc
        from body import running_spring
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            stands,runs=(self._jumped(speed)[100][1] for speed in (0.,7.))
        self.assertTrue(.3<stands.jump_lead(2.6)<.6,stands.jump_lead(2.6))
        self.assertTrue(.1<runs.jump_lead(2.6)<.3,runs.jump_lead(2.6))
        self.assertEqual(replace(stands,gait=None).jump_lead(2.6),0.)
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420))
        plan=lambda player: pc.takeoff_jump(player,.42,1.2,.4,3.,'one',limits)
        self.assertLessEqual(plan(runs).speed,running_spring(7.,runs.height,runs.gait.style)+1e-6)
        self.assertGreater(plan(replace(runs,gait=None)).speed,2.7)

    def test_one_with_no_time_to_spring_leaves_later(self):
        rows=self._jumped(0.,2.6,0.); off,_=self._flight(rows)
        self.assertTrue(.25<rows[off][0]-.5<.6,rows[off][0])

    def test_nothing_jumps_as_a_jump_starts_or_ends(self):
        for speed in (0.,3.,6.):
            rows=self._jumped(speed,2.6)
            for (_,a,za),(t,b,zb) in zip(rows,rows[1:]):
                for one,two in zip(za,zb):
                    moved=math.dist([y-x for x,y in zip((*a.position,0.),one.centre)],[y-x for x,y in zip((*b.position,0.),two.centre)])
                    self.assertLess(moved,.09,(speed,round(t,3),two.zone))

    def test_a_jump_looked_ahead_to_is_the_one_it_makes(self):
        # Headers are planned from a look ahead.
        import physics_clock as pc
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.)
        for speed in (0.,5.):
            rows=self._jumped(speed,2.6)
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
                start=rows[120][1]; at=.5+.6+2.6/9.81
                ahead=pc.body_zones('k',start.advance(rows[120][0],at,**limits),at)
            live=min(rows,key=lambda r:abs(r[0]-at))[2]
            one,two=(next(z.centre for z in zones if z.zone=='head') for zones in (ahead,live))
            self.assertLess(math.dist(one,two),.08,speed)


class LeanTests(unittest.TestCase):
    def test_trunk_leans_with_the_push(self):
        from body import RUNNING_LEAN
        rows=_gait_run(target=(30.,34.),seconds=4.)
        at=lambda t: min(rows,key=lambda r:abs(r[0]-t))
        # Accelerating at 4 m/s² while running: atan(4/g) plus the running lean.
        self.assertAlmostEqual(at(1.25)[2].lean[0],math.atan2(4.,9.81)+RUNNING_LEAN,delta=math.radians(1.5))
        # Braking at 5 m/s² leans back, as far as the trunk extends (20°).
        self.assertLess(at(2.5)[2].lean[0],math.radians(-15))
        self.assertGreaterEqual(at(2.5)[2].lean[0],math.radians(-20)-1e-9)
        # Standing still it is upright.
        self.assertLess(abs(at(3.9)[2].lean[0]),math.radians(.5))
        for a,b in zip(rows,rows[1:]):
            heads=[next(z.centre for z in r[4] if z.zone=='head') for r in (a,b)]
            self.assertLess(math.dist(*heads)*240,2*8.)

    def test_steady_running_leans_slightly_forward_and_walking_stays_upright(self):
        from body import RUNNING_LEAN
        self.assertAlmostEqual(_steady(8.,10)[-1][2].lean[0],RUNNING_LEAN,delta=math.radians(.5))
        self.assertLess(abs(_steady(1.4,10)[-1][2].lean[0]),math.radians(.5))

    def test_body_leans_into_a_turn(self):
        rows=_gait_run(turn=(2.,(40.,60.)))
        turning=[r for r in rows if 2.75<r[0]<4.]
        for r in turning:
            # Turning left: the trunk tilts left (negative right lean), and
            # the head sits inside the pelvis on the turn's side.
            self.assertLess(r[2].lean[1],math.radians(-10))
            head=next(z.centre for z in r[4] if z.zone=='head')
            torso=next(z.centre for z in r[4] if z.zone=='torso')
            facing=math.atan2(*reversed(r[2].velocity))
            left=(-math.sin(facing),math.cos(facing))
            self.assertGreater(sum((h-t)*l for h,t,l in zip(head,torso,left)),.1)


class ArmSwingTests(unittest.TestCase):
    def test_arms_swing_against_the_legs(self):
        for top in (1.4,8.):
            rows=_steady(top)
            pairs=list(zip(rows,rows[1:]))
            lands=[b for a,b in pairs if a[2].left.lift is not None and b[2].left.lift is None]
            self.assertTrue(lands)
            for r in lands:
                # Left foot lands ahead: left arm back, right arm forward.
                left,right,_,_=r[2].arms
                self.assertLess(left,0.); self.assertGreater(right,0.)

    def test_shoulder_range_and_elbow_bend_follow_the_gait(self):
        import math
        for top,low,high,elbow in ((1.4,20,35,35),(3.5,55,70,92),(8.,85,105,92)):
            rows=_steady(top)
            angles=[r[2].arms for r in rows]
            rom=math.degrees(max(a[0] for a in angles)-min(a[0] for a in angles))
            # Walkers swing about 25-30° of shoulder range; runners more.
            self.assertTrue(low<rom<high,(top,rom))
            self.assertAlmostEqual(math.degrees(angles[-1][2]),elbow,delta=1)
            for side,r in ((s,r) for s in ('left','right') for r in rows):
                shoulder,elbow_at,wrist=arm_joints(r[4],side)
                # The elbow only bends forward, wherever the upper arm swings:
                # the forearm turns up and ahead from the line of the arm.
                facing=math.atan2(*reversed(r[2].velocity))
                ahead=lambda a,b:(b[0]-a[0])*math.cos(facing)+(b[1]-a[1])*math.sin(facing)
                upper=(ahead(shoulder,elbow_at),elbow_at[2]-shoulder[2])
                fore=(ahead(elbow_at,wrist),wrist[2]-elbow_at[2])
                self.assertGreater(upper[0]*fore[1]-upper[1]*fore[0],0.,(top,side,r[0]))

    def test_hands_move_continuously(self):
        rows=_gait_run(target=(30.,34.),seconds=4.)
        hand=lambda r,s: next(z.centre for z in r[4] if z.zone==s+'_hand')
        for a,b in zip(rows,rows[1:]):
            for s in ('left','right'):
                self.assertLess(math.dist(hand(a,s),hand(b,s))*240,2*8.)


class StyleTests(unittest.TestCase):
    def test_styles_cluster_near_the_norm_within_bounds(self):
        from body import movement_style, STYLE_SPREAD, MAX_ASYMMETRY
        styles=[movement_style(f'p{i}') for i in range(3000)]
        for name,(norm,spread,limit) in STYLE_SPREAD.items():
            values=[getattr(s,name) for s in styles]
            z=[(v-norm)/spread for v in values]
            self.assertLessEqual(max(map(abs,z)),limit+1e-9,name)
            self.assertLess(abs(sum(z)/len(z)),.08,name)
            # Most players near the norm, few at the edges.
            self.assertGreater(sum(abs(x)<1 for x in z)/len(z),.62,name)
            self.assertLess(sum(abs(x)>1.5 for x in z)/len(z),.16,name)
        self.assertTrue(all(abs(s.arm_asymmetry)<=MAX_ASYMMETRY for s in styles))
        # Left-dominant swing is the more common, as measured.
        self.assertGreater(sum(s.arm_asymmetry>0 for s in styles),1.3*sum(s.arm_asymmetry<0 for s in styles))
        self.assertTrue(all(s.arm_width>=0 for s in styles))

    def test_independent_arms_and_stride_timing(self):
        from body import Style, steady_gait, arm_swing, gait_timing
        style=Style(shoulder_width=.2, elbow_difference=.1, arm_phase=.03, stride=1.08)
        for speed in (1.4, 3.5, 8.):
            gait=steady_gait((30.,34.),(speed,0.),0.,1.8,.25,style=style)
            arms=arm_swing(gait,1.8)
            self.assertAlmostEqual(arms['left'][1]-arms['right'][1],.1)
            self.assertAlmostEqual(arms['left'][3],.2)
            self.assertNotAlmostEqual(arms['left'][0],-arms['right'][0])
            stride,period,_=gait_timing(speed,1.8,style)
            self.assertAlmostEqual(stride,1.08*gait_timing(speed,1.8)[0])
            self.assertAlmostEqual(stride/period,speed)

    def test_style_is_fixed_per_player(self):
        from body import movement_style
        self.assertEqual(movement_style('Peppa'),movement_style('Peppa'))
        self.assertNotEqual(movement_style('Peppa'),movement_style('Finn'))

    def test_style_shapes_every_gait_within_anatomy(self):
        from body import Style, SHOULDER_FLEXION
        lopsided=Style(arm_swing=1.6,arm_asymmetry=.25,walk_elbow=math.radians(43),
                       run_elbow=math.radians(116),arm_width=math.radians(9.8),pelvis=1.4)
        for top in (1.4,3.5,8.):
            rows=_gait_run(top=top,target=(90.,34.),seconds=9.,style=lopsided)
            steady=[r for r in rows if r[1]==top][-240:]
            left=[r[2].arms[0] for r in steady]; right=[r[2].arms[1] for r in steady]
            # The left arm swings 25% more than the right at every speed.
            ratio=(max(right)-min(right))/(max(left)-min(left))
            self.assertAlmostEqual(ratio,.75,delta=.02)
            elbow=steady[-1][2].arms[2]
            self.assertAlmostEqual(elbow,lopsided.walk_elbow if top<2 else lopsided.run_elbow,delta=.01)
            for r in rows:
                for angle in r[2].arms[:2]:
                    self.assertTrue(SHOULDER_FLEXION[0]<=angle<=SHOULDER_FLEXION[1])
                # The hands never pass into the trunk.
                trunk=[z for z in r[4] if z.zone in ('torso','chest')]
                for side in ('left','right'):
                    hand=next(z for z in r[4] if z.zone==side+'_hand')
                    self.assertTrue(all(room(z,hand.centre)>0 for z in trunk),(top,r[0],side))
        # Through a sprint start, a stop and a turn the style stays continuous.
        for kw in (dict(target=(30.,34.),seconds=4.),dict(turn=(2.,(40.,60.)))):
            rows=_gait_run(style=lopsided,**kw)
            for a,b in zip(rows,rows[1:]):
                for s in ('left','right'):
                    ha=next(z.centre for z in a[4] if z.zone==s+'_hand'); hb=next(z.centre for z in b[4] if z.zone==s+'_hand')
                    self.assertLess(math.dist(ha,hb)*240,2*8.)


class GaitStyleTests(unittest.TestCase):
    def test_fifteen_presets_stay_inside_the_athlete_spread(self):
        from body import GAIT_STYLES, STYLE_SPREAD, MAX_ASYMMETRY, movement_style, STYLE
        self.assertEqual(len(GAIT_STYLES),15)
        for preset,centre in GAIT_STYLES.items():
            self.assertTrue(set(centre)<=set(STYLE_SPREAD),preset)
            for i in range(200):
                s=movement_style(f'p{i}',preset)
                for name,(norm,spread,limit) in STYLE_SPREAD.items():
                    self.assertLessEqual(abs(getattr(s,name)-norm),spread*limit+1e-12,(preset,name))
                self.assertLessEqual(abs(s.arm_asymmetry),MAX_ASYMMETRY)
            # Players of one style vary around its centre, not at it.
            self.assertNotEqual(movement_style('a',preset),movement_style('b',preset))
        self.assertEqual(movement_style('Peppa',None),movement_style('Peppa'))

    def test_body_and_standout_ability_tilt_the_style(self):
        from players import gait_weights
        # Position alone changes nothing.
        self.assertEqual(gait_weights(dict(pos='LW')),gait_weights(dict(pos='CB')))
        plain=gait_weights(dict(acceleration=80,flair=60))
        self.assertEqual(plain,gait_weights(dict(acceleration=50)))
        quick=gait_weights(dict(acceleration=99,flair=99))
        self.assertAlmostEqual(quick['quick_stepper']/plain['quick_stepper'],3.)
        self.assertAlmostEqual(quick['loose_elbows']/plain['loose_elbows'],3.)
        self.assertEqual(quick['stiff_hips'],plain['stiff_hips'])
        tall,short=gait_weights(dict(height=1.95)),gait_weights(dict(height=1.69))
        self.assertGreater(tall['long_strider']/short['long_strider'],3.)
        self.assertLess(tall['quick_stepper'],short['quick_stepper'])
        self.assertGreater(gait_weights(dict(traits=['physical']))['powerful'],gait_weights({})['powerful'])

    def test_every_squad_player_has_a_fixed_style(self):
        import collections
        from players import new, choose_gait_style
        from body import GAIT_STYLES
        players=new()['players']
        styles=collections.Counter(p['gait_style'] for p in players.values())
        self.assertTrue(set(styles)<=set(GAIT_STYLES))
        self.assertEqual(styles.most_common(1)[0][0],'textbook')
        self.assertGreaterEqual(len(styles),12)
        k,p=next(iter(players.items()))
        self.assertEqual(choose_gait_style(p,k),p['gait_style'])

    def test_style_reaches_the_moving_body(self):
        from movement import PhysicalPlayer
        from physics_clock import with_gait
        from body import movement_style
        player=PhysicalPlayer.stationary(0,0,.2,0.,1.8,'loose_elbows')
        self.assertEqual(with_gait('k',player,0.).gait.style,movement_style('k','loose_elbows'))

    def test_distinct_presets_stay_continuous_and_anatomical(self):
        from body import movement_style, SHOULDER_FLEXION
        for preset in ('powerful','quick_stepper','loose_elbows','off_beat'):
            style=movement_style('edge',preset)
            for kw in (dict(target=(30.,34.),seconds=4.),dict(turn=(2.,(40.,60.)),seconds=4.)):
                rows=_gait_run(style=style,**kw)
                for a,b in zip(rows,rows[1:]):
                    for angle in b[2].arms[:2]:
                        self.assertTrue(SHOULDER_FLEXION[0]<=angle<=SHOULDER_FLEXION[1])
                    for s in ('left','right'):
                        ha=next(z.centre for z in a[4] if z.zone==s+'_hand'); hb=next(z.centre for z in b[4] if z.zone==s+'_hand')
                        self.assertLess(math.dist(ha,hb)*240,2*8.,(preset,s))
                    self.assertTrue(all(_lowest(z)>=-1e-9 for z in b[4]),preset)


class PlacementTests(unittest.TestCase):
    def test_touchdown_distance_follows_walking_jogging_and_sprint_data(self):
        from body import touchdown_share, gait_timing
        # Sprint: the toe .24 of stature ahead (Garden et al., ISBS 2022),
        # the ankle .77 of a .152-stature foot behind it. Jogging: the heel 9 cm
        # ahead (Heiderscheit et al. 2011), the ankle .23 of a foot before it.
        # Both are measured from the centre of mass, which a runner's lean
        # carries .016 (jogging) and .024 (sprinting) of stature past the hip.
        for speed,ahead in ((1.34,.19),(3.,.085+.016),(9.,.123+.024)):
            _,period,duty=gait_timing(speed,1.8)
            self.assertAlmostEqual(touchdown_share(speed,1.8)*duty*period*speed/1.8,ahead,places=6)

    def test_body_inclines_over_its_feet(self):
        from body import placement, braking, HIP, RUNNING_LEAN
        v=(8.,0.)
        # Turning left at a/g = .5: the foot lands outside (right of) the body
        # by the hip height times a/g (a runner's steady lean pushes nothing).
        x,y=placement((RUNNING_LEAN,-math.atan(.5)),0.,v,1.8)
        self.assertAlmostEqual(y,-HIP*1.8*.5); self.assertAlmostEqual(x,0.)
        accelerating=placement((RUNNING_LEAN+math.atan(.4),0.),0.,v,1.8)[0]
        slowing=placement((RUNNING_LEAN-math.atan(.3),0.),0.,v,1.8)[0]
        self.assertLess(accelerating,0.); self.assertGreater(slowing,-accelerating)
        # Leaning back while backpedalling speeds the body up: not braking.
        self.assertEqual(braking((-math.atan(.3),0.),(-3.,0.),0.,1.8),0.)
        self.assertGreater(braking((-math.atan(.3),0.),(3.,0.),0.,1.8),.8)

    def test_both_feet_land_outside_a_body_leaning_into_a_curve(self):
        # The inside foot too: held to its side of the upright midline, neither side's feet would carry the lean.
        from body import landing_point, STYLE, RUNNING_LEAN, Gait, Foot
        for turn in (1,-1):
            gait=Gait(0.,Foot((0.,0.)),Foot((0.,0.)),(6.,0.),(RUNNING_LEAN,-turn*math.atan(.5)),style=STYLE)
            left,right=(turn*landing_point(gait,side,(0.,0.),(6.,0.),0.,1.8,0.)[1] for side in ('left','right'))
            self.assertLess(max(left,right),-.2,turn)
            self.assertGreater(turn*(left-right),0.)        # and do not cross

    def test_a_cut_drops_the_hips_in_and_tips_the_boots_on_edge(self):
        # Footballers' chests stay within about 10 degrees of upright in a 90 degree cut (PMC12952934), the
        # waist bending about 20 (PMC8766617); their boots meet the turf on edge (Driscoll, side-cut).
        from body import STUD_TIP, _unit
        from physics_clock import on_bone
        bends,tilts,ankles=[],[],[]
        for t,speed,gait,_,zones in _gait_run(turn=(2.,(40.,60.))):
            if not 2.<t<4.5: continue
            hips=[_bone(zones,side+'_thigh')[1] for side in ('left','right')]
            left=_unit((hips[0][0]-hips[1][0],hips[0][1]-hips[1][1],0.))
            angle=lambda v,way: math.atan2(sum(a*b for a,b in zip(v,way)),v[2])
            low,high=([sum(v)/2 for v in zip(*ends)] for ends in (hips,_bone(zones,'chest',1)))
            bends.append((t,-gait.lean[1],angle([b-a for a,b in zip(low,high)],left)))
            for side in ('left','right'):
                foot=getattr(gait,side)
                if foot.lift is not None: continue
                heel=[z for z in zones if z.zone==side+'_foot' and z.radius==STUD_TIP][0]
                a,b=on_bone(heel,1.),on_bone(heel,-1.); v=[y-x for x,y in zip(a,b)]
                if min(a[2],b[2])-STUD_TIP>.004: continue           # up on its toes
                if v[0]*left[0]+v[1]*left[1]<0: v=[-x for x in v]
                ankle,knee=_bone(zones,side+'_shin'); shin=[k-e for k,e in zip(knee,ankle)]
                tilts.append(abs(math.asin(v[2]/math.hypot(*v))))
                ankles.append(math.asin(sum(a*b for a,b in zip(shin,v))/math.hypot(*shin)/math.hypot(*v))*(1 if side=='left' else -1))
                self.assertGreater(min(_lowest(z) for z in zones if z.zone==side+'_foot'),-1e-3)
        self.assertGreater(max(tilts),math.radians(5))
        # The ankle's own range: about 23 degrees rolled in and 12 out, a little more as the heel comes up.
        self.assertLess(max(ankles),math.radians(18)); self.assertGreater(min(ankles),math.radians(-26))
        hard=max(b for _,b,_ in bends); first=next(row for row in bends if row[1]>.8*hard)
        self.assertLess(first[2],first[1]-math.radians(8))

    def test_turning_feet_land_outside_the_turn(self):
        rows=_gait_run(turn=(2.,(40.,60.)))
        pairs=list(zip(rows,rows[1:]))
        outside=[]
        for a,b in pairs:
            if 2.75<b[0]<4.25:
                for s in ('left','right'):
                    if getattr(a[2],s).lift is not None and getattr(b[2],s).lift is None:
                        foot=getattr(b[2],s).anchor
                        facing=math.atan2(*reversed(b[2].velocity))
                        left=(-math.sin(facing),math.cos(facing))
                        body=next(z.centre for z in b[4] if z.zone=='torso')
                        outside.append(sum((f-p)*l for f,p,l in zip(foot,body,left)))
        self.assertTrue(outside)
        # Turning left, the planted feet sit on the right, out of the turn.
        self.assertLess(sum(outside)/len(outside),-.05)

    def test_braking_lowers_the_body_and_plants_feet_ahead(self):
        rows=_gait_run(target=(30.,34.),seconds=4.)
        mean=lambda a,b: (lambda z: sum(z)/len(z))([_pelvis(r) for r in rows if a<r[0]<b])
        # Speeding up (1.0-1.6 s) against braking hard (2.0-2.9 s).
        self.assertTrue(all(r[2].lean[0]<0 for r in rows if 2.<r[0]<2.9))
        self.assertLess(mean(2.,2.9),mean(1.,1.6)-.015)


class DirectionTests(unittest.TestCase):
    def test_steps_shorten_sideways_and_backwards_within_step_rate(self):
        from body import heading_style, gait_timing, STYLE, SIDE_REACH, BACK_REACH, MAX_STEP_RATE
        reach=lambda d: heading_style(STYLE,(2*math.cos(d),2*math.sin(d)),0.).reach
        self.assertAlmostEqual(reach(0.),1.); self.assertAlmostEqual(reach(math.pi/2),SIDE_REACH)
        self.assertAlmostEqual(reach(math.pi),BACK_REACH)
        self.assertTrue(SIDE_REACH<reach(math.pi/4)<1.)
        for d in (0.,math.pi/4,math.pi/2,math.pi):
            for v in (1.,2.,4.,9.):
                stride,period,_=gait_timing(v,1.8,heading_style(STYLE,(v*math.cos(d),v*math.sin(d)),0.))
                self.assertLessEqual(2/period,MAX_STEP_RATE+1e-9)
                self.assertAlmostEqual(stride/period,v)

    def test_shuffle_backpedal_and_diagonal_keep_the_feet_apart_and_smooth(self):
        for target in ((20.,44.),(20.,24.),(10.,34.),(28.,40.)):
            rows=_gait_run(target=target,top=4.,seconds=4.)
            for a,b in zip(rows,rows[1:]):
                # Facing stays along +x: the left foot keeps left of the right.
                left,right=(sum(c[1] for c,_ in b[3][s])/len(b[3][s]) for s in ('left','right'))
                # A shuffle keeps its base; pulling up on a diagonal the feet may
                # pass as close as a walker's (8-9.5 cm between the ankles,
                # Arellano & Kram 2011) but never touch.
                self.assertGreater(left-right,.14 if target[0]<=20. else .08,(target,b[0]))
                legs=lambda s:[z for z in b[4] if z.zone.startswith(s) and z.zone.endswith(('foot','shin'))]
                self.assertTrue(not any(meeting(p,q) for p in legs('left_') for q in legs('right_')),(target,b[0]))
                for s in ('left','right'):
                    self.assertLess(max(math.dist(p,q) for (p,_),(q,_) in zip(a[3][s],b[3][s]))*240,20.,(target,b[0],s))
                # From the first step on, the pelvis never jolts: it moves at
                # most about 2 m/s, sinking into a stop (a jolt shows 3-8 m/s).
                self.assertLess(abs(_pelvis(b)-_pelvis(a))*240,2.5,(target,b[0]))
            # Shuffling and backpedalling hold a low, level athletic stance.
            steady=[_pelvis(r) for r in rows if 1.5<r[0]<2.5]
            if target[0]==20.:
                self.assertLess(max(steady)-min(steady),.045,target)
                self.assertGreater(1.-sum(steady)/len(steady),.06,target)


def _curve_run(radius, top, turn, seconds=8.):
    """Run a steady curve (turn +1 left, -1 right), facing along the travel.

    Returns the stance times of each foot after 5 s and the player at the end."""
    import physics_clock as pc
    from unittest.mock import patch
    from movement import PhysicalPlayer
    from dataclasses import replace
    from body import STYLE
    cx, cy = 50., 34.+turn*radius
    dt = 1/240
    limits = dict(top=top, accel=4., brake=5., turn_rate=None, side_speed=4., back_speed=5.6)
    player = pc.with_gait('k', PhysicalPlayer.stationary(50/105, 0., 34/68, 0., 1.8), 0.)
    player = replace(player, gait=replace(player.gait, style=STYLE))
    contacts, down = {'left': [], 'right': []}, {}
    with patch('physics_clock.CONNECTED_LEG_GEOMETRY', True):
        for i in range(round(seconds/dt)):
            t = i*dt
            (x, y), (vx, vy) = player.position, player.state[2:]
            a = math.atan2(y-cy, x-cx)+turn*.6
            target = (cx+radius*math.cos(a), cy+radius*math.sin(a)) if t > 2 else (x+20, y)
            facing = math.atan2(vy, vx) if math.hypot(vx, vy) > .5 else 0.
            player = player.target(target, facing, t)
            before = player.gait
            player = player.advance(t, t+dt, **limits)
            for side in contacts:
                was, now = getattr(before, side), getattr(player.gait, side)
                if was.lift is not None and now.lift is None: down[side] = t+dt
                if was.lift is None and now.lift is not None and down.get(side, 0) > 5:
                    contacts[side].append(t+dt-down[side])
        zones = pc.body_zones('k', player, t+dt)
    return contacts, player, zones


class CurveTests(unittest.TestCase):
    def test_inside_foot_stays_down_longer_in_a_curve(self):
        # Inside contact 6-12% longer than outside (Churchill et al. 2015;
        # Chang & Kram 2007; footballers 0.148 against 0.137 s, Filter et
        # al. 2020).
        for turn, inside, outside in ((1, 'left', 'right'), (-1, 'right', 'left')):
            contacts, _, _ = _curve_run(12., 6., turn)
            mean = lambda s: sum(contacts[s])/len(contacts[s])
            self.assertGreater(mean(inside), 1.05*mean(outside), turn)
            self.assertLess(mean(inside), 1.2*mean(outside), turn)

    def test_trunk_turns_into_the_curve_above_the_hips(self):
        from body import trunk_turn, gait_timing, TRUNK_ROTATION
        stride = gait_timing(6., 1.8)[1]
        for turn in (1, -1):
            # Over a stride the arms' swing turns the shoulders as far one way as the other.
            off = []
            for part in range(8):
                _, player, zones = _curve_run(12., 6., turn, 6.+part/8*stride)
                yaw = trunk_turn(player.gait)
                self.assertGreater(turn*yaw, math.radians(2)); self.assertLess(abs(yaw), TRUNK_ROTATION)
                right, left = _bone(zones, 'chest', 1)
                angle = math.atan2(left[1]-right[1], left[0]-right[0])-(player.facing+math.pi/2)
                off.append(math.remainder(angle-yaw, math.tau))
            # (The sideways lean tilts that axis too, by up to about 2°.)
            self.assertAlmostEqual(sum(off)/8, 0., delta=math.radians(2))
        # Running straight it stays square.
        from body import Gait, Foot
        self.assertEqual(trunk_turn(Gait(0., Foot((0., 0.)), Foot((0., 0.)), (8., 0.), (.1, 0.))), 0.)


class BalanceArmTests(unittest.TestCase):
    def test_outside_arm_lifts_in_a_turn_and_both_when_braking(self):
        from body import balance_arms, Gait, Foot, STYLE, RUNNING_LEAN, BALANCE_ARM
        from dataclasses import replace
        foot=Foot((0.,0.))
        still=Gait(0.,foot,foot,(8.,0.),(RUNNING_LEAN,0.))
        self.assertEqual(balance_arms(still,1.8),(0.,0.))
        # Turning left: the right arm is on the outside.
        left,right=balance_arms(replace(still,lean=(RUNNING_LEAN,math.radians(-20))),1.8)
        self.assertGreater(right,2*left); self.assertLessEqual(right,BALANCE_ARM)
        l2,r2=balance_arms(replace(still,lean=(RUNNING_LEAN,math.radians(20))),1.8)
        self.assertAlmostEqual(l2,right); self.assertAlmostEqual(r2,left)
        l3,r3=balance_arms(replace(still,lean=(RUNNING_LEAN-math.radians(20),0.)),1.8)
        self.assertGreater(l3,0.); self.assertAlmostEqual(l3,r3)
        # The forearm goes out with the upper arm, not hanging from it.
        from body import arm_swing
        self.assertGreater(arm_swing(replace(still,lean=(RUNNING_LEAN,math.radians(-20))),1.8)['right'][4],.9*right)
        # A well-balanced player corrects less than a poorly balanced one.
        from body import movement_style
        steady=replace(still,lean=(RUNNING_LEAN,math.radians(-20)))
        good=balance_arms(replace(steady,style=movement_style('k',balance=95)),1.8)
        poor=balance_arms(replace(steady,style=movement_style('k',balance=30)),1.8)
        self.assertLess(good[1],poor[1])

    def test_balance_attribute_reaches_the_body(self):
        from movement import PhysicalPlayer
        from physics_clock import with_gait
        from body import movement_style
        player=PhysicalPlayer.stationary(0,0,.2,0.,1.8,'textbook',90.)
        self.assertEqual(with_gait('k',player,0.).gait.style.arm_balance,movement_style('k','textbook',90.).arm_balance)

    def test_turning_arms_stay_continuous_clear_and_within_range(self):
        from body import SHOULDER_FLEXION
        rows=_gait_run(turn=(2.,(40.,60.)))
        for a,b in zip(rows,rows[1:]):
            for s in ('left','right'):
                ha=next(z.centre for z in a[4] if z.zone==s+'_hand'); hb=next(z.centre for z in b[4] if z.zone==s+'_hand')
                self.assertLess(math.dist(ha,hb)*240,2*8.)
                hand=next(z for z in b[4] if z.zone==s+'_hand')
                self.assertTrue(all(room(z,hand.centre)>0 for z in b[4] if z.zone in ('torso','chest')))
        # Mid-turn (left), the outside (right) hand is further from the trunk.
        mid=[r for r in rows if 2.75<r[0]<4.25]
        gap=lambda r,s: math.dist(next(z.centre for z in r[4] if z.zone==s+'_hand'),next(z.centre for z in r[4] if z.zone=='chest'))
        self.assertGreater(sum(gap(r,'right')-gap(r,'left') for r in mid)/len(mid),.03)


class BodyShapeTests(unittest.TestCase):
    """The collision body is one capsule per bone, as big as the player."""

    def body(self, height=1.8, mass=76.):
        import physics_clock as pc
        from movement import PhysicalPlayer, PlayerIntent
        player=pc.with_gait('a',PhysicalPlayer((20.,34.,0.,0.),0.,PlayerIntent((20.,34.),0.,0.,0.),height=height,mass=mass),0.)
        with unittest.mock.patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            return pc.body_zones('a',player,0.)

    def volume(self, zones, step=.02):
        """Litres inside any part, counted on a grid."""
        from ball import room
        inside=0
        spans=[[(min(z.centre[k]-abs((z.axis or (0.,)*3)[k])-z.radius for z in zones),max(z.centre[k]+abs((z.axis or (0.,)*3)[k])+z.radius for z in zones))][0] for k in range(3)]
        counts=[int((b-a)/step)+1 for a,b in spans]
        cells=set()
        for z in zones:
            axis=z.axis or (0.,)*3
            lo,hi=([math.floor((z.centre[k]-abs(axis[k])-z.radius-spans[k][0])/step) for k in range(3)],
                   [math.ceil((z.centre[k]+abs(axis[k])+z.radius-spans[k][0])/step) for k in range(3)])
            for i in range(lo[0],hi[0]+1):
                for j in range(lo[1],hi[1]+1):
                    for k in range(lo[2],hi[2]+1):
                        if (i,j,k) in cells: continue
                        p=tuple(spans[n][0]+(c+.5)*step for n,c in enumerate((i,j,k)))
                        if room(z,p)<0: cells.add((i,j,k))
        return len(cells)*step**3*1000

    def test_a_body_fills_as_much_space_as_its_mass(self):
        # A lean man's density is about 1.07 kg/L; hands and boots are a little big.
        for height,mass in ((1.8,62.),(1.8,76.),(1.8,95.),(1.68,64.),(1.95,90.)):
            with self.subTest(height=height,mass=mass):
                self.assertAlmostEqual(self.volume(self.body(height,mass))/(mass/1.07),1.,delta=.08)

    def test_shoulders_are_as_broad_as_a_mans(self):
        # 517 mm at 1.80 m (ANSUR II men), clear of the arms' swing.
        zones=[z for z in self.body() if z.zone=='chest']
        across=[abs(z.centre[1]-34.)+abs(z.axis[1])+z.radius for z in zones]
        self.assertAlmostEqual(2*max(across),.517,delta=.03)

    def test_a_shin_narrows_evenly_to_an_ankle_that_lies_to_the_inside(self):
        from ball import room
        from body import SHIN_INSIDE
        import physics_clock as pc
        real=pc.bones
        with patch.object(pc,'bones',lambda zones,height,mass,limbs: real(zones,height,mass)): zones=self.body()  # the norm's limbs
        for side,out in (('left',1.),('right',-1.)):
            shin,=(z for z in zones if z.zone==side+'_shin')
            low,top=pc.on_bone(shin,-1.),pc.on_bone(shin,1.); low=(low[0],low[1]+out*SHIN_INSIDE*1.8,low[2])
            def reach(up,way):
                at=tuple(a+up/math.dist(low,top)*(b-a) for a,b in zip(low,top)); far=0.
                while room(shin,(at[0],at[1]+far*way,at[2]))<0: far+=.0005
                return far
            # 91 scanned feet reach 43 mm to the inside and 30 to the outside of the
            # ankle 70-110 mm over the sole (Schuster et al.); the joint is 70 over it.
            for up in (.02,.04):
                self.assertAlmostEqual(reach(up,-out),.043,delta=.004); self.assertAlmostEqual(reach(up,out),.030,delta=.004)
            wide=[reach(.04*k,1.)+reach(.04*k,-1.) for k in range(1,11)]
            for a,b in zip(wide,wide[1:]): self.assertTrue(.001<b-a<.008,wide)

    def test_a_thigh_narrows_evenly_to_the_knee(self):
        from ball import room
        import physics_clock as pc
        real=pc.bones
        with patch.object(pc,'bones',lambda zones,height,mass,limbs: real(zones,height,mass)): zones=self.body()  # the norm's limbs
        thigh,=(z for z in zones if z.zone=='left_thigh'); shin,=(z for z in zones if z.zone=='left_shin')
        knee,hip=pc.on_bone(thigh,-1.),pc.on_bone(thigh,1.); long=math.dist(knee,hip)
        def girth(share):
            at=tuple(a+share*(b-a) for a,b in zip(knee,hip)); far=0.
            while room(thigh,(at[0]+far,at[1],at[2]))<0: far+=.0005
            return math.tau*far
        # Men of this size: 38.7 cm just above the knee and 57.9 just under the crotch (ANSUR II).
        self.assertAlmostEqual(girth(.11),.387,delta=.015); self.assertAlmostEqual(girth(.75),.579,delta=.02)
        self.assertLess(abs(pc.thick(thigh,-1.)-pc.thick(shin,1.)),.005)       # and no step at the knee

    def test_a_forearm_narrows_evenly_to_the_wrist(self):
        import physics_clock as pc
        real=pc.bones
        with patch.object(pc,'bones',lambda zones,height,mass,limbs: real(zones,height,mass)): zones=self.body()  # the norm's limbs
        upper,fore=(z for z in zones if z.zone=='left_arm')
        # Professionals' forearms are 27.2 cm round, a quarter of the way down, and their wrists 16.8 (JSMT 2019).
        self.assertAlmostEqual(math.tau*pc.thick(fore,.5),.272,delta=.01); self.assertAlmostEqual(math.tau*pc.thick(fore,-.9),.168,delta=.01)
        self.assertLess(0.,pc.thick(fore,1.)-pc.thick(upper,-1.)); self.assertLess(pc.thick(fore,1.)-pc.thick(upper,-1.),.007)     # an elbow is slimmer than the forearm's bulge below it

    def test_an_upper_arm_narrows_to_the_elbow_and_the_trunk_to_the_waist(self):
        # 1,774 men (ANSUR 1988): the arm is 33.5 cm round at the armpit and 27.7 at the
        # elbow; the trunk 99.1 at the chest, 92.6 below it and 86.2 at the waist.
        import physics_clock as pc
        for height,mass in ((1.7,66.),(1.8,76.),(1.92,90.)):
            zones=self.body(height,mass); upper=next(z for z in zones if z.zone=='left_arm')
            self.assertAlmostEqual(pc.thick(upper,-1.)/pc.thick(upper,.56),27.7/33.5,delta=.02)
            girth=lambda z: math.tau*z.radius+4*math.hypot(*z.axis)
            _,waist,ribs,chest=(girth(z) for z in zones if z.zone in ('torso','chest') and z.axis is not None and z.zone!='shoulders' and z.radius>.08)
            self.assertAlmostEqual(ribs/chest,92.6/99.1,delta=.015); self.assertAlmostEqual(waist/chest,86.2/99.1,delta=.03)

    def test_the_thighs_stand_out_no_wider_than_the_pelvis(self):
        import physics_clock as pc
        for height,mass in ((1.8,62.),(1.8,76.),(1.7,80.),(1.92,95.)):
            zones=self.body(height,mass)
            out=lambda z: max(abs(pc.on_bone(z,s)[1]-34.)+pc.thick(z,s) for s in (-1.,1.))
            pelvis=next(z for z in zones if z.zone=='torso')
            for thigh in (z for z in zones if z.zone.endswith('_thigh')):
                self.assertLess(abs(pc.on_bone(thigh,1.)[1]-34.)+pc.thick(thigh,1.),out(pelvis)+.004)

    def test_a_heavier_player_is_bigger_everywhere_but_no_taller(self):
        light,heavy=self.body(mass=62.),self.body(mass=95.)
        self.assertEqual([z.zone for z in light],[z.zone for z in heavy])
        for a,b in zip(light,heavy):
            if not a.zone.endswith(('_foot','_hand')): self.assertGreater(b.radius,a.radius,a.zone)
        top=lambda zones: max(z.centre[2]+abs((z.axis or (0.,)*3)[2])+z.radius for z in zones)
        self.assertAlmostEqual(top(light),top(heavy),delta=.01)

    def test_no_gap_between_a_bone_and_the_next(self):
        from ball import nearest_part
        zones=self.body()
        for side in ('left','right'):
            bones=[z for part in ('_thigh','_shin') for z in zones if z.zone==side+part]+[z for z in zones if z.zone==side+'_arm']
            thigh,shin,upper,fore=bones
            hand=next(z for z in zones if z.zone==side+'_hand')
            ends=lambda z,s: tuple(c+s*a for c,a in zip(z.centre,z.axis))
            for a,b in ((ends(thigh,-1),ends(shin,1)),(ends(upper,-1),ends(fore,1)),(ends(fore,-1),ends(hand,1))):
                self.assertLess(math.dist(a,b),1e-9)
            boot=[z for z in zones if z.zone==side+'_foot']
            self.assertLess(min(math.dist(ends(shin,-1),z.centre)-z.radius-thick(shin,-1.) for z in boot),0.)
        head,neck=(next(z for z in zones if z.zone==name) for name in ('head','neck'))
        self.assertLess(math.dist(nearest_part(neck,head.centre).centre,head.centre),head.radius)

    def test_players_of_one_size_differ_a_little_as_men_do(self):
        import statistics as st, physics_clock as pc
        from body import movement_style, LIMB_SPREAD
        from movement import PhysicalPlayer, PlayerIntent
        own=[movement_style(f'p{i}').limbs for i in range(1500)]
        for spread,values in zip(LIMB_SPREAD.values(),zip(*own)):
            self.assertAlmostEqual(st.mean(values),1.,delta=.004); self.assertAlmostEqual(st.pstdev(values),spread,delta=.006)
            self.assertLess(max(abs(v-1) for v in values),2*spread+1e-9)
        def radii(key,**more):
            player=pc.with_gait(key,PhysicalPlayer((20.,34.,0.,0.),0.,PlayerIntent((20.,34.),0.,0.,0.),**more),0.)
            with unittest.mock.patch('physics_clock.CONNECTED_LEG_GEOMETRY',True): return {z.zone:z.radius for z in pc.body_zones(key,player,0.)}
        self.assertNotEqual(radii('Finn')['left_shin'],radii('Peppa')['left_shin'])
        self.assertEqual(radii('Finn'),radii('Finn',strength=99))       # its attributes have no say
        self.assertGreater(radii('Finn',mass=90.)['left_shin'],radii('Finn')['left_shin'])


class WeightTests(unittest.TestCase):
    """Balance and spin come from where the body's parts are."""

    def _weighed(self, speed=0., **more):
        """What the body weighs up to over a second of standing or running: [Weight]."""
        import physics_clock as pc
        from body import weigh
        t=PlayerContactTests()
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',t.player(20.,34.,speed,0.,(90.,34.) if speed else (20.,34.),**more),0.); out=[]
            for i in range(240):
                p=p.advance(i/240,(i+1)/240,**t.limits); w=weigh(pc.body_zones('k',p,(i+1)/240),p.height)
                out.append((p,w))
        return out

    def test_a_standing_body_weighs_up_as_measured(self):
        player,(at,turn,_)=self._weighed()[-1]
        self.assertAlmostEqual(at[2]/player.height,.565,delta=.02)          # Winter: .55, and the boots' soles
        self.assertLess(math.dist(at[:2],player.position),.06)
        self.assertTrue(1.<turn*player.mass<1.7,turn*player.mass)           # 1.2-1.4 kg m^2 (de Leva; Winter)

    def test_a_running_body_is_harder_to_turn(self):
        still=self._weighed()[-1][1][1]; runs=[w[1] for _,w in self._weighed(6.)[120:]]
        self.assertGreater(sum(runs)/len(runs),1.4*still)

    def test_a_hit_turns_a_compact_body_more_than_a_spread_one(self):
        t=PlayerContactTests(); p=t.player(20.,34.,0.,0.,(20.,34.))
        small,wide=(replace(p,weight=((0.,0.,1.),i,.12)).pushed([((0.,10.),1.,5.)],0.,1/240).spin for i in (.016,.048))
        self.assertAlmostEqual(small,3*wide,places=6)

    def test_drawing_its_limbs_in_speeds_up_a_turn_in_the_air(self):
        from movement import Jump
        t=PlayerContactTests(); a=t.player(20.,34.,0.,0.,(20.,34.)); b=t.player(40.,34.,0.,0.,(40.,34.))
        def go(n,players):
            if n==24: return {**players,'a':replace(players['a'],jump=Jump(.6,2.8,.25,(0.,0.)))}
            return {**players,'a':replace(players['a'],spin=3.)} if n==160 else players
        rows=[p['a'] for _,p,_ in t.run_pair(a,b,1.2,go)]
        fly=[p for p in rows[165:] if p.gait.hop and len(p.gait.hop)>2]
        turning=[p.spin*p.weight[1] for p in fly]; self.assertGreater(len(fly),40)
        self.assertLess(max(turning)-min(turning),1e-6*max(turning)+1e-9)
        self.assertGreater(max(p.weight[1] for p in fly),1.1*min(p.weight[1] for p in fly))
        self.assertGreater(max(p.spin for p in fly),1.1*min(p.spin for p in fly))


class SpineTests(unittest.TestCase):
    """Pelvis, waist and neck: the trunk bends and twists between hips and head."""
    LIMITS=dict(top=8.5,accel=5.5,brake=7.,lateral_accel=6.,turn_rate=math.radians(400),side_speed=4.5,back_speed=5.5)

    def _seen(self, secs, ball, speed=0., low=None, face=None):
        """[(time, player, zones)] of a player with the ball at ``ball`` (x, y from it), who
        runs on at ``speed``, stands bent by ``low`` or turns to ``face`` at .2 s."""
        import physics_clock as pc
        from ball import BallState,BALL_RADIUS
        from movement import BodyPose,PhysicalPlayer
        from dataclasses import replace
        from unittest.mock import patch
        x,y=30.,34.; player=PhysicalPlayer.stationary(0,0.,x/105,0.,1.8); rows=[]
        if speed: player=replace(player,state=(x,y,speed,0.)).target((x+60.,y),0.,0.,0.)
        if low is not None: player=replace(player,pose=BodyPose(0.,(low,0.),(.2,.25)))
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            players={'k':player}
            for i in range(round(secs*240)):
                if face is not None and i==48: players={'k':players['k'].target((x,y),face,i/240,0.)}
                at=BallState(tuple(p+b for p,b in zip(players['k'].position,ball))+(BALL_RADIUS,),(0.,0.,0.))
                _,players,_=pc.advance_tick(at,players,limits=self.LIMITS,time_origin=i/240,body_contacts=True)
                t=(i+1)/240; rows.append((t,players['k'],pc.body_zones('k',players['k'],t)))
        return rows

    @staticmethod
    def _turned(player, line):
        """How far a (right end, left end) line across the body is turned to the left, degrees."""
        right,left=line
        return math.degrees(math.remainder(math.atan2(left[1]-right[1],left[0]-right[0])-player.facing-math.pi/2,math.tau))

    @staticmethod
    def _across(zones, name, n=-1):
        """[right end, left end] of the trunk's ``n``th bone of that name."""
        from physics_clock import on_bone
        zone=[z for z in zones if z.zone==name][n]
        return sorted((on_bone(zone,-1.),on_bone(zone,1.)),key=lambda p: math.dist(p,next(z.centre for z in zones if z.zone=='left_arm')),reverse=True)

    def test_shoulders_turn_against_the_hips_in_a_run(self):
        # Men's shoulders turn 23 degrees in all (22.6 +- 3.5, Ford et al. 2013; 23.8 at 3 m/s, Pontzer et al. 2009).
        rows=self._seen(2.,(6.,0.),3.)[240:]
        chest=[self._turned(p,self._across(z,'chest')) for _,p,z in rows]
        hips=[self._turned(p,self._across(z,'torso',0)) for _,p,z in rows]
        self.assertTrue(16<max(chest)-min(chest)<32,max(chest)-min(chest))
        self.assertTrue(8<max(hips)-min(hips)<20,max(hips)-min(hips))
        self.assertLess(sum(a*b for a,b in zip(chest,hips)),0.)
        # The arms' swing carries the shoulders: each goes forward with its own arm.
        from body import arm_swing
        ahead=[arm_swing(p.gait,1.8) for _,p,_ in rows]
        self.assertLess(sum(c*(a['left'][0]-a['right'][0]) for c,a in zip(chest,ahead)),0.)

    def test_the_pelvis_lies_across_its_hips(self):
        for _,p,z in self._seen(1.5,(6.,0.),6.)[240::7]:
            hips=[_bone(z,s+'_thigh')[1] for s in ('right','left')]; pelvis=self._across(z,'torso',0)
            self.assertAlmostEqual(self._turned(p,hips),self._turned(p,pelvis),delta=1.)
            slope=lambda q: math.degrees(math.asin((q[1][2]-q[0][2])/math.dist(*q)))
            self.assertAlmostEqual(slope(hips),slope(pelvis),delta=1.)

    def test_the_head_turns_to_the_ball_and_the_body_does_not(self):
        for side in (1,-1):
            rows=self._seen(1.2,(0.,side*8.))
            looks=[math.degrees(math.remainder(p.gaze[0]-p.facing,math.tau)) for _,p,_ in rows]
            self.assertTrue(55<side*looks[-1]<90,looks[-1])
            self.assertLess(abs(math.degrees(rows[-1][1].facing)),1.)
            # Heads turn at some 300 degrees a second when hurried.
            self.assertTrue(150<max(abs(b-a)*240 for a,b in zip(looks,looks[1:]))<320)
            # The neck turns 71 degrees (JTSS 2023); the ribs do a little of it.
            trunk=self._turned(rows[-1][1],self._across(rows[-1][2],'chest'))
            self.assertTrue(0<side*trunk<35,trunk); self.assertLess(abs(looks[-1]-trunk),71.)

    def test_a_ball_behind_is_not_looked_at_through_its_own_neck(self):
        p=self._seen(1.,(-8.,.1))[-1][1]
        self.assertLess(abs(math.degrees(math.remainder(p.gaze[0]-p.facing,math.tau))),1.)

    def test_the_head_looks_down_to_a_ball_at_its_feet(self):
        near,far=(self._seen(1.,(d,0.))[-1] for d in (.6,20.))
        self.assertTrue(20<math.degrees(near[1].gaze[1])<50); self.assertLess(abs(math.degrees(far[1].gaze[1])),5.)
        head=lambda row: next(z.centre for z in row[2] if z.zone=='head')
        self.assertGreater(head(near)[0],head(far)[0]+.02)

    def test_in_a_turn_the_head_goes_first_then_the_chest_then_the_hips(self):
        # Head, then trunk, then pelvis (Khobkhun et al. 2021).
        rows=self._seen(1.4,(0.,8.),face=math.radians(100)); rows=rows[48:]
        when=lambda angles: next(i for i,a in enumerate(angles) if a>45)
        head=when([math.degrees(p.gaze[0]) for _,p,_ in rows])
        chest=when([math.degrees(p.facing)+self._turned(p,self._across(z,'chest')) for _,p,z in rows])
        hips=when([math.degrees(p.facing)+self._turned(p,self._across(z,'torso',0)) for _,p,z in rows])
        self.assertTrue(head<chest<hips,(head,chest,hips))

    def test_bent_over_the_back_rounds_and_the_head_stays_up(self):
        low=self._seen(1.,(20.,0.),low=math.radians(35))[-1][2]
        mid=lambda name,n: [z.centre for z in low if z.zone==name][n]
        pelvis,waist,ribs,shoulders=mid('torso',0),mid('torso',1),mid('chest',0),mid('chest',2)
        tilt=lambda a,b: math.degrees(math.atan2(b[0]-a[0],b[2]-a[2]))
        # Of 98 degrees people bend forward, 55 are the back's and 43 the hips' (J Biomech 2018).
        self.assertGreater(tilt(waist,ribs),tilt(pelvis,waist)+3.); self.assertGreater(tilt(ribs,shoulders),tilt(pelvis,waist)+5.)
        self.assertAlmostEqual(tilt(pelvis,shoulders),35.,delta=2.)
        neck=_bone(low,'neck'); self.assertLess(tilt(*neck),25.)

    def test_the_spine_never_jumps_or_overturns(self):
        import physics_clock as pc
        for rows in (self._seen(1.5,(0.,6.),7.),self._seen(1.4,(-3.,4.),face=math.radians(-150))):
            twist=[]; heads=[]
            for _,p,z in rows:
                chest,hips=self._turned(p,self._across(z,'chest')),self._turned(p,self._across(z,'torso',0))
                twist.append(chest-hips); self.assertLess(abs(twist[-1]),46.)
                self.assertLess(abs(math.degrees(pc.look_round(p))-chest),75.)
                head=next(q.centre for q in z if q.zone=='head'); heads.append([h-c for h,c in zip(head,p.position)])
            self.assertLess(max(abs(b-a)*240 for a,b in zip(twist,twist[1:])),600.)
            self.assertLess(max(math.dist(a,b)*240 for a,b in zip(heads,heads[1:])),2.5)

    def test_a_hit_turns_the_shoulders_square(self):
        # Two runners meeting shoulder first sink no deeper than square ones: 3 kN on a shoulder outdoes the waist.
        from unittest.mock import patch
        pair=PlayerContactTests()
        rows=pair.run_pair(pair.player(18.1,34.15,4.,0.,(60.,34.15)),pair.player(21.4,34.,-4.,0.,(0.,34.),math.pi),.5)
        self.assertGreater(max(p['a'].squared for _,p,_ in rows),.5)
        from physics_clock import meeting
        import physics_clock as pc
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            trunks=lambda t,p,k: [z for z in pc.body_zones(k,p[k],t) if z.zone in ('torso','chest')]
            deep=max(a.radius+b.radius-m[3] for t,p,_ in rows[60::3] for a in trunks(t,p,'a') for b in trunks(t,p,'b') for m in meeting(a,b,math.inf))
        self.assertLess(deep,.15)

    def test_a_hurt_neck_is_held_as_a_head_is(self):
        from unittest.mock import patch
        import physics_clock as pc
        from dataclasses import replace
        pair=PlayerContactTests()
        rows=pair.run_pair(pair.player(18.1,34.,4.,0.,(60.,34.)),pair.player(21.4,34.,-4.,0.,(0.,34.),math.pi),1.)
        t,p=next((t,p['a']) for t,p,_ in reversed(rows) if p['a'].dive)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            neck,head=(pc.body_zones('a',replace(p,hurt=(part,1.,p.dive.launched_at)),t) for part in ('neck','head'))
        self.assertEqual(neck,head)


class FirmnessTests(unittest.TestCase):
    """How hard the body is depends on exactly where it is touched."""

    def _body(self, speed=0., **more):
        import physics_clock as pc
        t=PlayerContactTests()
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',t.player(20.,34.,speed,0.,(90.,34.) if speed else (20.,34.),**more),0.)
            for i in range(60): p=p.advance(i/240,(i+1)/240,**t.limits)
            return p,pc.body_zones('k',p,.25)

    def _at(self, speed=0.):
        """firm(part, way, s, n): N/m where the skin faces ``way``, at ``s`` along the part's nth bone."""
        from body import firmness
        p,zones=self._body(speed); firm=firmness(zones,p.height,(1.,0.,0.))
        def at(part,way,s=0.,n=0):
            z=[z for z in zones if z.zone==part][n]
            return firm(z,tuple(c+s*a+z.radius*w for c,a,w in zip(z.centre,z.axis,way)))
        return p,zones,at

    def test_only_the_point_of_the_elbow_is_hard(self):
        from body import arm_joints
        for speed in (0.,6.):
            _,zones,at=self._at(speed)
            for side in ('left','right'):
                shoulder,elbow,wrist=arm_joints(zones,side)
                out=[(e-a)/math.dist(shoulder,elbow)+(e-b)/math.dist(wrist,elbow) for a,e,b in zip(shoulder,elbow,wrist)]; size=math.hypot(*out)
                self.assertGreater(size,.2)     # bent enough to say which side is out
                tip=tuple(v/size for v in out); inside=tuple(-v for v in tip)
                hard,soft=at(side+'_arm',tip,1.,1),at(side+'_arm',inside,1.,1)
                self.assertGreater(hard,100e3); self.assertLess(soft,30e3)
                self.assertLess(at(side+'_arm',tip,.5,1),50e3)      # a few cm down the forearm

    def test_the_kneecap_is_hard_and_the_back_of_the_knee_soft(self):
        _,_,at=self._at()
        for side in ('left','right'):
            self.assertGreater(at(side+'_shin',(1.,0.,0.),1.),100e3)
            self.assertLess(at(side+'_shin',(-1.,0.,0.),1.),30e3)
            for s in (.6,.4,.2,0.): self.assertEqual(at(side+'_shin',(1.,0.,0.),s),60e3)        # shinbone, all the way down
            self.assertLess(at(side+'_shin',(-1.,0.,0.),.4),30e3)                               # calf

    def test_the_forehead_is_harder_than_the_face_and_the_belly_softest(self):
        _,_,at=self._at()
        self.assertGreater(at('head',(.8,0.,.6)),1.8*at('head',(.9,0.,-.4),-1.))
        self.assertLess(at('torso',(1.,0.,0.),0.,1),at('chest',(1.,0.,0.),0.,0))

    def test_a_ball_springs_off_the_forehead_as_measured_and_dies_on_the_belly(self):
        from body import rebound
        self.assertAlmostEqual(rebound(150e3),.7,delta=.05)    # .7 +- .11 off players' heads
        self.assertAlmostEqual(rebound(25e3),.55,delta=.06)    # what the engine gave every part
        self.assertLess(rebound(10e3),.45)

    def test_a_ball_leaves_as_hard_as_the_spot_it_hits(self):
        import physics_clock as pc
        from ball import BallState, BALL_RADIUS
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            p,zones=self._body()
            def off(part,n,way):
                z=[z for z in zones if z.zone==part][n]; at=tuple(c+(z.radius+BALL_RADIUS)*w for c,w in zip(z.centre,way))
                ball=BallState(at,tuple(-15.*w for w in way))
                event=dict(kind='player_contact',player='k',zone=part,normal=way,surface_velocity=(0.,0.,0.),body_mass_range=(1e6,1e6),position=at)
                return [math.hypot(*pc.resolve_contact(ball,event,'mid_mass',**more).velocity)/15 for more in ({},dict(players={'k':p},time=.25))]
            plain,brow=off('head',0,(.8,0.,.6)); _,belly=off('torso',1,(1.,0.,0.))
            self.assertAlmostEqual(plain,.55,places=4); self.assertGreater(brow,.65); self.assertLess(belly,.45)
            foot=off('left_foot',0,(0.,0.,1.)); self.assertEqual(*foot)       # boots are not skin

    def test_an_arm_strikes_as_fast_as_it_moves_not_as_the_body_does(self):
        import physics_clock as pc
        t=PlayerContactTests(); a=t.player(20.,34.,0.,0.,(20.,34.)); b=t.player(20.,34.52,0.,0.,(20.,34.52))
        def hurts(swing):
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
                players={'a':pc.with_gait('a',a,0.),'b':pc.with_gait('b',b,0.)}
                # A tick ago its limbs were that much further back.
                before={**players,'a':replace(players['a'],state=(20.,34.-swing/240,0.,0.))}
                return pc.press_players(players,.25,1/240,before,t.limits)
        still,swung=hurts(0.),hurts(8.)
        self.assertIsNone(still['b'].hurt); self.assertEqual(swung['b'].hurt[0].split('_')[1],'arm')
        self.assertEqual(still['b'].state[2:],swung['b'].state[2:])      # it hurts more; it does not shove more

    def test_heads_and_elbows_hurt_at_speeds_a_shoulder_does_not(self):
        from physics_clock import hurts_like
        self.assertAlmostEqual(hurts_like(4.,35e3,25e3),4.,delta=.2)
        self.assertGreater(hurts_like(4.,150e3,150e3),8.)
        self.assertLess(hurts_like(4.,10e3,25e3),3.)


class HandTests(unittest.TestCase):
    def _bends(self,zones,side):
        """(degrees from the forearm's line, its two ends, thickness) of a hand."""
        from physics_clock import on_bone
        _,elbow,wrist=arm_joints(zones,side); hand=next(z for z in zones if z.zone==side+'_hand')
        fore,way=(tuple(b-a for a,b in zip(*ends)) for ends in ((elbow,wrist),(on_bone(hand,1.),on_bone(hand,-1.))))
        return math.degrees(math.acos(max(-1.,min(1.,sum(u*v for u,v in zip(fore,way))/math.hypot(*fore)/math.hypot(*way))))),on_bone(hand,1.),on_bone(hand,-1.),hand.radius

    def test_a_hanging_hand_goes_on_from_the_wrist_half_curled(self):
        # Open it is .109 of stature long and .049 wide (ANSUR II); half
        # curled the knuckles reach about .08, and it fills about .43 L.
        zones=BodyShapeTests().body()
        for side in ('left','right'):
            bend,wrist,end,thick=self._bends(zones,side); long=math.dist(wrist,end)
            self.assertLess(math.dist(wrist,arm_joints(zones,side)[2]),1e-9)
            self.assertLess(bend,20.)       # about 16 back at rest (Lee & Jung 2014)
            self.assertAlmostEqual((long+thick)/1.8,.08,delta=.005)
            self.assertAlmostEqual(1000*(math.pi*thick**2*long+math.tau/3*thick**3),.43,delta=.06)

    def test_a_pushing_hand_bends_back_to_lie_on_who_it_pushes(self):
        from physics_clock import body_zones, meeting
        rows=PlayerContactTests().reaching(1.)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            seen=0
            for t,p,_ in rows[::6]:
                a,b=(body_zones(k,p[k],t) for k in 'ab')
                for side,hand in zip(('left','right'),p['a'].hands):
                    if not (hand and hand.held and hand.share>.95): continue
                    seen+=1; self.assertLess(self._bends(a,side)[0],81.)
                    own=next(z for z in a if z.zone==side+'_hand')
                    self.assertGreater(-own.axis[2]/math.hypot(*own.axis),math.cos(math.radians(30)))      # upright on their chest
                    self.assertLess(max((own.radius+z.radius-m[3] for z in b if z.zone in ('torso','chest') for m in meeting(own,z)),default=0.),.02)
            self.assertGreater(seen,10)

    def _shaken(self,tense,push,steps=480):
        """(back, to the thumb) degrees of a wrist, tick by tick, as its forearm is shaken."""
        from movement import Wrist
        from body import move_wrist
        wrist=Wrist(tense=tense); out=[]
        for n in range(steps):
            t=n/240; at=tuple(a*math.sin(w*t+f) for a,w,f in push)
            wrist=move_wrist(wrist,((0.,0.,1.4),(0.,0.,1.1),(.3+at[0],at[1],1.1+at[2])),'left',1.8,(1.,0.,0.),(0.,(0.,0.),.5,tense,0.),1/240)
            out.append(tuple(map(math.degrees,wrist.bend)))
        return out

    def test_a_loose_wrist_trails_and_a_locked_one_does_not(self):
        # Relaxed about 1.2 N m/rad, tensed about 26 (Lakie 1980, Sinkjaer & Hayashi 1989).
        jog=((0.,1.,0.),(.05,14.,0.),(0.,1.,0.))
        swings=[max(b for b,_ in rows[120:])-min(b for b,_ in rows[120:]) for rows in (self._shaken(0.,jog),self._shaken(1.,jog))]
        self.assertGreater(swings[0],15.); self.assertLess(swings[1],4.)

    def test_a_wrist_goes_all_the_way_round_within_its_range(self):
        # Circled hard it reaches every way, and no further than wrists go.
        rows=self._shaken(0.,((0.,1.,0.),(.12,14.,0.),(.12,14.,math.pi/2)),960)
        for back,tilt in rows:
            self.assertLessEqual((back/(80. if back>0 else 75.))**2+(tilt/(20. if tilt>0 else 31.))**2,1.001)
        self.assertEqual({(b>0,t>0) for b,t in rows if abs(b)>5 and abs(t)>5},{(True,True),(True,False),(False,True),(False,False)})

    def test_hands_stiffen_to_shield_and_for_a_hit_they_see_coming(self):
        t=PlayerContactTests(); from movement import BodyPose
        far=t.player(60.,10.,0.,0.,(60.,10.))
        easy,low=(t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),pose=pose),far,.8)[-1][1]['a'].wrists for pose in (None,BodyPose(0.,(.1,.35),(.2,.25),((.05,.25),(.05,-.25)),.12)))
        self.assertLess(max(w.tense for w in easy),.1); self.assertGreater(min(w.tense for w in low),.5)
        # Muscles tighten 100-150 ms before a blow that is seen coming (Lacquaniti & Maioli 1989).
        rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),0.),t.player(22.2,34.,-3.,0.,(10.,34.),math.pi),1.)
        hit=next(n for n,(_,p,_) in enumerate(rows) if p['a'].sway is not None)
        self.assertGreater(max(w.tense for w in rows[hit][1]['a'].wrists),.3)

    def _flops(self,preset,ball=(40.,20.)):
        """(degrees a jogger's left hand flops through, how curled and how turned down it is)."""
        import numpy as np
        import physics_clock as P
        p=replace(PlayerContactTests().player(20.,34.,4.,0.,(80.,34.)),gait_style=preset); rows=[]
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            players={'winger':p}
            for n in range(300):
                before={k:P.with_gait(k,q,n/240) for k,q in players.items()}
                after={k:q.advance(n/240,(n+1)/240,**PlayerContactTests.limits) for k,q in before.items()}
                near=after['winger'].position if ball is None else ball
                players=P.press_players(after,(n+1)/240,1/240,before,PlayerContactTests.limits,near)
                rows.append(players['winger'].wrists[0])
        rows=rows[140:]; bends=np.degrees([w.bend for w in rows])
        return float(np.linalg.norm(bends.std(0))),rows[-1].curl,math.degrees(rows[-1].twist)

    def test_each_running_style_has_its_own_hand_habits(self):
        # Runners hold theirs open, half closed or in a fist, firm or flopping.
        loose,tight=self._flops('loose_elbows'),self._flops('powerful')
        self.assertGreater(loose[0],2*tight[0]); self.assertLess(loose[1],tight[1]-.15)
        # With the ball at its feet the loose player loosens up further.
        self.assertGreater(self._flops('loose_elbows',None)[0],1.1*loose[0])
        self.assertLessEqual(self._flops('powerful',None)[0],1.05*tight[0])

    def test_a_grabbing_hand_opens_wide_then_shuts_and_a_guarding_one_spreads(self):
        # Hands open widest about two thirds of the way there and close on
        # what they take (Jeannerod 1984); fingers spread up to about 25 degrees.
        from movement import Reach
        t=PlayerContactTests()
        def went(reach):
            rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),arms=(reach,)*2),t.player(20.6,34.,0.,0.,(20.6,34.)),1.2)
            return [(p['a'].wrists[0],p['a'].hands[0]) for _,p,_ in rows]
        grab=went(Reach('b',0.,1.)); touch=next(n for n,(w,h) in enumerate(grab) if h and h.held)
        before,after=grab[touch][0],grab[-1][0]
        self.assertLess(before.curl,.35); self.assertGreater(max(w.spread for w,_ in grab[:touch+1]),.4)
        self.assertGreater(after.curl,.8); self.assertLess(after.spread,.1); self.assertGreater(after.tense,.9)
        guard=went(Reach('b',.1))[-1][0]
        self.assertLess(guard.curl,.3); self.assertGreater(guard.spread,.6)
        self.assertGreater(guard.spread,went(Reach('b',1.))[-1][0].spread)      # a flat shove spreads them less

    def test_a_hand_that_goes_for_a_body_lands_on_it(self):
        # It is not brushed aside by the very back it reaches for.
        from movement import Reach
        t=PlayerContactTests()
        rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),arms=(Reach('b',0.,1.),)*2),t.player(20.55,34.,0.,0.,(20.55,34.)),.8)
        for n in (0,1):
            held=next((tm for tm,p,_ in rows if p['a'].hands[n] and p['a'].hands[n].held),9.)
            self.assertLess(held,.25)

    def test_who_jumps_beside_a_rival_holds_him_off_as_bravely_as_he_is(self):
        from movement import Jump
        t=PlayerContactTests()
        def touches(bravery,gap):
            pair=[t.player(20.,y,0.,0.,(20.,y),bravery=bravery) for y in (34.,34.+gap)]
            def go(n,players): return {k:replace(p,jump=Jump(n/240+.5,2.8,.25,(0.,0.))) for k,p in players.items()} if n==72 else players
            rows=t.run_pair(*pair,1.3,go)
            return sum(bool(h and h.held) for tm,p,_ in rows for k in 'ab' if p[k].jump and tm>.8 for h in p[k].hands), max((h.pushed for _,p,_ in rows for k in 'ab' for h in p[k].hands if h),default=0.)
        # A few cm decide whether a hand gets there in one jump, so over several.
        held,given=zip(*(touches(1.,gap) for gap in (.5,.55,.6,.65,.7,.75)))
        self.assertGreater(sum(held)/len(held),30)
        self.assertGreater(max(given),1.)
        for gap in (.5,.65): self.assertEqual(touches(0.,gap)[0],0)

    def test_a_brave_jumper_leans_into_the_rival_beside_him(self):
        import physics_clock as pc
        from body import trunk_axis
        from movement import Jump
        t=PlayerContactTests()
        def lean(bravery,at=.8,**more):
            pair=[t.player(20.,y,0.,0.,(20.,y),bravery=b,**w) for y,b,w in ((34.,bravery,more),(34.75,0.,{}))]
            def go(n,players): return {k:replace(p,jump=Jump(at,2.8,.25,(0.,0.))) for k,p in players.items()} if n==round((at-.5)*240) else players
            rows=t.run_pair(*pair,at+.15,go); tm,p,_=rows[-1]
            with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True): up=trunk_axis(pc.body_zones('a',p['a'],tm))
            return math.degrees(math.atan2(up[1],up[2]))
        brave,timid=lean(1.,strength=85),lean(0.,strength=85)
        self.assertGreater(brave,timid+6.)
        self.assertLess(brave,25.)
        self.assertGreater(brave,lean(1.,strength=30)+1.)
        again=[lean(1.,at,strength=85) for at in (.8,.95,1.1)]
        self.assertGreater(max(again)-min(again),.5)     # no two alike

    def _guards(self, key='a', closes=1.5, faces=math.pi/2, arm='right'):
        """A side-on shielder's arms and the defender who comes in on it, from when their bodies are close."""
        import physics_clock as pc
        from body import arm_joints
        from movement import BodyPose, Reach
        t=PlayerContactTests()
        shielder=replace(t.player(20.,34.,0.,0.,(20.,34.),faces,arms=(None,Reach('b',.5)) if arm=='right' else (Reach('b',.5),None)),pose=BodyPose(faces,(.1,.1),(.2,.25),((0.,.35),(0.,-.35)),.12))
        rows=t.run_pair(shielder,t.player(20.95,34.,-closes,0.,(18.,34.),math.pi),1.2); out=[]
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            for tm,p,_ in rows:
                mine,his=(pc.body_zones(k,p[k],tm) for k in 'ab'); trunk=[z for z in his if z.zone in ('torso','chest')]
                joints=arm_joints(mine,arm); fore=[z for z in mine if z.zone==arm+'_arm'][1]
                near=min(math.dist(joints[0],pc.nearest_part(z,joints[0]).centre)-z.radius for z in trunk)
                gap=min(m[3]-fore.radius-z.radius for z in trunk for m in pc.meeting(fore,z,9.))
                out.append((tm,p['a'].hands[arm=='right'],joints,near,gap,p['a']))
        return out

    def test_a_guarding_arm_folds_to_a_forearm_bar_as_the_body_closes(self):
        rows=[r for r in self._guards() if r[3]<.14]
        first=rows[0][0]; settled=[r for r in rows if r[0]>first+.25]
        self.assertGreater(len(settled),40)
        self.assertGreater(sum(bool(h and h.held) for _,h,*_ in settled)/len(settled),.9)
        for tm,hand,(shoulder,elbow,wrist),near,gap,_ in settled[::6]:
            upper,fore=(tuple(b-a for a,b in zip(*e)) for e in ((shoulder,elbow),(elbow,wrist)))
            bent=math.degrees(math.acos(sum(u*f for u,f in zip(upper,fore))/math.hypot(*upper)/math.hypot(*fore)))
            self.assertTrue(55<bent<140,(tm,bent))          # about square, as coached
            self.assertLess(gap,.03,tm)                     # the forearm is what touches
            self.assertGreater(gap,-.04,tm)

    def test_a_shielder_turns_side_on_to_bar_a_man_right_behind_it(self):
        # Coached: about 45 degrees or more side-on, the near arm bent across him.
        from body import trunk_turn, TRUNK_ROTATION
        for arm,sign in (('left',1),('right',-1)):
            rows=self._guards(faces=math.pi,arm=arm,closes=.8); tm,hand,_,near,gap,player=next(r for r in rows if r[0]>.7)
            self.assertGreater(hand.bar,.9,arm); self.assertLess(abs(gap),.04,arm); self.assertTrue(hand.held,arm)
            waist=sign*trunk_turn(player.gait); hips=sign*math.remainder(player.facing-math.pi,math.tau)
            self.assertTrue(math.radians(15)<waist<=TRUNK_ROTATION+1e-9,(arm,waist))
            self.assertTrue(math.radians(45)<waist+hips<math.radians(90),(arm,waist,hips))
            for a,b in zip(rows,rows[1:]): self.assertLess(abs(math.remainder(b[5].facing+trunk_turn(b[5].gait)-a[5].facing-trunk_turn(a[5].gait),math.tau))*240,math.radians(500))
        # One beside it needs no such turn.
        self.assertTrue(all(r[5].side_on==0==r[5].gait.guard for r in self._guards()))

    def test_an_arm_folds_to_a_bar_without_a_jump(self):
        rows=self._guards()+self._guards(faces=math.pi)+self._guards(faces=math.pi,arm='left')
        for a,b in zip(rows,rows[1:]):
            if b[0]<a[0]: continue
            for n in (1,2): self.assertLess(math.dist(tuple(x-y for x,y in zip(a[2][n],a[2][0])),tuple(x-y for x,y in zip(b[2][n],b[2][0])))*240,12.,(b[0],n))

    def test_no_two_players_hold_their_hands_alike(self):
        from body import movement_style, GAIT_STYLES
        from movement import BodyPose
        styles=[movement_style(f'p{n}','textbook') for n in range(40)]
        # Braced, some open their hands and some make fists.
        self.assertLess(min(s.hand_brace for s in styles),.3); self.assertGreater(max(s.hand_brace for s in styles),.6)
        t=PlayerContactTests(); far=t.player(60.,10.,0.,0.,(60.,10.)); low=BodyPose(0.,(.1,.35),(.2,.25),((.05,.25),(.05,-.25)),.12)
        def curls(name):
            rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),pose=low),far,1.5,lambda n,p: {**p,'a':replace(p['a'],gait=replace(p['a'].gait,style=movement_style(name,'textbook')))} if p['a'].gait else p)
            return [[w.curl for w in p['a'].wrists] for _,p,_ in rows][-120:]
        one,other=(curls(f'p{n}') for n in (min(range(40),key=lambda n: styles[n].hand_brace),max(range(40),key=lambda n: styles[n].hand_brace)))
        self.assertGreater(other[-1][0]-one[-1][0],.3)
        self.assertGreater(abs(one[-1][0]-one[-1][1]),.005)          # its two hands differ
        self.assertGreater(max(c[0] for c in one)-min(c[0] for c in one),.005)     # and are never quite still

    def test_fingers_open_rest_and_close(self):
        from body import fingers, HAND_LENGTH
        zones=BodyShapeTests().body(); long=HAND_LENGTH*1.8
        reach={}
        for curl in (0.,.5,1.):
            all_five=fingers(zones,'left',1.8,(1.,0.,0.),curl); self.assertEqual(len(all_five),5)
            _,wrist,end,_=self._bends(zones,'left'); way=tuple((b-a)/math.dist(wrist,end) for a,b in zip(wrist,end))
            reach[curl]=max(sum((x-w)*v for x,w,v in zip(finger[-1],wrist,way)) for finger in all_five[1:])
            lengths=[sum(math.dist(a,b) for a,b in zip(f,f[1:])) for f in all_five]
            self.assertEqual(max(lengths[1:]),lengths[2])       # the middle one is the longest
        self.assertAlmostEqual(reach[0.],long,delta=.006)
        self.assertLess(reach[.5],.8*long); self.assertLess(reach[1.],.6*long)

    def test_the_turf_bends_a_falling_hand_back(self):
        # Filmed falls: wrists bent back about 80 degrees at most (50-110),
        # and no hand goes into the ground.
        from physics_clock import body_zones
        t=PlayerContactTests(); most=[]
        def knock(tick,players):
            a=players['a']
            return {**players,'a':a.pushed((((a.mass*4/24,0.),1.05,0.),),tick/240,1/240)} if 48<=tick<72 else players
        rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.)),t.player(60.,10.,0.,0.,(60.,10.)),1.6,knock)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            down=[(time,p['a']) for time,p,_ in rows if p['a'].dive is not None]
            self.assertTrue(down)
            for time,player in down[::2]:
                zones=body_zones('a',player,time)
                for side in ('left','right'):
                    bend,wrist,end,thick=self._bends(zones,side); most.append(bend)
                    self.assertGreater(min(wrist[2],end[2])-thick,-.002,(side,round(time,3)))
        self.assertTrue(40<max(most)<=110,max(most))


class CapsuleTests(unittest.TestCase):
    def test_a_ball_meets_a_bone_anywhere_along_it(self):
        from ball import MovingContact, earliest_player_contact, BALL_RADIUS
        bone=MovingContact('a',(0.,0.,1.),(0.,0.,0.),.05,axis=(0.,0.,.4))
        for z in (.7,1.,1.3):
            hit,zone,normal=earliest_player_contact((-1.,0.,z),(1.,0.,z),0.,1.,(bone,))
            self.assertAlmostEqual(-1+2*hit,-BALL_RADIUS-.05,places=6)
            self.assertAlmostEqual(zone.centre[2],z,places=6)
            self.assertAlmostEqual(normal[0],-1.,places=6)
        self.assertIsNone(earliest_player_contact((-1.,0.,1.4+BALL_RADIUS+.051),(1.,0.,1.4+BALL_RADIUS+.051),0.,1.,(bone,)))

    def test_an_upper_arm_gives_way_below_the_shoulder_but_not_at_it(self):
        import physics_clock as pc
        from ball import MovingContact
        a=PlayerContactTests().player(20.,34.,0.,0.,(20.,34.),0.); b=replace(a,state=(20.,34.5,0.,0.))
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            a=pc.with_gait('a',a,0.); own=pc.body_zones('a',a,0.)
            arm=next(z for z in own if z.zone=='left_arm')
            for s,gives in ((-.6,True),(.95,False)):
                x,y,z=pc.on_bone(arm,s)
                block=MovingContact('b',(x,y+arm.radius+.01,z),(0.,0.,0.),.05,zone='chest')
                out=pc.give_way({'a':a,'b':b},{'a':['b']},lambda key: own if key=='a' else (block,),0.,1/240)
                self.assertEqual(out['a'].aside[0] is not None,gives,s)
                if gives: self.assertLess(out['a'].aside[0][1],0.)       # away from it

    def test_a_ball_meets_a_tapering_bone_on_its_sloping_side(self):
        from ball import MovingContact, earliest_player_contact, room, nearest_part, BALL_RADIUS
        cone=MovingContact('a',(0.,0.,1.),(0.,0.,0.),.05,axis=(0.,0.,.4),taper=.02)
        # The surface nearest a point is that of the nearest of all the spheres along it.
        for point in ((.3,0.,1.),(.1,.05,.7),(.2,0.,1.5),(0.,.4,.55),(.06,0.,1.2)):
            spheres=min(math.dist(point,(0.,0.,1.+.4*k/5000))-.05-.02*k/5000 for k in range(-5000,5001))
            self.assertAlmostEqual(room(cone,point),spheres,places=6)
        near=nearest_part(cone,(.3,0.,1.)); self.assertEqual((near.axis,near.taper),(None,0.))
        gaps=[]
        for z in (.7,1.,1.3):
            hit,zone,normal=earliest_player_contact((-1.,0.,z),(1.,0.,z),0.,1.,(cone,))
            at=(-1+2*hit,0.,z); gaps.append(-at[0]-BALL_RADIUS)
            self.assertAlmostEqual(room(cone,at),BALL_RADIUS,places=6)
            self.assertAlmostEqual(normal[2],-.02/.4,places=6)       # square to the slope
            self.assertAlmostEqual(math.dist(at,zone.centre),BALL_RADIUS+zone.radius,places=6)
        self.assertLess(gaps[0],gaps[1]-.01); self.assertLess(gaps[1],gaps[2]-.01)
        thick=.05+.02+BALL_RADIUS       # its thick end counts where the ball only just reaches it
        self.assertIsNotNone(earliest_player_contact((-1.,0.,1.4+thick-.001),(1.,0.,1.4+thick-.001),0.,1.,(cone,)))
        self.assertIsNone(earliest_player_contact((-1.,0.,1.4+thick+.001),(1.,0.,1.4+thick+.001),0.,1.,(cone,)))

    def test_bodies_meet_a_tapering_bone_where_it_is(self):
        import physics_clock as pc
        from ball import MovingContact
        cone=MovingContact('a',(0.,0.,1.),(0.,0.,0.),.05,axis=(0.,0.,.4),taper=.02)
        for z,thick in ((.65,.0325),(1.35,.0675)):
            other=MovingContact('b',(thick+.045,0.,z),(0.,0.,0.),.05)
            self.assertAlmostEqual(pc.pressing((cone,),(other,))[0],.005,delta=.0005)
            self.assertIsNone(pc.pressing((cone,),(replace(other,centre=(thick+.052,0.,z)),)))

    def test_a_turning_bone_hits_with_the_speed_of_the_part_that_hits(self):
        from ball import MovingContact, earliest_player_contact, BALL_RADIUS
        # Pivoting about its top, its bottom end comes at the ball.
        dt=1/240; speed=12.
        bone=MovingContact('a',(0.,0.,.5),(speed/2,0.,0.),.05,axis=(0.,0.,.3),turn=(-speed/2,0.,0.))
        ball=(BALL_RADIUS+.05+.02,0.,.2)
        hit,zone,_=earliest_player_contact(ball,ball,0.,dt,(bone,))
        self.assertAlmostEqual(hit*dt,.02/speed,places=5)
        self.assertAlmostEqual(zone.velocity[0],speed,places=2)
