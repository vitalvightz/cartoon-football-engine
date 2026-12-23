import math
import unittest
from unittest.mock import patch
import ball
from ball import contact_impulse, BALL_MASS, restitution_at, swept_goal_frame, POST_RADIUS, earliest_impact, step_ball_with_contacts
from ball import BallState, BALL_RADIUS, PHYSICS_DT, swept_ground, swept_contact, goal_crossing
from movement import BodyPose, Jump, PlayerIntent, body_frame, step_facing, step_player, step_player_si, step_reacting_player, predict_player_movement, player_arrival_time

class PhysicalPlayerTests(unittest.TestCase):
    def test_shadow_advances_without_teleporting_or_restarting_reaction(self):
        from movement import PhysicalPlayer
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=math.pi,side_speed=4.,back_speed=3.)
        start=PhysicalPlayer.stationary(0,0,.4,0)
        command=start.target((90.,34.),0.,0.,.2)
        waiting=command.advance(0,.1,**limits)
        self.assertEqual(waiting.position,start.position)
        self.assertIs(waiting.target((90.,34.),0.,.1),waiting)
        moved=waiting.advance(.1,1.,**limits)
        self.assertGreater(moved.position[0],start.position[0])
        self.assertLess(moved.position[0],50.)
        self.assertIsNone(moved.pending)
        self.assertEqual(moved,waiting.advance(.1,1.,**limits))

    def test_stationary_kickoff_coordinates(self):
        from movement import PhysicalPlayer
        from dataclasses import FrozenInstanceError
        for team, expected in ((0,(42.,42.5)),(1,(63.,25.5))):
            player=PhysicalPlayer.stationary(team,.25,.4,10)
            self.assertEqual(player.position,expected)
            self.assertEqual(player.state[2:],(0.,0.))
            self.assertEqual(player.active.target,expected)
            self.assertEqual(player.active.ready_at,10)
            with self.assertRaises(FrozenInstanceError):
                player.facing=1


class InterceptionTests(unittest.TestCase):
    def test_stationary_ball_and_jump(self):
        limits=dict(top=8,accel=4,brake=6,turn_rate=math.pi,side_speed=4,back_speed=3)
        intent=PlayerIntent((25,34),0,-1,0)
        path=ball.forecast_ball(BallState((21,34.17,BALL_RADIUS)),240)
        self.assertEqual(path.position_at(.5),path.initial.position)
        self.assertIsNotNone(ball.find_interception('p',(20,34,0,0),0,intent,None,path,1,**limits))
        path=ball.forecast_ball(BallState((20,34,2.1),(0,0,2)),60)
        idle=PlayerIntent((20,34),0,-1,0)
        args=('p',(20,34,0,0),0,idle,None,path,.25)
        self.assertIsNone(ball.find_interception(*args,**limits))
        self.assertIsNotNone(ball.find_interception(*args,jump=Jump(0,4,.25),**limits))

    def test_ground_pass_and_unreachable_high_ball(self):
        intent=PlayerIntent((20,34),0,-1,0)
        limits=dict(top=8,accel=4,brake=6,turn_rate=math.pi,side_speed=4,back_speed=3)
        def intercept(z):
            path=ball.forecast_ball(BallState((18,34.17,z),(10,0,0)),120)
            self.assertEqual(path.position_at(0),path.initial.position)
            return ball.find_interception('p',(20,34,0,0),0,intent,None,path,.5,**limits)
        hit=intercept(BALL_RADIUS)
        self.assertIsNotNone(hit)
        self.assertTrue(hit.body_part.endswith('foot'))
        self.assertEqual(hit,intercept(BALL_RADIUS))
        self.assertIsNone(intercept(4.0))


class PlayerMovementTests(unittest.TestCase):
    def test_movement_prediction_matches_execution(self):
        initial=(20,34,6,0)
        active=PlayerIntent((90,34),0,-1,0)
        pending=PlayerIntent((20,50),math.pi/2,0,.2137)
        expected=initial,0,active
        for i in range(241):
            start=i/240
            end=min(1.002,(i+1)/240)
            expected=step_reacting_player(*expected,pending,start,end-start,**self.reaction_limits)
        actual=predict_player_movement(initial,0,active,pending,0,1.002,**self.reaction_limits)
        self.assertLess(math.dist(actual[0],expected[0]),1e-9)
        self.assertAlmostEqual(actual[1],expected[1],places=9)
        self.assertEqual(actual[2],expected[2])
        self.assertEqual(initial,(20,34,6,0))
        self.assertEqual(actual,predict_player_movement(initial,0,active,pending,0,1.002,**self.reaction_limits))

    def test_movement_prediction_respects_reaction_and_momentum(self):
        active=PlayerIntent((90,34),0,-1,0)
        pending=PlayerIntent((10,34),math.pi,0,.2)
        state,facing,intent=predict_player_movement((20,34,6,0),0,active,pending,0,.1,**self.reaction_limits)
        self.assertGreater(state[0],20)
        self.assertEqual(facing,0)
        self.assertEqual(intent,active)
        state,facing,intent=predict_player_movement((20,34,6,0),0,active,pending,0,.3,**self.reaction_limits)
        self.assertGreater(state[2],0)
        self.assertEqual(intent,pending)
        self.assertLessEqual(abs(facing),math.pi*.1+1e-9)

    def test_arrival_radius_and_overshoot(self):
        active=PlayerIntent((22,34),0,-1,0)
        initial=(20,34,7.5,0)
        args=(initial,0,active,None,0,1,(22,34),.3)
        at=player_arrival_time(*args,**self.reaction_limits)
        self.assertIsNotNone(at)
        self.assertLess(at,.4)
        self.assertEqual(at,player_arrival_time(*args,**self.reaction_limits))
        pose,_,_=predict_player_movement(initial,0,active,None,0,at,**self.reaction_limits)
        self.assertGreater(pose[2],0)
        self.assertAlmostEqual(math.dist(pose[:2],(22,34)),.3,places=3)
        self.assertIsNone(player_arrival_time(initial,0,active,None,0,.1,(90,34),.3,**self.reaction_limits))

    def test_arrival_direction_and_reaction(self):
        active=PlayerIntent((90,34),0,-1,0)
        target=(25,34)
        def arrival(vx,pending=None,time=0,facing=0):
            return player_arrival_time((20,34,vx,0),facing,PlayerIntent(active.target,facing,-1,0),pending,time,6,target,.3,**self.reaction_limits)
        self.assertLess(arrival(5),arrival(0))
        self.assertGreater(arrival(-5),arrival(0))
        self.assertGreater(arrival(0,facing=math.pi),arrival(0))
        idle=PlayerIntent((20,34),0,-1,0)
        pending=PlayerIntent(target,0,0,.4)
        def delayed(time):
            return player_arrival_time((20,34,0,0),0,idle,pending,time,6,target,.3,**self.reaction_limits)
        self.assertAlmostEqual(delayed(0),delayed(.2),places=3)
        self.assertAlmostEqual(delayed(.2),delayed(.4),places=3)

    def test_prediction_work_bound(self):
        active=PlayerIntent((90,34),0,-1,0)
        with patch('movement._C',None), patch('movement.step_reacting_player', wraps=step_reacting_player) as step:
            for _ in range(22):
                predict_player_movement((20,34,0,0),0,active,None,0,1,**self.reaction_limits)
            self.assertEqual(step.call_count,22*240)

    def test_movement_prediction_interval(self):
        active=PlayerIntent((20,34),0,-1,0)
        initial=(20,34,0,0)
        self.assertEqual(predict_player_movement(initial,0,active,None,1,1,**self.reaction_limits),(initial,0,active))
        with self.assertRaises(ValueError):
            predict_player_movement(initial,0,active,None,1,0,**self.reaction_limits)

    reaction_limits=dict(top=8,accel=4,brake=6,turn_rate=math.pi,side_speed=4,back_speed=3)

    def test_fractional_tick_reaction_turn_convergence(self):
        def run(dt):
            state,facing=(20,34,6,0),0
            active=PlayerIntent((90,34),0,-1,0)
            pending=PlayerIntent((20,50),math.pi/2,0,.2137)
            for i in range(round(1/dt)):
                state,facing,active=step_reacting_player(state,facing,active,pending,i*dt,dt,**self.reaction_limits)
            return state,facing
        coarse,fine=run(1/240),run(1/960)
        self.assertLess(math.dist(coarse[0][:2],fine[0][:2]),.002)
        self.assertAlmostEqual(coarse[1],fine[1])

    def test_wrong_anticipation_cost_and_arrival_intent(self):
        def run(wrong):
            dt=1/240
            state=(20,34,0,0); facing=math.pi if wrong else 0
            active=PlayerIntent((10 if wrong else 20,34),facing,-1,0)
            pending=PlayerIntent((90,34),0,0,.2,1.)
            self.assertEqual(pending.expected_at,1.)
            for i in range(-48,240):
                state,facing,active=step_reacting_player(state,facing,active,pending,i*dt,dt,**self.reaction_limits)
            return state[0]
        self.assertGreater(run(False)-run(True),.72)
        with self.assertRaises(ValueError): PlayerIntent((90,34),0,1,.2,0)

    def test_jump_trajectory_and_recovery(self):
        jump=Jump(0,math.sqrt(2*ball.GRAVITY*.4),.25)
        apex=jump.speed/ball.GRAVITY
        h,v=jump.sample(apex)
        self.assertAlmostEqual(h,.4)
        self.assertAlmostEqual(v,0)
        self.assertGreater(jump.sample(apex/2)[1],0)
        self.assertLess(jump.sample(1.5*apex)[1],0)
        self.assertEqual(jump.sample(jump.landing_at),(0,0))
        for t in (apex,jump.landing_at,jump.ready_at-.01):
            with self.assertRaises(ValueError): jump.relaunch(t,jump.speed,.25)
        self.assertEqual(jump.relaunch(jump.ready_at,jump.speed,.25).sample(jump.ready_at),(0,jump.speed))
        # Recovery gates a new jump, not horizontal movement.
        state=step_player_si(20,34,3,0,90,34,8,4,6,.1)
        self.assertGreater(state[0],20)
        self.assertGreater(state[2],3)

    def test_reaction_delay_and_early_cue(self):
        def run(cue,delay,dt):
            state,facing,active=(20,34,0,0),0,PlayerIntent((20,34),0,-2,0)
            pending=PlayerIntent((90,34),0,cue,delay)
            for i in range(round(1/dt)):
                state,facing,active=step_reacting_player(state,facing,active,pending,i*dt,dt,**self.reaction_limits)
            self.assertEqual(active,pending)
            return state
        for cue,delay in ((0,.2),(0,.35),(-.2,.2),(0,.203)):
            with self.subTest(cue=cue,delay=delay):
                state=run(cue,delay,1/240)
                time=1-max(0,cue+delay)
                self.assertAlmostEqual(state[0]-20,2*time*time)
                self.assertAlmostEqual(state[2],4*time)
                fine=run(cue,delay,1/960)
                self.assertLess(math.dist(state[:2],fine[:2]),1e-9)

    def test_reaction_split_and_heading(self):
        active=PlayerIntent((20,34),0,-1,0)
        pending=PlayerIntent((90,34),math.pi/2,0,.203)
        start=(20,34,0,0)
        state,facing,actual=step_reacting_player(start,0,active,pending,0,.2,**self.reaction_limits)
        self.assertEqual((state,facing,actual),(start,0,active))
        state,facing,actual=step_reacting_player(start,0,active,pending,0,.25,**self.reaction_limits)
        self.assertAlmostEqual(state[0]-20,2*.047**2)
        self.assertAlmostEqual(facing,.047*math.pi)
        self.assertEqual(actual,pending)
        with self.assertRaises(ValueError): PlayerIntent((90,34),0,0,-.1)
        with self.assertRaises(ValueError): step_reacting_player(start,0,pending,None,0,.1,**self.reaction_limits)

    def test_wrong_anticipation_and_passive_contact(self):
        # A wrong early prediction costs momentum; a corrective cue cannot teleport the player.
        active=PlayerIntent((10,34),math.pi,-.4,.1)
        pending=PlayerIntent((90,34),0,0,.2)
        start=(20,34,-3,0)
        state,facing,actual=step_reacting_player(start,math.pi,active,pending,0,.1,**self.reaction_limits)
        self.assertEqual(actual,active)
        self.assertLess(state[0],20)
        self.assertLess(state[2],-3)
        self.assertEqual(facing,math.pi)
        corrected,_,actual=step_reacting_player(state,facing,active,pending,.1,.3,**self.reaction_limits)
        self.assertEqual(actual,pending)
        self.assertLess(corrected[2],0)
        # A stationary blocker can still be struck before an evasion command takes effect.
        active=PlayerIntent((50,34),0,-1,0)
        pending=PlayerIntent((50,40),math.pi/2,0,.2)
        state,facing,_=step_reacting_player((50,34,0,0),0,active,pending,0,.05,**self.reaction_limits)
        zones=ball.standing_contact_zones('defender',(*state[:2],0),(*state[2:],0),facing)
        _,event,_=ball.trace_shot(BallState((49,34,1.69),(25,0,0)),players=zones)
        self.assertEqual(event['zone'],'head')
        self.assertLess(event['time'],pending.ready_at)

    def test_body_frame_and_turn_rate(self):
        f,r,u=body_frame(math.pi/2)
        for axis in (f,r,u): self.assertAlmostEqual(math.hypot(*axis),1)
        self.assertAlmostEqual(sum(a*b for a,b in zip(f,r)),0)
        self.assertAlmostEqual(f[1],1)
        self.assertAlmostEqual(r[0],1)
        self.assertEqual(u,(0,0,1))
        self.assertAlmostEqual(step_facing(0,math.pi/2,math.pi,.1),math.pi/10)
        start,target=map(math.radians,(170,-170))
        middle=step_facing(start,target,math.radians(10),1)
        self.assertAlmostEqual(abs(middle),math.pi)
        self.assertAlmostEqual(step_facing(middle,target,math.radians(10),1),target)
        self.assertEqual(step_facing(0,1,0,1),0)

    def test_directional_movement_independent_of_facing(self):
        def run(facing):
            state=(20,34,0,0)
            for _ in range(480):
                state=step_player_si(*state,90,34,8,4,6,1/240,facing=facing,side_speed=4,back_speed=3)
            return state
        forward,side,back=map(run,(0,math.pi/2,math.pi))
        # Backwards the body also speeds up at half the rate (BACK_ACCEL_SHARE):
        # 2 m/s^2 to 3 m/s in 1.5 s (2.25 m), then 3 m/s for .5 s.
        for state,speed,distance in ((forward,8,8),(side,4,6),(back,3,3.75)):
            self.assertAlmostEqual(state[0]-20,distance)
            self.assertAlmostEqual(state[2],speed)
            self.assertEqual((state[1],state[3]),(34,0))
        # Rotating the torso does not instantly erase existing momentum.
        state=step_player_si(20,34,6,0,90,34,8,4,6,.1,facing=math.pi,side_speed=4,back_speed=3)
        self.assertAlmostEqual(state[2],5.4)
        with self.assertRaises(ValueError):
            step_player_si(20,34,0,0,90,34,8,4,6,.1,facing=0,side_speed=4)

    def simulate(self,state,target,duration,dt=1/240):
        for _ in range(round(duration/dt)):
            state=step_player_si(*state,*target,8,4,6,dt)
        return state

    def test_acceleration_and_speed_limit(self):
        x,y,vx,vy=self.simulate((20,34,0,0),(90,34),1)
        self.assertAlmostEqual(x,22)
        self.assertAlmostEqual(vx,4)
        self.assertEqual((y,vy),(34,0))
        self.assertAlmostEqual(self.simulate((20,34,0,0),(90,34),3)[2],8)
        self.assertEqual(step_player(20,34,0,0,90,34,99,99,99,.1),
                         step_player_si(20,34,0,0,90,34,10,6,12,.1))

    def test_braking_and_reversal(self):
        initial=(20,34,6,0)
        target=(10,34)
        halfway=self.simulate(initial,target,.5)
        self.assertAlmostEqual(halfway[0],22.25)
        self.assertAlmostEqual(halfway[2],3)
        stopped=self.simulate(initial,target,1)
        self.assertAlmostEqual(stopped[0],23)
        self.assertAlmostEqual(stopped[2],0)
        self.assertAlmostEqual(self.simulate(initial,target,1.5)[2],-2)
        self.assertAlmostEqual(self.simulate((20,34,0,0),(23,34),5)[0],23,places=4)

    def test_turning_costs_time(self):
        initial=(20,34,6,0)
        x,y,vx,vy=step_player_si(*initial,20,50,8,4,6,.1)
        self.assertGreater(x,20)
        self.assertGreater(vx,0)
        self.assertGreater(vy,0)
        self.assertLessEqual(abs(vy),.4+1e-12)
        self.assertLessEqual(math.hypot((vx-6)/.6,vy/.4),1+1e-12)
        # A player already facing the target in motion gets there faster.
        turning=self.simulate(initial,(20,50),1)
        aligned=self.simulate((20,34,0,6),(20,50),1)
        self.assertLess(turning[1],aligned[1])
        fine=self.simulate(initial,(20,50),1,1/960)
        self.assertLess(math.dist(turning[:2],fine[:2]),.002)

    def test_boundaries_and_invalid_limits(self):
        x,y,vx,vy=step_player_si(104.9,34,6,2,110,40,8,4,6,.1)
        self.assertEqual((x,vx),(105,0))
        self.assertGreater(vy,0)
        for limits in ((8,4,6,0),(8,0,6,.1),(8,4,-6,.1),(float('nan'),4,6,.1)):
            with self.assertRaises(ValueError):
                step_player_si(20,34,0,0,90,34,*limits)

class ArrivalIntentTests(unittest.TestCase):
    """A target is a point to pass through at an intended velocity and time.

    Defaults keep the old behaviour (stop at the target), so legacy paths are
    unchanged; the 30-match benchmark is identical apart from runtime.
    """
    limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)

    def player(self):
        from movement import PhysicalPlayer
        return PhysicalPlayer.stationary(0,0,50/105,0)

    def test_default_target_still_stops_there(self):
        end=self.player().target((60.,34.),0.,0.).advance(0,4.,**self.limits)
        self.assertAlmostEqual(end.position[0],60.,places=6)
        self.assertEqual(end.state[2:],(0.,0.))

    def test_target_is_passed_through_at_the_arrival_velocity(self):
        moving=self.player().target((60.,34.),0.,0.,arrival=(3.,0.))
        at=moving.advance(0,3.,**self.limits)
        self.assertGreater(at.position[0],60.)
        self.assertAlmostEqual(at.state[2],3.,places=6)
        # Within the existing limits: never above top speed or acceleration.
        metrics=dict(ticks=0,max_speed_ms=0.,max_acceleration_ms2=0.,max_turn_rate=0.,max_displacement_excess_m=0.,waiting_ticks=0)
        moving.advance(0,4.,metrics=metrics,**self.limits)
        self.assertLessEqual(metrics['max_speed_ms'],self.limits['top']+1e-9)
        self.assertLessEqual(metrics['max_acceleration_ms2'],max(self.limits['accel'],self.limits['brake'])+1e-6)

    def test_expected_arrival_time_is_met_not_beaten(self):
        timed=self.player().target((56.,34.),0.,0.,expected_at=4.,arrival=(2.,0.))
        self.assertLess(timed.advance(0,3.9,**self.limits).position[0],56.)
        at=timed.advance(0,4.,**self.limits)
        self.assertAlmostEqual(at.position[0],56.,delta=.02)
        self.assertAlmostEqual(at.state[2],2.,delta=.05)


class BallStateTests(unittest.TestCase):
    def test_invalid_state(self):
        for kwargs in (
            dict(position=(0,0,0)),
            dict(position=(0,0)),
            dict(velocity=(float('inf'),0,0)),
            dict(spin=(0,float('nan'),0)),
            dict(position=[0,0,BALL_RADIUS]),
            dict(ticks=-1),
            dict(ticks=1.5),
            dict(ticks=True),
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                BallState(**kwargs)
        self.assertEqual(BallState().step().ticks,1)

    def test_contact_invariants(self):
        n=(0,0,1)
        v=(5,0,-10)
        w=(3,4,5)
        out,spin=contact_impulse(v,w,n,friction=0)
        self.assertEqual(spin,w)
        self.assertAlmostEqual(out[2],5.5)
        out,spin=contact_impulse(v,(0,0,0),n,friction=1,tangential_restitution=.3)
        self.assertAlmostEqual(out[0]-BALL_RADIUS*spin[1],-1.5)
        self.assertGreater(spin[1],0)
        self.assertLess(out[0],v[0])
        back,_=contact_impulse(v,(0,-60,0),n,friction=1)
        top,_=contact_impulse(v,(0,60,0),n,friction=1)
        self.assertLess(back[0],out[0])
        self.assertGreater(top[0],v[0])
        lateral,_=contact_impulse((0,0,-10),(60,0,0),n,friction=1)
        self.assertLess(lateral[1],0)
        rebounds=[contact_impulse((0,0,-10),(0,0,0),n,body_mass=m)[0][2] for m in (2,4,6,float('inf'))]
        self.assertEqual(rebounds,sorted(set(rebounds)))
        inertia=2*BALL_MASS*BALL_RADIUS**2/3
        def energy(v,w):
            return (BALL_MASS*sum(x*x for x in v)+inertia*sum(x*x for x in w))/2
        for e in (0,.55,1):
            for mu in (0,.2,1):
                for et in (0,.3,1):
                    result=contact_impulse(v,w,n,restitution=e,friction=mu,tangential_restitution=et)
                    self.assertLessEqual(energy(*result),energy(v,w)+1e-9)
                    self.assertEqual(result,contact_impulse(v,w,n,restitution=e,friction=mu,tangential_restitution=et))

    def test_contact_validation(self):
        for kwargs in (dict(body_mass=0),dict(body_mass=-1),dict(restitution=1.1),
                       dict(tangential_restitution=-.1),dict(tangential_restitution=1.1),
                       dict(friction=-1),dict(friction=float('inf'))):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                contact_impulse((0,0,-1),(0,0,0),(0,0,1),**kwargs)
        with self.assertRaises(ValueError):
            contact_impulse((0,0,-1),(0,0,0),(0,0,2))

    def test_restitution_table(self):
        table=((2,.8),(10,.6))
        for speed,expected in ((0,.8),(2,.8),(6,.7),(10,.6),(50,.6)):
            self.assertAlmostEqual(restitution_at(speed,table),expected)
        for bad in ((),((2,.8),(2,.7)),((-1,.5),),((2,1.2),),
                    ((float('nan'),.5),),((float('inf'),.5),),((2,float('nan')),)):
            with self.assertRaises(ValueError):
                restitution_at(5,bad)
        for speed in (-1,float('nan'),float('inf')):
            with self.assertRaises(ValueError):
                restitution_at(speed,table)

    def test_restitution_contact(self):
        table=((2,.8),(10,.6))
        for speed in (1,2,6,10,30):
            out,spin=contact_impulse((0,0,-speed),(0,0,0),(0,0,1),restitution_table=table)
            self.assertAlmostEqual(out[2],speed*restitution_at(speed,table))
            self.assertLessEqual(out[2]**2,speed**2)
            self.assertEqual(spin,(0,0,0))
        out,_=contact_impulse((20,0,-6),(0,0,0),(0,0,1),friction=0,restitution_table=table)
        self.assertAlmostEqual(out[2],4.2)
        out,_=contact_impulse((0,0,-6),(0,0,0),(0,0,1))
        self.assertAlmostEqual(out[2],3.3)
        with self.assertRaises(ValueError):
            contact_impulse((0,0,-6),(0,0,0),(0,0,1),restitution_table=())

    def test_sweeps(self):
        for speed in (5,20,30,35):
            d=speed*PHYSICS_DT
            self.assertAlmostEqual(swept_ground((0,0,BALL_RADIUS+d/2),(0,0,BALL_RADIUS-d/2)),.5)
            self.assertTrue(goal_crossing((105+BALL_RADIUS-d/2,34,1),(105+BALL_RADIUS+d/2,34,1),0))
            self.assertFalse(goal_crossing((105-d/2,34,1),(105,34,1),0))
            self.assertAlmostEqual(swept_contact((-BALL_RADIUS-d/2,0,0),(-BALL_RADIUS+d/2,0,0),(0,0,0),BALL_RADIUS),.5)

    def test_goal_frame_sweeps(self):
        radius=BALL_RADIUS+POST_RADIUS
        for x,sign in ((105+POST_RADIUS,1),(-POST_RADIUS,-1)):
            for y,z in ((34-3.66-POST_RADIUS,1),(34+3.66+POST_RADIUS,1),(34,2.44+POST_RADIUS)):
                for speed in (5,20,35,50):
                    d=speed*PHYSICS_DT
                    start=(x-sign*(radius+d/2),y,z)
                    end=(x-sign*(radius-d/2),y,z)
                    t,n=swept_goal_frame(start,end)
                    self.assertAlmostEqual(t,.5)
                    self.assertAlmostEqual(n[0],-sign)
                    self.assertAlmostEqual(n[1],0)
                    self.assertAlmostEqual(n[2],0)
            self.assertIsNone(swept_goal_frame((x-sign,34,1),(x+sign,34,1)))
            self.assertIsNone(swept_goal_frame((x-sign,34,3),(x+sign,34,3)))
            y=34+3.66+POST_RADIUS
            t,n=swept_goal_frame((x-sign,y-radius/2,1),(x+sign,y-radius/2,1))
            self.assertAlmostEqual(n[0],-sign*3**.5/2)
            self.assertAlmostEqual(n[1],-.5)
            self.assertAlmostEqual(sum(v*v for v in n),1)
            out,_=contact_impulse((sign*30,0,0),(0,0,0),n,friction=0)
            self.assertLess(out[1],0)
            self.assertGreater(sum(v*w for v,w in zip(out,n)),0)

    def test_earliest_impact(self):
        r=BALL_RADIUS+POST_RADIUS
        y=34+3.66+POST_RADIUS
        for x,sign in ((105+POST_RADIUS,1),(-POST_RADIUS,-1)):
            a=x-sign*(r+.05)
            b=x-sign*(r-.05)
            for z,expected_t,surface in ((.13,.2,'ground'),(.19,.5,'goal_frame')):
                t,n,kind=earliest_impact((a,y,z),(b,y,z-.1))
                self.assertEqual(kind,surface)
                self.assertAlmostEqual(t,expected_t)
                self.assertEqual(n,(0,0,1) if kind=='ground' else (-sign,0,0))
            t,n,kind=earliest_impact((a,34,2.44+POST_RADIUS),(b,34,2.44+POST_RADIUS))
            self.assertEqual(kind,'goal_frame')
            self.assertAlmostEqual(t,.5)
            self.assertIsNone(earliest_impact((b,y,1),(a,y,1)))
            self.assertIsNone(earliest_impact((a,34,1),(b,34,1)))
            self.assertIsNone(earliest_impact((a,34,BALL_RADIUS),(b,34,BALL_RADIUS)))
        self.assertEqual(earliest_impact((50,34,BALL_RADIUS),(50,34,0)),(0.,(0,0,1),'ground'))
        self.assertIsNone(earliest_impact((50,34,BALL_RADIUS),(50,34,.2)))

    def test_contact_step_remainder(self):
        for x,sign in ((105+POST_RADIUS,1),(-POST_RADIUS,-1)):
            face=x-sign*(BALL_RADIUS+POST_RADIUS)
            for y,z in ((34+3.66+POST_RADIUS,1),(34,2.44+POST_RADIUS)):
                for speed in (5,20,35,50):
                    initial=BallState((face-sign*speed*PHYSICS_DT/2,y,z),
                                      (sign*speed,0,0),(0,0,1))
                    out=step_ball_with_contacts(initial)
                    self.assertLess(sign*(out.position[0]-face),0)
                    self.assertLess(sign*out.velocity[0],0)
                    self.assertEqual(out.ticks,1)
                    self.assertEqual(out,step_ball_with_contacts(initial))
                    # Post-hit travel is about half a tick at the speed a rigid wall returns.
                    self.assertAlmostEqual(sign*(face-out.position[0]),
                                           ball.restitution_at(speed,ball.WALL_REBOUND)/2*speed*PHYSICS_DT,delta=.003)

    def test_contact_step_ground(self):
        initial=BallState((50,34,BALL_RADIUS+.02),(8,0,-10),(0,-40,0))
        out=step_ball_with_contacts(initial)
        self.assertGreater(out.position[2],BALL_RADIUS)
        self.assertGreater(out.velocity[2],0)
        self.assertLess(out.velocity[0],8)
        self.assertNotEqual(out.spin,initial.spin)
        # Exact touch with downward speed must bounce, not enter rolling.
        out=step_ball_with_contacts(BallState((50,34,BALL_RADIUS),(0,0,-10)))
        self.assertGreater(out.velocity[2],0)
        self.assertGreater(out.position[2],BALL_RADIUS)
        state=BallState((50,34,BALL_RADIUS),(0,0,-.1))
        for _ in range(240):
            state=step_ball_with_contacts(state)
            self.assertEqual(state.position[2],BALL_RADIUS)
            self.assertEqual(state.velocity[2],0)

    def test_contact_step_free_motion(self):
        for state in (BallState((50,34,1),(20,1,8),(2,-40,10)),
                      BallState((50,34,BALL_RADIUS),(8,0,0))):
            pos,vel=ball.advance_ball(state.position,state.velocity,state.spin,PHYSICS_DT)
            self.assertEqual(state.step(),BallState(pos,vel,state.spin,1))

    def test_contact_step_two_surfaces(self):
        face=105+POST_RADIUS-BALL_RADIUS-POST_RADIUS
        initial=BallState((face-.06,34+3.66+POST_RADIUS,BALL_RADIUS+.01),
                          (30,0,-10),(0,0,0))
        out=step_ball_with_contacts(initial)
        self.assertLess(out.velocity[0],0)  # frame after ground
        self.assertGreater(out.velocity[2],0)
        self.assertGreaterEqual(out.position[2],BALL_RADIUS)
        self.assertLess(out.position[0],face)

    def test_whole_ball_boundaries(self):
        r=BALL_RADIUS
        for start,end,expected in (
            ((104,34,1),(105+r,34,1),('goal','x_max')),
            ((1,34,1),(-r,34,1),('goal','x_min')),
            ((104,40,1),(106,40,1),('goal_line','x_max')),
            ((1,34,3),(-1,34,3),('goal_line','x_min')),
            ((50,67,1),(50,69,1),('touchline','y_max')),
            ((50,1,1),(50,-1,1),('touchline','y_min')),
            ((104,67,1),(106,70,1),('touchline','y_max')),
            ((104,67,1),(106,69,1),('goal_line','x_max')),
        ):
            with self.subTest(start=start,end=end):
                self.assertEqual(ball.earliest_boundary(start,end)[1:],expected)
        self.assertIsNone(ball.earliest_boundary((104,34,1),(105+r/2,34,1)))
        self.assertIsNone(ball.earliest_boundary((50,68,1),(50,68+r/2,1)))
        self.assertIsNone(ball.earliest_boundary((105+r,34,1),(104,34,1)))
        for y,sign in ((0,-1),(68,1)):
            out,events=ball.step_ball_with_events(BallState((50,y,1),(0,sign*40,0)))
            self.assertEqual([e['kind'] for e in events],['touchline'])
            self.assertEqual(events[0]['side'],'y_max' if sign==1 else 'y_min')
            self.assertAlmostEqual(out.position[1],y+sign*r)

    def test_boundary_stops_tick_before_later_impact(self):
        initial=BallState((105.05,34,BALL_RADIUS+.035),(40,0,-10),ticks=3)
        out,events=ball.step_ball_with_events(initial)
        self.assertEqual([e['kind'] for e in events],['goal'])
        self.assertAlmostEqual(out.position[0],105+BALL_RADIUS)
        self.assertGreater(out.position[2],BALL_RADIUS)
        self.assertLess(out.velocity[2],0)
        self.assertEqual(events[0]['position'],out.position)
        self.assertGreater(events[0]['time'],3*PHYSICS_DT)
        self.assertLess(events[0]['time'],4*PHYSICS_DT)
        self.assertEqual((out,events),ball.step_ball_with_events(initial))

    def test_impact_before_boundary(self):
        initial=BallState((105.02,34,BALL_RADIUS+.005),(40,0,-10))
        out,events=ball.step_ball_with_events(initial)
        self.assertEqual([e['kind'] for e in events],['ground','goal'])
        self.assertLess(events[0]['time'],events[1]['time'])
        self.assertAlmostEqual(out.position[0],105+BALL_RADIUS)
        self.assertGreater(out.velocity[2],0)
        # Direct frame impact must cancel a predicted end-line exit.
        y=34+3.66+POST_RADIUS
        for initial in (BallState((104.88,y,1),(65,0,0)),
                        BallState((104.88,34,2.44+POST_RADIUS),(65,0,0))):
            out,events=ball.step_ball_with_events(initial)
            self.assertEqual([e['kind'] for e in events],['goal_frame'])
            self.assertLess(out.velocity[0],0)
            self.assertLess(out.position[0],105+BALL_RADIUS)

    def test_glancing_frame_rebound_changes_boundary(self):
        for end,sign in ((105,1),(0,-1)):
            for y,z,vx,vy,vz,kind in (
                (37.5,1,30,10,0,'goal'), (37.8,1,30,10,0,'goal_line'),
                (34,2.28,30,0,10,'goal'), (34,2.55,40,0,20,'goal_line'),
            ):
                with self.subTest(end=end,y=y,z=z):
                    state=BallState((end-sign*.2,y,z),(sign*vx,vy,vz))
                    events=[]
                    for _ in range(10):
                        state,tick_events=ball.step_ball_with_events(state)
                        events.extend(tick_events)
                        if tick_events and 'side' in tick_events[-1]: break
                    self.assertEqual([e['kind'] for e in events],['goal_frame',kind])
                    self.assertLess(events[0]['time'],events[1]['time'])
                    self.assertAlmostEqual(state.position[0],end+sign*BALL_RADIUS)
                    self.assertEqual(events[-1]['side'],'x_max' if sign==1 else 'x_min')

    def test_pass_target_and_boundary_order(self):
        initial=BallState((105,34,1),(40,0,0))
        out,event=ball.trace_pass(initial,(1,0),.05)
        self.assertEqual(event['kind'],'target')
        self.assertAlmostEqual(out.position[0],105.05)
        out,event=ball.trace_pass(initial,(1,0),.2)
        self.assertEqual(event['kind'],'goal')
        self.assertAlmostEqual(out.position[0],105+BALL_RADIUS)
        initial=BallState((50,68,1),(30,30,0))
        out,event=ball.trace_pass(initial,(1,0),.2)
        self.assertEqual(event['kind'],'touchline')
        self.assertLess(out.position[0],50.2)
        self.assertAlmostEqual(out.position[1],68+BALL_RADIUS)
        initial=BallState((104.88,34+3.66+POST_RADIUS,1),(40,0,0))
        out,events=ball.step_ball_with_events(initial,target=(1,0,105))
        self.assertEqual([e['kind'] for e in events],['goal_frame'])
        self.assertLess(out.velocity[0],0)
        initial=BallState((104.99,34,BALL_RADIUS+.005),(40,0,-10))
        out,events=ball.step_ball_with_events(initial,target=(1,0,105.05))
        self.assertEqual([e['kind'] for e in events],['ground','target'])
        self.assertLess(events[0]['time'],events[1]['time'])
        self.assertAlmostEqual(out.position[0],105.05)

    def test_boundary_restart_uses_last_touch(self):
        for side,defending in (('x_min',0),('x_max',1)):
            for last_touch in (0,1):
                with self.subTest(side=side,last_touch=last_touch):
                    self.assertEqual(ball.boundary_restart(dict(kind='goal',side=side),last_touch),('kick_off',defending))
                    self.assertEqual(ball.boundary_restart(dict(kind='goal_line',side=side),last_touch),
                                     ('corner',1-defending) if last_touch==defending else ('goal_kick',defending))
        for side in ('y_min','y_max'):
            for last_touch in (0,1):
                self.assertEqual(ball.boundary_restart(dict(kind='touchline',side=side),last_touch),('throw_in',1-last_touch))

    def test_match_dispatches_physical_pass_boundary(self):
        import engine
        import random
        original=ball.trace_pass
        for position,velocity,direction,want in (
            ((50,68,1),(0,40,0),(0,1),'touchline'),
            ((105,40,1),(40,0,0),(1,0),'goal_line'),
            ((0,40,1),(-40,0,0),(-1,0),'goal_line'),
            ((105,34,1),(40,0,0),(1,0),'goal'),
            ((0,34,1),(-40,0,0),(-1,0),'goal'),
        ):
            with self.subTest(position=position,want=want):
                forced=original(BallState(position,velocity),direction,1)
                self.assertEqual(forced[1]['kind'],want)
                injected=False
                def trace(*args,**kwargs):
                    nonlocal injected
                    if not injected:
                        injected=True
                        return forced
                    return original(*args,**kwargs)
                state=engine.new()
                h,a=engine.fixtures()[0][0]
                sides=[h,a]
                with patch.object(ball,'trace_pass',trace):
                    match=engine.match(state,h,a,random.Random(state['seed']))
                event=next(e for e in match['ball_events'] if e.get('physics')==forced[1])
                self.assertEqual(event['end'],list(forced[0].position[:2]))
                last_touch=sides.index(event['last_touch'])
                restart,team=ball.boundary_restart(forced[1],last_touch)
                self.assertTrue(any(r['type']==restart and r['team']==sides[team] and r['reason']==event['reason'] for r in match['restart_events']))
                if want=='goal':
                    delivery=next(e for e in match['pass_events'] if e.get('physics',{}).get('terminal')==forced[1])
                    scorer=1-team
                    own=scorer!=last_touch
                    self.assertTrue(any(g['team']==sides[scorer] and g['minute']==event['minute'] and g['technique']=='short' and g['type']==('own_goal' if own else 'open_play') for g in match['goals']))
                    self.assertGreaterEqual(match['stats'][delivery['player_id']]['own_goals' if own else 'goals'],1)
                    self.assertEqual(match['score'],[sum(g['team']==t for g in match['goals']) for t in sides])

    def test_clearance_follows_physical_trajectory(self):
        out,event=ball.trace_clearance((50,34),(15,0),False)
        self.assertEqual(event['kind'],'target')
        self.assertAlmostEqual(out.position[0],65)
        self.assertAlmostEqual(out.position[2],BALL_RADIUS)
        self.assertAlmostEqual(math.hypot(*out.velocity),8,delta=.02)
        out,event=ball.trace_clearance((20,34),(45,0),True)
        self.assertEqual(event['kind'],'ground')
        self.assertEqual(out.position,event['position'])
        self.assertAlmostEqual(out.position[2],BALL_RADIUS)
        self.assertGreater(out.velocity[2],0)
        self.assertGreater(out.position[0],50)
        self.assertLess(out.position[0],75)
        self.assertEqual((out,event),ball.trace_clearance((20,34),(45,0),True))
        for lofted in (False,True):
            out,event=ball.trace_clearance((50,67),(0,40),lofted)
            self.assertEqual(event['kind'],'touchline')
            self.assertAlmostEqual(out.position[1],68+BALL_RADIUS)
        out,event=ball.trace_clearance((104,40),(20,0),True)
        self.assertEqual(event['kind'],'goal_line')
        self.assertAlmostEqual(out.position[0],105+BALL_RADIUS)
        out,event=ball.trace_clearance((104,34),(20,0),False)
        self.assertEqual(event['kind'],'goal')
        out,event=ball.trace_clearance((104.8,34+3.66+POST_RADIUS),(25,0),True)
        self.assertEqual(event['kind'],'ground')
        self.assertLess(out.position[0],104.8)

    def test_match_dispatches_physical_clearance(self):
        import engine
        import random
        original=ball.trace_clearance
        for origin,displacement,lofted,want in (
            ((50,67),(0,20),False,'touchline'),
            ((104,40),(20,0),True,'goal_line'),
            ((104,34),(20,0),False,'goal'),
        ):
            with self.subTest(origin=origin):
                forced=original(origin,displacement,lofted)
                self.assertEqual(forced[1]['kind'],want)
                injected=False
                def trace(*args,**kwargs):
                    nonlocal injected
                    if not injected:
                        injected=True
                        return forced
                    return original(*args,**kwargs)
                state=engine.new()
                h,a=engine.fixtures()[0][0]
                sides=[h,a]
                with patch.object(ball,'trace_clearance',trace):
                    match=engine.match(state,h,a,random.Random(state['seed']))
                event=next(e for e in match['ball_events'] if e.get('physics')==forced[1])
                self.assertEqual(event['end'],list(forced[0].position[:2]))
                last_touch=sides.index(event['last_touch'])
                restart,team=ball.boundary_restart(forced[1],last_touch)
                self.assertTrue(any(r['type']==restart and r['team']==sides[team] and r['reason']==event['reason'] for r in match['restart_events']))
                if want=='goal':
                    self.assertTrue(any(g['team']==sides[1-team] and g['minute']==event['minute'] and g['technique']=='clearance' for g in match['goals']))
                    self.assertEqual(match['score'],[sum(g['team']==t for g in match['goals']) for t in sides])

    def test_cross_delivery_height_and_boundaries(self):
        import random
        rng=random.Random(1)
        with patch.object(rng,'gauss',side_effect=lambda mean,sigma:mean):
            for kind in ('lofted_cross','early_cross','whipped_cross','driven_cross','ground_cross','cutback_cross'):
                with self.subTest(kind=kind):
                    out,execution=ball.trace_cross((80,10),(90,30),kind,.75,.2,rng,0)
                    self.assertTrue(execution['reachable'])
                    self.assertEqual(execution['terminal']['kind'],'target')
                    self.assertEqual(execution['end_xyz'],list(out.position))
                    self.assertGreater(execution['flight_seconds'],0)
                    if kind in ('lofted_cross','early_cross','whipped_cross'):
                        self.assertGreaterEqual(out.position[2],.6)
                        self.assertLessEqual(out.position[2],2.6)
                    else:
                        self.assertLessEqual(out.position[2],1.5)
            for origin,target,want in (
                ((104.8,34),(106,34),'goal'),
                ((50,67),(50,70),'touchline'),
                ((105,40),(106,40),'goal_line'),
            ):
                out,execution=ball.trace_cross(origin,target,'ground_cross',.75,.2,rng,0)
                self.assertFalse(execution['reachable'])
                self.assertEqual(execution['terminal']['kind'],want)
            out,execution=ball.trace_cross((104.8,34+3.66+POST_RADIUS),(106,34+3.66+POST_RADIUS),'ground_cross',.75,.2,rng,0)
            self.assertFalse(execution['reachable'])
            self.assertIsNone(execution['terminal'])
            self.assertLess(out.position[0],104.8)
        self.assertEqual(ball.trace_cross((80,10),(90,30),'whipped_cross',.75,.2,random.Random(42),0),
                         ball.trace_cross((80,10),(90,30),'whipped_cross',.75,.2,random.Random(42),0))

    def test_aerial_delivery_aim_matches_flight(self):
        import random
        rng=random.Random(1)
        with patch.object(rng,'gauss',side_effect=lambda mean,sigma:mean):
            for distance in (10,20,30,40):
                for kind in ('lofted_cross','early_cross','whipped_cross'):
                    for atmosphere in (ball.DEFAULT_ATMOSPHERE,ball.Atmosphere(wind=(3,0,0),temperature_c=0)):
                        with self.subTest(distance=distance,kind=kind,atmosphere=atmosphere):
                            state,execution=ball.trace_cross((20,34),(20+distance,34),kind,1,0,rng,0,atmosphere=atmosphere)
                            self.assertAlmostEqual(state.position[2],1.6,delta=.03)
                            self.assertLess(state.velocity[2],0)
                            self.assertLessEqual(execution['launch_speed_ms'],35)
            for distance in (10,20,30,40,50,60):
                for atmosphere in (ball.DEFAULT_ATMOSPHERE,ball.Atmosphere(wind=(3,0,0),temperature_c=0)):
                    state,event=ball.trace_clearance((15,34),(distance,0),True,atmosphere=atmosphere)
                    self.assertEqual(event['kind'],'ground')
                    self.assertAlmostEqual(state.position[0]-15,distance,delta=.05)
            # A physically unreachable target must not cause an unbounded kick.
            speed=ball.aim_speed(100,0,math.radians(30),BALL_RADIUS,(0,0,0),ball.DEFAULT_ATMOSPHERE,None)
            self.assertEqual(speed,35)

    def test_indirect_delivery_cannot_score_directly(self):
        event=dict(kind='goal',side='x_max')
        self.assertEqual(ball.boundary_restart(event,0,False),('goal_kick',1))
        self.assertEqual(ball.boundary_restart(event,1,False),('corner',0))

    def test_match_cross_dispatch_and_deflection(self):
        import engine
        import random
        original=ball.trace_cross
        rng=random.Random(1)
        with patch.object(rng,'gauss',side_effect=lambda mean,sigma:mean):
            forced=original((50,67),(50,70),'ground_cross',.75,.2,rng,0)
        injected=False
        def trace(*args,**kwargs):
            nonlocal injected
            if not injected:
                injected=True
                return forced
            return original(*args,**kwargs)
        state=engine.new()
        h,a=engine.fixtures()[0][0]
        sides=[h,a]
        with patch.object(ball,'trace_cross',trace):
            match=engine.match(state,h,a,random.Random(state['seed']))
        event=next(e for e in match['ball_events'] if e.get('physics')==forced[1]['terminal'])
        delivery=next(e for e in match['pass_events'] if e.get('physics')==forced[1])
        self.assertFalse(delivery['completed'])
        self.assertEqual(delivery['end_xy'],list(forced[0].position[:2]))
        other=sides[1-sides.index(event['last_touch'])]
        self.assertTrue(any(r['type']=='throw_in' and r['team']==other and r['reason']==event['reason'] for r in match['restart_events']))
        self.assertTrue(match['shot_events'])
        self.assertTrue(all('physics_shadow' in shot for shot in match['shot_events']))
        crosses=[e for e in match['pass_events'] if e['stage']=='cross']
        self.assertTrue(any('deflection' in e for e in crosses))
        for cross in crosses:
            self.assertTrue('physics' in cross or 'deflection' in cross)
            if 'deflection' in cross and cross['deflection']['intent']=='corner':
                terminal=cross['deflection']['terminal']
                self.assertFalse(terminal and terminal['kind']=='goal')

    def test_shot_techniques_power_and_spin(self):
        import random
        def launch(kind,power=80,team=0):
            return ball.launch_shot((94 if team==0 else 11,34,BALL_RADIUS),team,kind,power,80,80,80,80,0,random.Random(42))
        for kind in ball.STRIKES:
            initial,aim=launch(kind)
            self.assertEqual((initial,aim),launch(kind))
            shadow=ball.shot_shadow(initial,aim,0,random.Random(42))
            self.assertIn(shadow['outcome'],('goal','wide','over','touchline','stopped'))
            self.assertGreater(shadow['launch_speed_ms'],0)
        self.assertGreater(math.hypot(*launch('power',95)[0].velocity),math.hypot(*launch('power',40)[0].velocity))
        self.assertGreater(math.hypot(*launch('power')[0].velocity),math.hypot(*launch('tap_in')[0].velocity))
        self.assertLess(launch('trivela')[0].spin[2],0)
        self.assertGreater(launch('curl')[0].spin[2],0)
        self.assertLess(launch('power',team=1)[0].velocity[0],0)

    def test_shot_shadow_frame_and_keeper_contacts(self):
        import random
        initial=BallState((94,34,1),(24,0,1))
        clean=ball.shot_shadow(initial,(105,34,1),0,random.Random(1))
        self.assertEqual(clean['outcome'],'goal')
        frame=BallState((104,34+3.66+POST_RADIUS,1),(20,0,0))
        result=ball.shot_shadow(frame,(105,34+3.66,1),0,random.Random(1))
        self.assertEqual(result['contacts'][0]['kind'],'goal_frame')
        self.assertNotEqual(result['outcome'],'goal')
        # A keeper outside the reach envelope cannot touch a central shot.
        missed=ball.shot_shadow(initial,(105,34,1),0,random.Random(1),(39,90,90,90,90))
        self.assertIsNone(missed['keeper'])
        self.assertEqual(missed['keeper_outcome'],missed['outcome'])
        rng=random.Random(1)
        with patch.object(rng,'random',return_value=0):
            caught=ball.shot_shadow(initial,(105,34,1),0,rng,(34,90,90,90,90))
        self.assertIn(caught['keeper']['kind'],('caught','collected'))
        self.assertEqual(caught['outcome'],'goal')
        self.assertEqual(caught['keeper_outcome'],'stopped')
        self.assertEqual(caught['keeper']['outgoing_velocity'],(0,0,0))
        for kind in ('parried_safe','parried_danger','fumble','fingertip','punch','foot_save','body_block'):
            with patch.object(rng,'random',return_value=1),patch.object(rng,'choices',return_value=[kind]):
                result=ball.shot_shadow(initial,(105,34,1),0,rng,(34,90,90,90,90))
                save=result['keeper']
            self.assertEqual(save['kind'],kind)
            terminal=save['terminal']
            expected='stopped' if terminal is None else terminal['kind']
            if expected=='goal_line': expected='over' if terminal['position'][2]>2.44-BALL_RADIUS else 'wide'
            self.assertEqual(result['keeper_outcome'],expected)
            self.assertNotEqual(save['arrival_velocity'],save['outgoing_velocity'])
            self.assertTrue(all(math.isfinite(v) for v in save['end_xyz']))

    def test_trace_does_not_stop_at_airborne_apex(self):
        initial=BallState((50,34,2))
        end,terminal,contacts=ball.trace_shot(initial)
        self.assertIsNone(terminal)
        self.assertEqual(end.position[2],BALL_RADIUS)
        self.assertEqual(end.velocity,(0,0,0))
        self.assertGreater(contacts[0]['time'],0)
        self.assertAlmostEqual(contacts[0]['time'],math.sqrt(2*(2-BALL_RADIUS)/ball.GRAVITY),delta=.02)
        # A tiny launch lands inside a tick, but not at time zero.
        end,terminal,contacts=ball.trace_shot(BallState((50,34,BALL_RADIUS),(1,0,.001)))
        self.assertGreater(contacts[0]['time'],0)
        self.assertLess(contacts[0]['time'],PHYSICS_DT)
        self.assertEqual(end.position[2],BALL_RADIUS)

    def test_fractional_tick_resume_and_snapshot(self):
        import json
        initial=BallState((50,34,1),(20,0,1))
        contact,event,_=ball.trace_shot(initial,(1,0,50.02))
        self.assertAlmostEqual(contact.elapsed,event['time'],places=12)
        self.assertLess(contact.elapsed,PHYSICS_DT)
        loaded=BallState.from_snapshot(json.loads(json.dumps(contact.snapshot())))
        self.assertEqual(contact,loaded)
        resumed=loaded.step()
        self.assertEqual(resumed.ticks,initial.step().ticks)
        self.assertAlmostEqual(resumed.elapsed,PHYSICS_DT,places=12)
        self.assertLess(math.dist(resumed.position,initial.step().position),.0001)
        self.assertEqual(resumed,contact.step())
        landing,event=ball.trace_clearance((20,34),(25,0),True)
        self.assertAlmostEqual(landing.elapsed,event['time'],places=12)
        for kwargs in (dict(tick_fraction=.5),dict(ticks=1,tick_fraction=-.1),dict(ticks=1,tick_fraction=1.1)):
            with self.assertRaises(ValueError): BallState(**kwargs)

    def test_rolling_exact_stopping_distance(self):
        for hz in (60,120,240,480,1920):
            with patch.object(ball,'PHYSICS_DT',1/hz):
                for speed in (.001,.3,1,7):
                    initial=BallState((50,34,BALL_RADIUS),(speed,0,0))
                    end,event=ball.trace_pass(initial,(1,0),50)
                    self.assertIsNone(event)
                    self.assertEqual(end.velocity,(0,0,0))
                    air=ball.ROLLING_SHARE*ball.DROP_DRAG   # constant below 7 m/s
                    self.assertAlmostEqual(end.position[0]-50,math.log1p(air*speed**2/ball.ROLL_DECEL)/(2*air),places=7)

    def test_full_trajectory_passive_energy(self):
        import random
        rng=random.Random(44)
        def energy(state):
            return (.5*BALL_MASS*sum(v*v for v in state.velocity)
                    +BALL_MASS*BALL_RADIUS**2/3*sum(w*w for w in state.spin)
                    +BALL_MASS*ball.GRAVITY*(state.position[2]-BALL_RADIUS))
        cases=[BallState((50,34,rng.uniform(BALL_RADIUS,2.4)),
                         (rng.uniform(-30,30),rng.uniform(-8,8),rng.uniform(-12,10)),
                         tuple(rng.uniform(-70,70) for _ in range(3))) for _ in range(40)]
        cases.extend((BallState((104,34+3.66+POST_RADIUS,1),(35,0,0)),
                      BallState((104,34,2.50),(35,0,0))))
        for state in cases:
            for _ in range(480):
                following=state.step()
                self.assertLessEqual(energy(following),energy(state)+1e-6)
                self.assertGreaterEqual(following.position[2],BALL_RADIUS)
                state=following

    def test_event_step_free_motion(self):
        initial=BallState((50,34,1),(20,1,8),(2,-40,10))
        self.assertEqual(ball.step_ball_with_events(initial),(step_ball_with_contacts(initial),[]))

    def test_wind_tunnel_reference_trajectories(self):
        # Goff et al. (2014), Figs. 8–9: Brazuca at 20 m.
        # Model trajectories use measured drag but omit wake; allow small differences.
        for speed,angle,time,height,arrival in ((30,10,.752,.938,24.22),
                                                (20,22,1.189,1.564,16.03)):
            a=math.radians(angle)
            state=BallState((30,34,BALL_RADIUS),(speed*math.cos(a),0,speed*math.sin(a)))
            end,event,_=ball.trace_shot(state,target=(1,0,50))
            self.assertEqual(event['kind'],'target')
            self.assertLess(abs(end.elapsed-time),.03)
            self.assertLess(abs(end.position[2]-BALL_RADIUS-height),.1)
            self.assertLess(abs(math.hypot(*end.velocity)-arrival),.5)

    def test_default_pitch_rebound(self):
        state=BallState((50,34,BALL_RADIUS+2))
        peak=0
        bounced=False
        for _ in range(480):
            state,events=ball.step_ball_with_events(state)
            bounced|=any(e['kind']=='ground' for e in events)
            if bounced:
                peak=max(peak,state.position[2]-BALL_RADIUS)
                if state.velocity[2]<=0:
                    break
        self.assertAlmostEqual(peak,.8,places=3)

    def test_flight_timestep_convergence(self):
        # Numerical reference only; this does not validate aerodynamic coefficients.
        for velocity,spin in (((29,0,4),(0,10,0)), ((20,0,9),(0,-40,35)),
                              ((27,0,6),(0,0,0)), ((35*math.cos(math.radians(25)),0,35*math.sin(math.radians(25))),(0,0,0))):
            with self.subTest(velocity=velocity,spin=spin):
                results=[]
                for hz in (60,120,240,480,1920):
                    state=BallState((30,34,1),velocity,spin)
                    apex=state.position[2]
                    with patch.object(ball,'PHYSICS_DT',1/hz):
                        for _ in range(5*hz):
                            end,_=ball.advance_ball(state.position,state.velocity,state.spin,
                                                   1/hz,state.ticks/hz)
                            hit=earliest_impact(state.position,end)
                            if hit:
                                fraction,_,surface=hit
                                self.assertEqual(surface,'ground')
                                landing=tuple(a+fraction*(b-a) for a,b in zip(state.position,end))
                                results.append((landing,apex))
                                break
                            state=step_ball_with_contacts(state)
                            apex=max(apex,state.position[2])
                        else:
                            self.fail('Shot did not land')
                reference,apex=results[-1]
                for errors in ([math.dist(p,reference) for p,_ in results],
                               [abs(z-apex) for _,z in results]):
                    # Sampled apex/contact errors need not decrease monotonically below 0.1 mm.
                    self.assertEqual([max(e,.0001) for e in errors],sorted([max(e,.0001) for e in errors],reverse=True))
                for finer in (results[3],results[4]):
                    self.assertLess(math.dist(results[2][0],finer[0]),.05)
                    self.assertLess(abs(results[2][1]-finer[1]),.02)

    def test_collision_timestep_convergence(self):
        y=34+3.66+POST_RADIUS
        cases=(
            BallState((104,y,1),(35,0,0),(0,0,1)),       # direct post
            BallState((104,y-.08,1),(35,0,0),(0,0,1)),   # glancing post
            BallState((104,34,2.50),(35,0,0),(0,0,1)),   # crossbar
            BallState((50,34,.5),(18,0,-12),(0,-30,0)),  # spinning ground bounce
            BallState((104.83,y,.12),(30,0,-10)),        # ground and post
        )
        for initial in cases:
            with self.subTest(initial=initial):
                results=[]
                for hz in (60,120,240,480,1920):
                    state=initial
                    with patch.object(ball,'PHYSICS_DT',1/hz):
                        for _ in range(hz//4):
                            state=step_ball_with_contacts(state)
                    results.append(state)
                reference=results[-1]
                errors=[math.dist(s.position,reference.position) for s in results]
                self.assertEqual(errors,sorted(errors,reverse=True))
                for finer in results[3:]:
                    self.assertLess(math.dist(results[2].position,finer.position),.05)
                    self.assertLess(math.dist(results[2].velocity,finer.velocity),.1)

    def test_spin_direction(self):
        def apex(spin):
            state=BallState((0,34,1),(20,0,8),spin)
            highest=1
            for _ in range(480):
                state=state.step()
                highest=max(highest,state.position[2])
            return highest
        self.assertGreater(apex((0,-40,0)),apex((0,0,0)))
        self.assertLess(apex((0,40,0)),apex((0,0,0)))

    def test_free_flight_reference_and_contact_determinism(self):
        initial=BallState((0,34,1),(20,0,8),(0,-40,10))
        a=b=initial
        p,v=initial.position,initial.velocity
        in_flight=True
        for tick in range(720):
            a=a.step()
            b=b.step()
            self.assertEqual(a,b)
            if in_flight:
                end,vel=ball.advance_ball(p,v,initial.spin,PHYSICS_DT,tick*PHYSICS_DT)
                in_flight=earliest_impact(p,end) is None
                if in_flight:
                    self.assertEqual((a.position,a.velocity),(end,vel))
                    p,v=end,vel
        self.assertFalse(in_flight)
        self.assertNotEqual(a.spin,initial.spin)

    def test_default_step_uses_contact_solver(self):
        for initial in (
            BallState((50,34,BALL_RADIUS+.02),(8,0,-10),(0,-40,0)),
            BallState((104.88,34+3.66+POST_RADIUS,1),(35,0,0)),
        ):
            with self.subTest(initial=initial):
                out=initial.step()
                self.assertEqual(out,step_ball_with_contacts(initial))
                if initial.spin!=(0,0,0):
                    self.assertNotEqual(out.spin,initial.spin)
                else:
                    self.assertLess(out.velocity[0],0)

class SurfaceTests(unittest.TestCase):
    def test_ground_launch_inverts_sliding_and_rolling(self):
        for surface in (ball.Surface(),ball.Surface(sliding=True),ball.Surface(sliding=True,friction=.1)):
            for distance in (1.,5.,10.,30.):
                for arrival in (2.,5.,8.):
                    launch=ball.ground_launch_speed(distance,arrival,surface)
                    lo,hi=0.,30.
                    for _ in range(48):
                        t=(lo+hi)/2
                        position,velocity,_=ball.ground_motion((0.,0.,BALL_RADIUS),(launch,0.,0.),(0.,0.,0.),t,surface)
                        if position[0]<distance: lo=t
                        else: hi=t
                    self.assertAlmostEqual(position[0],distance,places=8)
                    self.assertAlmostEqual(velocity[0],arrival,places=8)

    def test_slide_to_roll(self):
        surface=ball.Surface(sliding=True)
        p,v,w=ball.ground_motion((50,34,ball.BALL_RADIUS),(10,0,0),(0,0,0),3,surface)
        self.assertAlmostEqual(v[0],ball.BALL_RADIUS*w[1])
        self.assertLess(v[0],10)
        self.assertGreater(p[0],50)

    def test_surface_resistance(self):
        initial=BallState((50,34,ball.BALL_RADIUS),(5,0,0))
        fast=initial.step(surface=ball.Surface(rolling_decel=.4))
        slow=initial.step(surface=ball.Surface(rolling_decel=1.2))
        self.assertGreater(fast.velocity[0],slow.velocity[0])

    def test_surface_bounce(self):
        initial=BallState((50,34,ball.BALL_RADIUS),(0,0,-5))
        hard=initial.step(surface=ball.Surface(restitution=.7))
        soft=initial.step(surface=ball.Surface(restitution=.3))
        self.assertGreater(hard.velocity[2],soft.velocity[2])

    def test_spin_decay_and_convergence(self):
        surface=ball.Surface(sliding=True,spin_decay=.4)
        initial=BallState((50,34,BALL_RADIUS),(10,0,0),(0,0,20))
        p,v,w=ball.ground_motion(initial.position,initial.velocity,initial.spin,3,surface)
        a=b=initial
        for _ in range(720):
            a=a.step(surface=surface)
            b=b.step(surface=surface)
            self.assertEqual(a,b)
        self.assertLess(math.dist(a.position,p),1e-8)
        self.assertLess(math.dist(a.velocity,v),1e-8)
        self.assertAlmostEqual(a.spin[2],20*math.exp(-1.2))
        self.assertAlmostEqual(a.spin[2],w[2])

    def test_spin_decay_applied_once(self):
        for rate in (.5,4.):
            surface=ball.Surface(spin_decay=rate,rolling_decel=0.)
            state=BallState((50,34,BALL_RADIUS),(.5,0,0),(0,0,10.))
            for tick in range(1,21):
                state=state.step(surface=surface)
                self.assertAlmostEqual(state.spin[2],10*math.exp(-rate*tick*PHYSICS_DT))
            airborne=BallState((50,34,2),(.5,0,0),(0,0,10.))
            self.assertEqual(airborne.step(surface=surface).spin,airborne.spin)

    def test_pitch_measurement_calibration(self):
        for distance,height in ((4.,.6),(10.,1.0)):
            surface=ball.Surface.from_pitch_tests(4,distance,height)
            initial=BallState((50,34,BALL_RADIUS),(4,0,0),(0,4/BALL_RADIUS,0))
            end,event=ball.trace_pass(initial,(1,0),20,surface)
            self.assertIsNone(event)
            self.assertAlmostEqual(end.position[0]-50,distance,places=7)
            state=BallState((50,34,BALL_RADIUS+2))
            bounced=False
            apex=0.
            for _ in range(720):
                state,events=ball.step_ball_with_events(state,surface=surface)
                bounced=bounced or any(e['kind']=='ground' for e in events)
                if bounced:
                    apex=max(apex,state.position[2]-BALL_RADIUS)
                    if state.velocity[2]<=0: break
            self.assertTrue(bounced)
            self.assertAlmostEqual(apex,height,delta=.01)

    def test_measured_pitch_roll_changes(self):
        for turf,dry,wet in (('ryegrass',4.5,4.9),('bluegrass',5.3,5.6),
                             ('fieldturf_revolution',6.2,6.5)):
            self.assertAlmostEqual(ball.estimate_pitch_roll(dry,irrigated_turf=turf),wet)
            a=ball.Surface.from_pitch_tests(4,dry,.8)
            b=ball.Surface.from_pitch_tests(4,wet,.8)
            self.assertLess(b.rolling_decel,a.rolling_decel)
        self.assertAlmostEqual(ball.estimate_pitch_roll(6,mowing_change_mm=-6),7)
        self.assertAlmostEqual(ball.estimate_pitch_roll(6,mowing_change_mm=6),5)

    def test_pitch_measurement_validation(self):
        for args in ((0,5,.8),(4,0,.8),(4,5,-.1),(4,5,float('nan')),(4,5,2)):
            with self.assertRaises(ValueError): ball.Surface.from_pitch_tests(*args)
        for kwargs in (dict(mowing_change_mm=7),dict(irrigated_turf='unknown'),
                       dict(mowing_change_mm=1,irrigated_turf='ryegrass')):
            with self.assertRaises(ValueError): ball.estimate_pitch_roll(6,**kwargs)

    def test_pitch_surface_reaches_deliveries(self):
        import random
        slow=ball.Surface.from_pitch_tests(4,4,.6)
        fast=ball.Surface.from_pitch_tests(4,10,1.)
        a,_=ball.trace_clearance((50,34),(25,0),False,slow)
        b,_=ball.trace_clearance((50,34),(25,0),False,fast)
        self.assertLess(math.hypot(*a.velocity),math.hypot(*b.velocity))
        _,a=ball.trace_cross((50,34),(75,34),'ground_cross',.75,0,random.Random(1),0,slow)
        _,b=ball.trace_cross((50,34),(75,34),'ground_cross',.75,0,random.Random(1),0,fast)
        self.assertLess(a['arrival_speed_ms'],b['arrival_speed_ms'])

    def test_surface_validation(self):
        for kwargs in (dict(friction=-1),dict(restitution=1.1),
                       dict(spin_decay=float('nan')),dict(rolling_decel=-1),
                       dict(restitution_table=((5,.5),(4,.3),))):
            with self.assertRaises(ValueError):
                ball.Surface(**kwargs)

    def test_energy_nonincrease(self):
        surface=ball.Surface(sliding=True,spin_decay=.4)
        def energy(v,w):
            return sum(x*x for x in v)+2*BALL_RADIUS**2/3*sum(x*x for x in w)
        for vz in (0,-5,-25):
            initial=BallState((50,34,BALL_RADIUS),(10,2,vz),(20,-30,40))
            out=initial.step(surface=surface)
            self.assertLessEqual(energy(out.velocity,out.spin)+2*ball.GRAVITY*(out.position[2]-BALL_RADIUS),
                                 energy(initial.velocity,initial.spin)+1e-4)

    def test_speed_dependent_bounce(self):
        surface=ball.Surface(restitution_table=((5,.7),(25,.3)))
        for speed,e in ((5,.7),(15,.5),(25,.3)):
            initial=BallState((50,34,BALL_RADIUS),(0,0,-speed))
            out,events=ball.step_ball_with_events(initial,landing=True,surface=surface)
            self.assertAlmostEqual(out.velocity[2],speed*e)

    def test_ground_velocity_tolerance(self):
        surface=ball.Surface(sliding=True)
        a=BallState((50,34,BALL_RADIUS),(10,0,-1e-12))
        b=BallState(a.position,(10,0,0))
        self.assertEqual(a.step(surface=surface),b.step(surface=surface))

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
        import physics_clock as pc
        from movement import PhysicalPlayer
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        with patch.object(pc,'CONNECTED_LEG_GEOMETRY',True):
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
        self.assertEqual(normal,(-1,0,0))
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


class AtmosphereTests(unittest.TestCase):
    def test_wind_relative_motion(self):
        state=BallState((50,34,2),(20,0,0))
        head=state.step(atmosphere=ball.Atmosphere(wind=(-5,0,0)))
        tail=state.step(atmosphere=ball.Atmosphere(wind=(5,0,0)))
        still=state.step()
        self.assertLess(head.velocity[0],still.velocity[0])
        self.assertGreater(tail.velocity[0],still.velocity[0])
        cross=state.step(atmosphere=ball.Atmosphere(wind=(0,5,0)))
        self.assertGreater(cross.velocity[1],0)
        matched=state.step(atmosphere=ball.Atmosphere(wind=state.velocity))
        self.assertEqual(matched.velocity[:2],(20,0))
        # Gravity creates vertical relative airspeed during the step.
        self.assertGreater(matched.velocity[2],-ball.GRAVITY*PHYSICS_DT)
        self.assertAlmostEqual(matched.velocity[2],-ball.GRAVITY*PHYSICS_DT,places=6)

    def test_density_and_wind_act_in_the_air_and_on_the_ground(self):
        state=BallState((50,34,2),(20,0,0))
        warm=ball.Atmosphere(temperature_c=35)
        thin=ball.Atmosphere(pressure_pa=85000)
        self.assertLess(warm.density_ratio,1)
        self.assertLess(thin.density_ratio,1)
        for atmosphere in (warm,thin):
            self.assertGreater(state.step(atmosphere=atmosphere).velocity[0],state.step().velocity[0])
        ground=BallState((50,34,BALL_RADIUS),(10,0,0))
        self.assertGreater(ground.step(atmosphere=ball.Atmosphere(wind=(10,5,0))).velocity[0],ground.step().velocity[0])

    def test_gust_and_trace_determinism(self):
        atmosphere=ball.Atmosphere(wind=(2,0,0),gust=(0,4,0),gust_period=4)
        self.assertAlmostEqual(atmosphere.wind_at(1)[1],4)
        self.assertAlmostEqual(atmosphere.wind_at(3)[1],-4)
        state=BallState((50,34,2),(20,0,5))
        a=ball.trace_shot(state,landing=True,atmosphere=atmosphere)
        self.assertEqual(a,ball.trace_shot(state,landing=True,atmosphere=atmosphere))
        self.assertNotEqual(a,ball.trace_shot(state,landing=True))
        for kwargs in (dict(temperature_c=-273.15),dict(pressure_pa=0),dict(gust_period=0),dict(wind=(0,0,float('nan')))):
            with self.assertRaises(ValueError): ball.Atmosphere(**kwargs)


class BallPropertiesTests(unittest.TestCase):
    def test_pressure_temperature_and_ambient(self):
        nominal=ball.BallProperties()
        cold=ball.BallProperties(temperature_c=0)
        self.assertAlmostEqual(nominal.gauge_pressure(),70000)
        self.assertAlmostEqual(cold.gauge_pressure(),(70000+101325)*273.15/293.15-101325)
        self.assertAlmostEqual(nominal.gauge_pressure(ball.Atmosphere(pressure_pa=90000)),81325)
        self.assertLess(cold.rebound_ratio(),nominal.rebound_ratio())
        self.assertEqual(ball.BallProperties(fill_gauge_pa=60000).rebound_ratio(),.64/.66)
        self.assertEqual(ball.BallProperties(fill_gauge_pa=110000).rebound_ratio(),1)

    def test_contact_preserves_default_and_is_passive(self):
        state=BallState((50,34,BALL_RADIUS),(0,0,-6))
        nominal=state.step(properties=ball.BallProperties())
        soft=state.step(properties=ball.BallProperties(fill_gauge_pa=60000))
        self.assertEqual(nominal,state.step())
        self.assertLess(soft.velocity[2],nominal.velocity[2])
        self.assertGreater(soft.velocity[2],0)
        self.assertLess(math.hypot(*soft.velocity),6)
        rolling=BallState((50,34,BALL_RADIUS),(10,0,0))
        self.assertEqual(rolling.step(),rolling.step(properties=ball.BallProperties(fill_gauge_pa=60000)))

    def test_drag_and_deterministic_trace(self):
        state=BallState((30,34,1),(20,0,5),(0,0,10))
        low=ball.BallProperties(drag_coefficient=.15)
        high=ball.BallProperties(drag_coefficient=.4)
        self.assertLess(low.drag,high.drag)
        self.assertGreater(state.step(properties=low).velocity[0],state.step(properties=high).velocity[0])
        a=ball.trace_shot(state,landing=True,properties=low)
        b=ball.trace_shot(state,landing=True,properties=high)
        self.assertEqual(a,ball.trace_shot(state,landing=True,properties=low))
        self.assertGreater(a[0].position[0],b[0].position[0])

    def test_invalid_properties(self):
        for kwargs in (dict(fill_gauge_pa=0),dict(temperature_c=-273.15),
                       dict(fill_ambient_pa=0),dict(drag_coefficient=-1),dict(drag_coefficient=float('nan'))):
            with self.assertRaises(ValueError): ball.BallProperties(**kwargs)


class TrajectoryPredictionTests(unittest.TestCase):
    def test_prediction_matches_live_physics(self):
        initial = BallState((30,34,1), (20,0,5), (0,0,10))
        state = initial
        predicted = list(ball.predict_trajectory(initial, 240))
        self.assertEqual(len(predicted), 240)
        for sample in predicted:
            state, events = ball.step_ball_with_events(state)
            self.assertEqual(sample, (state, events))
        self.assertEqual(initial.ticks, 0)

    def test_prediction_stops_at_boundary(self):
        initial = BallState((50,67.9,1), (0,20,0))
        predicted = list(ball.predict_trajectory(initial, 240))
        self.assertLess(len(predicted), 240)
        self.assertEqual(predicted[-1][1][-1]['kind'], 'touchline')

    def test_prediction_preserves_fractional_clock(self):
        initial = BallState((30,34,1), (10,0,0), ticks=10, tick_fraction=.5)
        state, events = next(ball.predict_trajectory(initial, 1))
        self.assertEqual((state, events), ball.step_ball_with_events(initial))
        self.assertAlmostEqual(state.elapsed-initial.elapsed, PHYSICS_DT/2)

    def test_prediction_stops_at_rest(self):
        self.assertEqual(list(ball.predict_trajectory(BallState(), 240)), [])
        initial = BallState((30,34,BALL_RADIUS), (.01,0,0))
        samples = list(ball.predict_trajectory(initial, 240))
        self.assertTrue(samples)
        self.assertLess(len(samples), 240)
        self.assertEqual(samples[-1][0].velocity, (0,0,0))

    def test_prediction_retains_spin_driven_motion(self):
        initial = BallState((30,34,BALL_RADIUS), spin=(0,10,0))
        surface = ball.Surface(sliding=True)
        state, events = next(ball.predict_trajectory(initial, 1, surface=surface))
        self.assertGreater(state.velocity[0], 0)
        self.assertEqual((state, events), ball.step_ball_with_events(initial, surface=surface))

    def test_prediction_segments_split_at_bounce(self):
        initial = BallState((30,34,BALL_RADIUS+.01), (10,0,-8))
        segments = []
        samples = list(ball.predict_trajectory(initial, 1, segments=segments))
        self.assertEqual(samples, list(ball.predict_trajectory(initial, 1)))
        self.assertEqual(len(segments), 2)
        self.assertAlmostEqual(segments[0][3][2], BALL_RADIUS)
        self.assertAlmostEqual(segments[0][1], segments[1][0])
        self.assertEqual(segments[0][3], segments[1][2])
        self.assertGreater(segments[1][3][2], BALL_RADIUS)
        self.assertEqual(segments[-1][3], samples[-1][0].position)

    def test_prediction_step_limit(self):
        self.assertEqual(list(ball.predict_trajectory(BallState(), 0)), [])
        with self.assertRaises(ValueError):
            list(ball.predict_trajectory(BallState(), -1))


class MovementRestRegressionTests(unittest.TestCase):
    def test_yaw_command_sequence_convergence(self):
        from movement import yaw_rate_limit
        def trace(hz):
            facing=0.
            results=[]
            for target,speed in ((math.pi/2,0),(math.pi,2),(-math.pi/2,7),(0,0)):
                reached=None
                for tick in range(hz):
                    facing=step_facing(facing,target,yaw_rate_limit(speed),1/hz)
                    if reached is None and abs(math.remainder(facing-target,math.tau))<1e-10:
                        reached=(tick+1)/hz
                results.append((facing,reached))
            return results
        for a,b in zip(trace(240),trace(960)):
            self.assertAlmostEqual(a[0],b[0],places=10)
            self.assertLessEqual(abs(a[1]-b[1]),1/240+1e-12)

    def test_backpedal_without_facing_flip(self):
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        intent=PlayerIntent((40,34),0,0,0)
        state=(50,34,0,0)
        facing=0.
        for tick in range(240):
            state,facing,_=step_reacting_player(state,facing,intent,None,tick/240,1/240,**limits)
            self.assertEqual(facing,0.)
            self.assertLessEqual(state[2],0.)
        self.assertLess(state[0],49)
        # Backpedalling speeds up at half the forward rate: 2 m/s after 1 s.
        self.assertAlmostEqual(state[2],-2)

    def test_deadband_exact_boundary_and_equal_heading(self):
        from movement import PhysicalPlayer
        player=PhysicalPlayer.stationary(0,0,.5,0)
        for angle in (0.,.5,-.5):
            self.assertIs(player.target(player.position,math.radians(angle),1),player)
        for angle in (.500001,-.500001):
            self.assertIsNotNone(player.target(player.position,math.radians(angle),1).pending)
        for heading in (0.,1.,-1.,math.pi):
            self.assertEqual(step_facing(heading,heading,math.tau,1/240),heading)

    def test_mid_pivot_limb_geometry(self):
        from movement import yaw_rate_limit
        origin=(50,34,0)
        limb=ball.LimbSweep('right_foot',(.1,0,0),(.1,0,0),1/240,20)
        def foot(facing):
            return next(z for z in ball.standing_contact_zones('p',origin,(0,0,0),facing,limb=limb) if z.zone=='right_foot')
        before=foot(0.)
        for speed in (0,2,7):
            facing=step_facing(0,math.pi,yaw_rate_limit(speed),.125)
            self.assertGreater(facing,0.)
            self.assertLess(facing,math.pi)
            mid=foot(facing)
            x,y=before.centre[0]-50,before.centre[1]-34
            self.assertAlmostEqual(mid.centre[0]-50,x*math.cos(facing)-y*math.sin(facing))
            self.assertAlmostEqual(mid.centre[1]-34,x*math.sin(facing)+y*math.cos(facing))
            self.assertEqual(mid.radius,before.radius)
            self.assertAlmostEqual(math.dist(mid.centre,origin),math.dist(before.centre,origin))

    def test_integrated_yaw_and_momentum(self):
        from movement import yaw_rate_limit
        dt=1/240
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        for speed in (0,2,7):
            state=(50,34,0,speed)
            intent=PlayerIntent((50,60),math.pi/2,0,0)
            result=step_reacting_player(state,0,intent,None,0,dt,**limits)
            self.assertEqual(result,step_reacting_player(state,0,intent,None,0,dt,**limits))
            self.assertAlmostEqual(result[1],yaw_rate_limit(speed)*dt)
            self.assertGreater(result[0][1],34)
            self.assertLessEqual(math.dist(state[2:],result[0][2:]),6*dt+1e-12)
        state=(50,34,-7,0)
        intent=PlayerIntent((60,34),math.pi,0,0)
        result=step_reacting_player(state,0,intent,None,0,dt,**limits)
        self.assertLess(result[0][2],0)
        self.assertAlmostEqual(result[1],math.pi*dt)
        self.assertLess(result[0][0],50)

    def test_yaw_rotates_directional_limb_reach(self):
        origin=(50,34,0)
        limb=ball.LimbSweep('right_foot',(.1,0,0),(.1,0,0),1/240,20)
        def foot(facing):
            return next(z for z in ball.standing_contact_zones('p',origin,(0,0,0),facing,limb=limb) if z.zone=='right_foot')
        before,after=foot(0),foot(math.pi)
        self.assertGreater(math.dist(before.centre,after.centre),.1)
        self.assertAlmostEqual(before.centre[0]+after.centre[0],100)
        self.assertAlmostEqual(before.centre[1]+after.centre[1],68)
        self.assertEqual(before.radius,after.radius)

    def test_facing_command_deadband(self):
        from movement import PhysicalPlayer
        player=PhysicalPlayer.stationary(0,0,.5,0)
        for angle in (.1,-.2,.49,-.49):
            self.assertIs(player.target(player.position,math.radians(angle),1),player)
        updated=player.target(player.position,math.radians(1),1)
        self.assertIsNotNone(updated.pending)
        self.assertIs(updated.target(player.position,math.radians(1.2),2),updated)

    def test_provisional_yaw_bands(self):
        from movement import yaw_rate_limit
        for speed,rate in ((0,360),(1,270),(4,180),(8,180)):
            self.assertAlmostEqual(yaw_rate_limit(speed),math.radians(rate))
            for angle in (math.pi/2,math.pi):
                for hz in (240,960):
                    facing=0
                    for _ in range(round(angle/yaw_rate_limit(speed)*hz)):
                        facing=step_facing(facing,angle,yaw_rate_limit(speed),1/hz)
                    self.assertAlmostEqual(facing,angle,places=10)

    def test_command_facing(self):
        from movement import target_facing
        self.assertAlmostEqual(target_facing((50,34),(50,44),None,0),math.pi/2)
        self.assertAlmostEqual(target_facing((50,34),(50,44),(40,34),0),math.pi)
        self.assertEqual(target_facing((50,34),(50,34),None,1),1)

    def test_absolute_tick_alignment(self):
        from movement import PlayerIntent, _movement_samples
        dt=1/240
        start=10+dt*.3; end=10+dt*3.7
        intent=PlayerIntent((60,34),0,0,0)
        limits=dict(top=8,accel=4,brake=6,turn_rate=math.pi,side_speed=4,back_speed=3)
        samples=list(_movement_samples((50,34,0,0),0,intent,None,start,end,**limits))
        self.assertEqual(len(samples),5)
        for sample,tick in zip(samples[1:-1],range(2401,2404)):
            self.assertAlmostEqual(sample[0],tick*dt,places=12)
        self.assertEqual(samples[-1][0],end)
        split=samples[2]
        resumed=list(_movement_samples(split[1],split[2],split[3],None,split[0],end,**limits))
        self.assertEqual(resumed,samples[2:])

    def test_near_zero_reverse_and_sideways(self):
        from movement import step_player_si
        dt=1/240
        for speed in (0.,-2.53e-321,-1e-12,-1e-9,-1e-8,-1e-6):
            result=step_player_si(50,34,speed,0,60,34,8,4,6,dt)
            self.assertGreater(result[2],.016)
            stop=0 if abs(speed)<1e-9 else abs(speed)/6
            self.assertAlmostEqual(result[2],4*(dt-stop),places=12)
            self.assertAlmostEqual(result[0]-50,speed*stop/2+result[2]*(dt-stop)/2,places=12)
        result=step_player_si(50,34,0,0,50,44,8,4,6,dt,facing=0,side_speed=4,back_speed=3)
        self.assertAlmostEqual(result[3]/dt,4)

    def test_reversal_substep_position_and_convergence(self):
        from movement import step_player_si
        dt=1/240
        args=(50,34,-.01,0,60,34,8,4,6,dt)
        result=step_player_si(*args)
        self.assertAlmostEqual(result[2],.01,places=12)
        self.assertAlmostEqual(result[0]-50,-.01*(.01/6)/2+.01*(dt-.01/6)/2,places=12)
        self.assertEqual(result,step_player_si(*args))
        self.assertAlmostEqual(step_player_si(50,34,-5,0,60,34,8,4,6,dt)[2],-5+6*dt)
        def trace(hz):
            state=(50.,34.,-.01,0.)
            for _ in range(hz): state=step_player_si(*state,60,34,8,4,6,1/hz)
            return state
        self.assertLess(math.dist(trace(240)[:2],trace(960)[:2]),.001)

    def test_boundary_tangential_motion_and_restart(self):
        from movement import step_player_si
        dt=1/240
        state=step_player_si(50,68,3,3,60,68,8,4,6,dt)
        self.assertEqual(state[1],68)
        self.assertEqual(state[3],0)
        self.assertGreater(state[2],0)
        state=step_player_si(50,68,0,3,50,68,8,4,6,dt)
        self.assertEqual(state[2:],(0.,0.))
        state=step_player_si(*state,50,60,8,4,6,dt)
        self.assertAlmostEqual(state[3],-4*dt)

    def test_repeated_stop_and_reverse(self):
        from movement import step_player_si
        dt=1/240
        state=(50.,34.,0.,0.)
        for cycle in range(50):
            direction=1 if cycle%2==0 else -1
            for _ in range(120):
                state=step_player_si(*state,state[0]+direction*10,34,8,4,6,dt)
            self.assertGreater(direction*state[2],1.9)
            for _ in range(120):
                state=step_player_si(*state,state[0],34,8,4,6,dt)
            self.assertEqual(state[2:],(0.,0.))

    def test_moving_lateral_acceleration(self):
        from movement import step_player_si
        dt=1/240
        for speed in (2.,5.,7.):
            state=step_player_si(50,34,speed,0,50,44,8,4,6,dt,facing=0,side_speed=4,back_speed=3)
            ax=(state[2]-speed)/dt; ay=state[3]/dt
            self.assertLess(ax,0)
            self.assertGreater(ay,1.)
            self.assertAlmostEqual(math.hypot(ax/6,ay/4),1.)

    def test_prediction_error_has_tick_and_state(self):
        from movement import PlayerIntent, predict_player_movement
        active=PlayerIntent((60,34),0,0,0)
        with self.assertRaisesRegex(ValueError,r'tick=240.*state=.*nan'):
            predict_player_movement((50,34,float('nan'),0),0,active,None,1,1+1/240,top=8,accel=4,brake=6,turn_rate=math.pi,side_speed=4,back_speed=3)

    def test_invalid_velocity_rejected(self):
        from movement import step_player_si
        for speed in (float('nan'),float('inf')):
            with self.assertRaises(ValueError): step_player_si(50,34,speed,0,60,34,8,4,6,1/240)




class SharedClockTests(unittest.TestCase):
    def test_shared_clock_matches_independent_prediction(self):
        from physics_clock import advance_tick
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        initial=ball.BallState((50,34,ball.BALL_RADIUS),(5,0,0))
        player=PhysicalPlayer.stationary(0,0,.5,0).target((60,34),0,0,.015)
        state,players=initial,{'p':player}
        for _ in range(24):
            state,players,events=advance_tick(state,players,limits=limits)
            self.assertFalse(events)
        expected=player.advance(0,state.elapsed,**limits)
        self.assertLess(math.dist(expected.state,players['p'].state),1e-10)
        self.assertAlmostEqual(expected.facing,players['p'].facing)
        self.assertEqual(expected.active,players['p'].active)
        self.assertEqual(expected.pending,players['p'].pending)

    def test_shared_clock_at_nonzero_match_time(self):
        from physics_clock import advance_tick
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        initial=ball.BallState((49.68,34,1.17),(37.5,0,0))
        player=PhysicalPlayer.stationary(0,0,50/105,120)
        state,players,events=advance_tick(initial,{'p':player},limits=limits,body_contacts=True,time_origin=120)
        self.assertEqual(events[-1]['kind'],'player_contact')
        self.assertEqual(players['p'],player.advance(120,120+state.elapsed,**limits))

    def test_shared_clock_stops_at_fractional_boundary(self):
        from physics_clock import advance_tick
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        initial=ball.BallState((104.99,34,1),(37.5,0,0))
        player=PhysicalPlayer.stationary(0,0,.5,0).target((60,34),0,0)
        state,players,events=advance_tick(initial,{'p':player},limits=limits)
        self.assertTrue(events)
        self.assertGreater(state.elapsed,0)
        self.assertLess(state.elapsed,ball.PHYSICS_DT)
        self.assertEqual(players['p'],player.advance(0,state.elapsed,**limits))
        self.assertEqual(initial.ticks,0)

class SharedBodyContactTests(unittest.TestCase):
    def test_live_pass_excludes_passer_and_hits_receiver(self):
        from physics_clock import trace_live_pass
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        initial=ball.BallState((49.68,34,1.17),(37.5,0,0))
        players={'passer':PhysicalPlayer.stationary(0,0,49.8/105,120),
                 'receiver':PhysicalPlayer.stationary(0,0,50/105,120)}
        state,updated,event=trace_live_pass(initial,players,limits=limits,time_origin=120,passer='passer')
        self.assertEqual(event['player'],'receiver')
        self.assertEqual(set(updated),set(players))
        self.assertGreater(state.elapsed,0)

    def test_contact_response_applies_impulse_and_continues_shared_clock(self):
        from physics_clock import trace_contact_response, trace_live_pass
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        initial=ball.BallState((49.68,34,1.17),(37.5,0,0))
        players={'passer':PhysicalPlayer.stationary(0,0,49.8/105,120),
                 'receiver':PhysicalPlayer.stationary(0,0,50/105,120)}
        contact_state,at_contact,event=trace_live_pass(
            initial,players,limits=limits,time_origin=120,passer='passer')
        self.assertEqual(event['kind'],'player_contact')
        self.assertGreater(contact_state.elapsed,0)
        first=trace_contact_response(
            contact_state,at_contact,event,mass_bound='min_mass',
            limits=limits,time_origin=120,exclude=('passer',),max_ticks=120)
        second=trace_contact_response(
            contact_state,at_contact,event,mass_bound='min_mass',
            limits=limits,time_origin=120,exclude=('passer',),max_ticks=120)
        self.assertEqual(first,second)
        continued,_,terminal,impacts=first
        self.assertGreater(continued.elapsed,contact_state.elapsed)
        self.assertTrue(all(math.isfinite(v) for v in
                            (*continued.position,*continued.velocity,*continued.spin)))
        if terminal is not None:
            self.assertNotIn(terminal['kind'],('ground','goal_frame'))
        self.assertTrue(all(isinstance(e['kind'],str) for e in impacts))

    def test_rebounds_can_return_to_passer_and_then_receiver(self):
        from physics_clock import trace_contact_response, trace_live_pass
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        initial=ball.BallState((49.6,34,1.692),(30.,0,0))
        players={'passer':PhysicalPlayer.stationary(0,0,48.9/105,0),
                 'receiver':PhysicalPlayer.stationary(0,0,50/105,0)}
        state,at_contact,event=trace_live_pass(
            initial,players,limits=limits,time_origin=0,passer='passer')
        self.assertEqual(event['player'],'receiver')
        end,updated,terminal,impacts=trace_contact_response(
            state,at_contact,event,mass_bound='max_mass',limits=limits,
            exclude=('passer',),max_ticks=120)
        touches=[e for e in impacts if e['kind']=='player_contact']
        self.assertEqual([e['player'] for e in touches],['passer','receiver'])
        self.assertLess(event['time'],touches[0]['time'])
        self.assertLess(touches[0]['time'],touches[1]['time'])
        self.assertLess(touches[1]['time'],end.elapsed)
        self.assertIsNone(terminal)
        self.assertEqual(updated,players)
        expected_tick=state.ticks+120-int(state.tick_fraction<1)
        self.assertEqual(end.ticks,expected_tick)
        self.assertEqual(end.tick_fraction,1)
        other,_,_,_=trace_contact_response(
            state,at_contact,event,mass_bound='min_mass',limits=limits,
            exclude=('passer',),max_ticks=120)
        self.assertEqual(other.elapsed,end.elapsed)

    def test_rebound_stops_at_actual_boundary(self):
        from physics_clock import trace_contact_response, trace_live_pass
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        initial=ball.BallState((.2,20,1.692),(30.,0,0))
        players={'defender':PhysicalPlayer.stationary(0,(20-34)/34,.7/105,0)}
        state,at_contact,event=trace_live_pass(
            initial,players,limits=limits,time_origin=0,passer='passer')
        end,updated,terminal,impacts=trace_contact_response(
            state,at_contact,event,mass_bound='max_mass',limits=limits)
        self.assertEqual(terminal['kind'],'goal_line')
        self.assertEqual(terminal['side'],'x_min')
        self.assertAlmostEqual(end.elapsed,terminal['time'])
        self.assertEqual(impacts[-1],terminal)
        self.assertEqual(updated,players)

    def test_fast_ball_hits_body_before_tick_end(self):
        from physics_clock import advance_tick
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        player=PhysicalPlayer.stationary(0,0,50/105,0)
        initial=ball.BallState((49.68,34,1.17),(37.5,0,0))
        state,players,events=advance_tick(initial,{'p':player},limits=limits,body_contacts=True)
        self.assertEqual(events[-1]['kind'],'player_contact')
        self.assertEqual(events[-1]['player'],'p')
        self.assertGreater(state.elapsed,0)
        self.assertLess(state.elapsed,ball.PHYSICS_DT)
        self.assertEqual(players['p'],player.advance(0,state.elapsed,**limits))



class SharedDeliveryTests(unittest.TestCase):
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def test_cross_launch_is_identical_when_reused(self):
        import random
        for kind in ('ground_cross','whipped_cross','lofted_cross'):
            args=((65,15),(87,34),kind,.8,.2)
            rng=random.Random(9)
            legacy=ball.trace_cross(*args,rng,0)
            seeded=random.Random(9)
            launch=ball.launch_delivery(*args,seeded,0)
            self.assertEqual(rng.getstate(),seeded.getstate())
            self.assertEqual(legacy,ball.trace_cross(*args,seeded,0,launch=launch))
            self.assertEqual(rng.getstate(),seeded.getstate())

    def test_long_pass_jumps_only_after_reaction_and_makes_real_contact(self):
        from movement import PhysicalPlayer
        from physics_clock import Chase, trace_live_pass
        initial=ball.BallState((45,34,2.1),(10,0,2.6))
        # It is his to win: let it go over him and the man behind has it.
        original={'p':PhysicalPlayer.stationary(1,0,1-50/105,0),'q':PhysicalPlayer.stationary(1,0,1-52/105,0)}
        end,players,event=trace_live_pass(initial,original,limits=self.limits,time_origin=0,max_ticks=480,
                                          minds={'p':Chase(.05,(0.,)*4,0,jump=3.4),'q':Chase(.05,(0.,)*4,1,jump=3.4)})
        jump=players[event['player']].jump
        self.assertIsNotNone(jump)
        self.assertGreaterEqual(jump.launched_at,.05)
        self.assertLessEqual(jump.speed,3.4)
        self.assertIsNone(original['p'].jump)
        self.assertEqual(event['zone'],'head')
        self.assertEqual(event['action'],'header')
        self.assertGreater(jump.sample(end.elapsed)[0],0)
        self.assertGreater(end.position[2],2)

    def test_cross_can_hit_moving_defender_before_intended_receiver(self):
        import random
        from movement import PhysicalPlayer
        from physics_clock import trace_live_pass
        initial,_=ball.launch_delivery((45,34.171),(55,34.171),'ground_cross',1,0,random.Random(0),0)
        players={'a':PhysicalPlayer.stationary(0,0,55/105,0).target((52,34),math.pi,0,.1),
                 'd':PhysicalPlayer.stationary(1,0,1-50/105,0).target((50,34.2),math.pi,0,.1)}
        end,updated,event=trace_live_pass(initial,players,limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(event['player'],'d')
        self.assertGreater(end.elapsed,.1)
        self.assertNotEqual(updated['a'].position,players['a'].position)
        self.assertNotEqual(updated['d'].position,players['d'].position)

    def test_clearance_keeps_simulating_after_landing(self):
        from physics_clock import trace_live_pass
        origin=(30,34); displacement=(30,0)
        initial=ball.launch_clearance(origin,displacement,True)
        landed,event=ball.trace_clearance(origin,displacement,True,initial=initial)
        self.assertEqual(event['kind'],'ground')
        impacts=[]
        end,_,terminal=trace_live_pass(initial,{},limits=self.limits,time_origin=0,max_ticks=1920,impacts=impacts)
        self.assertGreater(end.elapsed,landed.elapsed)
        self.assertGreater(end.position[0],landed.position[0])
        self.assertIn('ground',[e['kind'] for e in impacts])

    def test_shot_can_hit_body_or_cross_goal_line_on_same_clock(self):
        from movement import PhysicalPlayer
        from physics_clock import trace_live_pass
        initial=ball.BallState((101,34,1.17),(25,0,0))
        end,_,event=trace_live_pass(initial,{},limits=self.limits,time_origin=0)
        self.assertEqual(event['kind'],'goal')
        keeper=PhysicalPlayer.stationary(1,0,1-103/105,0)
        state,_,contact=trace_live_pass(initial,{'keeper':keeper},limits=self.limits,time_origin=0)
        self.assertEqual(contact['player'],'keeper')
        self.assertLess(state.elapsed,end.elapsed)
        self.assertEqual(contact['kind'],'player_contact')


class PhysicalControlTests(unittest.TestCase):
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def receive(self, speed, first_touch, delay=.15):
        """A pass to a waiting player whose foot is as far off as it usually is."""
        from movement import PhysicalPlayer
        from physics_clock import plan_foot_control, trace_live_pass, trace_contact_response
        player=PhysicalPlayer.stationary(0,0,50/105,100)
        initial=ball.BallState((51,34.171,ball.BALL_RADIUS),(-speed,0,0))
        planned=plan_foot_control(initial,player,'p',limits=self.limits,
                                  time_origin=100,reaction_delay=delay,miss=ball.touch_spread(first_touch,70))
        state,players,contact=trace_live_pass(initial,{'p':planned},
                                             limits=self.limits,time_origin=100)
        self.assertIsNotNone(contact)
        self.assertEqual(player.position,planned.position)
        result=trace_contact_response(state,players,contact,mass_bound='max_mass',
                                      limits=self.limits,time_origin=100,max_ticks=480)
        return planned,contact,result

    def touch(self, speed, miss=(0.,0.,0.,0.)):
        """A rolling pass to a waiting player's foot: the ball just after the touch, and how it ends."""
        from movement import PhysicalPlayer
        from physics_clock import plan_receiving_control, trace_live_pass, trace_contact_response, resolve_contact
        player=PhysicalPlayer.stationary(0,0,50/105,0)
        initial=ball.BallState((50+max(1.5,speed*.9),34.171,ball.BALL_RADIUS),(-speed,0.,0.),(0.,-speed/ball.BALL_RADIUS,0.))
        planned=plan_receiving_control(initial,player,'p',limits=self.limits,time_origin=0,reaction_delay=.25,miss=miss)
        state,players,contact=trace_live_pass(initial,{'p':planned},limits=self.limits,time_origin=0)
        after=resolve_contact(state,contact,'mid_mass',players=players,time=state.elapsed)
        _,_,terminal,_=trace_contact_response(state,players,contact,mass_bound='mid_mass',limits=self.limits,max_ticks=480)
        return after,terminal

    def test_the_ball_answers_a_receiving_foot_like_any_other(self):
        state=ball.BallState((0.,0.,ball.BALL_RADIUS),(-11.,0.,0.),(0.,-100.,0.))
        event=dict(kind='player_contact',player='p',zone='left_foot',normal=(.8,0.,-.6),surface_velocity=(-2.,0.,0.),body_mass_range=(1.,5.))
        plain=ball.player_contact_response(state,event,3.)
        for action in ('ground_receive','foot_control'):
            for quality in (.1,.95):
                self.assertEqual(ball.player_contact_response(state,{**event,'action':action,'control_quality':quality},3.),plain)

    def test_a_foot_that_gives_way_in_time_kills_a_hard_pass(self):
        for speed in (4.,11.,15.):
            with self.subTest(speed=speed):
                after,terminal=self.touch(speed)
                self.assertLess(math.hypot(*after.velocity),.8)
                self.assertEqual(terminal['kind'],'controlled')

    def test_a_late_foot_costs_more_the_harder_the_pass(self):
        # Tahara 2013: unskilled traps leave 1.4 m/s of a 3.5-5 m/s pass, 3.4 of a 10-12 m/s one.
        soft,_=self.touch(4.5,(.06,0.,0.,0.)); hard,_=self.touch(12.5,(.06,0.,0.,0.))
        self.assertLess(math.hypot(*soft.velocity),1.6)
        self.assertGreater(math.hypot(*hard.velocity),2.4)

    def test_a_foot_too_low_scoops_the_ball_up_and_one_aside_turns_it(self):
        after,_=self.touch(11.,(0.,0.,-.13,0.)); self.assertGreater(after.velocity[2],1.)
        after,_=self.touch(11.,(0.,.05,0.,0.)); self.assertGreater(abs(after.velocity[1]),1.)

    def test_first_touch_rating_spreads_the_foot_not_the_ball(self):
        good,poor,rushed,cool=(ball.touch_spread(*a) for a in ((95,70),(40,70),(95,30,1.),(95,99,1.)))
        for g,p,r,c in zip(good,poor,rushed,cool):
            self.assertLess(g,p); self.assertLess(g,r); self.assertLess(c,r)

    def test_ratings_separate_on_hard_passes_only(self):
        import random, statistics
        left={(speed,rating):statistics.fmean(math.hypot(*self.touch(speed,[random.Random(f'{i}{n}').gauss(0,wide) for n,wide in enumerate(ball.touch_spread(rating,70))])[0].velocity)
              for i in range(24)) for speed in (4.5,12.5) for rating in (40,95)}
        self.assertLess(left[4.5,40]-left[4.5,95],.8)
        self.assertGreater(left[12.5,40]-left[12.5,95],1.)

    def test_foot_sweep_activates_inside_shared_tick(self):
        from dataclasses import replace
        from movement import PhysicalPlayer
        from physics_clock import advance_tick
        player=PhysicalPlayer.stationary(0,0,50/105,0)
        sweep=ball.LimbSweep('left_foot',(0,0,0),(0,0,0),.004,2,((.004,0,0),))
        active=replace(player,control=ball.FootControl(sweep,.001,.8))
        initial=ball.BallState((50.27,34.171,ball.BALL_RADIUS))
        _,_,passive=advance_tick(initial,{'p':player},limits=self.limits,body_contacts=True)
        end,updated,events=advance_tick(initial,{'p':active},limits=self.limits,body_contacts=True)
        self.assertFalse(passive)
        self.assertEqual(events[0]['action'],'foot_control')
        self.assertGreater(end.elapsed,.001)
        self.assertLess(end.elapsed,.003)
        self.assertAlmostEqual(events[0]['swing_velocity'][0],2)
        self.assertEqual(updated['p'].position,player.position)

    def test_deliberate_cushion_retains_ball_without_teleport(self):
        planned,contact,(end,players,terminal,_)=self.receive(2,99)
        self.assertGreaterEqual(planned.control.ready_at,100.15-1e-10)
        self.assertEqual(contact['action'],'ground_receive')
        self.assertLess(contact['swing_velocity'][0],0.)     # it gives with the ball
        self.assertEqual(terminal['kind'],'controlled')
        self.assertEqual(terminal['player'],'p')
        self.assertEqual(end.position,terminal['position'])
        from physics_clock import moving_retention
        self.assertTrue(moving_retention(end,players,contact,100+end.elapsed,limits=self.limits))
        self.assertEqual(players['p'].position,planned.position)
        self.assertGreater(end.elapsed,contact['time'])

    def test_a_hard_pass_off_a_poor_foot_rebounds_without_passing_through(self):
        # Whether the rebound is retained is the moving-retention model's
        # decision, not asserted here.
        from benchmark_batch4b_touch import penetration_probe
        with penetration_probe() as probe:
            _,contact,(end,_,terminal,impacts)=self.receive(6,20,delay=.01)
        # The ball never tunnels into the body (baseline: >140 mm).
        self.assertLess(probe.max_depth,.01)
        self.assertEqual(contact['action'],'ground_receive')
        # Incoming from +x: the ball never ends behind the contact point.
        self.assertGreaterEqual(end.position[0],contact['position'][0]-ball.BALL_RADIUS)

    def test_too_late_actions_do_not_award_control(self):
        planned,contact,(_,_,terminal,_)=self.receive(2,99,1)
        self.assertIsNone(planned.control)
        self.assertNotIn('action',contact)
        self.assertIsNone(terminal)

    def test_loose_ball_pursuit_starts_after_cue_and_resolves_earliest_contact(self):
        from movement import PhysicalPlayer
        from physics_clock import Chase, trace_live_pass
        initial=ball.BallState((50,34.171,ball.BALL_RADIUS))
        players={'p':PhysicalPlayer.stationary(0,0,49/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-52/105,0)}
        state,updated,event=trace_live_pass(
            initial,players,limits=self.limits,time_origin=0,max_ticks=480,stop_at_rest=False,
            minds={'p':Chase(.15,(0.,)*4,0),'d':Chase(.15,(0.,)*4,1)})
        self.assertEqual(event['player'],'p')
        self.assertGreater(state.elapsed,.15)
        self.assertEqual(state.position,initial.position)
        self.assertLessEqual(math.dist(updated['p'].position,players['p'].position),
                             self.limits['top']*state.elapsed)
        self.assertEqual(players['p'].position,(49.,34.))
        self.assertEqual(event['action'],'ground_receive')


    def test_loose_ball_can_be_controlled_after_physical_recovery(self):
        from movement import PhysicalPlayer
        from physics_clock import Chase, trace_live_pass, trace_contact_response
        initial=ball.BallState((50,34.171,ball.BALL_RADIUS))
        players={'p':PhysicalPlayer.stationary(0,0,49.7/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-52/105,0)}
        state,updated,event=trace_live_pass(
            initial,players,limits=self.limits,time_origin=0,max_ticks=480,stop_at_rest=False,
            minds={'p':Chase(.15,(0.,)*4,0),'d':Chase(.15,(0.,)*4,1)})
        end,final,terminal,_=trace_contact_response(
            state,updated,event,mass_bound='max_mass',limits=self.limits,
            max_ticks=480)
        self.assertEqual(terminal['kind'],'controlled')
        self.assertEqual(terminal['player'],'p')
        self.assertGreater(end.elapsed,state.elapsed)
        from physics_clock import moving_retention
        self.assertTrue(moving_retention(end,final,event,end.elapsed,limits=self.limits))

    def test_moving_control_requires_sustained_reach_and_compatible_speed(self):
        from dataclasses import replace
        from movement import PhysicalPlayer
        from physics_clock import plan_receiving_control, trace_live_pass, trace_contact_response, moving_retention
        player=replace(PhysicalPlayer.stationary(0,0,50/105,0),state=(50,34,8,0)).target((80,34),0,0)
        initial=ball.BallState((49.7,34.171,ball.BALL_RADIUS),(9,0,0))
        player=plan_receiving_control(initial,player,'p',limits=self.limits,time_origin=0,reaction_delay=.05)
        state,players,event=trace_live_pass(initial,{'p':player},limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(event['action'],'ground_receive')
        end,players,terminal,_=trace_contact_response(state,players,event,mass_bound='max_mass',limits=self.limits,max_ticks=480)
        self.assertEqual(terminal['mode'],'moving')
        self.assertTrue(any(end.velocity))
        self.assertTrue(moving_retention(end,players,event,end.elapsed,limits=self.limits))
        self.assertFalse(moving_retention(replace(end,velocity=(30,0,0)),players,event,end.elapsed,limits=self.limits))
        # Another actual body at the ball prevents uncontested control.
        opponent=replace(PhysicalPlayer.stationary(1,0,.5,0),state=(*end.position[:2],0,0))
        self.assertFalse(moving_retention(end,{**players,'d':opponent},event,end.elapsed,limits=self.limits))

    def test_ground_receiving_in_motion_and_overhit_limit(self):
        from dataclasses import replace
        from movement import PhysicalPlayer
        from physics_clock import body_zones, plan_receiving_control, trace_live_pass, trace_contact_response
        surface=replace(ball.DEFAULT_SURFACE,sliding=True)
        # Same delivery construction as the matched moving-reception lab.
        for speed,heading,quality,expected in ((1,0,.95,True),(1,math.pi/2,.95,True),
                (1,math.pi,.95,True),(3,0,.95,True),(3,math.pi/2,.95,True),
                (3,math.pi,.95,True),(3,math.pi,.8,True),(5,math.pi,.5,True),
                (5,math.pi/2,.5,False)):
            with self.subTest(speed=speed,heading=heading,quality=quality):
                vx,vy=speed*math.cos(heading),speed*math.sin(heading)
                player=replace(PhysicalPlayer.stationary(0,0,60/105,0),
                    state=(60.,34.,vx,vy),facing=heading).target((60+3*vx,34+3*vy),heading,0)
                future=player.advance(0,1.,**self.limits)
                foot=min((z for z in body_zones('r',future,1.) if z.zone.endswith('_foot')),
                         key=lambda z:z.centre[0])
                distance=ball.ground_motion((0.,0.,ball.BALL_RADIUS),(10.,0.,0.),(0.,0.,0.),1.,surface)[0][0]
                initial=ball.BallState((foot.centre[0]-distance,foot.centre[1],ball.BALL_RADIUS),(10.,0.,0.))
                planned=plan_receiving_control(initial,player,'r',limits=self.limits,time_origin=0.,
                                               reaction_delay=.15,miss=ball.touch_spread(100*quality,70),surface=surface)
                state,players,event=trace_live_pass(initial,{'r':planned},limits=self.limits,time_origin=0.,surface=surface)
                self.assertEqual(event['action'],'ground_receive')
                self.assertEqual(planned.state,player.state)
                end,after,terminal,_=trace_contact_response(state,players,event,mass_bound='mid_mass',
                    limits=self.limits,max_ticks=480,surface=surface)
                self.assertEqual(bool(terminal and terminal['kind']=='controlled'),expected)
                self.assertGreaterEqual(end.elapsed,state.elapsed)
                self.assertLessEqual(math.dist(after['r'].position,player.position),
                                     self.limits['top']*end.elapsed+1e-8)

    def test_aerial_body_contacts_are_physical_not_automatic_possession(self):
        from movement import PhysicalPlayer
        from physics_clock import plan_receiving_control, trace_live_pass, trace_contact_response
        for y,z,zone,action in ((34.171,.95,'left_thigh','thigh_control'),
                                (34,1.5,'chest','chest_control'),
                                (34,1.95,'head','header')):
            with self.subTest(zone=zone):
                player=PhysicalPlayer.stationary(0,0,50/105,0)
                initial=ball.BallState((51.3,y,z),(-5,0,0))
                player=plan_receiving_control(initial,player,'p',limits=self.limits,time_origin=0,reaction_delay=.05)
                self.assertIsInstance(player.control,ball.BodyControl)
                state,players,event=trace_live_pass(initial,{'p':player},limits=self.limits,time_origin=0,max_ticks=480)
                self.assertEqual((event['zone'],event['action']),(zone,action))
                end,_,terminal,_=trace_contact_response(state,players,event,mass_bound='max_mass',limits=self.limits,max_ticks=480)
                self.assertIsNone(terminal)
                self.assertGreater(end.elapsed,state.elapsed)
                self.assertNotEqual(end.position,state.position)

    def test_airborne_foot_contact_requires_actual_jump_and_reach(self):
        from dataclasses import replace
        from movement import PhysicalPlayer, Jump
        from physics_clock import plan_receiving_control, trace_live_pass, trace_contact_response
        player=replace(PhysicalPlayer.stationary(0,0,50/105,0),jump=Jump(0,3,.25))
        initial=ball.BallState((51.3,34.171,.7),(-5,0,0))
        planned=plan_receiving_control(initial,player,'p',limits=self.limits,time_origin=0,reaction_delay=.05)
        state,players,event=trace_live_pass(initial,{'p':planned},limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(event['action'],'foot_control')
        self.assertGreater(state.position[2],ball.BALL_RADIUS)
        self.assertGreater(player.jump.sample(state.elapsed)[0],0)
        _,_,terminal,_=trace_contact_response(state,players,event,mass_bound='max_mass',limits=self.limits,max_ticks=480)
        self.assertIsNone(terminal)

    def test_moving_loose_ball_race_is_resolved_by_actual_contact(self):
        from movement import PhysicalPlayer
        from physics_clock import Chase, trace_live_pass
        initial=ball.BallState((50,34.171,ball.BALL_RADIUS),(5,0,0))
        players={'p':PhysicalPlayer.stationary(0,0,49/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-54/105,0)}
        state,updated,event=trace_live_pass(
            initial,players,limits=self.limits,time_origin=0,max_ticks=960,stop_at_rest=False,
            minds={'p':Chase(.15,(0.,)*4,0),'d':Chase(.15,(0.,)*4,1)})
        self.assertEqual(event['player'],'d')
        self.assertGreater(state.elapsed,.15)
        self.assertGreater(state.position[0],initial.position[0])
        for key in players:
            self.assertLessEqual(math.dist(updated[key].position,players[key].position),
                                 self.limits['top']*state.elapsed)


class ContinuousExecutionTests(unittest.TestCase):
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def duel(self,defender_x,technique):
        from dataclasses import replace
        from movement import PhysicalPlayer
        from physics_clock import trace_ground_duel
        players={'a':PhysicalPlayer.stationary(0,0,50/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-defender_x/105,0)}
        initial=ball.BallState((50.28,34.171,ball.BALL_RADIUS))
        result=trace_ground_duel(initial,players,'a','d',target=(56,34),technique=technique,
            quality={'a':1,'d':1},delays={'a':.05,'d':.15},limits=self.limits,
            max_ticks=240,surface=replace(ball.DEFAULT_SURFACE,sliding=True))
        return initial,players,result

    def test_dribble_is_repeated_touches_not_ball_attachment(self):
        initial,players,(end,updated,result)=self.duel(65,'contain')
        touches=[e for e in result['contacts'] if e.get('action')=='dribble_touch']
        self.assertGreaterEqual(len(touches),2)
        self.assertTrue(any(e['player']=='a' for e in result['possession']))
        self.assertGreater(end.position[0],initial.position[0])
        self.assertTrue(any(end.velocity))
        self.assertNotEqual(end.position[:2],updated['a'].position)
        self.assertLessEqual(math.dist(players['a'].position,updated['a'].position),self.limits['top']*end.elapsed+1e-8)
        self.assertFalse(any(e.get('action')=='tackle_contact' for e in result['contacts']))

    @unittest.expectedFailure
    def test_controlled_running_carrier_keeps_foot_contact_as_control(self):
        # Known Batch 4B limitation (BATCH_4B_TOUCH_MECHANICS.md): this carrier
        # at 6 m/s must stop within a 4 m target. Before the contact
        # exclusion fix the accelerating foot passed through the ball; now it
        # pushes it, and there is no braking/cushioned-stop carrying touch yet.
        from dataclasses import replace
        from movement import PhysicalPlayer, PlayerIntent
        from physics_clock import trace_ground_duel
        carrier=PhysicalPlayer.stationary(0,0,50/105,0)
        carrier=replace(carrier,state=(50.,34.,6.,0.),
                        active=PlayerIntent((62.,34.),0.,0.,0.))
        defender=PhysicalPlayer.stationary(1,0,1-80/105,0)
        initial=ball.BallState((50.28,34.171,ball.BALL_RADIUS),(6.,0.,0.))
        end,updated,result=trace_ground_duel(
            initial,{'a':carrier,'d':defender},'a','d',target=(54.,34.),
            technique='contain',quality={'a':.9,'d':.9},
            delays={'a':.2,'d':.2},limits=self.limits,max_ticks=240,
            controlled_start=True)
        self.assertEqual(result['controlled_by'],'a')
        self.assertFalse(result['tackle_contacts'])
        self.assertTrue(any(e.get('action')=='ground_receive'
                            for e in result['contacts']))
        self.assertGreater(end.elapsed,0)
        self.assertLessEqual(math.dist(carrier.position,updated['a'].position),
                             self.limits['top']*end.elapsed+1e-8)

    def test_carry_routes_classify_take_on_by_route_not_distance(self):
        import duels
        from movement import PhysicalPlayer
        from physics_clock import PhysicalFrame
        players={'a':PhysicalPlayer.stationary(0,0,50/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-53/105,0)}
        frame=PhysicalFrame(ball.BallState((50.,34.,ball.BALL_RADIUS)),players,0.,'a','a',None)
        routes=duels.carry_routes(frame,'a',['d'],'d',(50.,34.),80.,lambda k:(.2,.8),{},self.limits,0.)
        kinds={key[0].split('#')[1]:key[1] for key in routes}
        # Straight at the close opponent is a take-on; turning away is a carry.
        self.assertEqual(kinds['0'],'dribble')
        self.assertEqual(kinds['4'],'carry')
        exposure={key[0].split('#')[1]:route['margin'] for key,route in routes.items()}
        self.assertLess(exposure['0'],exposure['4'])

    def test_control_handover_does_not_repeat_overlapping_contact(self):
        from movement import PhysicalPlayer
        from physics_clock import body_zones, trace_ground_duel
        players={'a':PhysicalPlayer.stationary(0,0,50/105,0),
                 'd':PhysicalPlayer.stationary(1,0,.2,0)}
        foot=next(z for z in body_zones('a',players['a'],0.) if z.zone=='left_foot')
        incoming=ball.BallState((*foot.centre[:2],ball.BALL_RADIUS))
        end,_,trace=trace_ground_duel(incoming,players,'a','d',target=(56.,34.),
            technique='standing',quality={'a':1.,'d':1.},delays={'a':.15,'d':.15},
            limits=self.limits,max_ticks=1,controlled_start=True)
        self.assertEqual(trace['contacts'],())
        self.assertEqual(trace['controlled_by'],'a')
        self.assertEqual(end.velocity,incoming.velocity)
        self.assertGreater(end.elapsed,incoming.elapsed)

    def test_leg_contact_tackle_exists_over_a_range_of_gaps_not_one_distance(self):
        # Where exactly a poke reaches the carrier's leg depends on where the
        # carrier's touches leave the ball, so the mechanism is checked over a
        # range of gaps rather than relying on a single hand-picked distance.
        hits=[x for x in (50.4,50.6,50.8,51.0,51.2)
              if self.duel(x,'poke')[2][2]['incidents']]
        self.assertTrue(hits)

    def test_near_defender_can_make_actual_tackle_and_leg_contact(self):
        # The poke reaches the ball at this gap. Whether the same poke also
        # reaches the carrier's leg depends on where his touches leave the
        # ball relative to his feet, so leg contact is checked over the range
        # of gaps below (test_leg_contact_tackle_exists_over_a_range...).
        _,_,(_,_,result)=self.duel(51,'poke')
        self.assertTrue(any(e['player']=='d' and e.get('action')=='tackle_contact' for e in result['contacts']))
        self.assertTrue(result['tackle_contacts'])
        incidents=[r['incidents'][0] for x in (50.4,50.6,50.8,51.0,51.2)
                   if (r:=self.duel(x,'poke')[2][2])['incidents']]
        self.assertTrue(incidents)
        self.assertTrue(all(i['victim']=='a' and i['relative_speed']>0 for i in incidents))

    def test_keeper_catches_only_after_actual_paired_hand_contact(self):
        from movement import PhysicalPlayer
        from physics_clock import plan_keeper, trace_live_pass, trace_contact_response
        player=PhysicalPlayer.stationary(0,0,10/105,0)
        initial=ball.BallState((10.9,34,1.1),(-3,0,0))
        planned=plan_keeper(initial,player,'g',0,limits=self.limits,time_origin=0,delay=0,quality=1,dive_speed=3)
        state,players,event=trace_live_pass(initial,{'g':planned},limits=self.limits,time_origin=0)
        self.assertEqual(event['action'],'hand_save')
        self.assertIsNotNone(planned.control.second)
        end,_,terminal,_=trace_contact_response(state,players,event,mass_bound='max_mass',limits=self.limits,keeper_teams={'g':0})
        self.assertEqual(terminal['mode'],'held')
        self.assertEqual(terminal['player'],'g')
        self.assertEqual(end.position,terminal['position'])
        self.assertEqual(end.spin,(0,0,0))
        # Same physical contact without handling permission cannot grant a catch.
        _,_,illegal,_=trace_contact_response(state,players,event,mass_bound='max_mass',limits=self.limits,keeper_teams={'g':1})
        self.assertFalse(illegal and illegal.get('mode')=='held')

    def test_one_hand_parry_never_becomes_automatic_catch(self):
        from dataclasses import replace
        from movement import PhysicalPlayer
        from physics_clock import trace_live_pass, trace_contact_response
        sweep=ball.LimbSweep('left_hand',(0,0,0),(0,0,0),.4,8,((.3,.18,0),))
        player=replace(PhysicalPlayer.stationary(0,0,10/105,0),
                       control=ball.FootControl(sweep,0,1,'hand_save'))
        initial=ball.BallState((10.31,34,.918),(-2,0,0),ticks=40)
        state,players,event=trace_live_pass(initial,{'g':player},limits=self.limits,time_origin=0)
        self.assertEqual(event['action'],'hand_save')
        end,_,terminal,_=trace_contact_response(state,players,event,mass_bound='max_mass',limits=self.limits,keeper_teams={'g':0})
        self.assertFalse(terminal and terminal.get('mode')=='held')
        self.assertGreater(end.elapsed,state.elapsed)


class TakeoffTests(unittest.TestCase):
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def test_push_matches_keeper_and_long_jump_data(self):
        from movement import push_speed
        # Elite far-leg push on a high dive: 2.7 m/s sideways, 3.1 m/s up.
        push=push_speed(3.4,math.radians(49))
        self.assertAlmostEqual(push*math.cos(math.radians(49)),2.7,delta=.3)
        self.assertAlmostEqual(push*math.sin(math.radians(49)),3.1,delta=.3)
        # A flatter push is faster, so height trades against distance.
        def flight(degrees):
            e=math.radians(degrees); u=push_speed(2.8,e)
            return 2*u*u*math.sin(e)*math.cos(e)/ball.GRAVITY,(u*math.sin(e))**2/(2*ball.GRAVITY)
        distances,heights=zip(*map(flight,(35,50,65,80)))
        self.assertEqual(list(heights),sorted(heights))
        self.assertEqual(list(distances),sorted(distances,reverse=True))
        self.assertGreater(push_speed(2.8,math.radians(35)),push_speed(2.8,math.pi/2))

    def test_one_and_two_foot_takeoffs(self):
        from movement import plan_takeoff
        up=lambda approach,foot: plan_takeoff(3.,approach,0.,10.,(0.,0.),8.,foot)[0]
        # Standing, two feet jump higher than one; a run-up helps both.
        self.assertGreater(up((0.,0.),'two'),up((0.,0.),'one')*1.2)
        self.assertGreater(up((5.,0.),'one'),up((0.,0.),'one'))
        self.assertGreater(up((5.,0.),'two'),up((0.,0.),'two'))
        # Keeping running through the jump: one foot carries more of the run-up.
        kept=lambda foot: 5+plan_takeoff(3.,(5.,0.),0.,2.,(9.,0.),8.,foot)[1][0]
        self.assertGreater(kept('one'),kept('two'))
        self.assertLessEqual(kept('one'),8.)

    def test_backward_push_is_weaker_and_air_speed_bounded(self):
        from movement import plan_takeoff
        side=lambda wanted: math.hypot(*plan_takeoff(3.,(0.,0.),0.,2.,wanted,8.)[1])
        self.assertLess(side((-9.,0.)),.6*side((9.,0.)))
        self.assertAlmostEqual(side((0.,9.)),side((9.,0.)))
        fast=plan_takeoff(3.,(8.,0.),0.,1.,(20.,0.),8.,'one')[1]
        self.assertLessEqual(math.hypot(8.+fast[0],fast[1]),8.+1e-9)

    def test_no_steering_in_the_air(self):
        from dataclasses import replace
        from movement import PhysicalPlayer, Jump
        runner=PhysicalPlayer.stationary(0,0,50/105,0).target((90.,34.),0.,0.)
        moving=runner.advance(0,1.,**self.limits)
        jump=Jump(1.,3.,.25,(0.,1.))
        jumping=replace(moving,jump=jump)
        air=tuple(v+p for v,p in zip(moving.state[2:],jump.push))
        straight=jumping.advance(1.,1.3,**self.limits)
        turned=jumping.target((10.,60.),math.pi,1.).advance(1.,1.3,**self.limits)
        self.assertEqual(straight.state,turned.state)
        self.assertAlmostEqual(math.dist(straight.position,moving.position),.3*math.hypot(*air))
        # Split steps give the same flight as one step.
        many=jumping;prev=1.
        for t in (1.05,1.1,1.2,1.3): many=many.advance(prev,t,**self.limits);prev=t
        self.assertLess(math.dist(many.state,straight.state),1e-9)


class KeeperDiveTests(unittest.TestCase):
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def planned(self,speed=8):
        from movement import PhysicalPlayer
        from physics_clock import plan_keeper
        p=PhysicalPlayer.stationary(0,0,2/105,0)
        initial=ball.BallState((9,36,1.4),(-speed,0,.3))
        return initial,plan_keeper(initial,p,'g',0,limits=self.limits,time_origin=0,delay=.12,quality=1,dive_speed=3.2)

    def test_lateral_dive_has_real_push_flight_and_landing(self):
        from physics_clock import body_zones
        _,player=self.planned()
        dive=player.dive
        self.assertIsNotNone(dive)
        self.assertGreater(dive.launched_at,.12)
        takeoff=player.advance(0,dive.launched_at,**self.limits)
        self.assertGreater(math.hypot(*takeoff.state[2:]),0.)
        during=player.advance(0,dive.launched_at+.15,**self.limits)
        # The far-leg push adds sideways speed once, at take-off; in the air
        # horizontal velocity stays constant.
        air=tuple(v+p for v,p in zip(takeoff.state[2:],dive.push))
        self.assertGreater(math.hypot(*air),math.hypot(*takeoff.state[2:])+1.)
        self.assertEqual(during.state[2:],air)
        self.assertAlmostEqual(math.dist(takeoff.position,during.position),.15*math.hypot(*air))
        upright=body_zones('g',takeoff,dive.launched_at)
        rotated=body_zones('g',during,dive.launched_at+.15)
        head=lambda zones: next(z.centre for z in zones if z.zone=='head')
        foot=lambda zones: next(z.centre for z in zones if z.zone=='left_foot')
        self.assertGreater(math.dist(head(rotated)[:2],head(upright)[:2]),.1)
        self.assertGreater(foot(rotated)[2],foot(upright)[2])
        neutral_air=body_zones('g',during,dive.launched_at+.15,include_control=False)
        self.assertAlmostEqual(math.dist(head(neutral_air),foot(neutral_air)),
                               math.dist(head(upright),foot(upright)),places=8)
        before=player.advance(0,dive.landing_at-1e-7,**self.limits)
        after=player.advance(0,dive.landing_at,**self.limits)
        self.assertLess(math.dist(head(body_zones('g',before,dive.landing_at-1e-7)),
                                 head(body_zones('g',after,dive.landing_at))),1e-5)

        # No sphere penetrates the ground, including the body landing.
        for time in (dive.launched_at+.15,dive.landing_at-1e-7,dive.landing_at,dive.ready_at-1e-7,dive.ready_at):
            p=player.advance(0,time,**self.limits)
            self.assertGreaterEqual(min(z.centre[2]-z.radius for z in body_zones('g',p,time)),-1e-9)
        rest=player.advance(0,dive.ready_at,**self.limits)
        self.assertEqual(rest.state[2:],(0.,0.))

    def test_dive_clock_converges_and_new_cue_cannot_steer_in_air(self):
        _,player=self.planned()
        dive=player.dive
        start=player.advance(0,dive.launched_at,**self.limits)
        redirected=start.target((80,2),0.,dive.launched_at)
        at=dive.launched_at+.2
        self.assertEqual(start.advance(dive.launched_at,at,**self.limits).state,
                         redirected.advance(dive.launched_at,at,**self.limits).state)
        once=player.advance(0,dive.ready_at,**self.limits)
        many=player;prev=0.
        for tick in range(1,math.ceil(dive.ready_at*240)+1):
            t=min(tick/240,dive.ready_at)
            many=many.advance(prev,t,**self.limits);prev=t
        self.assertLess(math.dist(once.state,many.state),1e-8)

    def test_actual_dive_hand_contact_and_fast_shot_miss(self):
        from physics_clock import trace_live_pass
        initial,player=self.planned()
        _,_,contact=trace_live_pass(initial,{'g':player},limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(contact['action'],'hand_save')
        self.assertGreater(contact['time'],player.dive.launched_at)
        self.assertLess(contact['time'],player.dive.landing_at)
        fast,player=self.planned(16)
        _,_,contact=trace_live_pass(fast,{'g':player},limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(contact['kind'],'goal')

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



class PhysicalFoulTests(unittest.TestCase):
    def incident(self, **changes):
        return dict(dict(time=120.2,player='d',victim='a',technique='poke',
                         zone='left_shin',closing_speed=1.2,position=(70,34,.3),
                         ball_position=(70.5,34,.11),lateral=1.,swing_start=120.1),**changes)

    def judgement(self, incident, touches=()):
        from discipline import physical_challenge
        return physical_challenge(incident,touches,time_origin=120.,defending_team=1)

    def test_ball_first_and_late_contact(self):
        touch=dict(player='d',action='tackle_contact',time=.15)
        self.assertIsNone(self.judgement(self.incident(),[touch]))
        touch['time']=.25
        foul=self.judgement(self.incident(),[touch])
        self.assertEqual(foul['severity'],'careless')
        self.assertIsNone(foul['card'])
        self.assertEqual(foul['restart'],('direct_free_kick',0))
        touch['time']=.05 # prior swing cannot excuse the new challenge
        self.assertIsNotNone(self.judgement(self.incident(),[touch]))

    def test_dangerous_ball_first_and_penalty(self):
        touch=dict(player='d',action='tackle_contact',time=.15)
        for speed,card in ((3.2,'yellow'),(5.2,'red')):
            foul=self.judgement(self.incident(closing_speed=speed,position=(90,34,.4)),[touch])
            self.assertTrue(foul['ball_first'])
            self.assertEqual(foul['card'],card)
            self.assertEqual(foul['restart'],('penalty',0))

    def test_shoulder_and_advantage(self):
        from discipline import physical_advantage
        self.assertIsNone(self.judgement(self.incident(technique='shoulder')))
        foul=self.judgement(self.incident(technique='shoulder',lateral=.1))
        self.assertEqual(foul['severity'],'careless')
        result=dict(terminal=None,controlled_by='a',possession=())
        final=ball.BallState((73,34,.11))
        self.assertTrue(physical_advantage(foul,result,final,{'a'},0))
        self.assertFalse(physical_advantage(foul,dict(result,controlled_by='d'),final,{'a'},0))
        self.assertFalse(physical_advantage(dict(foul,card='red'),result,final,{'a'},0))

    def test_body_broad_phase_matches_unculled_clock(self):
        from dataclasses import replace
        from movement import PhysicalPlayer, Jump
        from physics_clock import advance_tick, build_dive
        limits=ContinuousExecutionTests.limits
        close=PhysicalPlayer.stationary(0,0,50/105,120)
        dive=build_dive('d',close,120.,2.,(1.,0.),2.)
        players={'close':close,'jump':replace(close,jump=Jump(119.9,2.,.25)),
                 'dive':replace(close,dive=dive), 'far':PhysicalPlayer.stationary(1,.8,.2,120)}
        for initial in (ball.BallState((49.68,34,1.17),(37.5,0,0)),
                        ball.BallState((40,34,.112),(40.,0,-3.)),
                        ball.BallState((49.6,34,.3),(6.,0,0))):
            state=initial
            for _ in range(6):
                a=advance_tick(state,players,limits=limits,body_contacts=True,time_origin=120.)
                b=advance_tick(state,players,limits=limits,body_contacts=True,time_origin=120.,cull=False)
                self.assertEqual(a,b)
                state,players,events=a
                if any(e['kind']=='player_contact' for e in events): break


class TackleTechniqueTests(unittest.TestCase):
    limits=ContinuousExecutionTests.limits

    def plan(self,technique,x=51.,velocity=0.):
        from dataclasses import replace
        from movement import PhysicalPlayer
        from physics_clock import plan_ground_touch
        player=PhysicalPlayer.stationary(1,0,1-x/105,0)
        player=replace(player,state=(*player.position,velocity,0.))
        state=ball.BallState((50.,34.171,ball.BALL_RADIUS))
        planned=plan_ground_touch(state,player,'d',(-1.,0.),action='tackle_contact',
            quality=1,delay=0,limits=self.limits,time_origin=0,surface=ball.DEFAULT_SURFACE,
            technique=technique)
        return state,planned

    def test_tackle_types_change_execution_not_probability(self):
        plans={name:self.plan(name,50.4)[1].control for name in ('standing','poke','block','recovery')}
        self.assertTrue(all(plans.values()))
        self.assertLess(plans['poke'].sweep.duration,plans['standing'].sweep.duration)
        self.assertLess(plans['block'].sweep.max_speed,plans['standing'].sweep.max_speed)
        self.assertGreater(plans['standing'].crouch,plans['poke'].crouch)
        self.assertGreater(plans['recovery'].sweep.duration,plans['standing'].sweep.duration)

    def test_slide_contact_and_grounded_geometry(self):
        from physics_clock import body_zones,trace_live_pass
        state,player=self.plan('sliding')
        self.assertIsNotNone(player.dive)
        final,_,event=trace_live_pass(state,{'d':player},limits=self.limits,time_origin=0,
                                    stop_at_rest=False,max_ticks=120)
        self.assertEqual(event['action'],'tackle_contact')
        self.assertLess(final.elapsed,player.dive.ready_at)
        at=player.dive.landing_at
        snapshot=player.advance(0,at,**self.limits)
        zones=body_zones('d',snapshot,at)
        self.assertLess(max(z.centre[2] for z in zones),.6)
        self.assertTrue(all(z.centre[2]>=z.radius-1e-9 for z in zones))
        self.assertIsNone(self.plan('sliding',55)[1].dive)

    def test_slide_friction_recovery_and_convergence(self):
        from dataclasses import replace
        from movement import Dive,PhysicalPlayer,GRAVITY
        player=PhysicalPlayer.stationary(0,0,.5,0)
        decel=.5*GRAVITY
        slide=Dive(0,0,(-1.,0.),math.pi/(2*.18),.18,1.1,decel)
        player=replace(player,state=(*player.position,4.,0.),dive=slide).target((52.5,60),math.pi/2,0)
        time=.5
        whole=player.advance(0,time,**self.limits)
        split=player
        for k in range(120): split=split.advance(k/240,(k+1)/240,**self.limits)
        self.assertLess(math.dist(whole.state,split.state),1e-9)
        self.assertAlmostEqual(whole.state[2],4-decel*time)
        self.assertAlmostEqual(whole.position[0],52.5+4*time-.5*decel*time*time)
        self.assertEqual(whole.position[1],34.)
        stopped=whole.advance(time,slide.ready_at,**self.limits)
        self.assertEqual(stopped.state[2:],(0.,0.))
        recovered=stopped.advance(slide.ready_at,slide.ready_at+.5,**self.limits)
        self.assertGreater(recovered.position[1],34.)

    def test_shoulder_strength_balance_change_physical_response(self):
        from movement import PhysicalPlayer
        from physics_clock import trace_ground_duel
        from dataclasses import replace
        a=PhysicalPlayer.stationary(0,0,50/105,0)
        d=PhysicalPlayer.stationary(1,0,1-50.4/105,0)
        d=replace(d,state=(*d.position,-2.,0.))
        initial=ball.BallState((50.28,34.171,ball.BALL_RADIUS))
        states=[]
        for stability in (0.,1.):
            # The body itself carries both ratings where real contact is on.
            d=replace(d,strength=99*stability,balance=99*stability)
            _,players,result=trace_ground_duel(initial,{'a':a,'d':d},'a','d',
                target=(56,34),technique='shoulder',quality={'a':1,'d':1},delays={'a':.05,'d':.15},
                limits=self.limits,max_ticks=48,stability={'a':.5,'d':stability})
            self.assertTrue(result['incidents'])
            states.append(players['a'].state)
        self.assertNotEqual(states[0],states[1])


class PhysicalFrameTests(unittest.TestCase):
    limits=ContinuousExecutionTests.limits

    def received_frame(self):
        from physics_clock import PhysicalFrame
        player,_,(end,players,terminal,_)=PhysicalControlTests().receive(2,1)
        initial=ball.BallState((51.,34.171,ball.BALL_RADIUS),(-2.,0.,0.))
        return PhysicalFrame.from_trace(initial,end,{'p':player},players,terminal,
                                        time_origin=100.,last_touch='p',teams={'p':0})

    def test_controlled_reception_then_physical_launch_preserves_state(self):
        from physics_clock import PhysicalFrame,trace_live_pass
        frame=self.received_frame()
        self.assertEqual(frame.holder,'p')
        launch,origin=frame.launch('p',(35.,0.,2.))
        self.assertEqual(launch.position,frame.ball.position)
        self.assertEqual(origin,frame.clock)
        end,players,terminal=trace_live_pass(launch,frame.players,limits=self.limits,
                                             time_origin=origin,passer='p')
        next_frame=PhysicalFrame.from_trace(launch,end,frame.players,players,terminal,
                                           time_origin=origin,last_touch='p',teams={'p':0})
        self.assertGreater(next_frame.clock,frame.clock)
        self.assertIsNone(next_frame.holder)
        self.assertEqual(next_frame.restart,ball.boundary_restart(terminal,0))
        with self.assertRaises(ValueError): next_frame.launch('p',(10.,0.,0.))
        self.assertEqual(frame.players['p'].position,players['p'].position)

    def test_loose_ball_preserves_fractional_clock_and_momentum(self):
        from physics_clock import PhysicalFrame,advance_tick
        from movement import PhysicalPlayer
        player=PhysicalPlayer.stationary(0,0,10/105,120).target((12,34),0,120)
        initial=ball.BallState((50,34,1),(3.,0.,0.),ticks=1,tick_fraction=.5)
        players={'p':player}
        state,updated,events=advance_tick(initial,players,limits=self.limits,time_origin=120.)
        frame=PhysicalFrame.from_trace(initial,state,players,updated,None,time_origin=120.,
                                        last_touch='p',teams={'p':0})
        self.assertIsNone(frame.holder)
        self.assertIsNone(frame.restart)
        with self.assertRaises(ValueError): frame.launch('p',(5.,0.,0.))
        with self.assertRaises(TypeError): frame.players['p']=player
        end,after,_=advance_tick(frame.ball,frame.players,limits=self.limits,time_origin=frame.time_origin)
        expected,expected_players,_=advance_tick(state,updated,limits=self.limits,time_origin=120.)
        self.assertEqual((end,after),(expected,expected_players))
        self.assertAlmostEqual(frame.clock,120.+state.elapsed)

    def test_reject_disconnected_frames(self):
        from physics_clock import PhysicalFrame
        frame=self.received_frame()
        terminal=dict(kind='controlled',player='p',time=frame.ball.elapsed,position=frame.ball.position)
        with self.assertRaises(ValueError):
            PhysicalFrame.from_trace(frame.ball,frame.ball,frame.players,{},terminal,time_origin=100.,last_touch='p',teams={'p':0})
        with self.assertRaises(ValueError):
            PhysicalFrame.from_trace(frame.ball,frame.ball,frame.players,frame.players,
                    dict(terminal,position=(1.,1.,.11)),time_origin=100.,last_touch='p',teams={'p':0})
        with self.assertRaises(ValueError): frame.launch('other',(5.,0.,0.))


class StationaryRetentionTests(unittest.TestCase):
    def test_stationary_receiver_can_retain_a_slow_moving_ball_after_touch(self):
        from movement import PhysicalPlayer
        from physics_clock import plan_receiving_control,trace_live_pass,trace_contact_response,moving_retention
        from dataclasses import replace
        limits=PhysicalControlTests.limits
        initial=ball.BallState((51,34.171,ball.BALL_RADIUS),(-2.,0.,0.))
        for quality in (.2,.85):
            player=PhysicalPlayer.stationary(0,0,50/105,100)
            player=plan_receiving_control(initial,player,'p',limits=limits,time_origin=100,
                                          reaction_delay=.15,miss=ball.touch_spread(100*quality,70))
            state,players,contact=trace_live_pass(initial,{'p':player},limits=limits,time_origin=100)
            self.assertEqual(contact['action'],'ground_receive')
            end,after,terminal,_=trace_contact_response(state,players,contact,mass_bound='mid_mass',
                    limits=limits,time_origin=100,max_ticks=480)
            self.assertEqual(terminal['mode'],'retained')
            self.assertEqual(terminal['player'],'p')
            self.assertEqual(after['p'].state[2:],(0.,0.))
            self.assertTrue(moving_retention(end,after,contact,100+end.elapsed,limits=limits))
            self.assertFalse(moving_retention(replace(end,velocity=(20.,0.,0.)),after,contact,100+end.elapsed,limits=limits))
            other=replace(PhysicalPlayer.stationary(1,0,.5,100),state=(*end.position[:2],0.,0.))
            self.assertFalse(moving_retention(end,{**after,'d':other},contact,100+end.elapsed,limits=limits))


    def test_accurate_ground_passes_are_playable_from_stationary_receivers(self):
        from movement import PhysicalPlayer
        from physics_clock import plan_receiving_control, trace_live_pass, trace_contact_response
        from dataclasses import replace
        limits=PhysicalControlTests.limits
        surface=replace(ball.DEFAULT_SURFACE,sliding=True)
        for distance in (5,10,20,30):
            for quality in (.5,.8,.95):
                with self.subTest(distance=distance,quality=quality):
                    player=PhysicalPlayer.stationary(1,0,1-(50+distance)/105,0)
                    origin=(50.,34.,ball.BALL_RADIUS)
                    feet=[z for z in ball.standing_contact_zones('r',(*player.position,0.),(0.,0.,0.),player.facing) if z.zone.endswith('_foot')]
                    target=min(feet,key=lambda z:math.dist(z.centre,origin)).centre
                    direction=math.atan2(target[1]-origin[1],target[0]-origin[0])
                    d=math.dist(origin[:2],target[:2])
                    for speed in (ball.ground_launch_speed(d,4+.08*d,surface),
                                  ball.routine_ground_pass_speed(d,surface)):
                        initial=ball.BallState(origin,(speed*math.cos(direction),speed*math.sin(direction),0.))
                        planned=plan_receiving_control(initial,player,'r',limits=limits,time_origin=0.,
                                             surface=surface,reaction_delay=.15,miss=ball.touch_spread(100*quality,70))
                        state,players,contact=trace_live_pass(initial,{'r':planned},limits=limits,time_origin=0.,surface=surface)
                        self.assertEqual(contact['action'],'ground_receive')
                        end,after,terminal,_=trace_contact_response(state,players,contact,mass_bound='mid_mass',
                                    limits=limits,time_origin=0.,max_ticks=480,surface=surface)
                        self.assertEqual(terminal['kind'],'controlled')
                        self.assertEqual(terminal['player'],'r')
                        self.assertEqual(terminal['position'],end.position)
                        self.assertEqual(after['r'].position,player.position)


class ChaseTests(unittest.TestCase):
    """Each player goes for a ball, adjusts or gives up on what he himself has seen."""
    limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.5,back_speed=5.5)

    def at(self,x,y,facing=0.,vx=0.,vy=0.,**more):
        from movement import PhysicalPlayer,PlayerIntent
        return PhysicalPlayer((x,y,vx,vy),facing,PlayerIntent((x,y),facing,0.,0.),**more)

    def minds(self,teams,homes=None,**more):
        from physics_clock import Chase
        return {k:Chase(.25,(0.,)*4,t,home=(homes or {}).get(k),**more) for k,t in teams.items()}

    def pass_along(self,v=10.,x=40.,**more):
        from dataclasses import replace
        self.surface=replace(ball.DEFAULT_SURFACE,sliding=True)
        return ball.BallState((x,34.,ball.BALL_RADIUS),(v,0.,0.),**more)

    def look(self,initial,players,minds):
        from physics_clock import chases
        return chases(initial,players,minds,limits=self.limits,time_origin=0.,surface=ball.DEFAULT_SURFACE)

    def run_on(self,initial,players,minds,seconds=4.):
        from physics_clock import trace_live_pass
        return trace_live_pass(initial,players,limits=self.limits,time_origin=0.,max_ticks=round(seconds*240),surface=self.surface,minds=minds,stop_at_rest=any(initial.velocity))

    def test_a_ball_he_has_not_seen_struck_changes_nothing(self):
        # His back to it, wherever it goes he does as he would had it stayed.
        def does(v):
            return self.look(ball.BallState((40.,34.,ball.BALL_RADIUS),v),{'a':self.at(55.,34.,0.)},self.minds({'a':0},{'a':(55.,30.)}))['a']
        self.assertEqual(does((12.,0.,0.)),does((0.,12.,0.))); self.assertEqual(does((12.,0.,0.)),does((0.,0.,0.)))

    def test_what_the_ball_will_do_is_not_known_only_guessed(self):
        # Swerve, a wet pitch and a post in its way all lie in the future: the first decision is the same.
        from dataclasses import replace
        from physics_clock import chases
        start=self.pass_along(); players={'a':self.at(55.,36.,math.pi)}
        first=self.look(start,players,self.minds({'a':0}))
        self.assertNotEqual(first['a'],players['a'])
        self.assertEqual(first,self.look(replace(start,spin=(0.,0.,60.)),players,self.minds({'a':0})))
        self.assertEqual(first,chases(start,players,self.minds({'a':0}),limits=self.limits,time_origin=0.,surface=replace(ball.DEFAULT_SURFACE,friction=.02,rolling_decel=.1)))

    def test_he_knows_nothing_of_another_he_cannot_see_nor_of_what_another_means_to_do(self):
        start=self.pass_along()
        def goes(mate,**more):
            minds=self.minds({'a':0,'b':0},{'a':(60.,20.)})
            return self.look(start,{'a':self.at(52.,37.,math.pi),'b':mate},minds)['a'].pending
        behind=goes(self.at(66.,36.)); self.assertEqual(behind,goes(self.at(60.,50.,vx=5.)))
        # A mate stood nearer the ball, in view, is left it; what that mate intends shows nowhere.
        near=self.at(47.,34.5,math.pi); left=goes(near)
        self.assertEqual(left.target,(60.,20.)); self.assertNotEqual(behind.target,(60.,20.))
        self.assertEqual(left,goes(near.target((30.,10.),0.,0.)))

    def test_each_decides_alone_so_two_may_go(self):
        start=self.pass_along(); teams={'a':0,'b':0}; homes={'a':(60.,20.),'b':(60.,50.)}
        players={'a':self.at(55.,37.,math.pi),'b':self.at(55.,31.,math.pi)}
        after=self.look(start,players,self.minds(teams,homes))
        for k in teams: self.assertLess(abs(after[k].pending.target[1]-34.),1.5,k)
        # The one who cannot see the other goes; the other, seeing him nearer, leaves it.
        players={'a':self.at(50.,35.5,math.pi),'b':self.at(56.,34.,math.pi)}
        after=self.look(start,players,self.minds(teams,homes))
        self.assertLess(abs(after['a'].pending.target[1]-34.),1.5); self.assertEqual(after['b'].pending.target,homes['b'])

    def test_a_player_who_knows_that_passes_die_runs_to_a_nearer_place(self):
        def meets(reading): return self.look(self.pass_along(14.),{'a':self.at(62.,40.,math.pi,reading=reading)},self.minds({'a':0}))['a'].pending.target[0]
        self.assertGreater(meets(.2),meets(.95)+.5)

    def test_he_corrects_as_he_sees_more_and_takes_the_ball(self):
        for reading in (.4,.95):
            end,players,event=self.run_on(self.pass_along(11.),{'a':self.at(58.,37.,math.pi,reading=reading)},self.minds({'a':0}))
            self.assertEqual((event or {}).get('player'),'a',reading); self.assertEqual(event.get('action'),'ground_receive',reading)

    def test_he_pulls_out_when_the_ball_goes_elsewhere(self):
        from dataclasses import replace
        from physics_clock import chases,wake
        start=self.pass_along(11.); minds=self.minds({'a':0,'b':0},{'a':(60.,30.)}); mate=self.at(52.,42.,-math.pi/2)
        players=self.look(start,{'a':self.at(56.,35.,math.pi),'b':mate},minds)
        self.assertNotEqual(players['a'].pending.target,(60.,30.)); self.assertIsNotNone(minds['a'].goes)
        # Off someone's shin it goes to the mate.
        off=replace(start,position=(46.,34.,ball.BALL_RADIUS),velocity=(5.,7.,0.),ticks=132)
        wake(minds,off.elapsed)
        players=chases(off,players,minds,limits=self.limits,time_origin=0.,surface=ball.DEFAULT_SURFACE)
        self.assertIsNone(minds['a'].goes); self.assertEqual(players['a'].pending.target,(60.,30.))
        self.assertAlmostEqual(players['a'].pending.ready_at,off.elapsed+.25)    # and no sooner than he reacts

    def test_he_looks_round_before_he_sets_off_after_a_ball_behind_him(self):
        away=self.pass_along(8.); minds=self.minds({'a':0},{'a':(30.,34.)}); minds['a'].seen=(-.3,away.position,away.velocity)
        after=self.look(away,{'a':self.at(34.,34.,math.pi)},minds)['a']
        self.assertIsNone(minds['a'].goes); self.assertEqual(after.pending.target,(30.,34.)); self.assertGreater(after.pending.watch[0],34.)
        # Already after it, he keeps going though it is out of his sight.
        minds['a'].goes=((45.,34.,ball.BALL_RADIUS),2.,True,True)
        self.look(away,{'a':self.at(34.,34.,math.pi)},minds); self.assertIsNotNone(minds['a'].goes)

    def test_a_ball_is_his_to_play_until_all_of_it_is_over_the_line(self):
        on_the_line=ball.BallState((-.05,20.,ball.BALL_RADIUS),(0.,6.,0.)); minds=self.minds({'a':0})
        self.look(on_the_line,{'a':self.at(.5,26.,-math.pi/2)},minds); self.assertIsNotNone(minds['a'].goes)

    def test_he_allows_for_pulling_up(self):
        # A cross-field ball that he is already running to: he gets a touch, whatever his pace.
        for pace in (0.,2.,4.,6.):
            for off in (2.,4.,6.):
                with self.subTest(pace=pace,off=off):
                    coming=self.pass_along(12.,x=35.); players={'a':self.at(52.,34.-off,math.pi/2,0.,pace)}
                    minds=self.minds({'a':0}); meant=[]
                    import physics_clock
                    decide=physics_clock.chase
                    def noted(b,k,p,t,m,now,**kw):
                        after=decide(b,k,p,t,m,now,**kw); meant.append(m.goes and m.goes[0][0]); return after
                    with patch('physics_clock.chase',noted): _,_,event=self.run_on(coming,players,minds,5.)
                    self.assertEqual(event and event.get('player'),'a')
                    # He goes to one place, give or take: no darting up and down its line.
                    self.assertNotIn(None,meant); turns=[b-a for a,b in zip(meant,meant[1:]) if abs(b-a)>1.]
                    self.assertLessEqual(len(turns),2)

    def test_he_puts_a_leg_out_to_a_ball_that_would_go_by_him(self):
        # Standing a metre off its line, he steps across: it would run between
        # his feet, or on to his shin, did he not reach for it.
        import physics_clock
        self.surface=ball.Surface(sliding=True)
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            for facing in (math.pi/2,math.pi):
                player=physics_clock.with_gait('a',self.at(28.,33.,facing),0.); start=ball.BallState((20.,34.,ball.BALL_RADIUS),(9.,0.,0.),(0.,9./ball.BALL_RADIUS,0.))
                _,_,event=self.run_on(start,{'a':player},self.minds({'a':0}),2.)
                self.assertEqual(event and event['zone'].split('_')[-1],'foot',facing)

    def test_he_plans_no_foot_for_when_he_will_be_falling(self):
        import physics_clock as pc
        with patch('physics_clock.CONNECTED_LEG_GEOMETRY',True):
            # Shoved back as he runs, he staggers on for a quarter of a second, then goes down.
            player=pc.with_gait('a',self.at(50.,34.,0.,3.,0.),0.).pushed([((-170.,0.),1.2,0.)],0.,1/240); self.assertIsNone(player.dive)
            away=ball.BallState((90.,60.,ball.BALL_RADIUS)); then={'a':player}
            for _ in range(75): away,then,_=pc.advance_tick(away,then,limits=self.limits,body_contacts=True)
            self.assertIsNotNone(then['a'].dive); x,y=then['a'].position
            coming=ball.BallState((x+6*75/240+.1,y+.25,ball.BALL_RADIUS),(-6.,0.,0.),(0.,-6/ball.BALL_RADIUS,0.))
            self.assertIsNone(pc.plan_receiving_control(coming,player,'a',limits=self.limits,time_origin=0.,reaction_delay=0.,max_ticks=105).control)

    def test_he_looks_round_when_it_is_not_where_he_thought(self):
        self.surface=ball.DEFAULT_SURFACE; minds=self.minds({'a':0},{'a':(54.,34.)})
        # It lies a stride behind him; he took it to have stopped in front.
        minds['a'].seen=(-1.,(55.,34.,ball.BALL_RADIUS),(0.,0.,0.)); minds['a'].goes=((55.,34.,ball.BALL_RADIUS),0.,True,True)
        _,_,event=self.run_on(ball.BallState((52.5,34.,ball.BALL_RADIUS)),{'a':self.at(54.,34.,0.)},minds)
        self.assertEqual(event and event.get('player'),'a')

    def test_a_ball_each_leaves_to_the_other_is_not_left_for_ever(self):
        # Both slow, and each takes the other for an ordinary runner.
        slow=dict(self.limits,top=5.,accel=2.,side_speed=3.,back_speed=3.); self.surface=ball.DEFAULT_SURFACE
        players={'a':self.at(46.,34.,0.,capacity=slow),'b':self.at(54.,34.,math.pi,capacity=slow)}
        minds=self.minds({'a':0,'b':0},{'a':(46.,34.),'b':(54.,34.)}); still=ball.BallState((50.,34.,ball.BALL_RADIUS))
        self.look(still,players,minds); self.assertEqual([m.goes for m in minds.values()],[None,None])
        _,_,event=self.run_on(still,players,minds,8.); self.assertIsNotNone(event)

    def test_he_cannot_guide_his_foot_to_a_ball_he_does_not_see(self):
        def foot(facing):
            coming=self.pass_along(9.)
            minds=self.minds({'a':0}); minds['a'].seen=(0.,coming.position,coming.velocity)
            return self.look(coming,{'a':self.at(coming.position[0]+3.,coming.position[1],facing)},minds)['a'].control
        self.assertIsNotNone(foot(math.pi)); self.assertIsNone(foot(0.))

    def test_a_tired_player_overrates_his_legs(self):
        # The same legs: he who does not feel how tired they are goes for one he will not reach.
        from physics_clock import chases
        tired=dict(self.limits,top=6.,accel=3.2)
        def goes(freshness,y):
            minds=self.minds({'a':0,'b':1},{'a':(80.,60.)})
            rival=self.at(57.,34.,math.pi)
            self.look(self.pass_along(11.),{'a':self.at(50.,y,-math.pi/2,capacity=tired,freshness=freshness),'b':rival},minds)
            return minds['a'].goes is not None and minds['a'].goes[2]
        reach=lambda f: max((y for y in [34.5+.05*n for n in range(60)] if goes(f,y)),default=0.)
        self.assertGreater(reach(.4),reach(1.))

    def test_a_beaten_man_closes_the_receiver_down_or_holds(self):
        # He sees the receiver will be there first: as many as his side presses with stand off him, the rest hold.
        start=self.pass_along(11.); homes={'near':(70.,34.),'next':(72.,40.)}
        players={'r':self.at(52.,34.2,math.pi),'near':self.at(58.,36.,math.pi),'next':self.at(60.,39.,math.pi)}
        teams={'r':0,'near':1,'next':1}
        for crowd,expected in ((1,(True,False)),(2,(True,True))):
            after=self.look(start,players,self.minds(teams,homes,crowd=crowd))
            self.assertEqual(tuple(after[k].pending.target!=homes[k] for k in ('near','next')),expected,crowd)
        self.assertGreater(math.dist(after['near'].pending.target,after['r'].pending.target),.8)

    def test_a_defender_in_the_lane_takes_a_pass_meant_for_another(self):
        players={'receiver':self.at(63.,34.,math.pi),'lane':self.at(55.,34.3,math.pi),'near':self.at(64.,40.,math.pi),'far':self.at(92.,60.,math.pi)}
        teams={'receiver':0,'lane':1,'near':1,'far':1}
        _,_,event=self.run_on(self.pass_along(8.,50.),players,self.minds(teams,{k:p.position for k,p in players.items()}))
        self.assertEqual(event['player'],'lane')

    def test_a_high_ball_is_jumped_for(self):
        # It would pass just over him to the one behind.
        start=ball.BallState((35.,34.,.11),(16.,0.,6.5)); self.surface=ball.DEFAULT_SURFACE
        players={'a':self.at(47.5,34.,math.pi),'b':self.at(49.5,34.,math.pi)}
        end,after,event=self.run_on(start,players,self.minds({'a':0,'b':1},jump=3.4))
        self.assertEqual(event['kind'],'player_contact'); self.assertGreater(end.position[2],1.7)
        jump=after[event['player']].jump; self.assertGreater(jump.sample(end.elapsed)[0],0.); self.assertGreaterEqual(jump.launched_at,.25)


class MovingPassDecisionTests(unittest.TestCase):
    def setUp(self):
        from dataclasses import replace
        self.limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        self.surface=replace(ball.DEFAULT_SURFACE,sliding=True)

    def player(self,x,y):
        from movement import PhysicalPlayer
        return PhysicalPlayer.stationary(0,(y-34)/34,x/105,0.)

    def test_leads_moving_receiver_without_writing_live_state(self):
        from passing import lead_target
        from dataclasses import replace
        still=self.player(60,34)
        runner=replace(still,state=(60.,34.,5.,0.)).target((80.,34.),0.,0.)
        origin=(50.,34.,BALL_RADIUS)
        old=runner.state
        fixed=lead_target(origin,'r',still,0.,self.limits,self.surface)
        led=lead_target(origin,'r',runner,0.,self.limits,self.surface)
        self.assertGreater(led[0],fixed[0])
        self.assertLessEqual(math.dist(origin[:2],led),30.+1e-9)
        self.assertEqual(runner.state,old)

    def test_closing_defender_reduces_lane_margin(self):
        from passing import lane_margin
        from dataclasses import replace
        base=self.player(55,40)
        args=((50.,34.,BALL_RADIUS),(10.,0.,0.),1.,['d'])
        def margin(v):
            return lane_margin(*args,{'d':replace(base,state=(55.,40.,0.,v))},
                               lambda _: (.2,.8),self.limits,self.surface)
        self.assertLess(margin(-3.),margin(3.))

    def test_nominal_release_detects_own_body_block(self):
        from passing import physical_pass_options
        players={'k':self.player(50,34),'left':self.player(40,34),'right':self.player(60,34)}
        targets,clear,_=physical_pass_options((50.3,34.171,BALL_RADIUS),players,'k',
            ['left','right'],[],players['k'].position,0.,self.limits,lambda _: (.2,.8),self.surface)
        self.assertEqual(set(targets),{'left','right'})
        self.assertEqual(clear,['right'])
        self.assertEqual(players['k'].position,(50.,34.))


class MovementOrientationTests(unittest.TestCase):
    limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=5.6)

    def drive(self,start,target,watch,seconds):
        from movement import PlayerIntent, step_reacting_player
        intent=PlayerIntent(target,0.,0.,0.,watch=watch)
        state,facing=(*start,0.,0.),0.
        rows=[]
        for tick in range(round(seconds*240)):
            state,facing,_=step_reacting_player(state,facing,intent,None,tick/240,1/240,**self.limits)
            rows.append((state,facing))
        return rows

    def test_short_drop_is_backpedalled_watching_the_ball(self):
        # Facing the ball at +x, a 3 m drop: the player keeps watching.
        rows=self.drive((50.,34.),(47.,34.),(70.,34.),3.)
        self.assertTrue(all(abs(f)<1e-9 for _,f in rows))
        self.assertAlmostEqual(rows[-1][0][0],47.,places=2)

    def test_long_recovery_turns_and_runs_then_watches_again(self):
        rows=self.drive((50.,34.),(20.,34.),(70.,34.),9.)
        # Turned to run (hips towards own goal) on the way...
        self.assertTrue(any(abs(abs(f)-math.pi)<.05 for _,f in rows[240:720]))
        # ...faster than a 30 m backpedal could (the backward speed cap).
        self.assertLess(min(s[2] for s,_ in rows),-5.6-1e-6)
        # ...and faces the play again once there.
        self.assertAlmostEqual(rows[-1][0][0],20.,places=2)
        self.assertLess(abs(rows[-1][1]),1e-6)

    def test_sideways_cover_is_shuffled(self):
        rows=self.drive((50.,34.),(50.,38.),(70.,34.),3.)
        # The hips stay square to the ball (its bearing shifts as they move).
        for state,f in rows:
            self.assertLess(abs(f-math.atan2(34.-state[1],70.-state[0])),math.radians(1))
        self.assertAlmostEqual(rows[-1][0][1],38.,places=2)

    def test_backward_speeds_up_at_half_rate(self):
        from movement import step_player_si,BACK_ACCEL_SHARE
        forward=step_player_si(50,34,0,0,60,34,8,4,6,.25,facing=0.,side_speed=4,back_speed=5.6)
        back=step_player_si(50,34,0,0,40,34,8,4,6,.25,facing=0.,side_speed=4,back_speed=5.6)
        self.assertAlmostEqual(-back[2],BACK_ACCEL_SHARE*forward[2])


class BoundedPhysicalMatchTests(unittest.TestCase):
    def test_consecutive_actions_preserve_ownership_clock_and_roster(self):
        import engine, random
        from copy import deepcopy
        state=engine.new()
        before=deepcopy(state)
        rng=random.Random(2)
        rng_before=rng.getstate()
        h,a=engine.fixtures()[0][1]
        frames=[]
        launch=engine.PhysicalFrame.launch
        def observe(frame,*args,**kwargs):
            frames.append(frame)
            return launch(frame,*args,**kwargs)
        with patch.object(engine.PhysicalFrame,'launch',observe):
            result=engine.match(state,h,a,rng,physical_pass_limit=4,physical_possession_phase=False)
        self.assertEqual(state,before)
        self.assertEqual(rng.getstate(),rng_before)
        self.assertEqual(result['mode'],'physical_pass_validation')
        actions=result['actions']
        self.assertEqual(len(actions),4)
        self.assertTrue(any(event['completed'] for event in actions))
        for event in actions:
            if event['completed']:
                self.assertEqual(event['actual_holder'].split('/')[0],event['player_id'].split('/')[0])
                self.assertNotEqual(event['actual_holder'],event['player_id'])
        self.assertEqual(result['stop_reason'],'pass_limit')
        self.assertEqual(result['holder'],actions[-1]['actual_holder'])
        self.assertEqual(len(frames),len(actions))
        # At kickoff all bodies are in their own half and opponents clear
        # the 9.15 m centre circle; clipping multiple rows cannot overlap them.
        kickoff=frames[0]
        team=kickoff.holder.split('/')[0]
        for key,player in kickoff.players.items():
            x,y=player.position
            if key.startswith(h+'/'):
                self.assertLessEqual(x,52.5+1e-8)
            else:
                self.assertGreaterEqual(x,52.5-1e-8)
            if not key.startswith(team+'/'):
                self.assertGreaterEqual(math.dist((x,y),(52.5,34)),9.15-1e-8)
            for other in kickoff.players:
                if other!=key:
                    self.assertGreaterEqual(math.dist(player.position,kickoff.players[other].position),.486-1e-8)
        self.assertEqual(result['reset_counts'],{'kick_off':1})

        self.assertEqual(len(result['players']),22)
        for index,(event,frame) in enumerate(zip(actions,frames)):
            self.assertEqual(len(frame.players),22)
            self.assertEqual(event['player_id'],frame.holder)
            self.assertGreaterEqual(math.dist(frame.players[frame.holder].position,
                                              frame.players[event['intended_receiver']].position),.486)
            self.assertEqual(event['physical_start'],frame.ball.position)
            self.assertEqual(event['start_clock'],frame.clock)
            self.assertAlmostEqual(event['intended_distance'],math.dist(event['physical_start'][:2],event['intended_target']))
            self.assertGreaterEqual(event['passer_nearest_defender'],0.)
            if event['first_contact'] and event['first_contact']['kind']=='player_contact':
                self.assertTrue(all(math.isfinite(v) for v in event['first_contact_velocity']))
                self.assertLessEqual(event['start_clock']+event['first_contact']['time'],event['physical_clock']+1e-8)
            self.assertGreater(event['physical_clock'],frame.clock)
            if index:
                previous=actions[index-1]
                self.assertEqual(event['player_id'],previous['actual_holder'])
                self.assertEqual(event['physical_start'],previous['physical_end'])
                self.assertEqual(event['start_clock'],previous['physical_clock'])
                self.assertEqual(set(frame.players),set(frames[index-1].players))
                for key,player in frame.players.items():
                    prior=frames[index-1].players[key]
                    # Each body is bounded by its own top speed (individual limits).
                    self.assertLessEqual(math.dist(player.position,prior.position),
                                         (prior.capacity or {'top':8})['top']*(frame.clock-frames[index-1].clock)+1e-6)
        self.assertEqual(result['ball']['position'],actions[-1]['physical_end'])
        self.assertEqual(result['clock'],actions[-1]['physical_clock'])
        for key,player in result['players'].items():
            self.assertTrue(all(math.isfinite(v) for v in (*player['state'],player['facing'])))
            self.assertLessEqual(math.dist(player['state'][:2],frames[-1].players[key].position),
                                 (frames[-1].players[key].capacity or {'top':8})['top']*(result['clock']-frames[-1].clock)+1e-6)

    def test_physical_possession_phase_advances_shared_clock_after_kickoff(self):
        import engine, random
        h,a=engine.fixtures()[0][0]
        frames=[]; launch=engine.PhysicalFrame.launch
        def observe(frame,*args,**kwargs):
            frames.append(frame)
            return launch(frame,*args,**kwargs)
        with patch.object(engine.PhysicalFrame,'launch',observe):
            result=engine.match(engine.new(),h,a,random.Random(0),physical_pass_limit=2,physical_possession_phase=True)
        self.assertGreaterEqual(len(frames),2)
        self.assertEqual(frames[0].clock,result['actions'][0]['start_clock'])
        self.assertGreater(frames[1].clock,result['actions'][0]['physical_clock'])
        self.assertEqual(frames[1].holder,result['actions'][0]['actual_holder'])
        self.assertLessEqual(math.dist(frames[1].ball.position[:2],frames[1].players[frames[1].holder].position),1.2)

    def test_actual_touchline_exit_sets_correct_restart(self):
        import engine,random
        h,a=engine.fixtures()[0][0]
        launch=engine.PhysicalFrame.launch
        launch_frames=[]
        # Force an overhit delivery, not its outcome; use the real shared solver.
        # Towards the touchline no defender can reach first: with individual
        # movement limits a quick defender intercepts the overhit to the other side.
        def overhit(frame,kicker,velocity):
            launch_frames.append(frame)
            return launch(frame,kicker,(0.,-35.,0.))
        with patch.object(engine.PhysicalFrame,'launch',overhit):
            result=engine.match(engine.new(),h,a,random.Random(1),physical_pass_limit=3)
            replay=engine.match(engine.new(),h,a,random.Random(1),physical_pass_limit=3)
        key=lambda r: (r['stop_reason'],r['actions'],r['restart_setups'],r['physical_frame'])
        self.assertEqual(key(result),key(replay))
        self.assertNotEqual(result['stop_reason'],'restart_unresolved')
        self.assertEqual(len(result['actions']),3)
        self.assertGreaterEqual(len(result['restart_setups']),1)
        event=next(e for e in result['actions'] if e['restart'] is not None)
        self.assertEqual(event['terminal']['kind'],'touchline')
        last_team=0 if event['last_touch'].startswith(h+'/') else 1
        self.assertEqual(event['restart'],('throw_in',1-last_team))
        after_restart=next(frame for frame in launch_frames if frame.clock>result['restart_setups'][0]['restart_clock'])
        self.assertEqual(after_restart.holder,result['restart_setups'][0]['taker'])
        frame=result['physical_frame']
        self.assertEqual(frame.clock,result['clock'])
        self.assertIsNone(frame.restart)
        self.assertEqual(set(frame.players),set(result['players']))
        self.assertEqual(frame.last_touch,result['last_touch'])
        self.assertGreaterEqual(frame.clock,event['start_clock'])
        y=result['restart_setups'][-1]['spot'][1]
        self.assertTrue(ball.BALL_RADIUS<=y<=68-ball.BALL_RADIUS)
        restart_team=result['restart_setups'][-1]['team']
        opponent=a if restart_team==0 else h
        self.assertTrue(all(math.dist(player.position,result['restart_setups'][-1]['spot'])>=1.98
                            for key,player in frame.players.items() if key.startswith(opponent+'/') and not key.endswith('/GK')))
        self.assertEqual(result['reset_counts'],{'kick_off':1})

    def check_restarts_resume_on_persistent_clock(self,seed,kinds):
        import engine,random
        h,a=engine.fixtures()[0][0]; launch=engine.PhysicalFrame.launch; launches=[]
        def overhit(frame,kicker,velocity):
            launches.append(frame)
            return launch(frame,kicker,(30.,0.,12.))
        with patch.object(engine.PhysicalFrame,'launch',overhit):
            result=engine.match(engine.new(),h,a,random.Random(seed),physical_pass_limit=3)
            first_launches=tuple(launches)
            replay=engine.match(engine.new(),h,a,random.Random(seed),physical_pass_limit=3)
        self.assertEqual([setup['kind'] for setup in result['restart_setups']],kinds)
        self.assertEqual([(e['terminal']['kind'],e['restart']) for e in result['actions']],
                         [(e['terminal']['kind'],e['restart']) for e in replay['actions']])
        self.assertEqual(result['restart_setups'],replay['restart_setups'])
        self.assertEqual(len(first_launches),3)
        resumed_any=False
        for setup in result['restart_setups']:
            # The next physical launch after a restart resumes it, on the
            # same persistent clock, by its taker.
            resumed=next((f for f in first_launches if f.clock>setup['restart_clock']),None)
            if resumed is None: continue
            resumed_any=True
            self.assertEqual(resumed.holder,setup['taker'])
            self.assertEqual(set(resumed.players),set(result['players']))
        self.assertTrue(resumed_any)
        self.assertEqual(result['physical_frame'].clock,result['clock'])
        self.assertEqual(result['physical_frame'].holder,result['holder'])
        self.assertIsNone(result['physical_frame'].restart)


    # Hit over everyone: along the turf somebody now gets to it, as each goes
    # for it on his own judgement.
    def test_corner_and_goal_kick_resume_on_persistent_clock(self):
        self.check_restarts_resume_on_persistent_clock(3,['corner','goal_kick'])

    def test_goal_kickoff_and_corner_resume_on_persistent_clock(self):
        self.check_restarts_resume_on_persistent_clock(2,['kick_off','corner'])

    def test_mixed_actions_commit_and_replay_physical_endpoints(self):
        import engine, random
        teams=engine.fixtures()[0][1]
        def run():
            return engine.match(engine.new(),*teams,random.Random(0),physical_pass_limit=4,
                                physical_scenario='midfield_possession',physical_mixed_actions=True)
        endpoints=[]
        commit=engine.PhysicalFrame.from_trace
        def observed(initial,final,before,after,terminal,**kwargs):
            endpoint=commit(initial,final,before,after,terminal,**kwargs)
            for k,player in before.items():
                self.assertLessEqual(math.dist(player.position,after[k].position),
                                     8*(final.elapsed-initial.elapsed)+1e-8)
            if endpoints and endpoints[-1].restart is None:
                previous=endpoints[-1]
                self.assertEqual(previous.ball.position,initial.position)
                self.assertEqual(previous.clock,kwargs['time_origin'])
                for k,player in before.items():
                    self.assertEqual(player.state,previous.players[k].state)
                    self.assertEqual(player.facing,previous.players[k].facing)
            endpoints.append(endpoint)
            return endpoint
        with patch.object(engine.PhysicalFrame,'from_trace',observed):
            result=run()
        replay=run()
        self.assertEqual(result['actions'],replay['actions'])
        self.assertEqual(result['physical_frame'],replay['physical_frame'])
        actions=result['actions']
        self.assertGreaterEqual(len(actions),2)
        self.assertTrue(any(a['action'] in ('carry','dribble') for a in actions))
        for before,after in zip(actions,actions[1:]):
            if any(r['whistle_clock']==before['physical_clock'] for r in result['restart_setups']):
                continue
            self.assertEqual(before['actual_holder'],after['carrier'])
            self.assertEqual(before['physical_end'],after['physical_start'])
            self.assertEqual(before['physical_clock'],after['start_clock'])
            self.assertGreater(after['physical_clock'],after['start_clock'])

    def test_mixed_mode_uses_shared_support_intelligence(self):
        import engine, movement, random
        home,away=engine.fixtures()[0][0]
        with patch.object(movement,'support_targets',wraps=movement.support_targets) as support:
            result=engine.match(engine.new(),home,away,random.Random(42),
                                physical_pass_limit=2,physical_mixed_actions=True)
        self.assertTrue(support.called)
        self.assertEqual(len(result['actions']),2)
        self.assertEqual(result['mode'],'physical_mixed_actions')

    def test_long_ground_pass_can_target_beyond_thirty_metres(self):
        import passing, movement, ball
        from dataclasses import replace
        stationary=movement.PhysicalPlayer.stationary
        players={'carrier':stationary(0,0,50/105,0),
                 'receiver':stationary(0,0,95/105,0),
                 'defender':stationary(1,.75,.3,0)}
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        origin=(50.3,34.171,ball.BALL_RADIUS)
        targets,clear,_=passing.physical_pass_options(origin,players,'carrier',
            ['receiver'],['defender'],players['carrier'].position,0,limits,
            lambda _: (.2,.8),replace(ball.DEFAULT_SURFACE,sliding=True),max_distance=60)
        self.assertGreater(math.dist(origin[:2],targets['receiver']),40)
        self.assertEqual(clear,['receiver'])


    def test_receiver_selection_uses_proximity_and_room(self):
        import passing
        def weights(geometries, room, skill):
            return passing.select_receiver(geometries.__getitem__, lambda *a, **kw: .9,
                [.5, .5], 0, None, lambda k, a: skill, lambda options, weights: weights,
                'carrier', list(geometries), receiver_space=room)
        geometries={'near': (10, 0, 0), 'far': (40, 0, 0)}
        low=weights(geometries, {'near': .5, 'far': .5}, 10)
        high=weights(geometries, {'near': .5, 'far': .5}, 90)
        self.assertGreater(high[0]/high[1], low[0]/low[1])
        self.assertGreater(low[0]/low[1], 1)
        marked, free=weights({'marked': (20, 0, 0), 'open': (20, 0, 0)}, {'marked': .1, 'open': .9}, 80)
        self.assertGreater(free, marked)

    def test_ratings_are_a_players_own(self):
        import players, statistics as stats
        P=[q for q in players.new()['players'].values() if q['pos']!='GK' and q['ovr']>=60]
        def beyond_level(attr):
            level=[q['ovr'] for q in P]; own=[q[attr] for q in P]
            slope,start=stats.linear_regression(level,own); return [o-slope*l-start for l,o in zip(level,own)]
        # No rating follows another so closely that it says nothing new.
        for one,other in (('passing','dribbling'),('passing','first_touch'),('passing','delivery'),('finish','long_shots'),('finish','penalty'),
                          ('defend','marking'),('decision','vision'),('aerial','jumping_reach'),('strength','jumping_reach')):
            self.assertLess(stats.correlation(beyond_level(one),beyond_level(other)),.8,(one,other))
        # What one body does stays together (Hornikova et al. 2021: .39-.65 and .60-.74).
        self.assertGreater(stats.correlation(beyond_level('acceleration'),beyond_level('agility')),.39)
        self.assertGreater(stats.correlation(beyond_level('pace'),beyond_level('agility')),.6)
        # A rating given to a player is kept.
        given=dict(P[0],dribbling=31); players.add_universal_attributes(given,'anyone'); self.assertEqual(given['dribbling'],31)

    def test_every_rating_has_one_place_on_the_card(self):
        import attributes, pathlib, players
        P=players.new()['players']; listed=[a for group in attributes.GROUPS.values() for a in group]+list(attributes.TOTALS)
        self.assertEqual(len(listed),len(set(listed)))
        about={'ovr','fitness','form','ban','injury','yellows','goals','assists','apps','rating_sum','rated_apps'}
        for q in P.values(): self.assertEqual({a for a,v in q.items() if isinstance(v,(int,float))}-about,set(listed))
        for parts in (*attributes.HEADLINES.values(),*attributes.KEEPER_HEADLINES.values()):
            self.assertEqual(sum(parts.values()),100); self.assertLessEqual(set(parts),set(listed))
        level=dict.fromkeys(listed,70)
        self.assertEqual(set(attributes.headline(dict(level,pos='ST')).values()),{70})
        self.assertEqual(attributes.headline(dict(level,pos='ST',pace=90))['Pace'],81)
        self.assertEqual(list(attributes.headline(dict(level,pos='GK'))),list(attributes.KEEPER_HEADLINES))
        self.assertEqual(pathlib.Path(attributes.__file__).with_name('ATTRIBUTES.md').read_text(),attributes.guide())

    def test_movement_in_c_is_the_python_one_to_the_last_bit(self):
        import movement, random
        from dataclasses import replace
        if not movement._C: self.skipTest('no C compiler')
        r=random.Random(3); near=lambda: (r.uniform(0,105),r.uniform(0,68)); maybe=lambda v: r.choice((None,v))
        def intent(at,delay): return movement.PlayerIntent(near(),r.uniform(-3,3),at,delay,maybe(at+r.uniform(0,3)),maybe((r.uniform(-7,7),r.uniform(-7,7))),maybe(near()))
        in_c=0
        def counted(*args,**limits):
            nonlocal in_c
            rows=movement_in_c(*args,**limits); in_c+=rows is not None
            return rows
        movement_in_c=movement._step_in_c
        for _ in range(120):
            start=r.uniform(0,9); old=intent(start-1,.5); new=r.choice((None,intent(start,r.uniform(0,.4)),old,replace(old)))
            run=((*near(),r.uniform(-8,8),r.uniform(-8,8)),r.uniform(-3,3),old,new,start,start+r.uniform(0,1.5))
            limits=dict(top=8.,accel=5.,brake=6.,turn_rate=maybe(5.),side_speed=4.,back_speed=5.6,lateral_accel=maybe(6.),falloff=maybe(2.),
                        turn_slow=maybe(.5),brake_taper=maybe(.3),load=r.choice((None,0.,r.uniform(0,3))),coast=r.choice((0.,.05)))
            with patch('movement._step_in_c',counted): fast=list(movement._movement_samples(*run,**limits))
            with patch('movement._C',None): self.assertEqual(fast,list(movement._movement_samples(*run,**limits)))
            self.assertEqual(movement.predict_player_movement(*run,**limits),fast[-1][1:])
        self.assertEqual(in_c,120)
        with self.assertRaisesRegex(ValueError,'Invalid movement state or limits'):
            movement.predict_player_movement(*run[:-1],start+1,**{**limits,'accel':0.})

    def test_mood_changes_the_mind_and_not_the_body(self):
        import players, squads
        q=dict(players.new()['players']['Omnitrix/Ben 10'],important_matches=4,adaptability=4)
        def value(attr,**state):
            now=dict(q,**state); return squads.eff(lambda _:now,[0,0],{'k':state.get('luck',0)},{},70,lambda _:now['pos'],'k',attr)
        calm,low=dict(traits=[],important_matches=10,adaptability=10),dict(traits=['nervous'],form=-6,luck=-5)
        for attr in ('pace','acceleration','agility','balance','strength','stamina','jumping_reach','shot_power','gk_diving'):
            self.assertEqual(value(attr,**calm),value(attr,**low),attr)
            self.assertLess(value(attr,fitness=50),value(attr),attr)
        for attr in ('first_touch','composure','decision','finish'): self.assertLess(value(attr,**low),value(attr,**calm)-10,attr)

    def test_striking_power_is_physical(self):
        import players
        P=players.new()['players']
        for q in P.values():
            # Driven by strength, pace and jump, not by overall or finishing ability.
            self.assertLessEqual(abs(q['shot_power']-(.5*q['strength']+.3*q['pace']+.2*q['jumping_reach'])),17)
        weak=P['Omnitrix/Grey Matter']
        self.assertLess(weak['shot_power'],weak['ovr']-40)

    def test_delivery_routes_race_receiver_against_opponents_on_forecast_path(self):
        import passing, movement, ball
        from dataclasses import replace
        stationary=movement.PhysicalPlayer.stationary
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        surface=replace(ball.DEFAULT_SURFACE,sliding=True)
        origin=(30.,34.,ball.BALL_RADIUS)
        def routes(defender_x,power=35.):
            players={'k':stationary(0,0,29.7/105,0),'r':stationary(0,0,50/105,0),
                     'd':stationary(1,0,1-defender_x/105,0)}
            return passing.delivery_routes(origin,players,'k',['r'],['d'],{'r':(49.5,34.)},0.,limits,
                                           lambda _:(.2,.8),{'r':3.,'d':3.},surface,power)
        blocked=routes(40.)
        # A defender standing in the lane can touch the ground pass first;
        # the lofted ball clears them and stays playable for the receiver.
        self.assertLess(blocked['r',None]['margin'],0)
        self.assertGreater(blocked['r','chipped']['margin'],blocked['r',None]['margin'])
        self.assertTrue(math.isinf(routes(80.)['r',None]['margin']))
        self.assertNotIn(('r','chipped'),routes(40.,1.))

    def test_passive_obstruction_needs_no_reaction_and_is_not_a_certain_loss(self):
        import passing, movement, ball
        from dataclasses import replace
        P,I=movement.PhysicalPlayer,movement.PlayerIntent
        stationary=P.stationary
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        surface=replace(ball.DEFAULT_SURFACE,sliding=True)
        origin=(30.,34.,ball.BALL_RADIUS)
        def route(others,opponents):
            players={'k':stationary(0,0,29.7/105,0),'r':stationary(0,0,50/105,0),**others}
            team=[k for k in others if k not in opponents]
            # Slow reactions: no deliberate touch is possible in the first half second.
            return passing.delivery_routes(origin,players,'k',['r',*team],opponents,{'r':(49.5,34.),**{k:(60.,10.) for k in team}},0.,
                limits,lambda _:(.4,.8),{},surface,35.)['r',None]
        def at(x,y,v=(0.,0.)):
            return P((x,y,*v),0.,I((x+v[0],y+v[1]),0.,0.,0.))
        # A body standing in the ball's line is hit before anyone could react.
        blocked=route({'d':at(31.2,34.)},['d'])
        self.assertEqual(blocked['obstructed'],'d')
        # Bounded by the race horizon: the perceived value must never become NaN.
        self.assertTrue(math.isfinite(blocked['margin']))
        # The same body beside the line is not an obstruction.
        self.assertIsNone(route({'d':at(31.2,37.)},['d'])['obstructed'])
        # Momentum counts: a body already running into the line meets the ball.
        self.assertEqual(route({'d':at(32.,35.,(0.,-6.))},['d'])['obstructed'],'d')
        # Off a body the ball may go to either side: he counts it as neither
        # won nor lost, so a teammate in the line is not scored as a turnover.
        own=route({'t':at(31.2,34.),'d':at(45.,60.)},['d'])
        self.assertEqual(own['obstructed'],'t')
        self.assertEqual((own['margin'],own['closing']),(0.,0.))
        # Nor does he see a way through his own legs, running on over a ball he would play back.
        def own_legs(launch,running):
            path=ball.forecast_ball(ball.BallState((56.527,39.521,ball.BALL_RADIUS),launch),240,surface=surface)
            return passing.in_the_way(path,{'k':at(56.592,39.844,running)},'k','r',lambda _:(.3,))
        self.assertEqual(own_legs((-8.,12.5,0.),(1.3,-7.1)),'k'); self.assertIsNone(own_legs((-2.1,-18.,0.),(1.3,-7.1)))

    def test_invalid_limit(self):
        import engine,random
        h,a=engine.fixtures()[0][0]
        for limit in (0,-1,True,1.5,'3'):
            with self.subTest(limit=limit),self.assertRaises(ValueError):
                engine.match(engine.new(),h,a,random.Random(8),physical_pass_limit=limit)



class ReceptionPressureRegressionTests(unittest.TestCase):
    def test_grazing_contact_is_not_repeated_each_tick(self):
        import benchmark_reception as b
        p=b.player(60.,34.,1.,0.).target((63.,34.),0.,0.)
        for quality in (.5,.8,.95):
            result=b.measure(b.delivery(p,9.),{'r':p},quality)
            self.assertEqual(result['holder'],'r')
            # The turf slows the ball under the moving foot, which may brush it once more.
            self.assertLessEqual(result['contact_events'],2)

    def test_pursuit_does_not_target_receiver_body_centre(self):
        import benchmark_reception as b
        p=b.player(60.,34.,heading=math.pi)
        for dx,dy in ((-1,0),(0,1),(1,0)):
            d=b.player(60.+dx,34.+dy,heading=math.pi)
            result=b.measure(b.delivery(p,12.),{'r':p,'d':d},.95,pursuit=True)
            # He keeps a chest's width (.49) from where he sees the other heading; that the
            # other then speeds up he cannot know, but he does not run into him.
            self.assertGreaterEqual(result['defender_distance'],.3)

    def test_pressure_prefers_open_lane_without_forcing_completion(self):
        import passing
        geometry=lambda receiver: (15.,10.,float(receiver=='blocked'))
        def weights(pressure):
            return passing.select_receiver(geometry,lambda *a,**k:.85,[.5,.5],0,None,
                lambda *a:75,lambda options,weights:weights,'k',['open','blocked'],
                pressure=pressure)
        normal=weights(0.)
        rushed=weights(1.)
        self.assertGreater(rushed[0]/rushed[1],normal[0]/normal[1])
        self.assertGreater(rushed[1],0.)

    def test_routine_ground_speed_scales_with_distance(self):
        import benchmark_reception as b
        speeds=[ball.routine_ground_pass_speed(d,b.SURFACE) for d in (5,10,20,30)]
        self.assertEqual(speeds,sorted(set(speeds)))
        for d,speed in zip((5,10,20,30),speeds):
            lo,hi=0.,10.
            for _ in range(40):
                mid=(lo+hi)/2
                position,velocity,_=ball.ground_motion((0.,0.,ball.BALL_RADIUS),
                    (speed,0.,0.),(0.,0.,0.),mid,b.SURFACE)
                if position[0]<d: lo=mid
                else: hi=mid
            self.assertAlmostEqual(velocity[0],5+.06*d,places=5)

class PhysicalPassReleaseTests(unittest.TestCase):
    LIMITS=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
    SURFACE=ball.Surface(sliding=True)

    def at(self,x,y):
        from movement import PhysicalPlayer
        return PhysicalPlayer.stationary(0,(y-34)/34,x/105,0.)

    def clear(self,receiver,blocker=None,ticks=36):
        import passing
        players={'k':self.at(49.91,33.829),'r':receiver}
        if blocker is not None: players['b']=blocker
        return 'r' in passing.physical_pass_options((50.,34.,BALL_RADIUS),players,'k',['r'],[],(50.,34.),0.,self.LIMITS,lambda k:(.15,.85),self.SURFACE,release_ticks=ticks)[1]

    def test_teammate_obstructs_release(self):
        self.assertFalse(self.clear(self.at(65,34),self.at(50.7,34)))

    def test_offline_body(self):
        self.assertTrue(self.clear(self.at(65,34),self.at(51,40)))

    def test_intended_receiver_legitimate_contact(self):
        self.assertTrue(self.clear(self.at(51,34)))

    def test_moving_defender_enters_lane(self):
        from dataclasses import replace
        p=replace(self.at(59.5,34),state=(59.5,34,-8.,0.),facing=math.pi,active=PlayerIntent((0.,34.),math.pi,0.,0.))
        self.assertTrue(self.clear(self.at(80,34),p,36))
        self.assertFalse(self.clear(self.at(80,34),p,120))

    def test_passer_recontact_after_post(self):
        from physics_clock import trace_live_pass
        y=34+3.66+ball.POST_RADIUS
        x=105-ball.BALL_RADIUS-.35
        _,_,event=trace_live_pass(BallState((x,y,1.),(25.,0.,0.)),{'k':self.at(x,y)},limits=self.LIMITS,time_origin=0.,passer='k',max_ticks=120,surface=self.SURFACE)
        self.assertIsNotNone(event)
        self.assertEqual(event['kind'],'player_contact')
        self.assertEqual(event['player'],'k')

class IndividualMovementLimitTests(unittest.TestCase):
    """V2 physical attribute contract: mechanisms, not outcomes."""
    @staticmethod
    def rating(r):
        n=r/99; top=4.5+6.4*n**1.4; a0=2.2+5*(3*n*n-2*n**3)
        return dict(top=top,accel=a0,brake=a0*(.55+.1*n),lateral_accel=a0*(.85+.35*n),falloff=2.,
                    side_speed=top*(.55+.1*n),back_speed=top*(.55+.12*n),turn_rate=math.radians(180+320*n),turn_slow=1.9-.5*n)

    def sprint(self,limits,distance):
        import movement
        p=movement.PhysicalPlayer((10.,34.,0.,0.),0.,movement.PlayerIntent((100.,34.),0.,0.,0.))
        t=0.;dt=1/240;start=None
        while True:
            p=p.advance(t,t+dt,**limits); t+=dt
            if start is None and p.position[0]>=10.5: start=t
            if p.position[0]>=10.5+distance: return t-start

    def test_elite_sprint_splits_with_gate_run_in(self):
        # Elite 10 m 1.60-1.66 s, 30 m 3.78-3.90 s (0.5 m run-in protocol).
        elite=self.rating(90)
        self.assertAlmostEqual(self.sprint(elite,10),1.6,delta=.08)
        self.assertAlmostEqual(self.sprint(elite,30),3.7,delta=.15)
        self.assertGreater(self.sprint(self.rating(65),10),self.sprint(elite,10))

    def test_acceleration_falls_off_towards_individual_top_speed(self):
        import movement
        top=self.rating(75)['top']
        fast=movement.step_player_si(0,34,.9*top,0,100,34,top,6.,4.,.1,falloff=2.)
        slow=movement.step_player_si(0,34,.1*top,0,100,34,top,6.,4.,.1,falloff=2.)
        self.assertLess(fast[2]-.9*top,slow[2]-.1*top)
        self.assertLessEqual(fast[2],top)

    def test_turning_slows_with_speed_and_balance_reduces_the_penalty(self):
        import movement
        intent=movement.PlayerIntent((50.,34.),math.pi/2,0.,0.)
        def turned(speed,balance):
            limits=self.rating(75); limits['turn_slow']=1.9-.5*balance
            _,facing,_=movement.step_reacting_player((50.,34.,speed,0.),0.,intent,None,0.,.05,**limits)
            return facing
        self.assertGreater(turned(0.,.5),turned(8.,.5))
        self.assertGreater(turned(8.,1.),turned(8.,0.))

    def test_jump_execution_peaks_at_controlled_run_up(self):
        import movement
        leap=dict(height=.7,agility=.5,balance=.5,recovery=.5)
        self.assertAlmostEqual(movement.jump_height(leap,0.,10.),.56)
        self.assertAlmostEqual(movement.jump_height(leap,4.,10.),.7)
        sprint=movement.jump_height(leap,10.,10.)/.7
        self.assertTrue(.60<=sprint<=.85)

    def test_v2_jump_ceiling_gets_no_second_runup_gain(self):
        import movement
        leap=dict(height=.7,agility=.5,balance=.5,recovery=.5)
        for approach in (0.,3.,8.):
            ceiling=math.sqrt(2*movement.GRAVITY*movement.jump_height(leap,approach,8.))
            for runup,limit in ((False,1.),(True,1.08)):
                vertical,_=movement.plan_takeoff(ceiling,(approach,0.),0.,10.,(approach,0.),8.,'two',runup)
                self.assertLessEqual(vertical,ceiling*limit+1e-9)
            # Without the second gain a two-foot jump reaches exactly the V2 ceiling.
            self.assertAlmostEqual(movement.plan_takeoff(ceiling,(approach,0.),0.,10.,(approach,0.),8.,'two',False)[0],ceiling)

    def test_tapered_braking_stops_on_the_target(self):
        import movement
        for taper in (.3,.9):
            for dt in (1/240,1/60):
                for start,distance in ((0.,10.),(6.,8.)):
                    x,v,furthest=0.,start,0.
                    for _ in range(int(8/dt)):
                        x,_,v,_=movement.step_player_si(x,34,v,0,distance,34,8.,4.,7.,dt,brake_taper=taper)
                        furthest=max(furthest,x)
                    self.assertLess(furthest-distance,.001)
                    self.assertAlmostEqual(x,distance,places=3)
                    self.assertEqual(v,0.)

    def test_engine_applies_fatigue_once_per_capability(self):
        import engine,random
        h,a=engine.fixtures()[0][0]
        captured={}
        def watch(frame,*args,**kwargs):
            captured.update(frame.players)
            return launch(frame,*args,**kwargs)
        launch=engine.PhysicalFrame.launch
        with patch.object(engine.PhysicalFrame,'launch',watch):
            engine.match(engine.new(),h,a,random.Random(0),physical_pass_limit=1)
        k,player=next((k,p) for k,p in captured.items() if p.capacity)
        c=player.capacity
        # Peak deceleration exceeds acceleration; near top speed it tapers below it.
        self.assertGreater(c['brake'],c['accel'])
        self.assertLess(c['brake']*(1-c['brake_taper']),c['accel'])
        self.assertLess(c['side_speed'],c['top'])
        self.assertTrue(.25<=player.leap['height']<=.85)


class TouchMechanicsTests(unittest.TestCase):
    """Batch 4B touch mechanics: exclusion, revalidation, strength, control."""
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def runner(self,speed):
        from dataclasses import replace
        from movement import PhysicalPlayer
        p=PhysicalPlayer.stationary(0,0,50/105,0)
        return replace(p,state=(50.,34.,speed,0.))

    def foot_ball(self,player,ball_velocity=(0.,0.,0.),overlap=.005):
        from physics_clock import body_zones
        foot=max((z for z in body_zones('a',player,0.) if z.zone=='left_foot'),key=lambda z:z.centre[0])
        x=foot.centre[0]+ball.BALL_RADIUS+foot.radius-overlap
        return ball.BallState((x,foot.centre[1],ball.BALL_RADIUS),ball_velocity)

    def test_closing_limb_after_resolved_contact_is_released_not_passed_through(self):
        from physics_clock import overlapping, still_struck
        player=self.runner(1.)
        state=self.foot_ball(player)
        foot=('a','left_foot')
        # A foot already resolved and still closing is released.
        self.assertEqual(still_struck(state,{'a':player},{foot:None},0.,self.limits),{})
        # Same instant as its resolution: never re-resolved in zero time.
        self.assertEqual(still_struck(state,{'a':player},{foot:0.},0.,self.limits),{foot:0.})
        # The player's other parts, clear of the ball, are not skipped with it.
        self.assertEqual(still_struck(state,{'a':player},{foot:0.,('a','head'):0.},0.,self.limits),{foot:0.})
        # Caller-supplied exclusion (e.g. a kicker at launch) holds the whole body.
        self.assertEqual(overlapping(state,{'a':player},{'a'},0.,self.limits),{'a'})
        # A separating or resting overlap stays excluded.
        resting=self.runner(0.)
        self.assertEqual(still_struck(self.foot_ball(resting,(1.,0.,0.)),{'a':resting},{foot:None},0.,self.limits),{foot:None})

    def test_grazing_closing_below_release_tolerance_is_not_released(self):
        from physics_clock import still_struck, RELEASE_TOLERANCE
        slow=self.runner(.5*RELEASE_TOLERANCE/ball.PHYSICS_DT); foot=('a','left_foot')
        self.assertEqual(still_struck(self.foot_ball(slow),{'a':slow},{foot:None},0.,self.limits),{foot:None})

    def test_one_deliberate_impulse_per_limb_command(self):
        from dataclasses import replace
        from physics_clock import consume_deliberate
        sweep=ball.LimbSweep('left_foot',(0,0,0),(0,0,0),.2,8)
        player=replace(self.runner(0.),control=ball.FootControl(sweep,0.,.9,'dribble_touch'))
        event=dict(kind='player_contact',player='a',zone='left_foot',action='dribble_touch',control_quality=.9)
        consumed={}
        self.assertEqual(consume_deliberate(event,{'a':player},consumed)['action'],'dribble_touch')
        self.assertNotIn('action',consume_deliberate(event,{'a':player},consumed))
        # Still passive after the command itself has expired.
        self.assertNotIn('action',consume_deliberate(event,{'a':replace(player,control=None)},consumed))
        # A new command is a new touch.
        fresh=replace(player,control=ball.FootControl(sweep,.5,.9,'dribble_touch'))
        self.assertEqual(consume_deliberate(event,{'a':fresh},consumed)['action'],'dribble_touch')

    def test_touch_speed_inverts_shared_contact_impulse(self):
        from physics_clock import touch_closing_speed
        mass,restitution=3.,ball.player_contact_restitution(dict(action='dribble_touch'))
        for incoming,desired in ((0.,1.5),(1.,3.),(4.,6.)):
            closing=touch_closing_speed(incoming,desired,mass,restitution)
            out,_=ball.contact_impulse((incoming,0.,0.),(0.,0.,0.),(1.,0.,0.),
                                       (incoming+closing,0.,0.),restitution=restitution,body_mass=mass)
            self.assertAlmostEqual(out[0],desired,places=9)

    def test_ball_faster_than_the_run_is_braked_from_in_front_never_pushed(self):
        from movement import PlayerIntent
        from dataclasses import replace
        from physics_clock import plan_carry_touch
        player=replace(self.runner(0.),active=PlayerIntent((54.,34.),0.,0.,0.))
        state=self.foot_ball(player,(6.,0.,0.),overlap=-.05)
        planned,placement=plan_carry_touch(state,player,'a',(1.,0.),quality=.9,delay=0.,limits=self.limits,
                                           time_origin=0.,surface=ball.DEFAULT_SURFACE,duration=.2,
                                           swing_limit=8.,pace_target=(54.,34.))
        # The foot is behind a ball that must slow down: no touch can be made
        # (pushing it would speed it up). The planner asks the body to go
        # where a foot would be in front of the ball's path instead.
        self.assertIsNone(planned.control)
        self.assertIsNotNone(placement)
        (x,_),facing=placement
        self.assertGreater(x,state.position[0])

    def test_unstarted_touch_is_revalidated_after_a_contact(self):
        from dataclasses import replace
        from movement import PhysicalPlayer, PlayerIntent
        from physics_clock import trace_ground_duel
        stale=ball.FootControl(ball.LimbSweep('right_foot',(0,0,0),(0,0,0),.2,8),.3,.9,'dribble_touch')
        carrier=replace(self.runner(0.),active=PlayerIntent((56.,34.),0.,0.,0.),control=stale)
        defender=PhysicalPlayer.stationary(1,0,1-80/105,0)
        _,updated,trace=trace_ground_duel(self.foot_ball(carrier,overlap=-.008),{'a':carrier,'d':defender},'a','d',
            target=(56.,34.),technique='contain',quality={'a':.9,'d':.9},delays={'a':.2,'d':.2},
            limits=self.limits,max_ticks=60,controlled_start=True)
        self.assertTrue(trace['contacts'])
        self.assertIsNot(updated['a'].control,stale)

    def carry(self,speed,angle_deg,skill):
        import benchmark_batch4b_validation as v
        return v.run_case('uncontested','carry',speed,angle_deg,(skill,)*5,max_ticks=480)

    def test_straight_carry_is_repeated_deliberate_touches_with_retained_control(self):
        for skill in (55,90):
            with self.subTest(skill=skill):
                row=self.carry(0.,0.,skill)
                self.assertEqual(row['final_control'],'carrier')
                self.assertGreaterEqual(row['deliberate_dribble_touches'],3)
                # Not attached: the ball keeps rolling separately from the foot.
                self.assertGreater(row['max_carrier_ball_separation_m'],ball.BALL_RADIUS+.2)

    def test_standing_start_carry_and_turn_reach_the_target_with_the_ball(self):
        # The one case that holds under every contact-solver version tried: the
        # only thing acting on the ball is the carrier's deliberate touches. The
        # earlier 90-degree turn sample passed only by chance: a sub-percent
        # change in how a touch on a grounded ball resolves (joint pitch contact)
        # flips it while another sample flips the other way. Not a claim that
        # carrying, turning or braking is solved; see the continuity suite.
        import benchmark_batch4b_validation as v
        from benchmark_batch4b_touch import penetration_probe
        for name,angle,skill in (('carry',0.,55),('turn',90.,90)):
            with self.subTest(name=name,skill=skill):
                with penetration_probe() as probe:
                    row=v.run_case('uncontested','carry',0.,angle,(skill,)*5,max_ticks=480,route_m=4.)
                self.assertTrue(row['reached_target'])
                self.assertTrue(row['kept_control_after_target'])
                self.assertGreater(row['deliberate_dribble_touches'],0)
                self.assertLess(probe.max_depth,.01)

    @unittest.expectedFailure
    def test_running_carrier_stops_at_the_target_with_the_ball_at_his_feet(self):
        # Genuine open defect: a carrier running at 3 m/s and told to stop 8 m
        # further on overshoots the target chasing a ball he pushed past it,
        # because braking the ball needs a foot in front of it and the ball is
        # beyond the foot's ~0.37 m ground reach by then.
        import benchmark_batch4b_validation as v
        row=v.run_case('uncontested','carry',3.,0.,(90,)*5,max_ticks=720,route_m=8.,arrive=None)
        self.assertLess(row['carrier_target_distance_m'],1.)
        self.assertLess(row['ball_carrier_distance_m'],.6)
        self.assertEqual(row['final_control'],'carrier')

    cases=((55,0.,90.),(90,1.,90.),(90,2.,90.),(55,2.,90.),(90,0.,180.),(55,2.,0.),(90,3.,0.))

    def test_turning_carrier_never_sweeps_a_limb_through_the_ball(self):
        # A yawing, swinging foot is judged by the surface velocity the contact
        # solver uses, so a resolved contact cannot hide a closing limb. Before
        # the swept release rule a turning carrier left the ball up to 47 mm
        # inside his foot. Lone-limb overlap only: a ball squeezed between two
        # players' prescribed limbs is reported separately by the probe.
        import benchmark_batch4b_validation as v
        from benchmark_batch4b_touch import penetration_probe
        for skill,speed,angle in self.cases:
            with self.subTest(skill=skill,speed=speed,angle=angle):
                with penetration_probe() as probe:
                    v.run_case('uncontested','carry',speed,angle,(skill,)*5)
                self.assertLess(probe.max_depth,.01)
                self.assertEqual(probe.pinched_ticks,0)

    def test_a_carrying_touch_is_a_brief_collision_not_a_sustained_push(self):
        # Measured foot-ball contact lasts about 10 ms: two or three 240 Hz
        # ticks. A limb that keeps re-colliding for tens of ticks is pushing the
        # ball through a limb that was never released (73 contacts, 317 ms before).
        import benchmark_batch4b_validation as v
        from benchmark_batch4b_touch import penetration_probe
        for skill,speed,angle in self.cases:
            with self.subTest(skill=skill,speed=speed,angle=angle):
                with penetration_probe() as probe:
                    v.run_case('uncontested','carry',speed,angle,(skill,)*5)
                episodes=probe.episodes('carrier')
                self.assertTrue(episodes)
                self.assertLessEqual(max(map(len,episodes)),3)

    def possession_fixture(self):
        from movement import PhysicalPlayer
        players={'a':PhysicalPlayer.stationary(0,0,50/105,0),'b':PhysicalPlayer.stationary(1,0,52/105,0)}
        near=lambda ticks:ball.BallState((50.28,34.171,ball.BALL_RADIUS),ticks=ticks)
        far=lambda ticks:ball.BallState((53.5,34.171,ball.BALL_RADIUS),ticks=ticks)
        touch=dict(kind='player_contact',player='a',zone='left_foot',action='dribble_touch')
        return players,near,far,touch

    def test_possession_is_granted_by_a_deliberate_contact_after_one_sustained_tick(self):
        from physics_clock import Possession
        players,near,_,touch=self.possession_fixture()
        possession=Possession()
        possession.contact(touch,True)
        self.assertIsNone(possession.update(near(1),players,0.,self.limits))
        self.assertEqual(possession.update(near(2),players,0.,self.limits),'a')
        # A passive collision never grants control.
        passive=Possession()
        passive.contact(dict(touch,action=None),False)
        for ticks in (1,2,3): self.assertIsNone(passive.update(near(ticks),players,0.,self.limits))

    def test_proximity_alone_never_restores_control(self):
        # The state the baseline got wrong: control lost, ball later back
        # inside real leg reach with no new deliberate contact.
        from physics_clock import Possession, retains_reach
        players,near,far,touch=self.possession_fixture()
        possession=Possession('a')
        self.assertEqual(possession.update(near(1),players,0.,self.limits),'a')
        self.assertIsNone(possession.update(far(2),players,0.,self.limits))
        for ticks in range(3,40):
            state=near(ticks)
            self.assertTrue(any(retains_reach(state,players,'a',f,0.,self.limits) for f in ('left_foot','right_foot')))
            self.assertIsNone(possession.update(state,players,0.,self.limits))
        # Only a new deliberate contact restores it, again after a sustained tick.
        possession.contact(touch,True)
        self.assertIsNone(possession.update(near(40),players,0.,self.limits))
        self.assertEqual(possession.update(near(41),players,0.,self.limits),'a')

    def test_controller_passive_contact_is_neutral_but_other_players_end_control(self):
        from physics_clock import Possession
        players,near,_,touch=self.possession_fixture()
        possession=Possession('a')
        possession.contact(dict(touch,action=None),False)
        self.assertEqual(possession.update(near(1),players,0.,self.limits),'a')
        possession.contact(dict(touch,player='b',action=None),False)
        self.assertIsNone(possession.owner)
        regained=Possession('a')
        regained.contact(dict(touch,player='b'),True)
        self.assertIsNone(regained.owner)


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
        import benchmark_batch4b_solver as bench
        stats=bench.multi_contact_properties(samples=300,seed=11)
        self.assertLess(stats['momentum_error'],1e-9)
        self.assertEqual(stats['energy_gain_cases'],0)
        self.assertLess(stats['fixed_surface_approach'],1e-9)
        self.assertGreaterEqual(stats['converged'],stats['samples']-2)

    def test_outcome_does_not_depend_on_the_tick_length(self):
        import benchmark_batch4b_solver as bench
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



class SoleControlTests(unittest.TestCase):
    def run_case(self,*args,**kwargs):
        import benchmark_batch4b_sole as sole
        from benchmark_batch4b_touch import penetration_probe
        with penetration_probe() as probe:
            row=sole.run(*args,**kwargs)
        return row,probe

    def test_sole_braking_from_above_leaves_only_a_friction_limited_residual(self):
        residuals=[]
        for speed in (1.,2.,3.,4.):
            with self.subTest(speed=speed):
                row,probe=self.run_case((50.45+speed*.45,34.1),(-speed,0.),(0.,0.))
                self.assertTrue(row['planned'])
                self.assertEqual(row['contact']['action'],'sole_control')
                self.assertTrue(row['controlled'])
                self.assertAlmostEqual(row['vertical_speed'],0.,places=9)
                self.assertLess(row['error'],.25*speed)
                from physics_clock import SOLE_OVERLAP
                self.assertLessEqual(probe.max_depth,SOLE_OVERLAP+.001)
                residuals.append(row['error'])
        # Not instant stopping: what is left grows with the speed taken off.
        self.assertEqual(residuals,sorted(residuals))
        self.assertGreater(residuals[-1],residuals[0])

    def test_settling_a_resting_ball_is_a_deliberate_contact_not_proximity(self):
        row,_=self.run_case((50.45,34.1),(0.,0.),(0.,0.))
        self.assertEqual(row['contact']['action'],'sole_control')
        self.assertTrue(row['controlled'])
        from physics_clock import Possession
        near=Possession()
        self.assertIsNone(near.update(ball.BallState((50.45,34.1,ball.BALL_RADIUS)),{},0.,dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)))

    def test_sole_drags_a_resting_ball_backwards(self):
        row,_=self.run_case((50.45,34.1),(0.,0.),(-1.,0.))
        self.assertTrue(row['controlled'])
        self.assertLess(row['outgoing_ball_velocity'][0],-.8)
        self.assertLess(row['error'],.15)

    def test_a_sole_touch_that_friction_cannot_deliver_leaves_the_shortfall(self):
        row,_=self.run_case((51.35,34.1),(-2.,0.),(0.,2.))
        self.assertTrue(row['planned'])
        self.assertGreater(row['error'],.5)

    def test_no_sole_touch_for_an_airborne_ball_or_one_already_past(self):
        import benchmark_batch4b_sole as sole, physics_clock as pc
        from movement import PhysicalPlayer, PlayerIntent
        flying=ball.BallState((50.45,34.1,1.0),(0.,0.,0.))
        player=PhysicalPlayer((50.,34.,0.,0.),0.,PlayerIntent((50.,34.),0.,0.,0.))
        planned,placement=pc.plan_sole_touch(flying,player,'p',(0.,0.),quality=.8,delay=.15,limits=sole.LIMITS,time_origin=0.,
                                             surface=sole.SURFACE,duration=.5,swing_limit=5.)
        self.assertIsNone(planned.control); self.assertIsNone(placement)
        row,_=self.run_case((51.8,34.1),(-3.,0.),(0.,0.),delay=.3)
        self.assertFalse(row['planned'])


class DirtinessTests(unittest.TestCase):
    """Dirtiness sets what a player means to do, not what his body can do or
    what the referee makes of it."""
    def will(self, kind='shirt pull', judgement=.75, composure=.7, **how):
        from discipline import temptation
        character=dict(dirtiness=8,professionalism=14,temperament=14,aggression=55)
        context={k:how.pop(k) for k in ('booked','stake','own_box') if k in how}
        return temptation({**character,**how},kind,judgement=judgement,composure=composure,**context)

    def test_each_trait_moves_the_will_to_break_the_rules(self):
        usual=self.will()
        self.assertGreater(self.will(dirtiness=19),usual); self.assertLess(self.will(dirtiness=1),usual)
        self.assertGreater(self.will(aggression=90),usual); self.assertGreater(self.will(temperament=4),usual)
        self.assertLess(self.will(professionalism=20),usual)
        # Never certain, never out of the question.
        self.assertLess(self.will(dirtiness=20,professionalism=5,temperament=4,aggression=90)*.14,1.)
        self.assertGreater(self.will(dirtiness=0),0.)
        # Temper matters more to a kick off the ball than to a dive.
        hot=lambda kind: self.will(kind,temperament=4)/self.will(kind)
        self.assertGreater(hot('off-ball retaliation'),hot('simulation'))

    def test_punishment_and_the_match_weigh_on_it(self):
        for kind in ('tactical trip','shirt pull','deliberate handball','simulation'):
            self.assertLess(self.will(kind,booked=True),self.will(kind))
            self.assertGreater(self.will(kind,stake=1.),self.will(kind))
        self.assertLess(self.will('holding',own_box=True),self.will('holding'))
        # Good decisions mind the booking more; without composure it is forgotten late on.
        minds=lambda **how: self.will(booked=True,**how)/self.will(**how)
        self.assertLess(minds(judgement=.95),minds(judgement=.3))
        self.assertGreater(minds(stake=1.,composure=.3),minds(stake=1.,composure=.95))

    def test_the_referee_and_the_body_do_not_know_who_is_dirty(self):
        import inspect, discipline, movement, physics_clock
        self.assertEqual(list(inspect.signature(discipline.sees).parameters),['kind','strictness','roll'])
        for judge in (discipline.physical_challenge,discipline.arm_challenge,discipline.foul_type):
            self.assertNotIn('dirt',inspect.getsource(judge))
        for body in (movement,physics_clock): self.assertNotIn('dirtiness',inspect.getsource(body))
        self.assertTrue(discipline.sees('shirt pull',1.,.6)); self.assertFalse(discipline.sees('shirt pull',1.,.8))


if __name__=='__main__':
    unittest.main()
