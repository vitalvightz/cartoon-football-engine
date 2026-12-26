"""The ball meeting players and surfaces."""
import ball
import math
import unittest
from ball import BALL_RADIUS, BallState, PHYSICS_DT, POST_RADIUS, contact_impulse
from movement import BodyPose, Jump
from unittest.mock import patch


class BallSurroundingsTests(unittest.TestCase):
    """The ball in the air, on the grass and off the frame against published measurements."""
    turf=ball.Surface(sliding=True)

    def test_side_force_from_spin_matches_measurements(self):
        # Wind tunnel (Asai 2007) and tracked kicks: lift coefficient at a spin ratio.
        for ratio,lift in ((.14,.20),(.18,.21),(.22,.24),(.34,.29)):
            speed=25.; spin=(0.,0.,ratio*speed/BALL_RADIUS)
            _,(_,vy,_)=ball.advance_ball((0.,0.,2.),(speed,0.,0.),spin,PHYSICS_DT)
            self.assertAlmostEqual(vy/PHYSICS_DT/(ball.DRAG_SCALE*speed**2)/lift,1.,delta=.15)

    def test_shots_and_crosses_are_aimed_with_their_bend(self):
        import random
        straight=random.Random(3); straight.gauss=lambda mean,sd: mean
        for kind in ('curl','trivela','topspin','power','dipping','finesse'):
            for foot in (-1,1):
                state,aim=ball.launch_shot((83.,30.,BALL_RADIUS),0,kind,80,80,80,80,80,0,straight,foot)
                end,_,_=ball.trace_shot(state,target=(1.,0.,105.))
                self.assertLess(math.dist(end.position,aim),.3,(kind,foot))
        end,done=ball.trace_cross((88.,8.),(96.,36.),'whipped_cross',1.,0.,straight,0)
        self.assertLess(abs(done['lateral_error_m']),.3)
        self.assertTrue(done['reachable'])

    def test_a_rolling_ball_meets_the_same_air_as_a_flying_one(self):
        # Rolling, the turf must also turn the ball: a push at its centre moves
        # a thin shell 3/5 as much as in flight.
        for speed in (10.,20.):
            _,v,_=ball.ground_motion((0.,0.,BALL_RADIUS),(speed,0.,0.),(0.,speed/BALL_RADIUS,0.),PHYSICS_DT,self.turf)
            expected=ball.ROLL_DECEL+.6*ball.air_drag(speed)*speed**2
            self.assertAlmostEqual((speed-v[0])/PHYSICS_DT/expected,1.,delta=.02)
        wind=ball.Atmosphere(wind=(8.,0.,0.))
        roll=lambda air: BallState((50.,34.,BALL_RADIUS),(6.,0.,0.),(0.,6/BALL_RADIUS,0.)).step(surface=self.turf,atmosphere=air).velocity[0]
        self.assertGreater(roll(wind),roll(ball.DEFAULT_ATMOSPHERE))

    def test_a_low_ball_keeps_the_speed_real_grass_leaves_it(self):
        # 50 km/h at 15 degrees: 56-69% on dry grass (Tennessee 2024), 45-70% FIFA turf.
        a=math.radians(15); v=50/3.6
        state=BallState((50.,34.,BALL_RADIUS),(v*math.cos(a),0.,-v*math.sin(a)))
        out,_=ball.step_ball_with_events(state,landing=True,surface=self.turf)
        self.assertTrue(.56<=math.hypot(*out.velocity)/v<=.69)

    def test_small_bounces_fade_out_without_a_jump(self):
        def up(speed):
            out,_=ball.step_ball_with_events(BallState((50.,34.,BALL_RADIUS),(0.,0.,-speed)),landing=True,surface=self.turf)
            return out.velocity[2]
        rebounds=[up(i/100) for i in range(1,200)]
        self.assertLess(max(abs(b-a) for a,b in zip(rebounds,rebounds[1:])),.03)
        self.assertEqual(up(.05),0.)
        self.assertLess(up(20.)/20,up(6.)/6)   # a harder hit wastes more

    def test_a_post_returns_the_ball_as_a_rigid_wall_does(self):
        # Iga et al.: 9.05 m/s in, 7.21 out; 19.46 in, 14.40 out.
        face=105+POST_RADIUS-BALL_RADIUS-POST_RADIUS
        for speed,back in ((9.05,7.21),(19.46,14.40)):
            state=BallState((face-.01,34+3.66+POST_RADIUS,1.),(speed,0.,0.))
            out,events=ball.step_ball_with_events(state)
            self.assertEqual([e['kind'] for e in events],['goal_frame'])
            self.assertAlmostEqual(-out.velocity[0]/back,1.,delta=.02)

    def test_a_measured_header(self):
        # Kristensen: ball in at 3.80 m/s, head at 2.23, ball out at 6.42.
        event=dict(normal=(1.,0.,0.),surface_velocity=(2.227,0.,0.),zone='head',player='a',body_mass_range=ball.effective_mass_range('head'))
        velocity,_=ball.player_contact_response(BallState((50.,34.,1.7),(-3.803,0.,0.)),event,sum(event['body_mass_range'])/2,restitution=.72)
        self.assertAlmostEqual(velocity[0]/6.42,1.,delta=.05)


    def test_a_ball_off_one_leg_meets_the_other(self):
        # Between the shins, between the thighs, off the chest onto an arm, at 20 m/s.
        import physics as pc
        from movement import PhysicalPlayer
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        with patch.object(pc.settings,'CONNECTED_LEG_GEOMETRY',True):
            for across,height,way in ((0.,.29,(-1.,0.,0.)),(0.,.50,(-1.,0.,0.)),(.24,1.06,(-1.,0.,0.))):
                player=pc.with_gait('a',PhysicalPlayer.stationary(.5,0.,20/105,0.,1.8),0.); at=player.position
                state=BallState((at[0]-.8*way[0],at[1]+across,height-.8*way[2]),tuple(20*w for w in way)); players={'a':player}; struck={}
                for _ in range(40):
                    struck=pc.still_struck(state,players,struck,state.elapsed,limits)
                    state,players,events=pc.advance_tick(state,players,limits=limits,body_contacts=True,exclude_zones=struck,surface=self.turf)
                    for event in events:
                        if event['kind']=='player_contact':
                            state=pc.resolve_contact(state,event,'mid_mass',self.turf,players,state.elapsed)
                            struck[event['player'],event['zone']]=state.elapsed
                    inside=BALL_RADIUS-min(pc.room(z,state.position) for z in pc.body_zones('a',players['a'],state.elapsed))
                    self.assertLess(inside,.01,(across,height))


class MovingContactTests(unittest.TestCase):
    def test_sampled_curve_and_vector_swing(self):
        origin=(50,34,0); velocity=(0,5,0); facing=math.pi/2
        limb=ball.LimbSweep('right_foot',(0,0,0),(.08,.02,0),.02,20,((0,.2,0),))
        curved=ball.standing_contact_zones('p',origin,velocity,facing,limb=limb)
        chord=ball.standing_contact_zones('p',origin,velocity,facing,limb=ball.LimbSweep('right_foot',limb.start,limb.end,limb.duration,20))
        point=(50.46,34.135,.11)
        hit=ball.earliest_player_contact(point,point,0,.02,curved)
        self.assertIsNone(ball.earliest_player_contact(point,point,0,.02,chord))
        self.assertEqual(hit[1].zone,'right_foot')
        self.assertAlmostEqual(hit[1].velocity[0],20)
        self.assertAlmostEqual(hit[1].velocity[1],5)
        self.assertAlmostEqual(math.hypot(*hit[1].velocity),math.sqrt(425))
        returning=(50.05,34.2,.11)
        hit=ball.earliest_player_contact(returning,returning,.01,.01,tuple(z for z in curved if z.zone=='right_foot'))
        self.assertIsNotNone(hit)
        self.assertAlmostEqual(hit[1].swing_velocity[0],-18)
        self.assertAlmostEqual(hit[1].swing_velocity[1],8)
        arc=ball.LimbSweep.curved('right_foot',(0,0,0),(0,.4,0),(.08,.02,0),.05,20)
        zones=ball.standing_contact_zones('p',origin,(0,0,0),facing,limb=arc)
        self.assertIsNotNone(ball.earliest_player_contact((50.46,34.13,.11),(50.46,34.13,.11),0,.05,zones))

    def test_stooped_header_and_contact_mass_mapping(self):
        pose=BodyPose(0,(math.radians(70),0),(.2,.25))
        bent=ball.standing_contact_zones('p',(50,34,0),(0,0,0),pose)
        self.assertAlmostEqual(bent[0].centre[2],1.2300981406146194)
        state=BallState((51.5,34,bent[0].centre[2]),(-25,0,0))
        _,event,_=ball.trace_shot(state,players=bent)
        self.assertEqual(event['zone'],'head')
        self.assertEqual(event['body_mass_range'],(8,12))
        _,event,_=ball.trace_shot(state,players=ball.standing_contact_zones('p',(50,34,0),(0,0,0),0))
        self.assertNotEqual(event['zone'],'head')
        self.assertEqual(ball.effective_mass_range('head','braced_header'),(8,12))
        self.assertEqual(ball.effective_mass_range('chest','chest_block'),(10,25))
        self.assertEqual(ball.effective_mass_range('torso','body_block'),(25,40))
        self.assertEqual(ball.effective_mass_range('left_hand','hand_save'),(.5,3))
        with self.assertRaises(ValueError): ball.effective_mass_range('head','chest_block')

    def test_fast_passive_swept_graze(self):
        # 37.5 m/s relative speed; both endpoints miss this grazing collision.
        dt=PHYSICS_DT
        player=ball.MovingContact('p',(50,34,1),(-7.5,0,0),.09,'chest')
        start=(49.922,34.195,1); end=(start[0]+30*dt,start[1],1)
        self.assertGreater(math.dist(start,player.centre),BALL_RADIUS+player.radius)
        self.assertGreater(math.dist(end,(50-7.5*dt,34,1)),BALL_RADIUS+player.radius)
        hit=ball.earliest_player_contact(start,end,0,dt,(player,))
        self.assertIsNotNone(hit)
        self.assertGreater(hit[0],0)
        self.assertLess(hit[0],1)

    def test_limb_swing_and_effective_mass(self):
        dt=PHYSICS_DT
        limb=ball.LimbSweep('left_foot',(0,0,0),(20*dt,0,0),dt,20)
        passive=ball.standing_contact_zones('p',(50,34,0),(5,0,0),0)
        active=ball.standing_contact_zones('p',(50,34,0),(5,0,0),0,limb=limb)
        self.assertEqual(len(active),len(passive))
        self.assertEqual([z for z in passive if z.zone!='left_foot'],[z for z in active if z.zone!='left_foot'])
        initial=BallState((50.33,34.171,BALL_RADIUS))
        self.assertFalse(ball.step_ball_with_events(initial,players=passive)[1])
        state,events=ball.step_ball_with_events(initial,players=active)
        event=events[0]
        self.assertEqual(event['zone'],'left_foot')
        self.assertEqual(event['surface_velocity'],(25,0,0))
        self.assertEqual(event['body_velocity'],(5,0,0))
        self.assertEqual(event['swing_velocity'],(20,0,0))
        self.assertEqual(event['body_mass_range'],(1,5))
        self.assertLess(state.elapsed,dt)
        self.assertIsNone(ball.earliest_player_contact((49,34.171,.11),(51,34.171,.11),dt,dt,tuple(z for z in active if z.zone=='left_foot')))
        with self.assertRaises(ValueError): ball.LimbSweep('left_foot',(0,0,0),(1,0,0),dt,20)
        for offset in ((2,0,0),(0,0,-.2)):
            with self.assertRaises(ValueError):
                ball.standing_contact_zones('p',(50,34,0),(0,0,0),0,limb=ball.LimbSweep('left_foot',offset,offset,dt,20))

    def test_hand_sweep_rotates_with_body_and_expires(self):
        dt=PHYSICS_DT
        limb=ball.LimbSweep('right_hand',(0,0,.1),(0.04,0,.1),dt,10)
        passive=ball.standing_contact_zones('p',(50,34,0),(0,0,0),math.pi/2)
        active=ball.standing_contact_zones('p',(50,34,0),(0,0,0),math.pi/2,limb=limb)
        a=next(z for z in active if z.zone=='right_hand')
        b=next(z for z in passive if z.zone=='right_hand')
        self.assertAlmostEqual(a.centre[2]-b.centre[2],.1)
        self.assertAlmostEqual(a.velocity[0],0)
        self.assertAlmostEqual(a.velocity[1],.04/dt)
        expired=ball.MovingContact('p',(50,34,1),(0,0,0),.09,'right_hand',dt/2)
        self.assertIsNone(ball.earliest_player_contact((49.55,34,1),(50,34,1),0,dt,(expired,)))
        self.assertIsNotNone(ball.earliest_player_contact((49.55,34,1),(50,34,1),0,dt,(ball.MovingContact('p',(50,34,1),(0,0,0),.09,'right_hand'),)))

    def test_jump_raises_passive_header_reach(self):
        jump=Jump(0,math.sqrt(2*ball.GRAVITY*.4),.25)
        height,vz=jump.sample(jump.speed/ball.GRAVITY)
        initial=BallState((49,34,2.09),(25,0,0))
        grounded=ball.standing_contact_zones('p',(50,34,0),(0,0,0),0)
        _,event,_=ball.trace_shot(initial,players=grounded)
        self.assertTrue(event is None or event['kind']!='player_contact')
        jumping=ball.standing_contact_zones('p',(50,34,height),(0,0,vz),0)
        _,event,_=ball.trace_shot(initial,players=jumping)
        self.assertEqual(event['zone'],'head')
        self.assertEqual(event['body_mass_range'],(8,12))

    def test_body_pose_lean_and_footprint(self):
        origin=(50,34,0)
        neutral=ball.standing_contact_zones('p',origin,(0,0,0),0)
        pose=BodyPose(0,(0,0),(.2,.25))
        self.assertEqual(ball.standing_contact_zones('p',origin,(0,0,0),pose),neutral)
        angle=.2
        leaning=ball.standing_contact_zones('p',origin,(0,0,0),BodyPose(0,(angle,0),(.2,.25)))
        right=ball.standing_contact_zones('p',origin,(0,0,0),BodyPose(0,(0,angle),(.2,.25)))
        self.assertAlmostEqual(leaning[0].centre[0]-50,.39*1.8*math.sin(angle))
        self.assertAlmostEqual(leaning[0].centre[2],1.8*(.55+.39*math.cos(angle)))
        self.assertAlmostEqual(right[0].centre[1]-34,-.39*1.8*math.sin(angle))
        for a,b in zip(neutral,leaning):
            self.assertEqual((a.zone,a.radius),(b.zone,b.radius))
            if a.zone.endswith(('_foot','_shin','_thigh')): self.assertEqual(a,b)
        # The stance ellipse is kinematic data, not an extra collider.
        self.assertEqual(ball.standing_contact_zones('p',origin,(0,0,0),BodyPose(0,(0,0),(.3,.4))),neutral)
        for lean,footprint in (((float('nan'),0),(.2,.2)),((math.pi/2,0),(.2,.2)),((0,0),(0,.2))):
            with self.assertRaises(ValueError): BodyPose(0,lean,footprint)

    def test_standing_body_zones(self):
        zones=ball.standing_contact_zones('player',(50,34,0),(0,0,0),0)
        for height,lateral,zone in (
            (BALL_RADIUS,.171,'left_foot'),(.234,.171,'left_shin'),
            (.612,.171,'left_thigh'),(.99,0,'torso'),(1.368,0,'chest'),
            (1.692,0,'head'),(.918,.288,'left_hand'),(1.188,.288,'left_arm'),
            (BALL_RADIUS,-.171,'right_foot'),(.918,-.288,'right_hand')):
            with self.subTest(zone=zone):
                hit=ball.earliest_player_contact((49,34+lateral,height),(51,34+lateral,height),0,1,zones)
                self.assertEqual(hit[1].zone,zone)
        for start,end in (((49,34,2.1),(51,34,2.1)),((49,34.8,1),(51,34.8,1))):
            self.assertIsNone(ball.earliest_player_contact(start,end,0,1,zones))
        self.assertTrue(all(zone.centre[2]>=zone.radius-1e-12 for zone in zones))

    def test_body_pose_scaling_and_rotation(self):
        short=ball.standing_contact_zones('p',(50,34,0),(0,0,0),0,1.6)
        tall=ball.standing_contact_zones('p',(50,34,.2),(1,2,3),math.pi/2,2.)
        for a,b in zip(short,tall):
            self.assertEqual(a.zone,b.zone)
            self.assertEqual(b.velocity,(1,2,3))
            self.assertAlmostEqual(b.radius,a.radius*1.25)
            self.assertAlmostEqual(b.centre[0]-50,-(a.centre[1]-34)*1.25)
            self.assertAlmostEqual(b.centre[1]-34,(a.centre[0]-50)*1.25)
            self.assertAlmostEqual(b.centre[2],a.centre[2]*1.25+.2)
        for height in (0,-1,float('nan')):
            with self.assertRaises(ValueError):
                ball.standing_contact_zones('p',(50,34,0),(0,0,0),0,height)

    def test_moving_body_contact_event(self):
        initial=BallState((49,34,1.69),(25,0,0))
        zones=ball.standing_contact_zones('defender',(50,34,0),(-2,0,0),0)
        state,event,_=ball.trace_shot(initial,players=zones)
        self.assertEqual(event['kind'],'player_contact')
        self.assertEqual(event['player'],'defender')
        self.assertEqual(event['zone'],'head')
        self.assertEqual(event['surface_velocity'],(-2,0,0))
        self.assertAlmostEqual(state.elapsed,event['time'],places=12)
        self.assertEqual(ball.trace_shot(initial,players=zones),ball.trace_shot(initial,players=zones))

    def test_relative_sweep(self):
        player=ball.MovingContact('defender',(51,34,1),(-2,0,0),.25)
        start=(50,34,1)
        end=(52,34,1)
        fraction,contact,normal=ball.earliest_player_contact(start,end,0,1,(player,))
        self.assertAlmostEqual(fraction,(1-.25-BALL_RADIUS)/4)
        self.assertEqual(contact,player)
        self.assertAlmostEqual(math.dist(normal,(-1,0,0)),0)
        same=ball.MovingContact('defender',(51,34,1),(2,0,0),.25)
        self.assertIsNone(ball.earliest_player_contact(start,end,0,1,(same,)))
        # A moving player can intercept a ball moving across their path.
        crossing=ball.MovingContact('defender',(51,33,1),(0,2,0),.25)
        self.assertIsNotNone(ball.earliest_player_contact(start,end,0,1,(crossing,)))

    def test_player_contact_impulse_envelope_uses_mass_bounds_without_mutation(self):
        initial=BallState((97,34,1),(25,0,0))
        player=ball.MovingContact('defender',(100,34,1),(-1,0,0),.3)
        state,event,_=ball.trace_shot(initial,players=(player,))
        before=state
        envelope=ball.contact_impulse_envelope(state,event)
        self.assertEqual(envelope['mass_range'],event['body_mass_range'])
        self.assertEqual(envelope['min_mass']['body_mass'],event['body_mass_range'][0])
        self.assertEqual(envelope['max_mass']['body_mass'],event['body_mass_range'][1])
        self.assertLess(envelope['min_mass']['velocity'][0],state.velocity[0])
        self.assertLess(envelope['max_mass']['velocity'][0],state.velocity[0])
        self.assertEqual(state,before)
        self.assertEqual(envelope,ball.contact_impulse_envelope(state,event))
        with self.assertRaises(ValueError):
            ball.contact_impulse_envelope(state,dict(kind='ground'))
        with self.assertRaises(ValueError):
            ball.contact_impulse_envelope(state,dict(event,body_mass_range=(0,1)))

    def test_player_contact_and_rebound(self):
        initial=BallState((97,34,1),(25,0,0))
        far=ball.MovingContact('keeper',(104,34,1),(0,0,0),.4)
        near=ball.MovingContact('defender',(100,34,1),(-1,0,0),.3)
        state,event,contacts=ball.trace_shot(initial,players=(far,near))
        self.assertEqual(event['kind'],'player_contact')
        self.assertEqual(event['player'],'defender')
        self.assertAlmostEqual(state.elapsed,event['time'],places=12)
        centre=tuple(c+v*state.elapsed for c,v in zip(near.centre,near.velocity))
        self.assertAlmostEqual(math.dist(state.position,centre),near.radius+BALL_RADIUS,places=6)
        velocity,spin=contact_impulse(state.velocity,state.spin,event['normal'],event['surface_velocity'])
        self.assertLess(velocity[0],0)
        rebound=BallState(state.position,velocity,spin,state.ticks,state.tick_fraction)
        self.assertLess(rebound.step().position[0],state.position[0])

    def test_contact_order(self):
        initial=BallState((104.98,34,1),(30,0,0))
        outside=ball.MovingContact('outside',(106,34,1),(0,0,0),.2)
        _,event,_=ball.trace_shot(initial,players=(outside,))
        self.assertEqual(event['kind'],'goal')
        falling=BallState((50,34,BALL_RADIUS+.001),(10,0,-10))
        player=ball.MovingContact('defender',(50.38,34,BALL_RADIUS),(0,0,0),.25)
        _,events=ball.step_ball_with_events(falling,players=(player,))
        self.assertEqual([e['kind'] for e in events],['ground','player_contact'])
        self.assertLess(events[0]['time'],events[1]['time'])

    def test_frame_and_target_order(self):
        initial=BallState((104.88,34+3.66+POST_RADIUS,1),(35,0,0))
        outside=ball.MovingContact('outside',(105.6,initial.position[1],1),(0,0,0),.2)
        _,events=ball.step_ball_with_events(initial,players=(outside,))
        self.assertEqual([event['kind'] for event in events],['goal_frame'])
        initial=BallState((50,34,1),(30,0,0))
        player=ball.MovingContact('defender',(52,34,1),(0,0,0),.3)
        _,event,_=ball.trace_shot(initial,target=(1,0,51),players=(player,))
        self.assertEqual(event['kind'],'target')
        _,event,_=ball.trace_shot(initial,target=(1,0,53),players=(player,))
        self.assertEqual(event['player'],'defender')

    def test_separating_overlap_and_validation(self):
        player=ball.MovingContact('defender',(50,34,1),(0,0,0),.3)
        self.assertIsNone(ball.earliest_player_contact((50.2,34,1),(50.5,34,1),0,1,(player,)))
        with self.assertRaises(ValueError):
            ball.MovingContact('defender',(50,34,1),(0,0,0),0)


class ContactCullingTests(unittest.TestCase):
    def test_culling_matches_reference(self):
        import random
        rng=random.Random(718)
        for _ in range(500):
            start=(50.,34.,1.)
            end=tuple(x+rng.uniform(-.2,.2) for x in start)
            players=tuple(ball.MovingContact(str(i),tuple(x+rng.uniform(-1,1) for x in start),tuple(rng.uniform(-8,8) for _ in start),.15,'shin',ball.PHYSICS_DT) for i in range(22))
            self.assertEqual(ball.earliest_player_contact(start,end,0,ball.PHYSICS_DT,players),ball.earliest_player_contact(start,end,0,ball.PHYSICS_DT,players,cull=False))

    def test_culling_preserves_fast_crossing_and_inactive_zones(self):
        dt=ball.PHYSICS_DT
        start,end=(0.,0.,1.),(.2,0.,1.)
        active=ball.MovingContact('active',(.3,0.,1.),(-8.,0.,0.),.1,'shin',dt)
        inactive=ball.MovingContact('inactive',(.22,0.,1.),(0.,0.,0.),.1,'shin',2*dt,active_from=dt)
        hit=ball.earliest_player_contact(start,end,0,dt,(inactive,active))
        self.assertIsNotNone(hit)
        self.assertEqual(hit[1].player,'active')
        self.assertEqual(hit,ball.earliest_player_contact(start,end,0,dt,(inactive,active),cull=False))


class PassContactClassificationTests(unittest.TestCase):
    def test_contact_does_not_imply_interception_or_control(self):
        from defending import classify_pass_contact
        event=dict(kind='player_contact',player='d')
        self.assertEqual(classify_pass_contact(event,{'d'}),'touch')
        self.assertEqual(classify_pass_contact(event,{'d'},intent='intercept'),'interceptions')
        self.assertEqual(classify_pass_contact(event,{'d'},intent='block'),'blocked_passes')
        self.assertEqual(classify_pass_contact(event,set()),'touch')
        self.assertEqual(classify_pass_contact(event,set(),controlled=True),'reception')
        self.assertIsNone(classify_pass_contact(dict(kind='touchline'),{'d'}))

    def test_active_movement_towards_contact_supplies_interception_intent(self):
        from defending import pass_contact_intent, classify_pass_contact
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        before=PhysicalPlayer.stationary(1,0,.5,0).target((60,34),0,0)
        at_contact=before.advance(0,.1,**limits)
        event=dict(kind='player_contact',player='d',position=(56,34,ball.BALL_RADIUS))
        intent=pass_contact_intent(before,at_contact,event)
        self.assertEqual(intent,'intercept')
        self.assertEqual(classify_pass_contact(event,{'d'},intent=intent),'interceptions')

    def test_stationary_or_misaligned_movement_is_only_a_touch(self):
        from defending import pass_contact_intent, classify_pass_contact
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        event=dict(kind='player_contact',player='d',position=(56,34,ball.BALL_RADIUS))
        stationary=PhysicalPlayer.stationary(1,0,.5,0)
        self.assertIsNone(pass_contact_intent(stationary,stationary,event))
        away=stationary.target((45,34),math.pi,0)
        away_at_contact=away.advance(0,.1,**limits)
        self.assertIsNone(pass_contact_intent(away,away_at_contact,event))
        self.assertEqual(classify_pass_contact(event,{'d'},intent=None),'touch')

    def test_pending_defensive_cue_does_not_count_before_activation(self):
        from defending import pass_contact_intent, classify_pass_contact
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        before=PhysicalPlayer.stationary(1,0,.5,0).target((60,34),0,0,delay=.5)
        at_contact=before.advance(0,.1,**limits)
        event=dict(kind='player_contact',player='d',position=(56,34,ball.BALL_RADIUS))
        self.assertIsNone(pass_contact_intent(before,at_contact,event))


class FirstTouchAssessmentTests(unittest.TestCase):
    def test_assessment_reports_post_contact_control_demands_without_deciding_control(self):
        state=ball.BallState((1.,0.,1.),(8.,0.,0.))
        event=dict(kind='player_contact',player='p',zone='right_foot',
                   body_mass_range=(2.,6.),normal=(-1.,0.,0.),
                   surface_velocity=(-.5,0.,0.),swing_velocity=(-.5,0.,0.),
                   body_velocity=(0.,0.,0.))
        assessment=ball.first_touch_assessment(state,event,80)
        self.assertEqual(assessment['first_touch_rating'],80.)
        self.assertEqual(assessment['mass_range'],(2.,6.))
        self.assertEqual(assessment['contact_zone'],'right_foot')
        self.assertAlmostEqual(assessment['incoming_normal_speed'],8.5)
        self.assertAlmostEqual(assessment['limb_approach_speed'],.5)
        self.assertEqual(assessment['body_approach_speed'],0.)
        for response in assessment['responses'].values():
            self.assertGreaterEqual(response['relative_speed'],0.)
            self.assertGreaterEqual(response['horizontal_relative_speed'],0.)
            self.assertGreaterEqual(response['upward_relative_speed'],0.)
            self.assertGreaterEqual(response['normal_rebound_speed'],0.)
            self.assertGreaterEqual(response['tangential_speed'],0.)
        self.assertEqual(assessment['model'],'diagnostic_first_touch_demand')
        self.assertNotIn('controlled',assessment)

    def test_assessment_rejects_invalid_first_touch_rating(self):
        state=ball.BallState((1.,0.,1.),(8.,0.,0.))
        event=dict(kind='player_contact',body_mass_range=(2.,6.),
                   normal=(-1.,0.,0.),surface_velocity=(0.,0.,0.),
                   body_velocity=(0.,0.,0.))
        for rating in (0,100,float('nan'),float('inf'),None):
            with self.assertRaises(ValueError):
                ball.first_touch_assessment(state,event,rating)


class JointContactSolverTests(unittest.TestCase):
    ground=dict(normal=(0,0,1),surface_velocity=(0,0,0),restitution=0.,friction=.2,body_mass=math.inf)

    def sole(self,press,drag=0.):
        return dict(normal=(0,0,-1),surface_velocity=(-drag,0,-press),restitution=.55,friction=.2,body_mass=3.)

    def test_one_contact_is_the_closed_form_result(self):
        import random
        rng=random.Random(7)
        for _ in range(500):
            vec=lambda s:tuple(rng.uniform(-s,s) for _ in range(3))
            n=vec(1);n=tuple(x/math.hypot(*n) for x in n)
            c=dict(normal=n,surface_velocity=vec(4),restitution=rng.random(),friction=rng.choice([0,.2,1.]),body_mass=rng.choice([1.,3.,math.inf]))
            v,w=vec(9),vec(50)
            ref=ball.contact_impulse(v,w,c['normal'],c['surface_velocity'],c['restitution'],c['friction'],0.,c['body_mass'])
            got=ball.solve_contacts(v,w,[c])
            self.assertLess(max(abs(a-b) for a,b in zip(ref[0]+ref[1],got[0]+got[1])),1e-9)

    def test_sole_on_a_rolling_ball_never_drives_it_into_the_pitch(self):
        R=ball.BALL_RADIUS
        for press in (.5,2.,6.):
            v,w,info=ball.solve_contacts((3.,0,0),(0,3./R,0),[self.sole(press),self.ground])
            self.assertTrue(info['converged'])
            self.assertAlmostEqual(v[2],0.,places=9)
        # Harder pressing removes more forward speed, as the friction cone permits.
        slow=ball.solve_contacts((3.,0,0),(0,3./R,0),[self.sole(.5),self.ground])[0][0]
        fast=ball.solve_contacts((3.,0,0),(0,3./R,0),[self.sole(2.),self.ground])[0][0]
        self.assertLess(fast,slow)
        self.assertLess(slow,3.)

    def test_a_dragging_sole_moves_a_resting_ball_with_it_by_friction_only(self):
        v,_,_=ball.solve_contacts((0,0,0),(0,0,0),[self.sole(1.,drag=2.),self.ground])
        self.assertLess(v[0],0.)
        self.assertGreater(v[0],-2.)   # friction-limited, never matches the foot

    def test_pinch_between_two_limbs_is_not_pushed_through_either(self):
        a=dict(normal=(1,0,0),surface_velocity=(3,0,0),restitution=.55,friction=.2,body_mass=3.)
        c=dict(normal=(-1,0,0),surface_velocity=(-3,0,0),restitution=.55,friction=.2,body_mass=3.)
        v,_,info=ball.solve_contacts((0,0,0),(0,0,0),[a,c])
        self.assertTrue(info['converged'])
        self.assertAlmostEqual(v[0],0.,places=9)
        first=ball.contact_impulse((0,0,0),(0,0,0),a['normal'],a['surface_velocity'],.55,.2,0.,3.)
        second=ball.contact_impulse(*first,c['normal'],c['surface_velocity'],.55,.2,0.,3.)
        self.assertGreater(abs(second[0][0]),1.)      # sequential squeezes it through limb a

    def test_momentum_energy_and_complementarity_over_random_contact_sets(self):
        import benchmarks.benchmark_batch4b_solver as bench
        stats=bench.multi_contact_properties(samples=300,seed=11)
        self.assertLess(stats['momentum_error'],1e-9)
        self.assertEqual(stats['energy_gain_cases'],0)
        self.assertLess(stats['fixed_surface_approach'],1e-9)
        self.assertGreaterEqual(stats['converged'],stats['samples']-2)

    def test_outcome_does_not_depend_on_the_tick_length(self):
        import benchmarks.benchmark_batch4b_solver as bench
        rows=bench.tick_rate_convergence(rates=(60,240,960))
        for row in rows:
            self.assertAlmostEqual(row['velocity'][0],rows[-1]['velocity'][0],places=3)
            self.assertAlmostEqual(row['velocity'][2],0.,places=9)

    def test_a_touch_on_a_grounded_ball_that_moves_off_the_pitch_is_unchanged(self):
        state=ball.BallState((10,10,ball.BALL_RADIUS),(2.,0,0),(0,2./ball.BALL_RADIUS,0))
        event=dict(normal=(.8,0,.6),surface_velocity=(0,0,0),body_mass_range=(3.,3.),action=None)
        got=ball.player_contact_response(state,event,3.)
        ref=ball.contact_impulse(state.velocity,state.spin,event['normal'],event['surface_velocity'],restitution=.55,friction=.2,body_mass=3.)
        self.assertEqual(got,ref)
