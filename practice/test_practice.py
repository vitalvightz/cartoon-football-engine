"""The practice pitch: python3 -m unittest practice.test_practice

Limits were set before the first run. Software behaviour only: how football-like the play is stands in RESULTS.md."""
import ctypes as C, math, re, unittest
import movement.stepping as steps
from ball import BALL_RADIUS,BallState,predict_trajectory
from passing import XT
from practice import lab

LIMITS=dict(top=9.2,accel=6.,brake=7.8,turn_rate=math.radians(436),side_speed=5.8,back_speed=5.9,lateral_accel=6.4,turn_slow=1.5,brake_taper=.6)

class SameLawsAsTheGame(unittest.TestCase):
    def test_legs(self):
        dt=1/120
        for start,facing,target,watch in (((20,20,0,0),0.,(45,30),None),((20,20,7,0),0.,(10,24),None),((20,20,0,4),1.,(26,20),(40,34)),((50,30,5,5),.8,(48,20),(80,34))):
            state,f=start,facing; s=(C.c_double*4)(*start); g=C.c_double(facing); l=lab.Limits(*[LIMITS[n] for n,_ in lab.Limits._fields_]); w=(C.c_double*2)(*watch) if watch else None
            for n in range(480):
                rate=steps.turning_rate(math.hypot(*state[2:]),LIMITS['top'],LIMITS['turn_rate'],LIMITS['turn_slow'])
                state=steps.step_player_si(*state,*target,LIMITS['top'],LIMITS['accel'],LIMITS['brake'],dt,facing=f,side_speed=LIMITS['side_speed'],back_speed=LIMITS['back_speed'],
                    lateral_accel=LIMITS['lateral_accel'],falloff=2.,brake_taper=LIMITS['brake_taper'],load=1.)     # load: the law the full body runs by
                want=steps.travel_facing(state[:2],state[2:],f,target,watch,**{k:LIMITS[k] for k in ('top','accel','side_speed','back_speed')},turn_rate=rate); f=steps.step_facing(f,want,rate,dt)
                lab.lib().legs(s,C.byref(g),C.byref(l),*target,w,dt,1)
                self.assertLess(math.dist(state[:2],s[:2]),.3,(start,target,n))

    def test_ball(self):
        # Until it lands: after that it runs up to 1.9 m short in 4 s here, for want of the spin a landing gives it.
        for vx,vz,ticks in ((4.,0.,480),(12.,0.,480),(24.,0.,480),(17.,9.,200),(24.,6.,140)):
            path=predict_trajectory(BallState((20.,34.,BALL_RADIUS),(vx,0.,vz)),2*ticks); path=list(path); b=lab.Ball(20,34,BALL_RADIUS,vx,0,vz,vz==0)
            lab.lib().ball_runs(C.byref(b),1/120,ticks); end=path[-1]
            self.assertLess(math.dist((b.x,b.y),end[0].position[:2]),.3 if vz==0 else 1.,(vx,vz))

    def test_where_goals_come_from(self):
        table=re.search(r'XT\[8\]\[12\] = \{(.*?)\};',(lab.HERE/'mind/worth.cpp').read_text(),re.S)[1]
        self.assertEqual([float(v) for v in re.findall(r'[\d.]+(?=f)',table)],[v for row in XT for v in row])

class OneMindEach(unittest.TestCase):
    def test_the_mind_cannot_reach_the_real_pitch(self):
        for path in (lab.HERE/'mind').iterdir():
            for name in re.findall(r'#include "(.*?)"',path.read_text()): self.assertIn(name,('mind.hpp','guess.hpp','worth.hpp'),path.name)

    def test_he_does_not_know_where_everyone_is(self):
        def wrong(**on):
            F,T,E,c=lab.play(lab.side(level=75),lab.side(level=75),20,3,**on); out=[]
            for t in T:
                f=F[min(len(F)-1,round(t.t*10))]
                for j in range(22):
                    if j==t.who%11: continue
                    k=(j+11)%22 if t.who>=11 else j; x,y=t.sees[2*j]/10,t.sees[2*j+1]/10
                    if t.who>=11: x,y=105-x,68-y
                    out.append(math.hypot(x-f.x[k],y-f.y[k]))
            return sorted(out)
        seen,all_seen=wrong(),wrong(sees_all=True)
        self.assertGreater(seen[int(.9*len(seen))],1.5*all_seen[int(.9*len(all_seen))])

class SeesThePointOfDefending(unittest.TestCase):
    """True of any football, so only which way round, not how much. The man on the ball is at (70, 34), and his goal is at x = 105."""
    ours=[(20,34),(50,10),(48,26),(48,42),(50,58),(58,16),(70,34),(58,52),(80,12),(82,30),(80,56)]
    rest=[(102,34),(88,14),(90,28),(90,42),(88,54),(78,20),(78,48),(60,12),(58,34),(60,56)]
    def worth(self,*man,rest=None): return lab.moment(self.ours,[*(rest or self.rest),man],6)
    def test_nearer_is_more_pressure(self):
        lost=[self.worth(70+d,34)[1] for d in (12,8,5,2)]; self.assertEqual(lost,sorted(lost)); self.assertGreater(lost[-1],2*lost[0])
    def test_in_front_beats_behind(self): self.assertLess(self.worth(73,34)[0],self.worth(67,34)[0])
    def test_delay_helps_most_when_mates_are_beaten(self):
        beaten=[self.rest[0],*[(x-32,y) for x,y in self.rest[1:]]]; saves=lambda rest: self.worth(60,34,rest=rest)[0]-self.worth(73,34,rest=rest)[0]
        self.assertGreater(saves(beaten),saves(self.rest))
    def test_somebody_free_to_pass_to_makes_pressure_less_dangerous(self):
        marked=iter(self.rest[1:]); alone=[(x,y) if n in (0,6) else (lambda q:(q[0]-1.,q[1]))(next(marked)) for n,(x,y) in enumerate(self.ours)]     # every mate has a man on him
        self.assertLess(self.worth(72,34)[1],lab.moment(alone,[*self.rest,(72,34)],6)[1])

class KnowsWhoseBallItIs(unittest.TestCase):
    def test_a_man_running_with_the_ball_still_has_it_between_touches(self):
        """Limit set after measuring .33 before the fix and .15 after it, on other seeds."""
        loose=n=0
        for seed in (7,8,9):
            F,T,_,_=lab.play(lab.side(level=75),lab.side(level=75),30,seed)
            for t in T:
                k=int(t.t*10+1e-3); h=F[k].holder
                if k>20 and h%11 and h>=0 and h//11!=t.who//11 and all(F[k-q].holder==h for q in range(6)): n+=1; loose+=t.holder<0
        self.assertGreater(n,200); self.assertLess(loose/n,.25)

class CoversForAMate(unittest.TestCase):
    def test_the_gap_a_centre_back_leaves_is_partly_filled(self):
        """Universal, so only which way: nothing tells anyone to cover, yet the men either side of him close in. 22 m to about 13 in 32 runs; real sides about 12."""
        from practice.experiments import _cover
        runs=[_cover(s,20.,46) for s in range(101,109)]; self.assertLess(sum(r[2] for r in runs)/8,sum(r[0] for r in runs)/8-3)

class LeavesHisPlaceWhenItCanBeSpared(unittest.TestCase):
    def test_holding_the_ball_up_makes_the_gap_behind_him_cheaper(self):
        """Universal, so only which way round: going as far from his place costs less if it puts him in front of the man with the ball, because everyone then has time to fill in."""
        men=[(5,34),(35,12),(33,27),(33,41),(35,56),(45,20),(44,34),(45,48),(58,14),(60,34),(58,54)]; theirs=[(100,34),(70,12),(75,27),(75,41),(70,56),(62,22),(54,35),(62,46),(46,8),(42,37),(46,60)]
        r=lab.Run(lab.side(level=75),lab.side(level=75),5,lab.start([*men,*theirs],(54,34.6),17)).go(1.5); q=r.inside(6,.5).notes; o=[v for v in q.options[:q.n] if v.kind==0]; self.assertGreaterEqual(q.holder,11)
        hx,hy=q.x[q.holder],q.y[q.holder]; front=min(o,key=lambda v: math.hypot(v.x-hx+2,v.y-hy)); far=math.hypot(front.x-q.x[6],front.y-q.y[6])
        others=[v for v in o if abs(math.hypot(v.x-q.x[6],v.y-q.y[6])-far)<8 and math.hypot(v.x-hx,v.y-hy)>9]; self.assertTrue(others); self.assertLess(front.price,min(v.price for v in others if math.hypot(v.x-q.x[6],v.y-q.y[6])>=far))

class TriesThingsOutCleanly(unittest.TestCase):
    def test_a_moment_is_put_back_exactly(self):
        puts_back=lab.lib().puts_back; puts_back.restype=C.c_bool
        v=[q for n,(x,y) in enumerate([*SeesThePointOfDefending.ours,*SeesThePointOfDefending.rest,(73,34)]) for q in (x,y,n%3-1.,n%4-2.)]; scene=(C.c_float*88)(*v)
        for who in range(22):
            if who!=6: self.assertTrue(puts_back(scene,6,who,C.c_float(60),C.c_float(20)),who)

class SameSeedSameGame(unittest.TestCase):
    def test_repeats(self):
        a,b=(lab.play(lab.side('Omnitrix'),lab.side('Omnitrix','counter'),20,7) for _ in range(2))
        def told(r): return [(e.t,e.what,e.who,e.x,e.y) for e in r[2]],[(q.bx,q.by,*q.x,*q.y) for q in r[0]],[(t.t,t.who,t.chose.x,t.chose.worth) for t in r[1]]
        self.assertEqual(told(a),told(b))
        other=lab.play(lab.side('Omnitrix'),lab.side('Omnitrix','counter'),20,8); self.assertNotEqual(told(a),told(other))

def told(r): return [(q.t,q.bx,q.by,q.holder,*q.x,*q.y,*q.tired) for q in r[0]],[(t.t,t.who,t.chose.kind,t.chose.x,t.chose.worth) for t in r[1]],[(e.t,e.what,e.who) for e in r[2]]
class ChangedWhileItRuns(unittest.TestCase):
    """What the sandbox's controls do, on the C++ itself."""
    @classmethod
    def setUpClass(cls): cls.sides=lab.side(),lab.side('Titans'); cls.plain=told(lab.play(*cls.sides,10,3))
    def after(self,*changes): return told(lab.play(*self.sides,10,3,changes=changes))
    def test_stopping_and_looking_inside_alter_nothing(self):
        r=lab.Run(*self.sides,3).go(4); [r.inside(who,2.) for who in (0,9,20)]; self.assertEqual(told(r.go(10).told()),self.plain)
    def test_going_back_is_the_same_as_having_planned_it(self):
        changes=[lab.change(4.1,'off',14),lab.change(6.3,'place',5,60,30),lab.change(7,'tired',3,.9),lab.change(8,'on',14,52,1)]
        r=lab.Run(*self.sides,3).go(10); self.assertEqual(told(r.edit(changes).go(10).told()),self.after(*changes)); self.assertEqual(told(r.edit([]).go(10).told()),self.plain)
    def test_only_what_was_changed_changes_at_that_moment(self):
        slow=lab.side(); slow.who[9].pace=.05
        for change in (lab.change(5,'place',5,60,30),lab.change(5,'tired',5,.9),lab.change(5,'sides',sides=(slow,self.sides[1])),lab.change(5,'off',5),lab.change(5,'give',5)):
            F,_,_=self.after(change); self.assertEqual(F[:50],self.plain[0][:50]); self.assertNotEqual(F[50:],self.plain[0][50:])
            # Everybody else runs on just as he was going: a tenth of a second later nobody is anywhere else.
            for i in range(22):
                if i!=5: self.assertLess(math.hypot(F[51][4+i]-self.plain[0][51][4+i],F[51][26+i]-self.plain[0][51][26+i]),.06,(change.what,i))
    def test_a_man_sent_off_is_gone_until_he_comes_back(self):
        F,T,E=self.after(lab.change(3,'off',14),lab.change(7,'on',14,52,1)); away=lambda t: 3<=t<7-1e-6
        self.assertTrue(all((q[4+14]==-999)==away(q[0]+1e-4) for q in F)); self.assertFalse([t for t in T if t[1]==14 and away(t[0])]); self.assertFalse([e for e in E if e[2]==14 and 3.01<e[0]<7]); self.assertTrue([t for t in T if t[1]==14 and t[0]>7])
    def test_it_plays_on_with_few_men(self):
        for gone in ([0],[0,11],[*range(2,11)],[0,*range(2,11),*range(13,22)]):
            F,_,_=self.after(*(lab.change(1,'off',i) for i in gone)); self.assertTrue(all(math.isfinite(v) for v in F[-1])); self.assertEqual(sum(v==-999 for v in F[-1][4:26]),len(gone))
    def test_what_is_written_down_is_what_he_thought(self):
        r=lab.Run(*self.sides,3).go(10)
        for t in r.told()[1][50:400:23]:
            q=r.inside(t.who,t.t); o=q.notes.options[q.notes.chosen]; self.assertAlmostEqual(q.t,t.t,5); self.assertEqual((o.kind,o.x,o.y,q.notes.holder),(t.chose.kind,t.chose.x,t.chose.y,t.holder))

if __name__=='__main__': unittest.main()
