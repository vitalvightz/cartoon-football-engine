"""Receiving, holding and passing."""
import ball
import math
import unittest
from ball import BALL_RADIUS, BallState
from movement import PlayerIntent


class PhysicalControlTests(unittest.TestCase):
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def receive(self, speed, first_touch, delay=.15):
        """A pass to a waiting player whose foot is as far off as it usually is."""
        from movement import PhysicalPlayer
        from physics import plan_foot_control, trace_live_pass, trace_contact_response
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
        from physics import plan_receiving_control, trace_live_pass, trace_contact_response, resolve_contact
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
        from physics import advance_tick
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
        from physics import moving_retention
        self.assertTrue(moving_retention(end,players,contact,100+end.elapsed,limits=self.limits))
        self.assertEqual(players['p'].position,planned.position)
        self.assertGreater(end.elapsed,contact['time'])

    def test_a_hard_pass_off_a_poor_foot_rebounds_without_passing_through(self):
        # Whether the rebound is retained is the moving-retention model's
        # decision, not asserted here.
        from benchmarks.benchmark_batch4b_touch import penetration_probe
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
        from physics import pursue_loose_ball
        initial=ball.BallState((50,34.171,ball.BALL_RADIUS))
        players={'p':PhysicalPlayer.stationary(0,0,49/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-52/105,0)}
        state,updated,event=pursue_loose_ball(
            initial,players,{'p':(.15,(0.,)*4),'d':(.15,(0.,)*4)},limits=self.limits,
            time_origin=0,max_ticks=480)
        self.assertEqual(event['player'],'p')
        self.assertGreater(state.elapsed,.15)
        self.assertEqual(state.position,initial.position)
        self.assertLessEqual(math.dist(updated['p'].position,players['p'].position),
                             self.limits['top']*state.elapsed)
        self.assertEqual(players['p'].position,(49.,34.))
        self.assertEqual(event['action'],'ground_receive')


    def test_loose_ball_can_be_controlled_after_physical_recovery(self):
        from movement import PhysicalPlayer
        from physics import pursue_loose_ball, trace_contact_response
        initial=ball.BallState((50,34.171,ball.BALL_RADIUS))
        players={'p':PhysicalPlayer.stationary(0,0,49.7/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-52/105,0)}
        state,updated,event=pursue_loose_ball(
            initial,players,{'p':(.15,(0.,)*4),'d':(.15,(0.,)*4)},limits=self.limits,
            time_origin=0,max_ticks=480)
        end,final,terminal,_=trace_contact_response(
            state,updated,event,mass_bound='max_mass',limits=self.limits,
            max_ticks=480)
        self.assertEqual(terminal['kind'],'controlled')
        self.assertEqual(terminal['player'],'p')
        self.assertGreater(end.elapsed,state.elapsed)
        from physics import moving_retention
        self.assertTrue(moving_retention(end,final,event,end.elapsed,limits=self.limits))

    def test_moving_control_requires_sustained_reach_and_compatible_speed(self):
        from dataclasses import replace
        from movement import PhysicalPlayer
        from physics import plan_receiving_control, trace_live_pass, trace_contact_response, moving_retention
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
        from physics import body_zones, plan_receiving_control, trace_live_pass, trace_contact_response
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
        from physics import plan_receiving_control, trace_live_pass, trace_contact_response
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
        from physics import plan_receiving_control, trace_live_pass, trace_contact_response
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
        from physics import pursue_loose_ball
        initial=ball.BallState((50,34.171,ball.BALL_RADIUS),(5,0,0))
        players={'p':PhysicalPlayer.stationary(0,0,49/105,0),
                 'd':PhysicalPlayer.stationary(1,0,1-54/105,0)}
        state,updated,event=pursue_loose_ball(initial,players,{'p':(.15,(0.,)*4),'d':(.15,(0.,)*4)},
                                            limits=self.limits,time_origin=0,max_ticks=960)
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
        from physics import trace_ground_duel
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
        from physics import trace_ground_duel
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
        from physics import PhysicalFrame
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
        from physics import body_zones, trace_ground_duel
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
        from physics import plan_keeper, trace_live_pass, trace_contact_response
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
        from physics import trace_live_pass, trace_contact_response
        sweep=ball.LimbSweep('left_hand',(0,0,0),(0,0,0),.4,8,((.3,.18,0),))
        player=replace(PhysicalPlayer.stationary(0,0,10/105,0),
                       control=ball.FootControl(sweep,0,1,'hand_save'))
        initial=ball.BallState((10.31,34,.918),(-2,0,0),ticks=40)
        state,players,event=trace_live_pass(initial,{'g':player},limits=self.limits,time_origin=0)
        self.assertEqual(event['action'],'hand_save')
        end,_,terminal,_=trace_contact_response(state,players,event,mass_bound='max_mass',limits=self.limits,keeper_teams={'g':0})
        self.assertFalse(terminal and terminal.get('mode')=='held')
        self.assertGreater(end.elapsed,state.elapsed)


class StationaryRetentionTests(unittest.TestCase):
    def test_stationary_receiver_can_retain_a_slow_moving_ball_after_touch(self):
        from movement import PhysicalPlayer
        from physics import plan_receiving_control,trace_live_pass,trace_contact_response,moving_retention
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
        from physics import plan_receiving_control, trace_live_pass, trace_contact_response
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


class TeamPursuitTests(unittest.TestCase):
    def test_lane_defender_eligible_even_when_not_nearest_receiver(self):
        from physics import plan_pursuit,trace_live_pass
        from movement import PhysicalPlayer
        def at(x,y,team):
            return PhysicalPlayer.stationary(team,(y-34)/34*(1 if team==0 else -1),
                                             (x if team==0 else 105-x)/105,0.)
        players={'receiver':at(63,34,0),'lane':at(55,34.3,1),
                 'near':at(64,40,1),'far':at(92,60,1)}
        initial=ball.BallState((50.,34.171,ball.BALL_RADIUS),(8.,0.,0.))
        teams={'receiver':0,'lane':1,'near':1,'far':1}
        self.assertGreater(math.dist(players['lane'].position,players['receiver'].position),
                           math.dist(players['near'].position,players['receiver'].position))
        limits=PhysicalControlTests.limits
        planned=plan_pursuit(initial,players,{k:(.15,ball.touch_spread(90,70)) for k in players},
                             limits=limits,time_origin=0,teams=teams,receiver='receiver')
        self.assertIsNotNone(planned['lane'].pending)
        self.assertEqual(planned['near'],players['near'])
        self.assertEqual(planned['far'],players['far'])
        self.assertEqual({k:p.state for k,p in planned.items()},{k:p.state for k,p in players.items()})
        _,_,terminal=trace_live_pass(initial,planned,limits=limits,time_origin=0)
        self.assertEqual(terminal['player'],'lane')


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

    def test_strike_physical_pass_uses_physical_state_and_preserves_origin(self):
        import random
        from dataclasses import replace
        from types import SimpleNamespace
        import ball as ball_logic
        from match.build_up import BuildUp
        from match.passes import Passes

        def make_match(receiver_player, kind='short', origin=(50.,34.,0.85), defenders=None, shot_power=75, *, holder='r', opposing_touch=False):
            kicker=self.player(50,34)
            states={'k':kicker,'r':receiver_player}
            def_keys=[]
            if defenders:
                states.update(defenders)
                def_keys=list(defenders)
            dummy=SimpleNamespace()
            dummy.attacking=0; dummy.defending=1; dummy.minute=1; dummy.clock=10.0
            dummy.line=[['k','r','mate'],def_keys+['opponent']]
            dummy.attack=SimpleNamespace(defenders=def_keys,restarted_by=None)
            dummy.ball_state=ball_logic.BallState(origin,(0.,0.,0.),ticks=3,tick_fraction=.4)
            dummy.physical_states=states
            dummy.limits=dict(self.limits)
            dummy.holder='k'; dummy.next_restart=None
            dummy.shadow=SimpleNamespace(time=10.0)
            dummy.movement_positions=[{'k':('CM',0.,.5),'r':('ST',.8,.9)},{}]
            dummy.dice=SimpleNamespace(pass_physics=random.Random(1),delivery_shadow=random.Random(1))
            dummy.physical_mixed_actions=False
            dummy.physical_pass_limit=None
            dummy.eff=lambda k,a: shot_power if a=='shot_power' else 75
            dummy.role=lambda k: 'ST' if k=='r' else 'CB' if k in def_keys else 'CM'
            dummy.player=lambda k: dict(name=k)
            dummy.advance_shadow=lambda now,observe=False: None
            dummy.commit_physical_frame=lambda frame: (setattr(dummy,'holder',frame.holder),setattr(dummy,'clock',12.0))
            dummy.intervention=lambda *a,**kw: None
            dummy.physical_path=lambda *a,**kw: None
            dummy.position=lambda k,t,p: dummy.movement_positions[t][k]
            dummy.attack_width=lambda k,t: dummy.movement_positions[t][k][1]
            dummy.defensive_depth=lambda k,t: 0.2
            dummy.defensive_width=lambda k,t: 0.0
            dummy.pass_geometry=lambda rec: Passes.pass_geometry(dummy,rec)
            dummy._pass_pos=lambda k,t,p: Passes._pass_pos(dummy,k,t,p)
            dummy.short_launch=lambda *a: Passes.short_launch(dummy,*a)
            captured={}
            def fake_shadow(initial,kicker_key,team,receiver_key,authority=False,*,restart_kind=None):
                captured['initial']=initial
                captured['receiver']=receiver_key
                touches=([dict(player='opponent')] if opposing_touch else []) + ([dict(player=holder)] if holder else [])
                return SimpleNamespace(holder=holder,restart=None,ball=initial),dict(
                    terminal=None,classification=None,outcomes={'mid_mass':dict(terminal=None,touches=touches)})
            def fake_record(*args,**kwargs):
                captured['intended']=kwargs.get('intended')
                captured['record_args']=args
                captured['event']={}
                return captured['event']
            dummy.shadow_execution=fake_shadow
            dummy.record_pass=fake_record
            chain=SimpleNamespace(carrier='k',receiver='r',kind=kind,recorded_kind=kind,
                pressure=0.1,pass_origin=list(origin[:2]),depth=0.9,step=0,complete=False)
            BuildUp.strike_physical_pass(dummy,chain)
            return captured

        # Stationary receiver: ignores stale legacy coordinate at (94.5, 61.2), preserves 3D origin & resets launch ticks.
        still=self.player(62,34).target((62.,34.),0.,10.)
        still=replace(still,state=(62.,34.,0.,0.),active=still.active,pending=None)
        res_still=make_match(still,origin=(50.,34.,0.85))
        self.assertEqual(res_still['initial'].position,(50.,34.,0.85))
        self.assertEqual(res_still['initial'].ticks,0)
        self.assertEqual(res_still['initial'].tick_fraction,1.)
        self.assertLess(math.dist(res_still['intended'],still.position),1.0)

        # Record the actual direct teammate, without changing the aimed receiver
        # or treating an opponent's deflection/recovery as a clean completion.
        for holder,opposing_touch,expected_recipient,complete in (
                ('mate',False,'mate',True),('r',True,'r',False),
                ('opponent',True,'r',False),('k',False,'r',False),(None,False,'r',False)):
            with self.subTest(holder=holder,opposing_touch=opposing_touch):
                result=make_match(still,holder=holder,opposing_touch=opposing_touch)
                self.assertEqual(result['event']['recipient_id'],expected_recipient)
                self.assertEqual(result['event']['completed'],complete)
                self.assertEqual(result['record_args'][3],holder=='r')
                self.assertEqual(result['event']['intended_receiver'],'r')
                self.assertEqual(result['event']['actual_holder'],holder)
                self.assertEqual(result['event']['time_s'],10.)
                self.assertEqual(result['event']['physical_clock'],12.)

        # Moving receiver / through ball: targets ahead along reachable motion, not current position.
        runner=replace(self.player(62,34),state=(62.,34.,6.,0.)).target((90.,34.),0.,10.)
        res_move=make_match(runner,kind='through_ball',origin=(50.,34.,BALL_RADIUS))
        self.assertGreater(res_move['intended'][0],runner.position[0]+2.0)
        self.assertGreater(res_move['intended'][0],res_still['intended'][0])

        # Different physical capabilities: faster player receives a further lead target than slower player.
        slow=replace(runner,capacity={**self.limits,'top':5.5,'accel':2.5,'brake':4.0})
        fast=replace(runner,capacity={**self.limits,'top':9.5,'accel':5.5,'brake':6.5})
        res_slow=make_match(slow,kind='through_ball',origin=(50.,34.,BALL_RADIUS))
        res_fast=make_match(fast,kind='through_ball',origin=(50.,34.,BALL_RADIUS))
        self.assertGreater(res_fast['intended'][0],res_slow['intended'][0])

        # Chipped pass refines target ahead along running receiver and respects shot_power speed cap.
        far_runner=replace(self.player(80,34),state=(80.,34.,6.,0.)).target((102.,34.),0.,10.)
        res_chip=make_match(far_runner,kind='chipped',origin=(25.,34.,BALL_RADIUS),shot_power=50)
        self.assertGreater(res_chip['intended'][0],far_runner.position[0]+2.0)
        self.assertLessEqual(math.hypot(*res_chip['initial'].velocity),ball_logic.striking_speed(50)+1e-6)

    def test_pass_intelligence_uses_physical_positions_over_legacy(self):
        import ball as ball_logic
        from types import SimpleNamespace
        from match.passes import Passes
        dummy=SimpleNamespace(
            attacking=0,defending=1,
            ball_state=ball_logic.BallState((50.,34.,BALL_RADIUS)),
            line=[['k','near','far'],['d']],
            physical_states={'k':self.player(50,34),'near':self.player(58,34),'far':self.player(90,60),'d':self.player(54,34)},
            movement_positions=[{'k':('CM',0.,.48),'near':('CM',0.8,.95),'far':('ST',0.,.55)},{'d':('CB',0.,.9)}],
            phase_assignments=[{'attack':{}},{'defend':{}}],
            eff=lambda k,a:75,
            role=lambda k:'CB' if k=='d' else 'CM',
            position=lambda k,t,p:dummy.movement_positions[t][k],
        )
        dummy._pass_pos=lambda k,t,p:Passes._pass_pos(dummy,k,t,p)
        dist_near,adv_near,obs_near=Passes.pass_geometry(dummy,'near')
        dist_far,_,_=Passes.pass_geometry(dummy,'far')
        self.assertAlmostEqual(dist_near,8.0,delta=1e-6)
        self.assertAlmostEqual(adv_near,8.0,delta=1e-6)
        self.assertGreater(obs_near,0.5)
        self.assertGreater(dist_far,40.0)


class ReceptionPressureRegressionTests(unittest.TestCase):
    def test_grazing_contact_is_not_repeated_each_tick(self):
        import benchmarks.benchmark_reception as b
        p=b.player(60.,34.,1.,0.).target((63.,34.),0.,0.)
        for quality in (.5,.8,.95):
            result=b.measure(b.delivery(p,9.),{'r':p},quality)
            self.assertEqual(result['holder'],'r')
            # The turf slows the ball under the moving foot, which may brush it once more.
            self.assertLessEqual(result['contact_events'],2)

    def test_pursuit_does_not_target_receiver_body_centre(self):
        import benchmarks.benchmark_reception as b
        p=b.player(60.,34.,heading=math.pi)
        for dx,dy in ((-1,0),(0,1),(1,0)):
            d=b.player(60.+dx,34.+dy,heading=math.pi)
            result=b.measure(b.delivery(p,12.),{'r':p,'d':d},.95,pursuit=True)
            self.assertGreaterEqual(result['defender_distance'],.485)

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
        import benchmarks.benchmark_reception as b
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
        from physics import trace_live_pass
        y=34+3.66+ball.POST_RADIUS
        x=105-ball.BALL_RADIUS-.35
        _,_,event=trace_live_pass(BallState((x,y,1.),(25.,0.,0.)),{'k':self.at(x,y)},limits=self.LIMITS,time_origin=0.,passer='k',max_ticks=120,surface=self.SURFACE)
        self.assertIsNotNone(event)
        self.assertEqual(event['kind'],'player_contact')
        self.assertEqual(event['player'],'k')
