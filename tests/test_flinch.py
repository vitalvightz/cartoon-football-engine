"""Flinching from a ball at the head (docs/TESTING_STANDARD.md, instincts step 2). Software behaviour: no rating bears on it."""
import math
import unittest
from dataclasses import replace
from unittest.mock import patch
from ball import BallState
from movement import Jump, PhysicalPlayer, PlayerIntent
from physics import FLINCH_AWAY, FLINCH_LATENCY, FLINCH_SOON, advance_tick, play, plan_receiving_control, with_gait
from tests.body_helpers import ball_arriving, footballer

TICK=1/240; LIMITS=footballer(75)
AT=(50.,34.); HEAD=1.69


class FlinchTests(unittest.TestCase):
    MEETS='head'        # what a ball at 50 km/h from 10 m meets
    def stands(self,facing=0.,**more):
        return with_gait('a',PhysicalPlayer((*AT,0.,0.),facing,PlayerIntent(AT,facing,0.,0.),**more),0.)

    def meets(self,ball,player,seconds,heedless=0,change=None):
        """[(time, player, ball)] until the ball has met him or ``seconds`` have gone, and what it met."""
        rows=[]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True),patch.dict(play.heedless,a=heedless):
            players={'a':player}
            for n in range(round(seconds/TICK)):
                if change: players=change(n,players)
                ball,players,events=advance_tick(ball,players,limits=LIMITS,body_contacts=True); rows.append((ball.elapsed,players['a'],ball))
                for event in events:
                    if event['kind']=='player_contact': return rows,event
        return rows,None

    def struck(self,kmh,off=0.,way=0.,far=10.,z=HEAD):
        """A ball struck ``kmh`` from ``far`` m away, ``way`` round from the x axis, to pass ``off`` m beside his head."""
        c,s=math.cos(way),math.sin(way); start=(AT[0]+far*c,AT[1]+far*s,.3)
        return ball_arriving(start,(AT[0]-off*s,AT[1]+off*c,z),far/(kmh/3.6))

    def moved(self,rows,without):
        """When his head first goes where it would not have gone without the reflex."""
        return next((t for (t,p,_),(_,q,_) in zip(rows,without) if max(abs(a-b) for a,b in zip(p.gaze,q.gaze))>1e-9),None)

    def test_the_head_goes_a_fifth_of_a_second_after_the_strike(self):
        for kmh in (50,80,110):
            with self.subTest(kmh=kmh):
                ball=self.struck(kmh); (rows,event),(calm,_)=(self.meets(ball,self.stands(),1.2,h) for h in (0,4))
                self.assertRegex(event['zone'],self.MEETS if kmh==50 else 'head')
                self.assertAlmostEqual(self.moved(rows,calm),.2,delta=TICK+1e-9)
                # By then his face is on its way down and off the ball's line.
                self.assertGreater(rows[-1][1].gaze[1],math.radians(8)); self.assertGreater(abs(rows[-1][1].gaze[0]),math.radians(8))

    def test_a_brave_man_flinches_the_same(self):
        timid,brave=([p.gaze for _,p,_ in self.meets(self.struck(80),self.stands(bravery=b),1.)[0]] for b in (.01,.99))
        self.assertEqual(timid,brave)

    def test_nothing_that_is_no_shock_makes_him_flinch(self):
        for name,ball,facing in (('wide',self.struck(80,1.),0.),('low',self.struck(80,z=.6),0.),('behind',self.struck(80),math.pi)):
            with self.subTest(name):
                (rows,_),(calm,_)=(self.meets(ball,self.stands(facing),.8,h) for h in (0,4))
                self.assertIsNone(self.moved(rows,calm))

    def test_a_lofted_ball_is_no_shock_until_it_is_nearly_there(self):
        ball=ball_arriving((AT[0]+30.,AT[1],.11),(*AT,HEAD),2.)
        (rows,event),(calm,_)=(self.meets(ball,self.stands(),2.3,h) for h in (0,4))
        self.assertIsNotNone(event); left=rows[-1][0]-self.moved(rows,calm)
        self.assertLess(left,FLINCH_SOON+.03); self.assertGreater(left,.4)

    def test_he_turns_away_from_the_side_it_comes_from_and_not_back_across_it(self):
        for way in (-60,-25,25,60):
            with self.subTest(way=way):
                rows,_=self.meets(self.struck(70,way=math.radians(way)),self.stands(),1.)
                self.assertLess(math.copysign(1,way)*(rows[-1][1].gaze[0]-math.radians(way)),0.)
        # Whatever a hair's breadth does to its line, his head does not twitch from side to side.
        for off in (-.02,0.,.02,.3,.38,.42):
            turns=[p.gaze[2] for _,p,_ in self.meets(self.struck(60,off),self.stands(),1.)[0]]
            signs=[t>0 for t in turns if abs(t)>.5]; self.assertLessEqual(sum(a!=b for a,b in zip(signs,signs[1:])),1,off)

    def test_a_ball_he_means_to_play_is_met_as_if_nothing_scared_him(self):
        ball=BallState((51.3,34.,1.8),(-5.,0.,0.)); chest=BallState((51.3,34.,1.5),(-5.,0.,0.))
        for name,at in (('head',ball),('chest',chest)):
            with self.subTest(name):
                ends=[]
                for heedless in (0,4):
                    with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True),patch.dict(play.heedless,a=heedless):
                        ready=plan_receiving_control(at,self.stands(),'a',limits=LIMITS,time_origin=0,reaction_delay=.05)
                    self.assertIsNotNone(ready.control)
                    rows,event=self.meets(at,ready,1.,heedless); self.assertIsNotNone(event); ends.append((rows[-1][2],event['zone'],rows[-1][1].gaze))
                self.assertEqual(*ends)
        # Up in the air for it, too.
        ends=[]
        for heedless in (0,4):
            up=replace(self.stands(),jump=Jump(.5,2.8,.25,(0.,0.)))
            rows,event=self.meets(ball_arriving((62.,34.,.3),(50.1,34.,2.02),.72),up,1.2,heedless); ends.append((rows[-1][2],event and event['zone']))
        self.assertEqual(ends[0][1],'head'); self.assertEqual(*ends)


if __name__=='__main__': unittest.main()
