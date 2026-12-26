"""Arm swing, balancing arms and hands."""
import math
import unittest
from ball import room
from body import arm_joints
from dataclasses import replace
from tests import test_body_shape, test_contacts
from tests.body_helpers import _gait_run, _steady
from unittest.mock import patch


class ArmSwingTests(unittest.TestCase):
    def test_arms_swing_against_the_legs(self):
        for top in (1.4,8.):
            rows=_steady(top)
            pairs=list(zip(rows,rows[1:]))
            lands=[b for a,b in pairs if a[2].left.lift is not None and b[2].left.lift is None]
            self.assertTrue(lands)
            for r in lands:
                # Left foot lands ahead: left arm back, right arm forward.
                left,right,_,_=r[2].arms
                self.assertLess(left,0.); self.assertGreater(right,0.)

    def test_shoulder_range_and_elbow_bend_follow_the_gait(self):
        import math
        for top,low,high,elbow in ((1.4,20,35,35),(3.5,55,70,92),(8.,85,105,92)):
            rows=_steady(top)
            angles=[r[2].arms for r in rows]
            rom=math.degrees(max(a[0] for a in angles)-min(a[0] for a in angles))
            # Walkers swing about 25-30° of shoulder range; runners more.
            self.assertTrue(low<rom<high,(top,rom))
            self.assertAlmostEqual(math.degrees(angles[-1][2]),elbow,delta=1)
            for side,r in ((s,r) for s in ('left','right') for r in rows):
                shoulder,elbow_at,wrist=arm_joints(r[4],side)
                # The elbow only bends forward, wherever the upper arm swings:
                # the forearm turns up and ahead from the line of the arm.
                facing=math.atan2(*reversed(r[2].velocity))
                ahead=lambda a,b:(b[0]-a[0])*math.cos(facing)+(b[1]-a[1])*math.sin(facing)
                upper=(ahead(shoulder,elbow_at),elbow_at[2]-shoulder[2])
                fore=(ahead(elbow_at,wrist),wrist[2]-elbow_at[2])
                self.assertGreater(upper[0]*fore[1]-upper[1]*fore[0],0.,(top,side,r[0]))

    def test_hands_move_continuously(self):
        rows=_gait_run(target=(30.,34.),seconds=4.)
        hand=lambda r,s: next(z.centre for z in r[4] if z.zone==s+'_hand')
        for a,b in zip(rows,rows[1:]):
            for s in ('left','right'):
                self.assertLess(math.dist(hand(a,s),hand(b,s))*240,2*8.)


class BalanceArmTests(unittest.TestCase):
    def test_outside_arm_lifts_in_a_turn_and_both_when_braking(self):
        from body import balance_arms, Gait, Foot, STYLE, RUNNING_LEAN, BALANCE_ARM
        from dataclasses import replace
        foot=Foot((0.,0.))
        still=Gait(0.,foot,foot,(8.,0.),(RUNNING_LEAN,0.))
        self.assertEqual(balance_arms(still,1.8),(0.,0.))
        # Turning left: the right arm is on the outside.
        left,right=balance_arms(replace(still,lean=(RUNNING_LEAN,math.radians(-20))),1.8)
        self.assertGreater(right,2*left); self.assertLessEqual(right,BALANCE_ARM)
        l2,r2=balance_arms(replace(still,lean=(RUNNING_LEAN,math.radians(20))),1.8)
        self.assertAlmostEqual(l2,right); self.assertAlmostEqual(r2,left)
        # Braking both do: alike as they pass each other, and in stride the one ahead further.
        l3,r3=balance_arms(replace(still,phase=.25,lean=(RUNNING_LEAN-math.radians(20),0.)),1.8)
        self.assertGreater(l3,0.); self.assertAlmostEqual(l3,r3)
        l4,r4=balance_arms(replace(still,lean=(RUNNING_LEAN-math.radians(20),0.)),1.8)
        self.assertGreater(l4,0.); self.assertGreater(r4,1.5*l4)
        # The forearm goes out with the upper arm, not hanging from it.
        from body import arm_swing
        self.assertGreater(arm_swing(replace(still,lean=(RUNNING_LEAN,math.radians(-20))),1.8)['right'][4],.9*right)
        # A well-balanced player corrects less than a poorly balanced one.
        from body import movement_style
        steady=replace(still,lean=(RUNNING_LEAN,math.radians(-20)))
        good=balance_arms(replace(steady,style=movement_style('k',balance=95)),1.8)
        poor=balance_arms(replace(steady,style=movement_style('k',balance=30)),1.8)
        self.assertLess(good[1],poor[1])

    def test_balance_attribute_reaches_the_body(self):
        from movement import PhysicalPlayer
        from physics import with_gait
        from body import movement_style
        player=PhysicalPlayer.stationary(0,0,.2,0.,1.8,'textbook',90.)
        self.assertEqual(with_gait('k',player,0.).gait.style.arm_balance,movement_style('k','textbook',90.).arm_balance)

    def test_turning_arms_stay_continuous_clear_and_within_range(self):
        from body import SHOULDER_FLEXION
        rows=_gait_run(turn=(2.,(40.,60.)))
        for a,b in zip(rows,rows[1:]):
            for s in ('left','right'):
                ha=next(z.centre for z in a[4] if z.zone==s+'_hand'); hb=next(z.centre for z in b[4] if z.zone==s+'_hand')
                self.assertLess(math.dist(ha,hb)*240,2*8.)
                hand=next(z for z in b[4] if z.zone==s+'_hand')
                self.assertTrue(all(room(z,hand.centre)>0 for z in b[4] if z.zone in ('torso','chest')))
        # Mid-turn (left), the outside (right) hand is further from the trunk.
        mid=[r for r in rows if 2.75<r[0]<4.25]
        gap=lambda r,s: math.dist(next(z.centre for z in r[4] if z.zone==s+'_hand'),next(z.centre for z in r[4] if z.zone=='chest'))
        self.assertGreater(sum(gap(r,'right')-gap(r,'left') for r in mid)/len(mid),.03)


class HandTests(unittest.TestCase):
    def _bends(self,zones,side):
        """(degrees from the forearm's line, its two ends, thickness) of a hand."""
        from physics import on_bone
        _,elbow,wrist=arm_joints(zones,side); hand=next(z for z in zones if z.zone==side+'_hand')
        fore,way=(tuple(b-a for a,b in zip(*ends)) for ends in ((elbow,wrist),(on_bone(hand,1.),on_bone(hand,-1.))))
        return math.degrees(math.acos(max(-1.,min(1.,sum(u*v for u,v in zip(fore,way))/math.hypot(*fore)/math.hypot(*way))))),on_bone(hand,1.),on_bone(hand,-1.),hand.radius

    def test_a_hanging_hand_goes_on_from_the_wrist_half_curled(self):
        # Open it is .109 of stature long and .049 wide (ANSUR II); half
        # curled the knuckles reach about .08, and it fills about .43 L.
        zones=test_body_shape.BodyShapeTests().body()
        for side in ('left','right'):
            bend,wrist,end,thick=self._bends(zones,side); long=math.dist(wrist,end)
            self.assertLess(math.dist(wrist,arm_joints(zones,side)[2]),1e-9)
            self.assertLess(bend,20.)       # about 16 back at rest (Lee & Jung 2014)
            self.assertAlmostEqual((long+thick)/1.8,.08,delta=.005)
            self.assertAlmostEqual(1000*(math.pi*thick**2*long+math.tau/3*thick**3),.43,delta=.06)

    def test_a_pushing_hand_bends_back_to_lie_on_who_it_pushes(self):
        from physics import body_zones, meeting
        rows=test_contacts.PlayerContactTests().reaching(1.)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            seen=0
            for t,p,_ in rows[::6]:
                a,b=(body_zones(k,p[k],t) for k in 'ab')
                for side,hand in zip(('left','right'),p['a'].hands):
                    if not (hand and hand.held and hand.share>.95): continue
                    seen+=1; self.assertLess(self._bends(a,side)[0],81.)
                    own=next(z for z in a if z.zone==side+'_hand')
                    self.assertGreater(-own.axis[2]/math.hypot(*own.axis),math.cos(math.radians(30)))      # upright on their chest
                    self.assertLess(max((own.radius+z.radius-m[3] for z in b if z.zone in ('torso','chest') for m in meeting(own,z)),default=0.),.02)
            self.assertGreater(seen,10)

    def _shaken(self,tense,push,steps=480):
        """(back, to the thumb) degrees of a wrist, tick by tick, as its forearm is shaken."""
        from movement import Wrist
        from ctypes import c_double
        from native import library
        from movement.player_row import _wrist, _wrist_row
        wrist=Wrist(tense=tense); out=[]
        for n in range(steps):
            t=n/240; at=tuple(a*math.sin(w*t+f) for a,w,f in push)
            row=(c_double*21)(*_wrist_row(wrist)); arm=(c_double*9)(0.,0.,1.4,0.,0.,1.1,.3+at[0],at[1],1.1+at[2])
            library().body_move_wrist(row,arm,0,c_double(1.8),(c_double*2)(1.,0.),(c_double*6)(0.,0.,0.,.5,tense,0.),c_double(1/240)); wrist=_wrist(tuple(row))
            out.append(tuple(map(math.degrees,wrist.bend)))
        return out

    def test_a_loose_wrist_trails_and_a_locked_one_does_not(self):
        # Relaxed about 1.2 N m/rad, tensed about 26 (Lakie 1980, Sinkjaer & Hayashi 1989).
        jog=((0.,1.,0.),(.05,14.,0.),(0.,1.,0.))
        swings=[max(b for b,_ in rows[120:])-min(b for b,_ in rows[120:]) for rows in (self._shaken(0.,jog),self._shaken(1.,jog))]
        self.assertGreater(swings[0],15.); self.assertLess(swings[1],4.)

    def test_a_wrist_goes_all_the_way_round_within_its_range(self):
        # Circled hard it reaches every way, and no further than wrists go.
        rows=self._shaken(0.,((0.,1.,0.),(.12,14.,0.),(.12,14.,math.pi/2)),960)
        for back,tilt in rows:
            self.assertLessEqual((back/(80. if back>0 else 75.))**2+(tilt/(20. if tilt>0 else 31.))**2,1.001)
        self.assertEqual({(b>0,t>0) for b,t in rows if abs(b)>5 and abs(t)>5},{(True,True),(True,False),(False,True),(False,False)})

    def test_hands_stiffen_to_shield_and_for_a_hit_they_see_coming(self):
        t=test_contacts.PlayerContactTests(); from movement import BodyPose
        far=t.player(60.,10.,0.,0.,(60.,10.))
        easy,low=(t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),pose=pose),far,.8)[-1][1]['a'].wrists for pose in (None,BodyPose(0.,(.1,.35),(.2,.25),((.05,.25),(.05,-.25)),.12)))
        self.assertLess(max(w.tense for w in easy),.1); self.assertGreater(min(w.tense for w in low),.5)
        # Muscles tighten 100-150 ms before a blow that is seen coming (Lacquaniti & Maioli 1989).
        rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),0.),t.player(22.2,34.,-3.,0.,(10.,34.),math.pi),1.)
        hit=next(n for n,(_,p,_) in enumerate(rows) if p['a'].sway is not None)
        self.assertGreater(max(w.tense for w in rows[hit][1]['a'].wrists),.3)

    def _flops(self,preset,ball=(40.,20.)):
        """(degrees a jogger's left hand flops through, how curled and how turned down it is)."""
        from statistics import pstdev
        import physics as P
        p=replace(test_contacts.PlayerContactTests().player(20.,34.,4.,0.,(80.,34.)),gait_style=preset); rows=[]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            players={'winger':p}
            for n in range(300):
                before={k:P.with_gait(k,q,n/240) for k,q in players.items()}
                after={k:q.advance(n/240,(n+1)/240,**test_contacts.PlayerContactTests.limits) for k,q in before.items()}
                near=after['winger'].position if ball is None else ball
                players=P.press_players(after,(n+1)/240,1/240,before,test_contacts.PlayerContactTests.limits,near)
                rows.append(players['winger'].wrists[0])
        rows=rows[140:]
        bends=zip(*(tuple(map(math.degrees,w.bend)) for w in rows))
        return math.hypot(*map(pstdev,bends)),rows[-1].curl,math.degrees(rows[-1].twist)

    def test_each_running_style_has_its_own_hand_habits(self):
        # Runners hold theirs open, half closed or in a fist, firm or flopping.
        loose,tight=self._flops('loose_elbows'),self._flops('powerful')
        self.assertGreater(loose[0],2*tight[0]); self.assertLess(loose[1],tight[1]-.15)
        # With the ball at its feet the loose player loosens up further.
        self.assertGreater(self._flops('loose_elbows',None)[0],1.1*loose[0])
        self.assertLessEqual(self._flops('powerful',None)[0],1.05*tight[0])

    def test_a_grabbing_hand_opens_wide_then_shuts_and_a_guarding_one_spreads(self):
        # Hands open widest about two thirds of the way there and close on
        # what they take (Jeannerod 1984); fingers spread up to about 25 degrees.
        from movement import Reach
        t=test_contacts.PlayerContactTests()
        def went(reach):
            rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),arms=(reach,)*2),t.player(20.6,34.,0.,0.,(20.6,34.)),1.2)
            return [(p['a'].wrists[0],p['a'].hands[0]) for _,p,_ in rows]
        grab=went(Reach('b',0.,1.)); touch=next(n for n,(w,h) in enumerate(grab) if h and h.held)
        before,after=grab[touch][0],grab[-1][0]
        self.assertLess(before.curl,.35); self.assertGreater(max(w.spread for w,_ in grab[:touch+1]),.4)
        self.assertGreater(after.curl,.8); self.assertLess(after.spread,.1); self.assertGreater(after.tense,.9)
        guard=went(Reach('b',.1))[-1][0]
        self.assertLess(guard.curl,.3); self.assertGreater(guard.spread,.6)
        self.assertGreater(guard.spread,went(Reach('b',1.))[-1][0].spread)      # a flat shove spreads them less

    def test_a_hand_that_goes_for_a_body_lands_on_it(self):
        # It is not brushed aside by the very back it reaches for.
        from movement import Reach
        t=test_contacts.PlayerContactTests()
        rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),arms=(Reach('b',0.,1.),)*2),t.player(20.55,34.,0.,0.,(20.55,34.)),.8)
        for n in (0,1):
            held=next((tm for tm,p,_ in rows if p['a'].hands[n] and p['a'].hands[n].held),9.)
            self.assertLess(held,.25)

    def test_who_jumps_beside_a_rival_holds_him_off_as_bravely_as_he_is(self):
        from movement import Jump
        t=test_contacts.PlayerContactTests()
        def touches(bravery,gap):
            pair=[t.player(20.,y,0.,0.,(20.,y),bravery=bravery) for y in (34.,34.+gap)]
            def go(n,players): return {k:replace(p,jump=Jump(n/240+.5,2.8,.25,(0.,0.))) for k,p in players.items()} if n==72 else players
            rows=t.run_pair(*pair,1.3,go)
            return sum(bool(h and h.held) for tm,p,_ in rows for k in 'ab' if p[k].jump and tm>.8 for h in p[k].hands), max((h.pushed for _,p,_ in rows for k in 'ab' for h in p[k].hands if h),default=0.)
        # A few cm decide whether a hand gets there in one jump, so over several.
        held,given=zip(*(touches(1.,gap) for gap in (.5,.55,.6,.65,.7,.75)))
        self.assertGreater(sum(held)/len(held),30)
        self.assertGreater(max(given),1.)
        for gap in (.5,.65): self.assertEqual(touches(0.,gap)[0],0)

    def test_a_brave_jumper_leans_into_the_rival_beside_him(self):
        import physics as pc
        from tests.body_helpers import trunk_axis
        from movement import Jump
        t=test_contacts.PlayerContactTests()
        def lean(bravery,at=.8,**more):
            pair=[t.player(20.,y,0.,0.,(20.,y),bravery=b,**w) for y,b,w in ((34.,bravery,more),(34.75,0.,{}))]
            def go(n,players): return {k:replace(p,jump=Jump(at,2.8,.25,(0.,0.))) for k,p in players.items()} if n==round((at-.5)*240) else players
            rows=t.run_pair(*pair,at+.15,go); tm,p,_=rows[-1]
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True): up=trunk_axis(pc.body_zones('a',p['a'],tm))
            return math.degrees(math.atan2(up[1],up[2]))
        brave,timid=lean(1.,strength=85),lean(0.,strength=85)
        self.assertGreater(brave,timid+6.)
        self.assertLess(brave,25.)
        self.assertGreater(brave,lean(1.,strength=30)+1.)
        again=[lean(1.,at,strength=85) for at in (.8,.95,1.1)]
        self.assertGreater(max(again)-min(again),.5)     # no two alike

    def _guards(self, key='a', closes=1.5, faces=math.pi/2, arm='right'):
        """A side-on shielder's arms and the defender who comes in on it, from when their bodies are close."""
        import physics as pc
        from body import arm_joints
        from movement import BodyPose, Reach
        t=test_contacts.PlayerContactTests()
        shielder=replace(t.player(20.,34.,0.,0.,(20.,34.),faces,arms=(None,Reach('b',.5)) if arm=='right' else (Reach('b',.5),None)),pose=BodyPose(faces,(.1,.1),(.2,.25),((0.,.35),(0.,-.35)),.12))
        rows=t.run_pair(shielder,t.player(20.95,34.,-closes,0.,(18.,34.),math.pi),1.2); out=[]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for tm,p,_ in rows:
                mine,his=(pc.body_zones(k,p[k],tm) for k in 'ab'); trunk=[z for z in his if z.zone in ('torso','chest')]
                joints=arm_joints(mine,arm); fore=[z for z in mine if z.zone==arm+'_arm'][1]
                near=min(math.dist(joints[0],pc.nearest_part(z,joints[0]).centre)-z.radius for z in trunk)
                gap=min(m[3]-fore.radius-z.radius for z in trunk for m in pc.meeting(fore,z,9.))
                out.append((tm,p['a'].hands[arm=='right'],joints,near,gap,p['a']))
        return out

    def test_a_guarding_arm_folds_to_a_forearm_bar_as_the_body_closes(self):
        rows=[r for r in self._guards() if r[3]<.14]
        first=rows[0][0]; settled=[r for r in rows if r[0]>first+.25]
        self.assertGreater(len(settled),40)
        self.assertGreater(sum(bool(h and h.held) for _,h,*_ in settled)/len(settled),.9)
        for tm,hand,(shoulder,elbow,wrist),near,gap,_ in settled[::6]:
            upper,fore=(tuple(b-a for a,b in zip(*e)) for e in ((shoulder,elbow),(elbow,wrist)))
            bent=math.degrees(math.acos(sum(u*f for u,f in zip(upper,fore))/math.hypot(*upper)/math.hypot(*fore)))
            self.assertTrue(55<bent<140,(tm,bent))          # about square, as coached
            self.assertLess(gap,.03,tm)                     # the forearm is what touches
            self.assertGreater(gap,-.04,tm)

    def test_a_shielder_turns_side_on_to_bar_a_man_right_behind_it(self):
        # Coached: about 45 degrees or more side-on, the near arm bent across him.
        from body import trunk_turn, TRUNK_ROTATION
        from physics.constants import FLESH
        for arm,sign in (('left',1),('right',-1)):
            rows=self._guards(faces=math.pi,arm=arm,closes=.8); tm,hand,_,near,gap,player=next(r for r in rows if r[0]>.7)
            self.assertGreater(hand.bar,.9,arm); self.assertTrue(-FLESH['arm']-FLESH['chest']<gap<.04,(arm,gap)); self.assertTrue(hand.held,arm)
            waist=sign*trunk_turn(player.gait); hips=sign*math.remainder(player.facing-math.pi,math.tau)
            self.assertTrue(math.radians(15)<waist<=TRUNK_ROTATION+1e-9,(arm,waist))
            self.assertTrue(math.radians(45)<waist+hips<math.radians(90),(arm,waist,hips))
            # Its own turn, less what a push spins it.
            for a,b in zip(rows,rows[1:]): self.assertLess(abs(math.remainder(b[5].facing+trunk_turn(b[5].gait)-a[5].facing-trunk_turn(a[5].gait),math.tau)*240-b[5].spin),math.radians(500))
        # One beside it needs no such turn.
        self.assertTrue(all(r[5].side_on==0==r[5].gait.guard for r in self._guards()))

    def test_an_arm_folds_to_a_bar_without_a_jump(self):
        rows=self._guards()+self._guards(faces=math.pi)+self._guards(faces=math.pi,arm='left')
        for a,b in zip(rows,rows[1:]):
            if b[0]<a[0]: continue
            for n in (1,2): self.assertLess(math.dist(tuple(x-y for x,y in zip(a[2][n],a[2][0])),tuple(x-y for x,y in zip(b[2][n],b[2][0])))*240,12.,(b[0],n))

    def test_no_two_players_hold_their_hands_alike(self):
        from body import movement_style, GAIT_STYLES
        from movement import BodyPose
        styles=[movement_style(f'p{n}','textbook') for n in range(40)]
        # Braced, some open their hands and some make fists.
        self.assertLess(min(s.hand_brace for s in styles),.3); self.assertGreater(max(s.hand_brace for s in styles),.6)
        t=test_contacts.PlayerContactTests(); far=t.player(60.,10.,0.,0.,(60.,10.)); low=BodyPose(0.,(.1,.35),(.2,.25),((.05,.25),(.05,-.25)),.12)
        def curls(name):
            rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.),pose=low),far,1.5,lambda n,p: {**p,'a':replace(p['a'],gait=replace(p['a'].gait,style=movement_style(name,'textbook')))} if p['a'].gait else p)
            return [[w.curl for w in p['a'].wrists] for _,p,_ in rows][-120:]
        one,other=(curls(f'p{n}') for n in (min(range(40),key=lambda n: styles[n].hand_brace),max(range(40),key=lambda n: styles[n].hand_brace)))
        self.assertGreater(other[-1][0]-one[-1][0],.3)
        self.assertGreater(abs(one[-1][0]-one[-1][1]),.005)          # its two hands differ
        self.assertGreater(max(c[0] for c in one)-min(c[0] for c in one),.005)     # and are never quite still

    def test_fingers_open_rest_and_close(self):
        from body import fingers, HAND_LENGTH
        zones=test_body_shape.BodyShapeTests().body(); long=HAND_LENGTH*1.8
        reach={}
        for curl in (0.,.5,1.):
            all_five=fingers(zones,'left',1.8,(1.,0.,0.),curl); self.assertEqual(len(all_five),5)
            _,wrist,end,_=self._bends(zones,'left'); way=tuple((b-a)/math.dist(wrist,end) for a,b in zip(wrist,end))
            reach[curl]=max(sum((x-w)*v for x,w,v in zip(finger[-1],wrist,way)) for finger in all_five[1:])
            lengths=[sum(math.dist(a,b) for a,b in zip(f,f[1:])) for f in all_five]
            self.assertEqual(max(lengths[1:]),lengths[2])       # the middle one is the longest
        self.assertAlmostEqual(reach[0.],long,delta=.006)
        self.assertLess(reach[.5],.8*long); self.assertLess(reach[1.],.6*long)

    def test_the_turf_bends_a_falling_hand_back(self):
        # Filmed falls: wrists bent back about 80 degrees at most (50-110),
        # and no hand goes into the ground.
        from physics import body_zones
        t=test_contacts.PlayerContactTests(); most=[]
        def knock(tick,players):
            a=players['a']
            return {**players,'a':a.pushed((((a.mass*4/24,0.),1.05,0.),),tick/240,1/240)} if 48<=tick<72 else players
        rows=t.run_pair(t.player(20.,34.,0.,0.,(20.,34.)),t.player(60.,10.,0.,0.,(60.,10.)),1.6,knock)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            down=[(time,p['a']) for time,p,_ in rows if p['a'].dive is not None]
            self.assertTrue(down)
            for time,player in down[::2]:
                zones=body_zones('a',player,time)
                for side in ('left','right'):
                    bend,wrist,end,thick=self._bends(zones,side); most.append(bend)
                    self.assertGreater(min(wrist[2],end[2])-thick,-.002,(side,round(time,3)))
        self.assertTrue(40<max(most)<=110,max(most))
