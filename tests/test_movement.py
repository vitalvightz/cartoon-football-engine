"""Running, turning, stopping and take-off."""
import ball
import math
import movement
import unittest
from ball import BallState
from movement import (
    Jump, PlayerIntent, _movement_samples, body_frame, player_arrival_time, predict_player_movement, step_facing, step_player, step_player_si,
    step_reacting_player)
from tests.body_helpers import footballer, sprint_splits
from tests.swap import swap
from unittest.mock import patch


class LuckTests(unittest.TestCase):
    def test_chance_is_the_same_in_any_language(self):
        """Software behaviour: the published SplitMix64 numbers for seed 0 (top 53 bits)."""
        import ctypes
        from native import library
        seed=ctypes.c_uint64(0); drawn=[int(library().movement_mix(ctypes.byref(seed))*2**53) for _ in range(3)]
        self.assertEqual(drawn,[z>>11 for z in (0xE220A8397B1DCDAF,0x6E789E6AA1B965F4,0x06C45D188009454F)])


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

    def test_a_standing_start_is_as_quick_whichever_way_it_goes(self):
        # Turning past the way it meant to go cost up to 1.1 s over 10 m in most directions.
        limits=dict(top=8.,accel=5.,brake=6.,turn_rate=6.,side_speed=4.,back_speed=5.6,lateral_accel=6.,falloff=2.,turn_slow=.5,brake_taper=.2)
        def takes(degrees):
            way=math.radians(degrees); target=(50+10*math.cos(way),34+10*math.sin(way))
            return player_arrival_time((50.,34.,0.,0.),0.,PlayerIntent(target,way,0.,0.),None,0.,8.,target,.3,**limits)
        ahead=takes(0)
        for degrees in range(15,181,15): self.assertLess(takes(degrees)-ahead,.1,degrees)

    def test_prediction_work_bound(self):
        # One step for each 1/240 s and no more, and nothing that would take over 10,000 of them.
        ask=((20,34,0,0),0,PlayerIntent((90,34),0,-1,0),None,0)
        times=[row[0] for row in _movement_samples(*ask,1,**self.reaction_limits)]
        self.assertEqual(len(times),1+240)
        for tick,time in enumerate(times): self.assertAlmostEqual(time,tick/240,places=12)
        predict_player_movement(*ask,10000/240,**self.reaction_limits)
        for forecast in (lambda until: predict_player_movement(*ask,until,**self.reaction_limits),
                         lambda until: player_arrival_time(*ask,until,(90,34),.3,**self.reaction_limits)):
            with self.assertRaisesRegex(ValueError,'step budget'): forecast(10001/240)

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
        goes=[(t,state) for t,state,*_ in _movement_samples(moving.state,moving.facing,moving.active,moving.pending,0,4.,**self.limits)]
        self.assertLessEqual(max(math.hypot(*state[2:]) for _,state in goes),self.limits['top']+1e-9)
        self.assertLessEqual(max(math.dist(a[2:],b[2:])/(u-t) for (t,a),(u,b) in zip(goes,goes[1:])),max(self.limits['accel'],self.limits['brake'])+1e-6)

    def test_expected_arrival_time_is_met_not_beaten(self):
        timed=self.player().target((56.,34.),0.,0.,expected_at=4.,arrival=(2.,0.))
        self.assertLess(timed.advance(0,3.9,**self.limits).position[0],56.)
        at=timed.advance(0,4.,**self.limits)
        self.assertAlmostEqual(at.position[0],56.,delta=.02)
        self.assertAlmostEqual(at.state[2],2.,delta=.05)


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
        from movement import PlayerIntent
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


class TakeoffTests(unittest.TestCase):
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def test_a_flatter_push_trades_height_for_distance(self):
        from movement import push_speed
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


class IndividualMovementLimitTests(unittest.TestCase):
    """V2 physical attribute contract: mechanisms, not outcomes."""
    # B1 and B2 of docs/TESTING_STANDARD.md, on the integrator matches use.
    def test_professional_10_m_from_a_standing_start(self):
        ten,=sprint_splits(footballer(65),.5,(10.,))
        self.assertTrue(1.67<=ten<=1.78,ten)

    @unittest.expectedFailure   # about 2.92 s, fast side: see "Open failures"
    def test_professional_20_m_from_a_standing_start(self):
        twenty,=sprint_splits(footballer(65),.5,(20.,))
        self.assertTrue(2.93<=twenty<=3.06,twenty)

    @unittest.expectedFailure   # about 1.11 s: see "Open failures" in the standard
    def test_professional_first_5_m_from_a_standing_start(self):
        five,=sprint_splits(footballer(65),.3,(5.,))
        self.assertTrue(.98<=five<=1.06,five)

    def test_acceleration_falls_off_towards_individual_top_speed(self):
        import movement
        top=footballer(75)['top']
        fast=movement.step_player_si(0,34,.9*top,0,100,34,top,6.,4.,.1,falloff=2.)
        slow=movement.step_player_si(0,34,.1*top,0,100,34,top,6.,4.,.1,falloff=2.)
        self.assertLess(fast[2]-.9*top,slow[2]-.1*top)
        self.assertLessEqual(fast[2],top)

    def test_turning_slows_with_speed_and_balance_reduces_the_penalty(self):
        import movement
        intent=movement.PlayerIntent((50.,34.),math.pi/2,0.,0.)
        def turned(speed,balance):
            limits=footballer(75); limits['turn_slow']=1.9-.5*balance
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
