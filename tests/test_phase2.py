"""Regression tests for Phase 2 integration, independent of motion calibration."""
from collections import Counter
from dataclasses import replace
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

import ball
from duels import ground_duel
from match.build_up import BuildUp
from match.duelling import Duelling


class Phase2Tests(TestCase):
    def test_recovery_commits_the_recovering_players_touch(self):
        match=Mock()
        match.clock=0.
        match.attacking=0
        match.defending=1
        match.line=[['a','b'],['d']]
        match.ball_state=ball.BallState((50.,34.,ball.BALL_RADIUS))
        match.physical_states={k:SimpleNamespace(position=(50.,34.)) for k in ('a','b','d')}
        match.eff.return_value=70
        match.cue.return_value=(.2,None)
        match.stability.return_value=.5
        match.limits={}
        initial=match.ball_state
        final=replace(initial,ticks=1)
        recovered=replace(initial,ticks=2)
        result=dict(terminal=None,controlled_by=None,last_touch='d',incidents=[],contacts=[],tackle_contacts=[])
        terminal=dict(kind='controlled',player='b',time=recovered.elapsed,position=recovered.position)
        match.shadow_recovery.return_value=(recovered,match.physical_states,dict(terminal=terminal,last_touch='b'))
        with patch('physics.trace_ground_duel',return_value=(final,match.physical_states,result)):
            frame,_,foul=BuildUp.resolve_build_up_duel(match,'a','d','standing',4)
        self.assertIsNone(foul)
        self.assertEqual((frame.holder,frame.last_touch),('b','b'))
        match.commit_physical_frame.assert_called_once_with(frame)

    def test_unresolved_duel_does_not_award_a_winner(self):
        stats={k:Counter() for k in ('a','d')}
        events=[]
        ground_duel(stats,1,events,'d','a','standing','unresolved')
        for player in stats.values():
            self.assertEqual(player['ground_duels_won'],0)
            self.assertEqual(player['tackle_contacts'],0)

    def test_missed_tackle_does_not_become_contact(self):
        match=Mock()
        match.line=[['a'],['d']]
        match.attacking=0
        match.defending=1
        chain=SimpleNamespace(carrier='a')
        frame=SimpleNamespace(holder='a',restart=None)
        result=dict(tackle_contacts=[])
        self.assertEqual(BuildUp.finish_build_up_duel(match,chain,frame,result,None,'d','standing',[50,34]),'continue')
        match.ground_duel.assert_called_once_with('d','a','standing','missed',recovery_player='a')

    def test_aerial_winner_requires_actual_header_and_close_rival(self):
        match=Mock()
        match.line=[['a'],['d','far']]
        match.clock=0.
        match.minute=1
        match.role.return_value='CB'
        match.stats={k:Counter() for k in ('a','d','far')}
        match.record=SimpleNamespace(counts=Counter(),aerials=[])
        control=ball.BodyControl('head',0.,.3,.8,(0.,0.))
        players={k:SimpleNamespace(control=control,airborne=lambda at: False) for k in ('d','far')}
        contact=dict(action='header',player='a',time=.1,position=(50.,34.,2.))
        def zones(k,*args):
            return [SimpleNamespace(zone='head',centre=(50.3 if k=='d' else 53.,34.,2.),radius=.12)]
        with patch('physics.body_zones',side_effect=zones):
            Duelling.physical_aerial_duel(match,contact,players,'cross')
        self.assertEqual(match.record.aerials[0]['winner'],'a')
        self.assertEqual(match.record.aerials[0]['loser'],'d')
        self.assertEqual(match.stats['far']['aerial_duels'],0)

    def test_a_beaten_rival_must_have_gone_up_for_the_ball(self):
        for jumped in (True,False):
            match=Mock()
            match.line=[['a'],['d']]; match.clock=0.; match.minute=1
            match.role.return_value='CB'
            match.stats={k:Counter() for k in ('a','d')}
            match.record=SimpleNamespace(counts=Counter(),aerials=[])
            players=dict(d=SimpleNamespace(control=None,airborne=lambda at: jumped))
            head=SimpleNamespace(zone='head',centre=(50.6,34.,2.),radius=.12)
            with patch('physics.body_zones',return_value=[head]):
                Duelling.physical_aerial_duel(match,dict(action='header',player='a',time=.1,position=(50.,34.,2.)),players,'high pass')
            self.assertEqual([e['loser'] for e in match.record.aerials],['d'] if jumped else [])


class DuelBystanderTests(TestCase):
    """Software behaviour: leaving distant players out of a duel's ticks does not lose or change them."""

    def test_distant_players_run_on_as_if_ticked(self):
        from unittest.mock import patch
        from movement import PhysicalPlayer, PlayerIntent
        from physics.duel import GroundDuel, trace_ground_duel
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        def at(x,y,to): return PhysicalPlayer((x,y,0.,0.),0.,PlayerIntent((x,y),0.,0.,0.)).target(to,0.,0.)
        players=dict(far=at(80.,60.,(60.,50.)),a=at(29.6,34.,(40.,34.)),d=at(33.,34.,(30.,34.)),near=at(31.,37.,(31.,34.)))
        start=ball.BallState((30.,34.,ball.BALL_RADIUS))
        def duel(): return trace_ground_duel(start,players,'a','d',target=(40.,34.),technique='standing',quality=dict(a=.7,d=.7),
                                             delays=dict(a=.2,d=.2),limits=limits,controlled_start=True)
        end,after,trace=duel()
        with patch.object(GroundDuel,'look_round',lambda self: None): whole_end,whole,whole_trace=duel()
        self.assertEqual(list(after),list(players))
        self.assertEqual((end,trace),(whole_end,whole_trace))
        for key in ('a','d','near'): self.assertEqual(after[key],whole[key])
        self.assertNotEqual(after['far'].position,players['far'].position)
        self.assertLess(max(abs(p-q) for p,q in zip(after['far'].position,whole['far'].position)),.01)   # 1 cm


class ChallengeRangeTests(TestCase):
    """Software behaviour: only players who are at the ball contest it."""

    def setUp(self):
        import random
        import engine
        from match import Match
        state=engine.new()
        h,a=engine.fixtures()[0][0]
        self.match=match=Match(state,h,a,random.Random(state['seed']),True,False,None,False,None,False)
        match.minute=1
        for t in (0,1):
            match.assignments[t]=match.assign(match.line[t],match.shapes[t])
            match.refresh(t)
        match.start_attack(True)
        self.outfield=[[k for k in match.line[t] if match.role(k)!='GK'] for t in (match.attacking,match.defending)]
        for i,side in enumerate(self.outfield):
            for j,k in enumerate(side): self.place(k,10.+8*j,5. if i else 63.)
        match.ball_state=ball.BallState((50.,34.,ball.BALL_RADIUS))
        self.carrier,self.defender=self.outfield[0][0],self.outfield[1][0]
        self.place(self.carrier,49.7,34.)

    def place(self,k,x,y):
        player=self.match.physical_players[k]
        self.match.physical_players[k]=replace(player,state=(x,y,0.,0.)).target((x,y),0.,self.match.clock)

    def test_a_distant_defender_cannot_challenge(self):
        self.assertIsNone(self.match.challenger(self.carrier))

    def test_the_nearest_defender_in_reach_challenges(self):
        self.place(self.defender,52.,34.)
        self.assertEqual(self.match.challenger(self.carrier),self.defender)

    def test_nobody_challenges_a_carrier_without_the_ball(self):
        self.place(self.defender,52.,34.)
        self.place(self.carrier,42.,34.)
        self.assertIsNone(self.match.challenger(self.carrier))

    def test_the_carrier_stays_with_the_ball_while_the_nearest_defender_closes(self):
        self.place(self.defender,58.,34.)
        self.match.movement_targets[self.match.attacking][self.carrier]=(80.,10.)
        self.match.close_on_ball(self.carrier)
        self.match.clock+=3.
        self.match.advance_shadow(self.match.clock,observe=False)
        at={k:self.match.physical_states[k].position for k in (self.carrier,self.defender)}
        self.assertLess(abs(at[self.carrier][0]-50.),1.3)
        self.assertLess(abs(at[self.defender][0]-50.),3.)
