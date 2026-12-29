"""Hands up from a ball at the head (docs/TESTING_STANDARD.md, instincts step 3). No rating bears on it."""
import math
import unittest
from dataclasses import replace
from unittest.mock import patch
from ball import BALL_RADIUS, thick
from movement import PhysicalPlayer, PlayerIntent, Reach
from body.limbs import arm_joints
from physics import advance_tick, body_zones, with_gait
from physics.contacts import meeting
from tests import test_flinch
from tests.body_helpers import ball_arriving
from tests.test_flinch import AT, HEAD, LIMITS, TICK

REACTION=.28; SIDES=('left','right')
sub=lambda a,b: tuple(x-y for x,y in zip(a,b))
dot=lambda a,b: sum(x*y for x,y in zip(a,b))


class GuardTests(test_flinch.FlinchTests):
    """All of step 2 again with the hands on (I8 among it), then the hands."""
    MEETS='hand|arm'
    def setUp(self):
        on=patch('physics.settings.GUARD_FACE',True); on.start(); self.addCleanup(on.stop)

    def stands(self,facing=0.,**more): return super().stands(facing,**{'reaction':REACTION,**more})

    def body(self,row):
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True): return body_zones('a',row[1],row[0])

    def palm(self,row,side): return next(z.centre for z in self.body(row) if z.zone==side+'_hand')

    def off_line(self,row,side):
        """How far (m) a palm is from the ball's line to the head's middle; infinite once the ball is past it."""
        head=next(z.centre for z in self.body(row) if z.zone=='head'); ball=row[2].position
        way=sub(head,ball); to=sub(self.palm(row,side),ball); f=dot(to,way)/dot(way,way)
        return math.dist(to,[f*w for w in way]) if 0<=f<=1 else math.inf

    def risen(self,rows,calm):
        """The first row at which a hand is not where it would have been, and how far (m) each palm has gone from there by the end."""
        n=next((n for n,(a,b) in enumerate(zip(rows,calm)) if any(a[1].hands)),None)
        return n,[math.dist(self.palm(rows[-1],s),self.palm(calm[len(rows)-1],s)) for s in SIDES]

    def both(self,ball,seconds,**more):
        rows,event=self.meets(ball,self.stands(**more),seconds)
        with patch('physics.settings.GUARD_FACE',False): calm,_=self.meets(ball,self.stands(**more),seconds)
        return rows,calm,event

    def test_hands_are_there_half_a_second_after_the_strike(self):       # I9
        rows,_=self.meets(self.struck(70,far=16.5),self.stands(),.9)
        there=next((row[0] for row in rows if min(self.off_line(row,s) for s in SIDES)<=BALL_RADIUS),None)
        self.assertIsNotNone(there); self.assertGreaterEqual(there,.41); self.assertLessEqual(there,.59)

    def test_there_in_time_for_a_slower_ball_and_not_for_a_fast_one(self):       # I10
        self.assertRegex(self.meets(self.struck(50),self.stands(),1.2)[1]['zone'],'hand|arm')
        self.assertEqual(self.meets(self.struck(110),self.stands(),1.2)[1]['zone'],'head')

    def test_hands_rise_as_fast_as_peoples(self):       # I14
        rows,calm,_=self.both(self.struck(76,far=16.5),.8); n,_=self.risen(rows,calm)
        def passed(row): return any(wrist[2]>shoulder[2] for shoulder,_,wrist in (arm_joints(self.body(row),s) for s in SIDES))
        took=next(row[0] for row in rows if passed(row))-rows[n][0]
        self.assertGreaterEqual(took,.105); self.assertLessEqual(took,.208)

    def test_worse_danger_moves_them_further_but_no_sooner(self):       # I15
        starts,gone=[],[]
        for kmh in (20,35,50,90):
            rows,calm,_=self.both(self.struck(kmh,far=.8*kmh/3.6),.72); n,far=self.risen(rows,calm); starts.append(n); gone.append(max(far))
        self.assertEqual(len(set(starts)),1,starts); self.assertLess(gone[0]+.05,gone[1]); self.assertLess(gone[1]+.05,gone[2]); self.assertAlmostEqual(gone[2],gone[3],delta=.03)

    def test_they_go_where_it_comes_from(self):       # I16
        for way,near in ((60,'left'),(-60,'right')):
            with self.subTest(way=way):
                rows,_=self.meets(self.struck(60,way=math.radians(way),far=13.),self.stands(),.74)
                other=SIDES[near=='left']; self.assertLess(self.off_line(rows[-1],near),self.off_line(rows[-1],other))
        high=[]
        for ball in (self.struck(50,far=11.),ball_arriving((AT[0]+3.,AT[1],7.5),(*AT,HEAD),.62)):
            rows,_=self.meets(ball,self.stands(),.58); high.append(max(self.palm(rows[-1],s)[2] for s in SIDES))
        self.assertGreater(high[1],high[0]+.05)

    def test_a_hand_on_a_rival_stays_there(self):       # I17
        rival=with_gait('b',PhysicalPlayer((AT[0],AT[1]-.55,0.,0.),0.,PlayerIntent((AT[0],AT[1]-.55),0.,0.,0.),reaction=9.),0.)
        players={'a':self.stands(arms=(None,Reach('b',.2,0.))),'b':rival}; ball=self.struck(70,far=16.5,way=.3)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for _ in range(round(.72/TICK)): ball,players,_=advance_tick(ball,players,limits=LIMITS,body_contacts=True)
        left,right=players['a'].hands; self.assertEqual(right.player,'b'); self.assertEqual(left.player,'a')

    def test_switched_off_nothing_changes(self):       # I18
        with patch('physics.settings.GUARD_FACE',False):
            off,_=self.meets(self.struck(60),self.stands(),1.); none,_=self.meets(self.struck(60),self.stands(),1.,8)
        self.assertEqual([p for _,p,_ in off],[p for _,p,_ in none]); self.assertFalse(any(any(p.hands) for _,p,_ in off))

    def test_he_does_not_hit_himself_and_courage_changes_nothing(self):       # I19
        for ball in (self.struck(70,far=16.5),self.struck(60,.3),self.struck(60,way=1.),self.struck(60,-.35)):
            rows,_=self.meets(ball,self.stands(),1.3)
            for row in rows[::6]:
                parts={z.zone:z for z in self.body(row)}
                for side in SIDES:
                    deep=max((thick(parts['head'],s)+thick(parts[side+'_hand'],t)-far for s,t,_,far,_ in meeting(parts['head'],parts[side+'_hand'],1.)),default=0.)
                    self.assertLessEqual(deep,.01)
        timid,brave=([p.hands for _,p,_ in self.meets(self.struck(60),self.stands(bravery=b),1.)[0]] for b in (.01,.99)); self.assertEqual(timid,brave)

    def test_time_to_think_keeps_them_down(self):       # I20
        rows,calm,_=self.both(self.struck(70,far=25.),1.4); self.assertIsNone(self.risen(rows,calm)[0])
        # The same ball going wide until 12 m away.
        wide=self.struck(70,3.,far=25.); rows=[]; players={'a':self.stands()}; ball=wide; turned=False
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for _ in range(330):
                if not turned and ball.position[0]-AT[0]<12.:
                    new=ball_arriving(ball.position,(*AT,HEAD),12./(70/3.6)); ball=replace(ball,velocity=new.velocity); turned=True
                ball,players,events=advance_tick(ball,players,limits=LIMITS,body_contacts=True); rows.append(players['a'])
                if any(e['kind']=='player_contact' for e in events): break
        self.assertTrue(any(any(p.hands) for p in rows))


if __name__=='__main__': unittest.main()
