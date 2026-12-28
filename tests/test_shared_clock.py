"""Ball and players on one clock."""
import ball
import math
import unittest


class MatchHalfTimingTests(unittest.TestCase):
    def test_overlapping_losses_count_once_and_keep_fractional_time(self):
        from match.state import HalfTiming
        half=HalfTiming(0.)
        half.record_loss(40.,70.25,'injury')
        half.record_loss(50.,90.,'substitution')
        half.record_loss(100.,105.5,'discipline')
        half.record_loss(50.,90.,'substitution duplicate')
        self.assertEqual(half.lost_between(0.,2700.),55.5)
        self.assertEqual(half.deadline(2700.),2755.5)
        self.assertFalse(half.finished(2755.49))
        self.assertTrue(half.finished(2755.5))

    def test_announced_minimum_and_losses_during_added_time(self):
        from match.state import HalfTiming
        half=HalfTiming(0.)
        half.record_loss(10.,100.,'injury')
        half.announce(120.)
        self.assertEqual(half.deadline(2700.),2820.)
        half.record_loss(2690.,2720.,'delayed restart')
        half.record_loss(2715.,2730.,'substitution')
        self.assertEqual(half.deadline(2710.),2830.) # only elapsed added time
        self.assertEqual(half.deadline(2730.),2850.)
        self.assertFalse(half.finished(2849.99))
        self.assertTrue(half.finished(2850.))
        with self.assertRaises(ValueError): half.announce(119.)
        half.announce(125.)
        self.assertEqual(half.deadline(2850.),2855.)


    def test_keeper_hold_and_deliberate_restart_countdown_thresholds(self):
        from match.state import keeper_time_expired, restart_countdown_expired
        self.assertFalse(keeper_time_expired(42.,50.))
        self.assertTrue(keeper_time_expired(42.,50.+1/240))
        self.assertFalse(restart_countdown_expired(120.,124.99))
        self.assertTrue(restart_countdown_expired(120.,125.))
        self.assertFalse(restart_countdown_expired(120.,125.,taking=True))

    def test_half_independence_and_extension_for_penalty(self):
        from match.state import HalfTiming
        first=HalfTiming(0.)
        first.record_loss(2600.,2630.,'injury')
        self.assertTrue(first.finished(2730.))
        self.assertFalse(first.finished(2730.,penalty_pending=True))
        self.assertTrue(first.finished(2732.,penalty_pending=False))
        second=HalfTiming(2732.+900.)
        self.assertFalse(second.finished(second.regulation_end-0.1))
        self.assertTrue(second.finished(second.regulation_end))
        self.assertEqual(second.deadline(second.regulation_end),second.regulation_end)
        with self.assertRaises(ValueError): second.record_loss(2600.,2630.,'previous half')
        with self.assertRaises(ValueError): second.record_loss(4000.,3999.,'backwards')


class SharedClockTests(unittest.TestCase):
    def test_shared_clock_matches_independent_prediction(self):
        from physics import advance_tick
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
        from physics import advance_tick
        from movement import PhysicalPlayer
        limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)
        initial=ball.BallState((49.68,34,1.17),(37.5,0,0))
        player=PhysicalPlayer.stationary(0,0,50/105,120)
        state,players,events=advance_tick(initial,{'p':player},limits=limits,body_contacts=True,time_origin=120)
        self.assertEqual(events[-1]['kind'],'player_contact')
        self.assertEqual(players['p'],player.advance(120,120+state.elapsed,**limits))

    def test_shared_clock_stops_at_fractional_boundary(self):
        from physics import advance_tick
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
        from physics import trace_live_pass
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
        from physics import trace_contact_response, trace_live_pass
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
        from physics import trace_contact_response, trace_live_pass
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
        from physics import trace_contact_response, trace_live_pass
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
        from physics import advance_tick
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
        from physics import plan_pursuit, trace_live_pass
        initial=ball.BallState((49,34,2.4),(2,0,2))
        original={'p':PhysicalPlayer.stationary(0,0,50/105,0)}
        planned=plan_pursuit(initial,original,{'p':(.05,(0.,)*4)},limits=self.limits,
                             time_origin=0,max_ticks=480,jump_speeds={'p':3.4})
        jump=planned['p'].jump
        self.assertIsNotNone(jump)
        self.assertGreaterEqual(jump.launched_at,.05)
        self.assertLessEqual(jump.speed,3.4)
        self.assertIsNone(original['p'].jump)
        end,players,event=trace_live_pass(initial,planned,limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(event['zone'],'head')
        self.assertEqual(event['action'],'header')
        self.assertGreater(jump.sample(end.elapsed)[0],0)
        self.assertGreater(end.position[2],2)

    def test_pursuit_observer_sees_each_forecast_and_the_live_chase(self):
        from unittest.mock import patch
        from movement import PhysicalPlayer
        from physics import plan_pursuit, pursue_loose_ball, settings, trace_live_pass, watching
        initial=ball.BallState((50,34.171,ball.BALL_RADIUS))
        players={'p':PhysicalPlayer.stationary(0,0,49/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-52/105,0)}
        candidates={key:(.15,(0.,)*4) for key in players}
        timing=dict(limits=self.limits,time_origin=0,max_ticks=480)
        for connected in (False,True):
            with self.subTest(connected=connected), patch.object(settings,'CONNECTED_LEG_GEOMETRY',connected):
                planned=plan_pursuit(initial,players,candidates,**timing)
                expected=trace_live_pass(initial,planned,stop_at_rest=False,**timing)
                groups=set()
                with watching(lambda _,before,__,after,events,origin: groups.add(tuple(after))):
                    actual=pursue_loose_ball(initial,players,candidates,**timing)
                self.assertEqual(actual,expected)
                self.assertEqual(groups,{('p',),('d',),('p','d')})

    def test_cross_can_hit_moving_defender_before_intended_receiver(self):
        import random
        from movement import PhysicalPlayer
        from physics import trace_live_pass
        initial,_=ball.launch_delivery((45,34.171),(55,34.171),'ground_cross',1,0,random.Random(0),0)
        players={'a':PhysicalPlayer.stationary(0,0,55/105,0).target((52,34),math.pi,0,.1),
                 'd':PhysicalPlayer.stationary(1,0,1-50/105,0).target((50,34.2),math.pi,0,.1)}
        end,updated,event=trace_live_pass(initial,players,limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(event['player'],'d')
        self.assertGreater(end.elapsed,.1)
        self.assertNotEqual(updated['a'].position,players['a'].position)
        self.assertNotEqual(updated['d'].position,players['d'].position)

    def test_clearance_keeps_simulating_after_landing(self):
        from physics import trace_live_pass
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
        from physics import trace_live_pass
        initial=ball.BallState((101,34,1.17),(25,0,0))
        end,_,event=trace_live_pass(initial,{},limits=self.limits,time_origin=0)
        self.assertEqual(event['kind'],'goal')
        keeper=PhysicalPlayer.stationary(1,0,1-103/105,0)
        state,_,contact=trace_live_pass(initial,{'keeper':keeper},limits=self.limits,time_origin=0)
        self.assertEqual(contact['player'],'keeper')
        self.assertLess(state.elapsed,end.elapsed)
        self.assertEqual(contact['kind'],'player_contact')
