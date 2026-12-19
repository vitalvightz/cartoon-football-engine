import unittest
from ball import contact_impulse, BALL_MASS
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
