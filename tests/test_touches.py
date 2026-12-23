"""Touches and sole control while carrying."""
import ball
import unittest


class TouchMechanicsTests(unittest.TestCase):
    """Batch 4B touch mechanics: exclusion, revalidation, strength, control."""
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def runner(self,speed):
        from dataclasses import replace
        from movement import PhysicalPlayer
        p=PhysicalPlayer.stationary(0,0,50/105,0)
        return replace(p,state=(50.,34.,speed,0.))

    def foot_ball(self,player,ball_velocity=(0.,0.,0.),overlap=.005):
        from physics import body_zones
        foot=max((z for z in body_zones('a',player,0.) if z.zone=='left_foot'),key=lambda z:z.centre[0])
        x=foot.centre[0]+ball.BALL_RADIUS+foot.radius-overlap
        return ball.BallState((x,foot.centre[1],ball.BALL_RADIUS),ball_velocity)

    def test_closing_limb_after_resolved_contact_is_released_not_passed_through(self):
        from physics import overlapping, still_struck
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
        from physics import still_struck, RELEASE_TOLERANCE
        slow=self.runner(.5*RELEASE_TOLERANCE/ball.PHYSICS_DT); foot=('a','left_foot')
        self.assertEqual(still_struck(self.foot_ball(slow),{'a':slow},{foot:None},0.,self.limits),{foot:None})

    def test_one_deliberate_impulse_per_limb_command(self):
        from dataclasses import replace
        from physics import consume_deliberate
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
        from physics import touch_closing_speed
        mass,restitution=3.,ball.player_contact_restitution(dict(action='dribble_touch'))
        for incoming,desired in ((0.,1.5),(1.,3.),(4.,6.)):
            closing=touch_closing_speed(incoming,desired,mass,restitution)
            out,_=ball.contact_impulse((incoming,0.,0.),(0.,0.,0.),(1.,0.,0.),
                                       (incoming+closing,0.,0.),restitution=restitution,body_mass=mass)
            self.assertAlmostEqual(out[0],desired,places=9)

    def test_ball_faster_than_the_run_is_braked_from_in_front_never_pushed(self):
        from movement import PlayerIntent
        from dataclasses import replace
        from physics import plan_carry_touch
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
        from physics import trace_ground_duel
        stale=ball.FootControl(ball.LimbSweep('right_foot',(0,0,0),(0,0,0),.2,8),.3,.9,'dribble_touch')
        carrier=replace(self.runner(0.),active=PlayerIntent((56.,34.),0.,0.,0.),control=stale)
        defender=PhysicalPlayer.stationary(1,0,1-80/105,0)
        _,updated,trace=trace_ground_duel(self.foot_ball(carrier,overlap=-.008),{'a':carrier,'d':defender},'a','d',
            target=(56.,34.),technique='contain',quality={'a':.9,'d':.9},delays={'a':.2,'d':.2},
            limits=self.limits,max_ticks=60,controlled_start=True)
        self.assertTrue(trace['contacts'])
        self.assertIsNot(updated['a'].control,stale)

    def carry(self,speed,angle_deg,skill):
        import benchmarks.benchmark_batch4b_validation as v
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
        import benchmarks.benchmark_batch4b_validation as v
        from benchmarks.benchmark_batch4b_touch import penetration_probe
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
        import benchmarks.benchmark_batch4b_validation as v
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
        import benchmarks.benchmark_batch4b_validation as v
        from benchmarks.benchmark_batch4b_touch import penetration_probe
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
        import benchmarks.benchmark_batch4b_validation as v
        from benchmarks.benchmark_batch4b_touch import penetration_probe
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
        from physics import Possession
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
        from physics import Possession, retains_reach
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
        from physics import Possession
        players,near,_,touch=self.possession_fixture()
        possession=Possession('a')
        possession.contact(dict(touch,action=None),False)
        self.assertEqual(possession.update(near(1),players,0.,self.limits),'a')
        possession.contact(dict(touch,player='b',action=None),False)
        self.assertIsNone(possession.owner)
        regained=Possession('a')
        regained.contact(dict(touch,player='b'),True)
        self.assertIsNone(regained.owner)


class SoleControlTests(unittest.TestCase):
    def run_case(self,*args,**kwargs):
        import benchmarks.benchmark_batch4b_sole as sole
        from benchmarks.benchmark_batch4b_touch import penetration_probe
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
                from physics import SOLE_OVERLAP
                self.assertLessEqual(probe.max_depth,SOLE_OVERLAP+.001)
                residuals.append(row['error'])
        # Not instant stopping: what is left grows with the speed taken off.
        self.assertEqual(residuals,sorted(residuals))
        self.assertGreater(residuals[-1],residuals[0])

    def test_settling_a_resting_ball_is_a_deliberate_contact_not_proximity(self):
        row,_=self.run_case((50.45,34.1),(0.,0.),(0.,0.))
        self.assertEqual(row['contact']['action'],'sole_control')
        self.assertTrue(row['controlled'])
        from physics import Possession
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
        import benchmarks.benchmark_batch4b_sole as sole, physics as pc
        from movement import PhysicalPlayer, PlayerIntent
        flying=ball.BallState((50.45,34.1,1.0),(0.,0.,0.))
        player=PhysicalPlayer((50.,34.,0.,0.),0.,PlayerIntent((50.,34.),0.,0.,0.))
        planned,placement=pc.plan_sole_touch(flying,player,'p',(0.,0.),quality=.8,delay=.15,limits=sole.LIMITS,time_origin=0.,
                                             surface=sole.SURFACE,duration=.5,swing_limit=5.)
        self.assertIsNone(planned.control); self.assertIsNone(placement)
        row,_=self.run_case((51.8,34.1),(-3.,0.),(0.,0.),delay=.3)
        self.assertFalse(row['planned'])
