import unittest
from ball import BallState, BALL_RADIUS, PHYSICS_DT, swept_ground, swept_contact, goal_crossing, step_ball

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

    def test_sweeps(self):
        for speed in (5,20,30,35):
            d=speed*PHYSICS_DT
            self.assertAlmostEqual(swept_ground((0,0,BALL_RADIUS+d/2),(0,0,BALL_RADIUS-d/2)),.5)
            self.assertTrue(goal_crossing((105+BALL_RADIUS-d/2,34,1),(105+BALL_RADIUS+d/2,34,1),0))
            self.assertFalse(goal_crossing((105-d/2,34,1),(105,34,1),0))
            self.assertAlmostEqual(swept_contact((-BALL_RADIUS-d/2,0,0),(-BALL_RADIUS+d/2,0,0),(0,0,0),BALL_RADIUS),.5)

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

    def test_shadow_and_determinism(self):
        initial=BallState((0,34,1),(20,0,8),(0,-40,10))
        a=b=initial
        p,v=initial.position,initial.velocity
        for tick in range(480):
            a=a.step()
            b=b.step()
            p,v=step_ball(p,v,initial.spin,PHYSICS_DT,tick*PHYSICS_DT)
            self.assertEqual(a,b)
            self.assertEqual((a.position,a.velocity),(p,v))

if __name__=='__main__':
    unittest.main()
