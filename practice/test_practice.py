"""The practice pitch: python3 -m unittest practice.test_practice

Limits were set before the first run. Software behaviour only: how football-like the play is stands in RESULTS.md."""
import ctypes as C, math, re, statistics, unittest
import movement.stepping as steps
from ball import BALL_RADIUS,BallState,forecast_ball
from passing import XT
from practice import lab

LIMITS=dict(top=9.2,accel=6.,brake=7.8,turn_rate=math.radians(436),side_speed=5.8,back_speed=5.9,lateral_accel=6.4,turn_slow=1.5,brake_taper=.6)

class DecisionVariability(unittest.TestCase):
    def test_choice_draws_and_equivalent_actions(self):
        import subprocess, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            exe=Path(d)/'choice'
            subprocess.run(['g++','-std=c++17','-O3','-ffast-math','-fno-associative-math','-march=x86-64-v3',str(lab.HERE/'test_choice.cc'),lab.lib()._name,'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)

class SameLawsAsTheGame(unittest.TestCase):
    def test_legs(self):
        dt=1/120
        for start,facing,target,watch in (((20,20,0,0),0.,(45,30),None),((20,20,7,0),0.,(10,24),None),((20,20,0,4),1.,(26,20),(40,34)),((50,30,5,5),.8,(48,20),(80,34))):
            state,f=start,facing; s=(C.c_double*4)(*start); g=C.c_double(facing); l=lab.Limits(*[LIMITS[n] for n,_ in lab.Limits._fields_]); w=(C.c_double*2)(*watch) if watch else None
            for n in range(480):
                heading=math.atan2(target[1]-state[1],target[0]-state[0]) if state[:2]!=target else f
                cue=steps.PlayerIntent(target,heading,0.,0.,watch=watch)
                state,f,_=steps.step_reacting_player(state,f,cue,None,n*dt,dt,**LIMITS,falloff=2.,load=1.)
                lab.lib().legs(s,C.byref(g),C.byref(l),*target,w,dt,1)
                self.assertLess(math.dist(state[:2],s[:2]),.3,(start,target,n))

    def test_ball(self):
        # Until it lands: after that it runs up to 1.9 m short in 4 s here, for want of the spin a landing gives it.
        for vx,vz,ticks in ((4.,0.,480),(12.,0.,480),(24.,0.,480),(17.,9.,200),(24.,6.,140)):
            end=forecast_ball(BallState((20.,34.,BALL_RADIUS),(vx,0.,vz)),2*ticks).final; b=lab.Ball(20,34,BALL_RADIUS,vx,0,vz,vz==0)
            lab.lib().ball_runs(C.byref(b),1/120,ticks)
            self.assertLess(math.dist((b.x,b.y),end.position[:2]),.3 if vz==0 else 1.,(vx,vz))
        for v in (17.,24.):         # with backspin, still in the air
            end=forecast_ball(BallState((20.,34.,BALL_RADIUS),(v*.9,0.,v*.435),(0.,-31.4,0.)),320).final; b=lab.Ball(20,34,BALL_RADIUS,v*.9,0,v*.435,False,0,31.4); lab.lib().ball_runs(C.byref(b),1/120,160); self.assertLess(math.dist((b.x,b.z),(end.position[0],end.position[2])),.4,v)

    def test_where_goals_come_from(self):
        table=re.search(r'XT\[8\]\[12\] = \{(.*?)\};',(lab.HERE/'mind/worth.cpp').read_text(),re.S)[1]
        self.assertEqual([float(v) for v in re.findall(r'[\d.]+(?=f)',table)],[v for row in XT for v in row])

class RunsLikeARealPlayer(unittest.TestCase):
    """P1 to P6 of docs/TESTING_STANDARD.md. Expected values and limits are fixed there, before running."""
    def do(self,test,level): from practice import bodies; return test(bodies)(bodies.Circle,level)
    def sprint(self,l): return self.do(lambda b:b.sprint,l)
    def stop(self,l,at=None): from practice import bodies; return bodies.stop(bodies.Circle,l,at)['stopping, m/s2']
    def turn(self,l): return self.do(lambda b:b.turn,l)['505 turn, s']
    def within(self,v,low,high): self.assertGreaterEqual(v,low); self.assertLessEqual(v,high)
    def test_sprint_of_a_professional(self): q=self.sprint(65); self.within(q['10 m, s'],1.665,1.785); self.within(q['20 m, s'],2.925,3.065)        # P1
    def test_sprint_of_a_student(self): self.within(self.sprint(50)['10 m, s'],1.755,1.985)                                                  # P2
    def test_gap_between_levels(self): self.within(self.sprint(50)['10 m, s']-self.sprint(90)['10 m, s'],.16,.32)                               # P3
    def test_stopping(self): self.within(self.stop(50),4.63,5.57)                                                                           # P4
    def test_turning(self): self.within(self.turn(50),2.35,2.73); self.within(self.turn(65),2.16,2.46)                                       # P5
    def test_each_rating_has_its_own_job(self):                                                                                            # P6
        low,high=((65,{'acceleration':r}) for r in (40,95)); self.assertGreater(self.sprint(low)['10 m, s'],self.sprint(high)['10 m, s']+.1); self.assertLess(abs(self.stop(low,6)/self.stop(high,6)-1),.01)
        low,high=((65,{'agility':r}) for r in (40,95)); self.assertGreater(self.turn(low),self.turn(high)+.05); self.assertGreater(self.stop(high),self.stop(low)); self.assertLess(abs(self.sprint(low)['10 m, s']/self.sprint(high)['10 m, s']-1),.01)

class OneMindEach(unittest.TestCase):
    def test_the_mind_cannot_reach_the_real_pitch(self):
        for path in (lab.HERE/'mind').iterdir():
            for name in re.findall(r'#include "(.*?)"',path.read_text()): self.assertIn(name,('mind.hpp','guess.hpp','worth.hpp','sight.hpp'),path.name)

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
    def test_beating_three_men_is_worth_having_far_from_goal_too(self):
        ours=[(5,34),*[(30,8+14*i) for i in range(4)],(45,34),(44,14),(44,54),(60,10),(62,34),(60,58)]
        def beaten(n): return lab.moment(ours,[(100,34),*[(75,10+16*i) for i in range(4)],*[(38 if k < n else 58,8+10*k) for k in range(6)]],5)[0]      # 7 m past them, so they can just get back
        self.assertGreater(beaten(3),beaten(0))

class TurnsWithAManOnHim(unittest.TestCase):
    """docs/TESTING_STANDARD.md, F1: men near him come along when he turns. In real matches (353 runs from a man within 3 m) running back left him worse off than going on, .0012 of a goal beside .0026."""
    def test_running_back_does_not_shake_a_man_off(self):
        ours=[(8,34),(22,10),(18,26),(18,42),(22,58),(34,24),(30,34),(34,46),(55,12),(58,34),(55,56)]; A=lab.side(level=75,formation='4-3-3'); gains=[]
        for dx,dy in ((2,0),(3,0),(2,1.5)):
            theirs=[(100,34),(80,12),(84,27),(84,41),(80,56),(62,22),(60,34),(62,46),(45,14),(30+dx,34+dy),(45,54)]; N=lab.Run(A,A,1,lab.start([*ours,*theirs],(30.5,34),6)).go(.2).inside(6,0.).notes
            worth={(round(p.x-N.ball_x),round(p.y-N.ball_y)): p.worth for p in N.options[:N.n] if p.kind==4}; gains.append(worth[-9,0]-worth[9,0])
        self.assertLess(statistics.mean(gains),.001)

class DefendsInTwos(unittest.TestCase):
    """docs/TESTING_STANDARD.md, D9: true of any football, so only which way round."""
    def test_one_goes_and_the_other_covers(self):
        from practice.experiments import scene
        def when_met(s):       # how near both are at the moment the first of them is nearest to him. Later on he may have run past one and at the other: that says what he did, not what they did
            F=scene(s+1,[(35+s%3,31+s%5-2),(33+s%3,40+s%5-2)],[(45,34),(47,46)],0)[0]; n=next((i for i,q in enumerate(F[:31]) if i>5 and q.holder!=12 and q.holder>=0),30); return min(sorted(math.dist((q.x[k],q.y[k]),(q.bx,q.by)) for k in (1,2)) for q in F[:n+1])
        near=[when_met(s) for s in range(32)]
        self.assertLess(statistics.mean(a for a,_ in near),6); self.assertGreater(statistics.mean(b-a for a,b in near),2); self.assertLess(sum(b<3 for _,b in near)/32,.25)

class TackleEvidence(unittest.TestCase):
    def test_estimate_belongs_to_the_attempt(self):
        from practice.experiments import _tackle_pairs
        def thought(t,who,holder,kind=1):
            q=lab.Thought(); q.t=t; q.who=who; q.holder=holder; q.chose.kind=kind; q.chose.pace=.25; return q
        def event(t,what,who,to):
            q=lab.Event(); q.t=t; q.what=what; q.who=who; q.to=to; return q
        T=[thought(1,1,12),thought(2,1,12),thought(2.1,1,12,0),thought(3,1,12),thought(4,12,12),thought(5,1,12),thought(5.1,1,13)]
        E=[event(1.1,5,1,12),event(1.8,5,1,12),event(2.2,5,1,12),event(3.1,1,12,13),event(3.2,5,1,12),event(4.1,4,12,1),event(5.1,5,1,13),event(5.2,5,1,13)]
        self.assertEqual(_tackle_pairs(T,E),[[(.25,False),(None,False),(None,False),(None,False),(None,False),(.25,False)],[(.25,True)]])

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

class GoesByTheBallWithoutIt(unittest.TestCase):
    def test_late_mates_do_not_make_him_late(self):
        """Universal: the same ball, the same man, and only his mates 15 m further up. Without the ball his own place must not move with them (it moved 6 m or more before the tenth version). Limit set before the first run.
        His first thought only: after that the man on the ball has gone somewhere else, because the men in front of him stand elsewhere."""
        def place(up,who):
            line=[(20,10),(20,26),(20,42),(20,58),(30,14),(30,34),(30,54),(40,12),(40,34),(40,56)]; ours=[(5,34),*((x+up*(i!=who),y) for i,(x,y) in enumerate(line,1))]
            theirs=[(100,34),(80,10),(80,26),(80,42),(80,58),(60,14),(50,34),(60,54),(45,8),(45,30),(45,60)]; T=lab.play(lab.side(level=75),lab.side(level=75),.8,3,lab.start([*ours,*theirs],(50,34),17))[1]
            return next(t.place_x for t in T if t.who==who)
        for who in (2,3,6,9): self.assertLess(abs(place(15,who)-place(0,who)),2,who)

class OffersHimself(unittest.TestCase):
    def test_late_mates_do_not_make_him_late_with_the_ball_either(self):
        """Universal, as above, for the side on the ball: only the man with it stays where he is. Written before the first run."""
        def place(up,who):
            line=[(20,10),(20,26),(20,42),(20,58),(30,14),(30,34),(30,54),(40,12),(40,34),(40,56)]; ours=[(5,34),*((x+up*(i not in (who,9)),y) for i,(x,y) in enumerate(line,1))]
            theirs=[(100,34),(80,10),(80,26),(80,42),(80,58),(60,14),(60,34),(60,54),(55,8),(55,30),(55,60)]; T=lab.play(lab.side(level=75),lab.side(level=75),.8,3,lab.start([*ours,*theirs],(40.5,34),9))[1]
            return next(t.place_x for t in T if t.who==who)
        for who in (2,3,6): self.assertLess(abs(place(15,who)-place(0,who)),2,who)

class KnowsWhenHeCanBeRobbed(unittest.TestCase):
    def test_only_by_somebody_who_is_near(self):
        """Universal, so only wide limits (set after seeing 1.00 and .85): with nobody within 14 m in front he is all but sure of keeping it on a run forward of 4 m, for real men lose 3 in 100 of all their runs; with a man 1.5 m in front of him he is not."""
        def sure(gap):
            ours=[(5,34),(20,10),(20,26),(20,42),(20,58),(30,14),(30,54),(35,24),(50,12),(40,34),(50,56)]; theirs=[(100,34),(80,10),(80,26),(80,42),(80,58),(65,14),(65,34),(65,54),(60,10),(40.5+gap,34),(60,58)]
            r=lab.Run(lab.side(level=75),lab.side(level=75),3,lab.start([*ours,*theirs],(40.5,34),9)).go(1.2); t=next(t for t in r.told()[1] if t.who==9); q=r.inside(9,t.t).notes
            return [o.pace for o in q.options[:q.n] if o.kind==4 and o.x>41 and math.hypot(o.x-40.5,o.y-34)<5]
        self.assertGreater(min(sure(14)),.95); self.assertLess(max(sure(1.5)),.9)

class GetsOnWithIt(unittest.TestCase):
    def test_nobody_stands_on_the_ball(self):
        """Software behaviour: real men have it under half a metre from where it was for over 4 s 2.7 times in 90 minutes of play, over 8 s .2 times. The limit, 10 s, was set after a fault: men stood on it for up to 100 s, 30 times in 90 minutes, and the measures of play leave out a ball that lies still, so none of them showed it."""
        for seed in range(860021,860033):
            F=lab.play(lab.side(level=75,formation='4-3-3'),lab.side(level=75,formation='4-3-3'),60,seed)[0]; x=y=since=0; who=-1
            for f in F:
                if f.holder<0 or f.holder!=who or math.hypot(f.bx-x,f.by-y)>.5: x,y,since=f.bx,f.by,f.t
                who=f.holder; self.assertLess(f.t-since,10,(seed,who,f.t))

def _gets_away(seed): return sum(e.what==3 for e in lab.play(lab.side(level=75,formation='4-3-3'),lab.side(level=75,formation='4-3-3'),60,seed)[2])
class KeepsTheBallWhenHeTurns(unittest.TestCase):
    def test_it_seldom_gets_away_from_the_man_on_it(self):
        """Software behaviour: he can't knock it off faster than he can turn and follow. The ball got over 2.5 m from him 114 times a side in 90 minutes; at most 40 (docs/TESTING_STANDARD.md, G2). 48 matches: in 24 chance alone moves it by a quarter."""
        self.assertLessEqual(sum(lab.many([(_gets_away,2090001+s) for s in range(48)])),42)

def _free_attacker(seed):
    ours=[(5,34),(20,10),(20,26),(20,42),(20,58),(33,14),(33,34),(33,54),(45,14),(45,34),(45,54)]; theirs=[(100,34),(80,10),(80,26),(80,42),(80,58),(60,10),(58,34),(52,14),(50,60),(50,30),(25,45)]
    f=lab.play(lab.side(level=75),lab.side(level=75),3.1,seed,lab.start([*ours,*theirs],(52,15),18))[0][30]; return sorted(math.hypot(f.x[i]-f.x[21],f.y[i]-f.y[21]) for i in range(1,11))[:2]

def _closing_down(seed):      # a square pass of 20 m to a man facing us. Half way there: does it cross the mind of each of our ten to be on him as it arrives?
    from practice import replay
    ours=[(5,34),(28,12),(28,28),(28,40),(28,56),(38,14),(41,34),(38,54),(85,14),(80,34),(85,54)]; theirs=[(100,34),(80,12),(80,26),(80,42),(80,56),(50,54),(50,34),(66,44),(58,8),(70,34),(58,60)]
    r=lab.Run(lab.side(level=75),lab.side(level=75),seed,lab.start([*ours,*theirs],(50.4,54),16)); r._lib(); still=(C.c_double*44)(); replay.lib().pitch_strike(r.w,16,17,50.,34.,False,C.addressof(still)); r.go(2)
    q=[r.inside(i,.8) for i in range(1,11)]; return [bool(q[i]) and q[i].notes.holder<0 and any(o.kind==0 and o.pace==1 and o.x>48 and abs(o.y-34)<5 for o in q[i].notes.options[:q[i].notes.n]) for i in range(10)]
class ArrivesWithTheBall(unittest.TestCase):
    def test_the_nearest_man_weighs_going_to_the_receiver_before_he_has_it(self):
        """Universal, so only which way: it used to cross nobody's mind until the ball was there (docs/TESTING_STANDARD.md, X1 to X9). Whether he goes is for him to weigh."""
        minds=lab.many([(_closing_down,seed) for seed in range(48)]); self.assertGreater(sum(any(m[4:7]) for m in minds),12); self.assertLess(sum(sum(m)>1 for m in minds),9); self.assertEqual(sum(sum(m[:4]) for m in minds),0)

class LooksAfterTheirMen(unittest.TestCase):
    def test_one_goes_to_a_free_attacker_and_the_others_leave_him(self):
        """Universal, so only wide limits (set after seeing 3.1 and 5.6 m, from 5.8 and 12.0; 5.0 when their men don't count). An attacker stands free behind the back line, away from the ball. Nobody is told to mark him.
        400 runs: the average of 12 swings by .38 m from set to set, of 96 by .13; over 1,600 it is 3.97."""
        near=lab.many([(_free_attacker,seed) for seed in range(400)]); one,two=(statistics.mean(q[k] for q in near) for k in (0,1)); self.assertLess(one,4.2); self.assertGreater(two-one,1.5)

def _high_ball(seed,past):      # kicked 35 m to a man with nobody near him, past m over him. How high he meets it, m, and whether he has it at once
    from practice import replay
    ours=[(5,34),(20,8),(20,26),(20,42),(20,60),(30,18),(30,34),(30,50),(40,10),(65,34),(40,60)]; theirs=[(100,34),*[(100,5+6*k) for k in range(10)]]
    r=lab.Run(lab.side(level=75),lab.side(level=75),seed,lab.start([*ours,*theirs],(30.4,34),6)); r._lib(); still=(C.c_double*44)(); replay.lib().pitch_strike(r.w,6,9,65.+past,34.,True,C.addressof(still))
    F,_,E,_=r.go(4).told()[:4]; e=next((e for e in E if e.t>.05 and e.what in (lab.EVENTS.index('got'),lab.EVENTS.index('blocked'))),None); return e and (F[math.ceil(e.t*10-1e-6)-1].bz,e.what==lab.EVENTS.index('got'))
class MeetsAHighBall(unittest.TestCase):
    def test_a_ball_at_his_head_comes_off_it(self):
        """Universal, so only which way: he used to pluck a ball at head height out of the air like one on the ground, 17 of 17. A head can't take it down, his chest and thigh often can (docs/TESTING_STANDARD.md, N2)."""
        met=[m for m in lab.many([(_high_ball,s,past) for s in range(6) for past in range(5)]) if m]; head=[has for z,has in met if z>1.9]; lower=[has for z,has in met if z<1.4]
        self.assertGreater(len(head),4); self.assertLess(sum(head)/len(head),.5); self.assertGreater(sum(lower)/len(lower),.7)

def _pass_to_nine(seed,near):      # 18 m along the ground to a man facing it, with one of theirs `near` m behind him. Does he play it as it comes?
    from practice import replay
    ours=[(5,34),(35,8),(35,26),(35,42),(35,60),(45,18),(42,34),(45,50),(56,20),(60,34),(56,48)]; theirs=[(100,34),(60+near,34),(75,12),(75,24),(75,44),(75,56),(80,20),(80,34),(80,48),(85,28),(85,40)]
    r=lab.Run(lab.side(level=75),lab.side(level=75),seed,lab.start([*ours,*theirs],(42.4,34),6)); r._lib(); still=(C.c_double*44)(); replay.lib().pitch_strike(r.w,6,9,60.,34.,False,C.addressof(still))
    E=[e for e in r.go(4).told()[2] if e.t>.05]; k=next((k for k,e in enumerate(E) if e.what==lab.EVENTS.index('got')),None)
    return k is not None and E[k].who==9 and E[k].kind>=2 and E[k+1].what==lab.EVENTS.index('kicked') and E[k+1].t==E[k].t
class PlaysItAsItComes(unittest.TestCase):
    def test_a_man_on_his_back_makes_him_play_it_first_time(self):
        """Universal, so only which way: real men play a low ball first time .45 of the time with a man within 3 m and .04 with nobody within 8 (docs/TESTING_STANDARD.md, S3). Before, nobody could."""
        tight,free=(sum(lab.many([(_pass_to_nine,s,d) for s in range(24)])) for d in (1.,15.)); self.assertGreater(tight,free+4)      # 67 and 0 of 96

class SeesABodyInTheWay(unittest.TestCase):
    def test_a_man_standing_on_the_line_of_a_pass_stops_it(self):
        """Universal, so only which way: what he expects of an 18 m pass, low and high, with one of theirs 1 m in front of him on its line, 1.5 m beside it, and 6 m ahead (docs/TESTING_STANDARD.md, V1 to V7). Before, a man on the line hardly counted."""
        from practice import replay; import numpy as np
        def expects(x,y):
            men=np.zeros((22,4),np.float32); men[:11,:2]=[(5,34),(50,34),(68,34),(40,5),(40,63),(35,20),(35,48),(30,10),(30,58),(25,30),(25,40)]; men[11:,:2]=[(100,34),(x,y),*[(90,6+7*k) for k in range(9)]]
            w=replay.ways(men,1,(50,34)); return w[4*2][3],w[4*2+2][3]
        on,beside,far=expects(51,34),expects(51,35.5),expects(56,34)
        self.assertLess(on[0],.5*beside[0]); self.assertLess(on[1],.5*beside[1]); self.assertGreater(far[1],.8*beside[1])      # a high ball is over a man further off

def _offsides(seed): return sum(e.what==lab.EVENTS.index('offside') for e in lab.play(lab.side(level=75),lab.side(level=75),120,seed)[2])

class KnowsWhoIsOnside(unittest.TestCase):
    def passes_to(self,x):
        """Whether he thinks of playing it to mate 9, who stands at x with nobody near him. Their line is at 70."""
        ours=[(5,34),(35,8),(35,26),(35,42),(35,60),(45,18),(50,34),(45,50),(60,10),(x,42),(60,60)]; theirs=[(100,34),(70,12),(70,24),(70,50),(70,60),(60,20),(58,30),(62,52),(52,20),(50,50),(48,42)]
        o=lab.Run(lab.side(level=75),lab.side(level=75),4,lab.start([*ours,*theirs],(50.4,34),6),{},(),True,sees_all=True).go(.6).inside(6,.05).notes; return any(q.kind in (2,3) and q.who==9 for q in o.options[:o.n])
    def test_a_man_past_the_line_is_not_back_at_once(self):
        """Universal. He used to picture every mate back onside by the time he kicked it. Of real men 1.5 to 3 m past the line, all still are .2 s later (docs/TESTING_STANDARD.md, Q2)."""
        self.assertTrue(self.passes_to(69)); self.assertFalse(self.passes_to(71.5)); self.assertFalse(self.passes_to(73))
    def test_seldom_offside(self):
        """Software: guards against passing to men who are off again. 96 matches of 2 minutes give about 14 flags now (5 to 24 by chance), 54 with the old fault (37 to 74). Whether 3.2 a side in 90 minutes is few enough is Q4 (docs/TESTING_STANDARD.md; real 1.7), not this test."""
        flags=sum(lab.many([(_offsides,1050001+s) for s in range(96)])); self.assertGreaterEqual(flags,4); self.assertLessEqual(flags,27)

class CoversForAMate(unittest.TestCase):
    def test_the_gap_a_centre_back_leaves_is_partly_filled(self):
        """Universal, so only which way: nothing tells anyone to cover, yet the men either side of him close in. 22 m to about 13 in 32 runs; real sides about 12."""
        from practice.experiments import _cover
        runs=[_cover(s,20.,46) for s in range(101,109)]; self.assertLess(sum(r[2] for r in runs)/8,sum(r[0] for r in runs)/8-3)

def _eyes_on_it(seed):
    F,_,E,_=lab.play(lab.side(level=75),lab.side(level=75),60,seed); E=[e for e in E if lab.EVENTS[e.what] not in ('beaten','shouted')]; o=[]
    for e,n in zip(E,E[1:]):
        if e.what==1 and e.kind==2 and n.what==2 and n.who//11==e.who//11 and n.who%11 and n.t-e.t>.6:      # a ground pass, and the mate who got it
            o+=[abs(math.remainder(math.atan2(f.by-f.y[n.who],f.bx-f.x[n.who])-f.gaze[n.who]/127*math.pi,math.tau))<math.radians(10) for f in F[math.ceil(e.t*10)+3:int(n.t*10)]]
    return o

class SeesLikeAMan(unittest.TestCase):
    """Universal, so only which way round. Nobody has moved far yet: he is mate 6 at (40, 34), and the ball is at (60, 34)."""
    def thought(self,theirs,seconds=.6,who=6,off=(),**rated):
        ours=[(5,34),(25,10),(25,26),(25,42),(25,58),(38,14),(40,34),(38,54),(62,12),(62,34),(62,56)]; r=lab.Run(lab.side(level=75,**rated),lab.side(level=75),4,lab.start([*ours,*theirs],(60,34),9),changes=[lab.change(0,'off',i) for i in off]).go(seconds+.6); return r.inside(who,seconds).notes
    far=[(100,34),(90,10),(90,26),(90,42),(90,58),(80,14),(80,30),(80,54),(75,8),(75,60),(55,60)]
    def test_he_cannot_see_through_a_man(self):
        """The same opponent in the same place, with a man standing right in the way or with nobody there. (Until step 3 this counted men in ordinary play, which moved with how everybody ran, not with his eyes:
        docs/TESTING_STANDARD.md, C10.)"""
        ours=[(5,34),(25,10),(25,26),(25,42),(25,58),(38,14),(40,34),(38,54),(62,12),(62,34),(62,56)]; got={True:[],False:[]}
        for x,y in ((56,38),(57,31),(55,36)):
            theirs=[(100,34),(90,10),(90,26),(90,58),(80,8),(80,30),(80,60),(75,4),(75,64),((40+x)/2,(34+y)/2),(x,y)]
            for there in (True,False):
                for s in range(15):
                    r=lab.Run(lab.side(level=75),lab.side(level=75),s,lab.start([*ours,*theirs],(60,34),9),changes=[] if there else [lab.change(0,'off',20)]).go(.8)
                    got[there]+=[r.inside(6,t.t).notes.sight[21]==3 for t in r.told()[1] if t.who==6 and .2<t.t<.7]
        share={k:sum(v)/len(v) for k,v in got.items()}; self.assertGreater(share[False],.3); self.assertLess(share[True],.8*share[False])
    def test_what_is_behind_him_he_knows_less_well(self):
        n=self.thought([*self.far[:9],(32,34),(48,34)],2.); self.assertGreater(n.unsure[20],n.unsure[21])
    def test_the_more_there_is_to_follow_the_less_he_gets_of_each(self):
        out=lambda **q: sum(self.thought(self.far,s,**q).unsure[21] for s in (1.5,2,2.5,3)); self.assertGreater(out(),out(off=[1,2,3,4,5,7,8,10,*range(12,21)]))
    def test_what_he_can_take_in(self):
        """One effect for each: vision always, composure only with somebody close."""
        near=[*self.far[:10],(41.5,34)]; can=lambda theirs,**q: self.thought(theirs,.3,**q).takes_in
        self.assertGreater(can(self.far,vision=95),can(self.far,vision=40)); self.assertGreater(can(near,composure=95),can(near,composure=40)); self.assertAlmostEqual(can(self.far,composure=95),can(self.far,composure=40),5); self.assertGreater(can(self.far),can(near))
    def test_a_team_man_knows_better_where_mates_out_of_sight_are(self):
        """Universal, so only which way round. The same man after the same six seconds, his teamwork changed only at the end: he is less sure of mates he hasn't seen for a while, and as sure as ever of the other side."""
        def he(teamwork,s):
            h,h2,a=[lab.side(level=75,formation='4-3-3') for _ in range(3)]; h2.who[6].teamwork=teamwork/99; r=lab.Run(h,a,s,changes=[lab.change(6,'sides',sides=(h2,a))]).go(8); return r.inside(6,6.).notes
        gone=[]; others=[]
        for s in range(8):
            a,b=he(75,s),he(10,s)
            for i in range(1,22):
                if i not in (6,11): (gone if i<11 and a.age[i]>2 else others if i>11 else []).append(b.unsure[i]-a.unsure[i])
        self.assertGreater(len(gone),20); self.assertGreater(statistics.mean(gone),.1); self.assertLess(abs(statistics.mean(others)),.03)      # .28 and .00
    def test_his_mind_comes_and_goes(self):
        """Universal, so only which way round. The worse he concentrates the more he loses; it goes in spells, not from one look to the next; and being worn out makes it worse."""
        def lost(c,tired=0.): return [[r.inside(i,at).notes.wandered for at in (3,3.6)] for s in range(5) for r in [lab.Run(lab.side(level=75,concentration=c),lab.side(level=75),s,lab.start(tired=tired)).go(5)] for i in range(1,11)]
        mean=lambda q: statistics.mean(a for a,_ in q); poor=lost(20); self.assertGreater(mean(poor),mean(lost(90))); self.assertGreater(mean(lost(20,1.)),mean(poor))
        self.assertLess(statistics.mean(abs(b-a) for a,b in poor),statistics.mean(abs(a-b) for (a,_),(_,b) in zip(poor,poor[1:])))
    def test_somebody_about_to_take_it_off_him_is_on_his_mind(self):
        """On the ball with nobody to pass to, the same opponent counts for more the nearer he is. Which way round is universal; how much is software: 1.53 or more as built, down to 1.16 or less in one of the three with each of four parts of it broken
        (docs/TESTING_STANDARD.md, "Attacks through midfield")."""
        for x,y in ((1.5,2),(2,-1.5),(-3,1.5)):      # 2.5 to 3.4 m off, and five times that. From 2.2 m behind him the ball is gone before he looks
            close,off=[self.thought([*self.far[:9],(62+k*x,34+k*y),(100,60)],.3,who=9,off=[*range(1,9),10]) for k in (1,5)]
            for n in (close,off): self.assertNotEqual(n.options[n.chosen].kind,0,(x,y,'he has lost it'))
            self.assertGreater(close.matters[20]-off.matters[20],1.35,(x,y))
    def test_he_watches_a_ball_that_is_coming_to_him(self):
        """Software: guards against looking elsewhere because the ball is still far off (docs/TESTING_STANDARD.md, W1 to W8). Real men look away about a fifth of the time as they wait for a pass. Within 10 degrees of it here
        .71 of the time (.64 to .78 in ten sixes of matches), with the old fault .46 (.40 to .55)."""
        on=sum(lab.many([(_eyes_on_it,s) for s in range(12)]),[]); self.assertGreater(len(on),500); self.assertGreater(statistics.mean(on),.58)
    def test_looking_round_is_no_timer(self):
        F,_,_,_=lab.play(lab.side(level=75),lab.side(level=75),20,5); gaps=[]; turn=lambda a,b: abs(math.remainder((b-a)/127*math.pi,math.tau))
        for i in (3,6,7,14,17): swings=[k for k in range(1,len(F)) if turn(F[k-1].gaze[i],F[k].gaze[i])>.35]; gaps+=[b-a for a,b in zip(swings,swings[1:])]
        self.assertGreater(len(gaps),20); self.assertGreater(statistics.pstdev(gaps),.5*statistics.mean(gaps))

def _strike(men,rest,ball,who,to,x,y,seed,seconds,runs=(0,0),**on):
    """A ground pass struck at once, everybody standing still but one: runs says who, and how fast up the pitch, m/s. Side 1 far off, unless rest says otherwise."""
    import numpy as np; from practice import replay
    A=lab.side(level=75,formation='4-3-3'); r=lab.Run(A,A,seed,lab.start([*men,*rest],ball,who),keeps=False,**on); r._lib(); v=np.zeros(44); v[2*runs[0]]=runs[1]; replay.lib().pitch_strike(r.w,who,to,x,y,False,v.ctypes.data); return r.go(seconds).told()
def _sets_off(off,beside,seed):
    F,*_=_strike([(5,34),(5,5),(5,60),(5,20),(5,50),(30,34),(30+off,34),(8,10),(8,55),(8,15),(8,45)],[(104,34)]+[(100,4+6*k) for k in range(10)],(30.4,34),5,6,30+off,34+beside,seed,2.5,sees_all=True)
    v=[math.dist((a.x[6],a.y[6]),(b.x[6],b.y[6]))*10 for a,b in zip(F,F[1:])]; k=next(i for i,q in enumerate(v) if q>.3); return v[k+6]
def _takes_it(off,beside,runs,seed):
    F,_,E,_=_strike([(5,34),(5,5),(5,60),(5,20),(5,50),(30,34),(30+off,34),(8,10),(8,55),(8,15),(8,45)],[(104,34)]+[(100,4+6*k) for k in range(10)],(30.4,34),5,6,30+off,34+beside,seed,9,runs=(6,runs),sees_all=True)
    return next(e.t for e in E if e.what==2 and e.who==6)-next(f.t for f in F if math.hypot(f.x[6]-f.bx,f.y[6]-f.by)<2.5)
class GoesForTheBall(unittest.TestCase):
    """docs/TESTING_STANDARD.md, "Safe passes", Y1, Y4 and Z1."""
    def test_he_sets_off_for_one_spot(self):
        """His speed .6 s after he sets off for a pass that goes by beside him. When his aim jumped between spots on its way it was 2.46 m/s; flat out in a straight line it is 3.5."""
        self.assertGreater(statistics.mean(lab.many([(_sets_off,off,beside,s) for off in (16,18,20,22,24) for beside in (2,3,4) for s in range(11,19)])),2.7)
    def test_he_does_not_back_off_with_a_slow_ball(self):
        """s from when a gentle pass is within 2.5 m of him until he has it, nobody else near. When every spot further on looked a little surer it was 1.75."""
        self.assertLess(statistics.mean(lab.many([(_takes_it,off,beside,runs,s) for off in (6,9,12) for beside in (1,2) for runs in (0,2,4) for s in range(11,17)])),1.4)
    def test_after_a_goal_he_knows_where_everybody_is(self):
        for seed in (4,5,6):
            F,T,E,_=_strike([(5,34),*[(60+4*k,8+6*k) for k in range(9)],(101,34)],[(90,10),*[(70-4*k,60-5*k) for k in range(10)]],(101.4,34),10,9,112,34,seed,3); goal=next(e.t for e in E if e.what==8); f=next(f for f in F if f.t>goal)
            for w in range(22):
                t=next(t for t in T if t.who==w and t.t>goal+1e-3); mine=lambda x,y: (x,y) if w<11 else (105-x,68-y); there=lambda n: (t.sees[2*n]/10,t.sees[2*n+1]/10)
                self.assertLess(max(math.dist(mine(52.5,34),there(22)),*(math.dist(mine(f.x[j],f.y[j]),there(j if w<11 else (j+11)%22)) for j in range(22))),3,(seed,w))

def _continuous_run(goals, start, end):
    # Kick-off instantly repositions both teams; that displacement is not running.
    return not any(start < t <= end for t in goals)

def _gets(seed):
    """m he thinks he gets towards where he is going in .9 s, less what he does get."""
    a=dict(level=75,formation='4-3-3'); r=lab.Run(lab.side(**a),lab.side(**a),seed).go(40); F,_,E,_=r.told(); goals=[e.t for e in E if e.what==lab.EVENTS.index("goal")]; out=[]
    for i in range(50,380,30):
        for w in (*range(1,11),*range(12,22)):
            k=r.inside(w,F[i].t)
            if F[i].holder==w or k is None or k.t>F[i].t+.25: continue
            n,j=k.notes,round(k.t*10); o=n.options[n.chosen]; at=lambda f: (f.x[w],f.y[w]) if w<11 else (105-f.x[w],68-f.y[w]); (x,y),(x2,y2)=at(F[j]),at(F[j+9]); d=math.dist((x,y),(o.x,o.y))
            if o.kind==0 and d>3 and _continuous_run(goals,F[j].t,F[j+9].t): out.append(((n.next_x[w%11]-x2)*(o.x-x)+(n.next_y[w%11]-y2)*(o.y-y))/d)
    return out
class KnowsHisLegs(unittest.TestCase):
    def test_goal_reset_is_not_running(self):
        self.assertTrue(_continuous_run([], 1., 1.9))
        self.assertTrue(_continuous_run([1., 2.], 1., 1.9))
        self.assertFalse(_continuous_run([1.5], 1., 1.9))
        self.assertFalse(_continuous_run([1.9], 1., 1.9))

    def test_he_knows_how_far_his_legs_take_him(self):
        """docs/TESTING_STANDARD.md, BB1. On average over what everybody without the ball sets off to do. When he reckoned with half the way at once it was 1.02 m too far, so there always seemed to be time left to drop back."""
        Z=sum(lab.many([(_gets,s) for s in range(21,29)]),[]); self.assertGreater(len(Z),300); self.assertLess(statistics.mean(Z),.5)

class AManInFront(unittest.TestCase):
    """docs/TESTING_STANDARD.md, "Attacks through midfield", AA2."""
    def test_a_man_in_front_matters_far_from_goal_too(self):
        """45 m up, everybody else the same. In real matches it takes the chance of getting to the box within 30 s from .18 to .06 with 5 or 6 back in good time; he used to take .36 off."""
        ours=[(5,34),*[(25,8+17*i) for i in range(4)],(45,34),(40,14),(40,54),(60,10),(62,34),(60,58)]
        for back in (62,68,74): worth=lambda x: lab.moment(ours,[(100,34),*[(back,10+16*i) for i in range(4)],*[(48 if k%2 else 38,6+14*k) for k in range(5)],(x,34)],5)[0]; self.assertLess(worth(48),.55*worth(41),back)

class LeavesHisPlaceWhenItCanBeSpared(unittest.TestCase):
    def test_holding_the_ball_up_makes_the_gap_behind_him_cheaper(self):
        """Universal, so only which way round: a centre back out of his place costs less with a mate in front of the man on the ball, because everyone then has time to fill in.
        It used to compare two of one player's options from one start; over 24 starts that came out right half the time, before and after the change it was written for, so it showed nothing."""
        s=SeesThePointOfDefending()
        for back in (2,3):
            for gone in ((60,34),(62,8)):
                left=[gone if i==back else p for i,p in enumerate(s.rest)]; costs=lambda x: s.worth(x,34,rest=left)[0]-s.worth(x,34)[0]; self.assertLess(costs(73),costs(60),(back,gone))

class TriesThingsOutCleanly(unittest.TestCase):
    def test_a_moment_is_put_back_exactly(self):
        puts_back=lab.lib().puts_back; puts_back.restype=C.c_bool
        v=[q for n,(x,y) in enumerate([*SeesThePointOfDefending.ours,*SeesThePointOfDefending.rest,(73,34)]) for q in (x,y,n%3-1.,n%4-2.)]; scene=(C.c_float*88)(*v)
        for who in range(22):
            if who!=6: self.assertTrue(puts_back(scene,6,who,C.c_float(60),C.c_float(20)),who)

class HasABody(unittest.TestCase):
    """Real football: 3,239 real passes (docs/TESTING_STANDARD.md, C1 to C4)."""
    def test_he_stops_going_the_wrong_way_before_he_strikes_it(self):
        wrong=[]
        for s in range(4):
            F,_,E,_=lab.play(lab.side(level=75,formation='4-3-3'),lab.side(level=75,formation='4-3-3'),75,9200+s)
            for e in E:
                i=int(e.t*10+1e-3); w=e.who
                if e.what!=1 or e.kind not in (2,3) or i<2 or w%11==0 or F[i].holder!=w or F[i-2].holder!=w: continue
                x,y=e.tx-e.x,e.ty-e.y; wrong.append(((F[i].x[w]-F[i-2].x[w])*x+(F[i].y[w]-F[i-2].y[w])*y)*5/math.hypot(x,y)<-1)
        self.assertGreater(len(wrong),20); self.assertLess(sum(wrong)/len(wrong),.08)      # real .024, .015 to .042 by match; .29 before he had one
    def test_and_knows_it(self):
        """The same mate behind him, the same man closing in: harder to find when he is running away from that mate."""
        def back(vx):
            men=[(5,34,0,0),(50,34,vx,0),(36,34,0,0)]+[(20,6+7*k,0,0) for k in range(8)]+[(100,34,0,0),(55,38,-3,-2)]+[(85,8*k,0,0) for k in range(9)]; o=(C.c_float*264)()
            L=lab.lib(); L.moment_ways.argtypes=[C.c_void_p,C.c_int,C.c_float,C.c_float,C.c_float,C.c_void_p]; L.moment_ways((C.c_float*88)(*[v for m in men for v in m]),1,50,34,.75,o); return o[8*6+3]
        self.assertGreater(back(0),back(5)+.02); self.assertAlmostEqual(back(0),back(-3),delta=.02)

class RunsNoMoreThanHeNeeds(unittest.TestCase):
    """docs/TESTING_STANDARD.md, C7 to C9. He walks, jogs, runs and sprints, mostly the first two, as real men do."""
    def test_he_has_four_gears(self):
        _,T,_,_=lab.play(lab.side(level=75,formation='4-3-3'),lab.side(level=75,formation='4-3-3'),40,9300); P=[t.chose.pace for t in T if t.who%11 and t.chose.kind==0]
        share=[sum(abs(p-g)<.01 for p in P)/len(P) for g in (.17,.35,.6,1)]
        self.assertGreater(sum(share),.99); self.assertGreater(share[0]+share[1],.5); self.assertGreater(min(share),.002)

class PlaysRealFootballBack(unittest.TestCase):
    """Software: the tool in replay.py does what it says, on a made-up moment."""
    def test_a_pass_is_struck_and_an_attack_followed(self):
        import numpy as np; from practice import replay
        men=np.zeros((22,4),np.float32); men[:11,:2]=[(5,34),(20,10),(20,26),(20,42),(20,58),(40,34),(40,14),(40,54),(60,34),(60,12),(60,56)]; men[11:,:2]=[(100,34),*((85,8*k) for k in range(10))]; men=men.clip(0,[105,68,9,9])
        air,ok,said,on,*_=replay.strike((men,5,np.array([40.,34.]),6,True,False,20.)); self.assertGreater(said,.8); self.assertEqual(on,1)      # nobody near
        n=30; them=np.repeat(105-men[None,:11,:2],n,0); them[...,1]=68-them[...,1]; them[:,1:,0]-=np.arange(n)[:,None]*.6; ball=np.c_[them[:,5],np.full(n,.11)]; us=np.repeat(men[None,:11,:2],n,0)
        self.assertEqual(replay.defend((us,them,ball,np.full(n,5),np.zeros(n),np.zeros((11,2)))).shape,(n,11,2))

    def test_first_reach_uses_direction_and_keeps_equal_races_tied(self):
        import numpy as np
        from practice.pass_contact import race
        men = np.array([[60, 33, 0, 0], [60, 35, 0, 0], [40, 34, 0, 0]], np.float32)
        right = race(men, (50, 34), (11, 0))
        left = race(np.asfortranarray(men), (50, 34), (-11, 0))
        self.assertEqual(right[0], right[1])
        self.assertLess(right[0], right[2])
        self.assertLess(left[2], left[0])
        with self.assertRaises(ValueError):
            race(men[:, :2], (50, 34), (11, 0))


class KeepsSomeMatchesUnseen(unittest.TestCase):
    """Software: what a brain is tuned on and what it is checked on stay apart."""
    def test_no_club_is_in_both_and_the_lock_holds(self):
        import json,os,tempfile; from pathlib import Path; from unittest import mock; from practice import real
        kept=json.loads((real.HERE/'matches.json').read_text(encoding='utf8')); clubs=lambda s: {c for m in kept[s].values() for c in m.split(',')[0].split(' - ')}
        self.assertFalse(clubs('learn')&clubs('reserved')); self.assertEqual(len({m for s in ('learn','reserved','spare') for m in kept[s]}),20)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(real,'HERE',Path(d)), mock.patch.dict(os.environ):
            shut=Path(d)/'reserved'; shut.mkdir(); (Path(d)/'matches.json').write_text('{"opened":[]}'); os.environ.pop('REAL_OPEN',None)
            with self.assertRaises(SystemExit): real.real(shut)
            os.environ['REAL_OPEN']='a test'; self.assertEqual(real.real(shut),[]); self.assertEqual(json.loads((Path(d)/'matches.json').read_text())['opened'],['a test'])
class ObservesPassEvidence(unittest.TestCase):
    def test_private_pass_aim_does_not_change_an_observers_read(self):
        from practice.pass_intention import RELEASE, trial

        for defender in (False, True):
            for outcome in (1, 0, -1):
                with self.subTest(defender=defender, outcome=outcome):
                    toward = trial(86401, False, defender, 1, outcome)
                    away = trial(86401, False, defender, -1, outcome)
                    self.assertEqual(toward, away)
                    forecast, actions, _ = toward
                    self.assertTrue(all(abs(v) < 3/3.6 for _, v in forecast[:RELEASE]))
                    self.assertFalse(any(t < RELEASE/120 and kind == 1 for t, kind, *_ in actions))
                    if outcome:
                        self.assertTrue(any(v*outcome > 3/3.6 for _, v in forecast[RELEASE:]))
                    else:
                        self.assertTrue(all(abs(v) < 3/3.6 for _, v in forecast[RELEASE:]))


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
        # Put him into open grass, not another player's path. Guard the fixture
        # against future changes to the first five seconds of play.
        destination=(60,5); f=self.plain[0][50]
        # Use the original player if the scene still satisfies the physical
        # preconditions; otherwise select an outfielder using only the edit
        # instant, not the later displacement assertion. A ball-holder may
        # have become slot 5 during a legitimate change in play.
        def safe(i):
            return all(min(math.dist(point,(f[4+j],f[26+j])) for j in range(22) if j!=i)>3
                       and math.dist(point,(f[1],f[2]))>5 for point in (destination,(f[4+i],f[26+i])))
        who=next((i for i in [5]+[j for j in range(1,11) if j!=5] if safe(i)),None)
        self.assertIsNotNone(who,'contact-free placement away from the ball')
        for point in (destination,(f[4+who],f[26+who])):
            self.assertGreater(min(math.dist(point,(f[4+i],f[26+i])) for i in range(22) if i!=who),3,'contact-free placement')
            self.assertGreater(math.dist(point,(f[1],f[2])),5,'placement away from the ball')
        for change in (lab.change(5,'place',who,*destination),lab.change(5,'tired',who,.9),lab.change(5,'sides',sides=(slow,self.sides[1])),lab.change(5,'off',who),lab.change(5,'give',who)):
            F,_,_=self.after(change); self.assertEqual(F[:50],self.plain[0][:50]); self.assertNotEqual(F[50:],self.plain[0][50:])
            # Everybody else runs on just as he was going: a tenth of a second later nobody is anywhere else, but for a man who changes his mind and pushes off the other way (up to 7 cm in 160 matches).
            # Were the others to lose their speed, the worst man would be 24 cm off or more (docs/TESTING_STANDARD.md, J8).
            for i in range(22):
                if i!=who: self.assertLess(math.hypot(F[51][4+i]-self.plain[0][51][4+i],F[51][26+i]-self.plain[0][51][26+i]),.08,(change.what,i))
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
