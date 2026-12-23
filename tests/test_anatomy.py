"""Bone lengths, joint limits and reach."""
import math
import unittest
from body import solve_limb
from tests.body_helpers import _boot, _lowest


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
        from physics import body_zones
        player=PhysicalPlayer.stationary(0,0,10/105,0)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',False):
            legacy=body_zones('p',player,0.)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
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
        from physics import body_zones, build_dive
        player=PhysicalPlayer.stationary(0,0,50/105,0)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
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
        from physics import body_zones
        from body import BOOT_SOLE
        base=PhysicalPlayer.stationary(0,0,10/105,0)
        self.assertEqual(base.height,1.8)
        for flag in (False,True):
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',flag):
                for height in (1.66,1.8,1.99):
                    zones=body_zones('p',replace(base,height=height),0.)
                    head=next(z for z in zones if z.zone=='head')
                    # Boots lift the connected body by their sole.
                    self.assertAlmostEqual(head.centre[2]+(head.axis[2] if flag else 0.)+head.radius-(BOOT_SOLE if flag else 0.),height)
                    self.assertTrue(all(_lowest(z)>=-1e-9 for z in zones))
