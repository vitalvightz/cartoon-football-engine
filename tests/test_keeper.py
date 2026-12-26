"""Goalkeeper dives."""
import ball
import math
import unittest
from tests.body_helpers import ball_arriving, footballer, keeper_abilities


def launch(rating,height,after):
    """(sideways, up) m/s of a keeper's whole body as he leaves the ground, in the set-up of
    Ibrahim 2019: ball 0.7 m inside the post and 1 m off the line, reached ``after`` s from
    the signal. Sideways counts the step before the push, as the study's momentum does."""
    from movement import PhysicalPlayer
    from physics import plan_keeper
    initial=ball_arriving((12.,34.,.3),(1.,34+7.32/2-.7,height),after)
    limits=footballer(rating)
    keeper=plan_keeper(initial,PhysicalPlayer.stationary(0,0,1/105,0.,1.86),'g',0,limits=limits,time_origin=0.,**keeper_abilities(rating))
    dive=keeper.dive or keeper.jump       # (one well on his way may jump for a high ball)
    before=keeper.advance(0,dive.launched_at,**limits).state[2:]
    return math.hypot(*(v+p for v,p in zip(before,dive.push))),dive.speed


class ProfessionalDiveTests(unittest.TestCase):
    """B7 of docs/TESTING_STANDARD.md: professional keepers diving for a ball 1.9 m high."""
    @classmethod
    def setUpClass(cls):
        cls.sideways,cls.up=launch(65,1.9,1.285)

    def test_sideways_speed_at_take_off(self):
        self.assertTrue(3.2<=self.sideways<=4.2,self.sideways)

    @unittest.expectedFailure   # about 2.6 m/s, too high: see "Open failures" in the standard
    def test_upward_speed_at_take_off(self):
        self.assertTrue(1.3<=self.up<=2.2,self.up)


class LowBallDiveTests(unittest.TestCase):
    """B8 of docs/TESTING_STANDARD.md: the same keepers diving for a ball .3 m high."""
    @classmethod
    def setUpClass(cls):
        cls.sideways,cls.up=launch(65,.3,1.228)

    @unittest.expectedFailure   # about 5.1 m/s, too fast across: see "Open failures"
    def test_sideways_speed_at_take_off(self):
        self.assertTrue(3.9<=self.sideways<=4.6,self.sideways)

    @unittest.expectedFailure   # about 2.0 m/s where professionals barely rise: see "Open failures"
    def test_upward_speed_at_take_off(self):
        self.assertTrue(0<=self.up<=.5,self.up)


class KeeperDiveTests(unittest.TestCase):
    limits=dict(top=8,accel=4,brake=6,turn_rate=None,side_speed=4,back_speed=3)

    def planned(self,speed=8):
        from movement import PhysicalPlayer
        from physics import plan_keeper
        p=PhysicalPlayer.stationary(0,0,2/105,0)
        initial=ball.BallState((9,36,1.4),(-speed,0,.3))
        return initial,plan_keeper(initial,p,'g',0,limits=self.limits,time_origin=0,delay=.12,quality=1,dive_speed=3.2)

    def test_lateral_dive_has_real_push_flight_and_landing(self):
        from physics import body_zones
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
        from physics import trace_live_pass
        initial,player=self.planned()
        _,_,contact=trace_live_pass(initial,{'g':player},limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(contact['action'],'hand_save')
        self.assertGreater(contact['time'],player.dive.launched_at)
        self.assertLess(contact['time'],player.dive.landing_at)
        fast,player=self.planned(16)
        _,_,contact=trace_live_pass(fast,{'g':player},limits=self.limits,time_origin=0,max_ticks=480)
        self.assertEqual(contact['kind'],'goal')
