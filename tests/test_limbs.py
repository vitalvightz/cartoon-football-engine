"""Flinching from a rival's arm, head or boot (docs/TESTING_STANDARD.md, instincts step 4). Software behaviour: no rating bears on it."""
import math
import unittest
from dataclasses import replace
from unittest.mock import patch
from ball import BALL_RADIUS, BallState, BodyControl, FootControl, LimbSweep
from movement import Jump, PhysicalPlayer, PlayerIntent, Reach
from physics import advance_tick, body_zones, play, with_gait
from tests.body_helpers import ball_arriving, footballer

TICK=1/240; LIMITS=footballer(75); AT=(50.,34.); HEAD=1.69; START=.3
FAR=BallState((80.,60.,BALL_RADIUS))
UP=(.5,-.25,.85)        # from where his right hand hangs to a head .6 m in front of him (ahead, right, up)


def man(key,at,facing=0.,speed=0.,**more):
    c,s=math.cos(facing),math.sin(facing); to=(at[0]+30*c,at[1]+30*s) if speed else at
    return with_gait(key,PhysicalPlayer((*at,speed*c,speed*s),facing,PlayerIntent(to,facing,0.,0.),**{'reaction':.28,**more}),0.)


def beside(way,far=.6,speed=0.,**more):
    """A rival ``way`` round to his left who faces him."""
    return man('b',(AT[0]+far*math.cos(way),AT[1]+far*math.sin(way)),way+math.pi,speed,**more)


def swing(to,takes,key='b',at=START):
    """That player's right hand goes ``to`` there in ``takes`` s, and back."""
    still=(0,0,0); path=tuple(tuple(v*math.sin(math.pi*k/20)**2 for v in to) for k in range(1,20))
    act=FootControl(LimbSweep('right_hand',still,still,2*takes,60.,path),at,1.,'hand_save')
    return lambda n,players: {**players,key:replace(players[key],control=act)} if n==round(at/TICK) else players


class LimbTests(unittest.TestCase):
    def runs(self,players,seconds,heed=0,change=None,ball=FAR,limbs=True,guard=False):
        """[(time, players, ball)]; ``heed`` is his own, and nothing scares his rival."""
        rows=[]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True),patch('physics.settings.MIND_LIMBS',limbs),patch('physics.settings.GUARD_FACE',guard),patch.dict(play.heedless,a=heed,b=4):
            for n in range(round(seconds/TICK)):
                if change: players=change(n,players)
                ball,players,_=advance_tick(ball,players,limits=LIMITS,body_contacts=True); rows.append((ball.elapsed,players,ball))
        return rows

    def flinch(self,players,seconds=1.2,key='a',**more):
        """When his head first goes where it would not have gone without the reflex."""
        with_,without=(self.runs(players,seconds,h,**more) for h in (0,16))
        return next((t for (t,p,_),(_,q,_) in zip(with_,without) if max(abs(a-b) for a,b in zip(p[key].gaze,q[key].gaze))>1e-9),None)

    def nearest(self,rows):
        """When a hand of the rival's is nearest his head."""
        def far(row):
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True): a,b=(body_zones(k,row[1][k],row[0]) for k in 'ab')
            head=next(z.centre for z in a if z.zone=='head'); return min(math.dist(head,z.centre) for z in b if z.zone=='right_hand')
        return min(rows,key=far)[0]

    def test_only_an_arm_he_can_see_scares_him(self):       # I11
        for way,takes,seen in ((50,.25,True),(-50,.35,True),(180,.25,False),(180,.35,False)):      # (from his right .25 s is 12 ms too quick)
            with self.subTest(way=way,takes=takes): self.assertEqual(self.flinch({'a':man('a',AT),'b':beside(math.radians(way))},change=swing(UP,takes)) is not None,seen)

    def test_no_sooner_than_he_can(self):       # I21
        two={'a':man('a',AT),'b':beside(math.radians(50))}
        self.assertGreaterEqual(self.flinch(two,change=swing(UP,.25)),START+.2)
        landed=self.nearest(self.runs(two,.7,change=swing(UP,.12))); moved=self.flinch(two,change=swing(UP,.12))
        self.assertTrue(moved is None or moved>landed,(moved,landed))

    def header(self):
        """A standing man who nods at a ball that gets to his forehead .35 s after he starts."""
        return ball_arriving((AT[0]+4.,AT[1],1.5),(AT[0]+.1,AT[1],1.75),START+.35),replace(man('a',AT),control=BodyControl('head',START,.5,1.,(.25,0.)))

    def test_going_for_a_ball_does_not_blind_him_to_an_elbow(self):     # I22
        up=man('a',AT); jumps=replace(up,jump=Jump(START+.3,2.8,.25,(0.,0.))); high=ball_arriving((62.,34.,.3),(50.1,34.,2.02),START+.52)
        self.assertIsNotNone(self.flinch({'a':jumps,'b':beside(math.radians(50))},change=swing(UP,.25),ball=high))
        ball,ready=self.header()
        self.assertIsNotNone(self.flinch({'a':ready,'b':beside(math.radians(50))},change=swing(UP,.25),ball=ball))
        for name,player,comes in (('jump',jumps,high),('planned',ready,ball)):
            with self.subTest(name): self.assertEqual(*(self.runs({'a':player},1.2,h,ball=comes)[-1][2] for h in (0,16)))

    def test_what_is_no_blow_scares_nobody(self):       # I23
        x,y=AT; stands=man('a',AT); slow=swing((.5,-.25,.85),2.)
        leaning=lambda key,side: (Reach(key,.5,0.),None) if side else (None,Reach(key,.5,0.))
        for name,players,change in (
                ('runs past',{'a':stands,'b':man('b',(x+5.,y+1.),math.pi,5.)},None),
                ('side by side',{'a':man('a',AT,0.,3.),'b':man('b',(x,y+.8),0.,3.)},None),
                ('leaning',{'a':man('a',AT,arms=leaning('b',True)),'b':man('b',(x,y+.6),0.,arms=leaning('a',False))},None),
                ('a slow hand',{'a':stands,'b':beside(math.radians(50))},slow),
                ('the other way',{'a':stands,'b':beside(math.radians(50))},swing((-.3,.4,.5),.25))):
            with self.subTest(name):
                for key in 'ab'[:1+(name in ('side by side','leaning'))]: self.assertIsNone(self.flinch(players,1.6,key,change=change))

    def test_two_going_up_for_a_header_do_as_before(self):      # I24
        x,y=AT
        for speed,late in ((0.,0.),(3.,.05)):
            with self.subTest(speed=speed):
                def jump(n,players):
                    for key,at in (('a',.4),('b',.4+late)):
                        if n==round(at/TICK): players={**players,key:replace(players[key],jump=Jump(n*TICK+.5,2.8,.25,(0.,0.)))}
                    return players
                rows=[]
                with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                    for on in (True,False):
                        with patch('physics.settings.MIND_LIMBS',on):
                            players={'a':man('a',AT,0.,speed),'b':man('b',(x,y+.62),0.,speed)}; ball=FAR
                            for n in range(480): ball,players,_=advance_tick(ball,jump(n,players),limits=LIMITS,body_contacts=True); rows.append([replace(p,alarmed=None,swung=None) for p in players.values()])
                self.assertEqual(rows[:480],rows[480:])

    def test_seeing_a_man_coming_all_the_way_does_not_switch_it_off(self):      # I25
        two={'a':man('a',AT),'b':beside(math.radians(50),3.2,3.9)}; rows=self.runs(two,1.,guard=True)
        met=next(t for t,p,_ in rows if p['a'].hurt); moved=self.flinch(two,1.); self.assertIsNotNone(moved); self.assertLess(moved,met)
        self.assertLess(next(t for t,p,_ in rows if any(h and h.player=='a' for h in p['a'].hands)),met)

    def test_a_man_down_guards_his_head_from_the_boots(self):      # I26
        import sys; from pathlib import Path; sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'tools'/'viz')]
        import scenes
        rows=[]
        for on in (True,False):
            with patch('physics.settings.MIND_LIMBS',on),patch('physics.settings.GUARD_FACE',on): rows.append(scenes.SCN['av_stand'][3]())
        on,off=rows; first=next(n for n,r in enumerate(on) if r[1]['a'].dive and r[1]['a'].swung)
        self.assertGreaterEqual(max(t-p['a'].alarmed for t,p,*_ in on if p['a'].dive and p['a'].alarmed is not None),.2)
        def parts(row):
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True): z=body_zones('a',row[1]['a'],row[0])
            return {k:next(q.centre for q in z if q.zone==k) for k in ('head','left_hand','right_hand')}
        on,off=([parts(r) for r in v[first:]] for v in (on,off)); far=lambda p,k: math.dist(p[k],p['head'])
        self.assertGreater(max(far(b,'left_hand')-far(a,'left_hand') for a,b in zip(on,off)),.05)
        self.assertGreater(max(math.dist(a['head'],b['head']) for a,b in zip(on,off)),.03)
        self.assertLess(max(math.dist(a['right_hand'],b['right_hand']) for a,b in zip(on,off)),.01)
        for k in ('head','left_hand'): self.assertLess(max(math.dist(q[k],p[k])-math.dist(d[k],c[k]) for p,q,c,d in zip(on,on[1:],off,off[1:])),.01)

    def test_courage_changes_nothing_and_a_busy_hand_stays(self):       # I27
        one,two=([p['a'].gaze for _,p,_ in self.runs({'a':man('a',AT,bravery=b),'b':beside(math.radians(50))},1.,change=swing(UP,.25))] for b in (.01,.99))
        self.assertEqual(one,two)
        x,y=AT; held=man('a',AT,arms=(None,Reach('c',.2,0.))); rows=[]; players={'a':held,'b':beside(math.radians(50)),'c':man('c',(x,y-.55))}
        rows=self.runs(players,.95,change=swing(UP,.5),guard=True); left,right=rows[-1][1]['a'].hands
        self.assertEqual(right.player,'c'); self.assertTrue(any(p['a'].hands[0] and p['a'].hands[0].player=='a' for _,p,_ in rows))


if __name__=='__main__': unittest.main()
