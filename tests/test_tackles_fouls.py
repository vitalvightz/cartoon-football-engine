"""Tackles, fouls and the referee."""
import inspect
import ball
import math
import unittest
from tests import test_ball_control
from tests.swap import source


class PhysicalFoulTests(unittest.TestCase):
    def incident(self, **changes):
        return dict(dict(time=120.2,player='d',victim='a',technique='poke',
                         zone='left_shin',closing_speed=1.2,position=(70,34,.3),
                         ball_position=(70.5,34,.11),lateral=1.,swing_start=120.1),**changes)

    def judgement(self, incident, touches=()):
        from discipline import physical_challenge
        return physical_challenge(incident,touches,time_origin=120.,defending_team=1)

    def test_ball_first_and_late_contact(self):
        touch=dict(player='d',action='tackle_contact',time=.15)
        self.assertIsNone(self.judgement(self.incident(),[touch]))
        touch['time']=.25
        foul=self.judgement(self.incident(),[touch])
        self.assertEqual(foul['severity'],'careless')
        self.assertIsNone(foul['card'])
        self.assertEqual(foul['restart'],('direct_free_kick',0))
        touch['time']=.05 # prior swing cannot excuse the new challenge
        self.assertIsNotNone(self.judgement(self.incident(),[touch]))

    def test_dangerous_ball_first_and_penalty(self):
        touch=dict(player='d',action='tackle_contact',time=.15)
        for speed,card in ((3.2,'yellow'),(5.2,'red')):
            foul=self.judgement(self.incident(closing_speed=speed,position=(90,34,.4)),[touch])
            self.assertTrue(foul['ball_first'])
            self.assertEqual(foul['card'],card)
            self.assertEqual(foul['restart'],('penalty',0))

    def test_shoulder_and_advantage(self):
        from discipline import physical_advantage
        self.assertIsNone(self.judgement(self.incident(technique='shoulder')))
        foul=self.judgement(self.incident(technique='shoulder',lateral=.1))
        self.assertEqual(foul['severity'],'careless')
        result=dict(terminal=None,controlled_by='a',possession=())
        final=ball.BallState((73,34,.11))
        self.assertTrue(physical_advantage(foul,result,final,{'a'},0))
        self.assertFalse(physical_advantage(foul,dict(result,controlled_by='d'),final,{'a'},0))
        self.assertFalse(physical_advantage(dict(foul,card='red'),result,final,{'a'},0))

    def test_body_broad_phase_matches_unculled_clock(self):
        from dataclasses import replace
        from movement import PhysicalPlayer, Jump
        from physics import advance_tick, build_dive
        limits=test_ball_control.ContinuousExecutionTests.limits
        close=PhysicalPlayer.stationary(0,0,50/105,120)
        dive=build_dive('d',close,120.,2.,(1.,0.),2.)
        players={'close':close,'jump':replace(close,jump=Jump(119.9,2.,.25)),
                 'dive':replace(close,dive=dive), 'far':PhysicalPlayer.stationary(1,.8,.2,120)}
        for initial in (ball.BallState((49.68,34,1.17),(37.5,0,0)),
                        ball.BallState((40,34,.112),(40.,0,-3.)),
                        ball.BallState((49.6,34,.3),(6.,0,0))):
            state=initial
            for _ in range(6):
                a=advance_tick(state,players,limits=limits,body_contacts=True,time_origin=120.)
                b=advance_tick(state,players,limits=limits,body_contacts=True,time_origin=120.,cull=False)
                self.assertEqual(a,b)
                state,players,events=a
                if any(e['kind']=='player_contact' for e in events): break


class TackleTechniqueTests(unittest.TestCase):
    limits=test_ball_control.ContinuousExecutionTests.limits

    def plan(self,technique,x=51.,velocity=0.):
        from dataclasses import replace
        from movement import PhysicalPlayer
        from physics import plan_ground_touch
        player=PhysicalPlayer.stationary(1,0,1-x/105,0)
        player=replace(player,state=(*player.position,velocity,0.))
        state=ball.BallState((50.,34.171,ball.BALL_RADIUS))
        planned=plan_ground_touch(state,player,'d',(-1.,0.),action='tackle_contact',
            quality=1,delay=0,limits=self.limits,time_origin=0,surface=ball.DEFAULT_SURFACE,
            technique=technique)
        return state,planned

    def test_tackle_types_change_execution_not_probability(self):
        plans={name:self.plan(name,50.4)[1].control for name in ('standing','poke','block','recovery')}
        self.assertTrue(all(plans.values()))
        self.assertLess(plans['poke'].sweep.duration,plans['standing'].sweep.duration)
        self.assertLess(plans['block'].sweep.max_speed,plans['standing'].sweep.max_speed)
        self.assertGreater(plans['standing'].crouch,plans['poke'].crouch)
        self.assertGreater(plans['recovery'].sweep.duration,plans['standing'].sweep.duration)

    def test_slide_contact_and_grounded_geometry(self):
        from physics import body_zones,trace_live_pass
        state,player=self.plan('sliding')
        self.assertIsNotNone(player.dive)
        final,_,event=trace_live_pass(state,{'d':player},limits=self.limits,time_origin=0,
                                    stop_at_rest=False,max_ticks=120)
        self.assertEqual(event['action'],'tackle_contact')
        self.assertLess(final.elapsed,player.dive.ready_at)
        at=player.dive.landing_at
        snapshot=player.advance(0,at,**self.limits)
        zones=body_zones('d',snapshot,at)
        self.assertLess(max(z.centre[2] for z in zones),.6)
        self.assertTrue(all(z.centre[2]>=z.radius-1e-9 for z in zones))
        self.assertIsNone(self.plan('sliding',55)[1].dive)

    def test_slide_friction_recovery_and_convergence(self):
        from dataclasses import replace
        from movement import Dive,PhysicalPlayer,GRAVITY
        player=PhysicalPlayer.stationary(0,0,.5,0)
        decel=.5*GRAVITY
        slide=Dive(0,0,(-1.,0.),math.pi/(2*.18),.18,1.1,decel)
        player=replace(player,state=(*player.position,4.,0.),dive=slide).target((52.5,60),math.pi/2,0)
        time=.5
        whole=player.advance(0,time,**self.limits)
        split=player
        for k in range(120): split=split.advance(k/240,(k+1)/240,**self.limits)
        self.assertLess(math.dist(whole.state,split.state),1e-9)
        self.assertAlmostEqual(whole.state[2],4-decel*time)
        self.assertAlmostEqual(whole.position[0],52.5+4*time-.5*decel*time*time)
        self.assertEqual(whole.position[1],34.)
        stopped=whole.advance(time,slide.ready_at,**self.limits)
        self.assertEqual(stopped.state[2:],(0.,0.))
        recovered=stopped.advance(slide.ready_at,slide.ready_at+.5,**self.limits)
        self.assertGreater(recovered.position[1],34.)

    def test_shoulder_strength_balance_change_physical_response(self):
        from movement import PhysicalPlayer
        from physics import trace_ground_duel
        from dataclasses import replace
        a=PhysicalPlayer.stationary(0,0,50/105,0)
        d=PhysicalPlayer.stationary(1,0,1-50.4/105,0)
        d=replace(d,state=(*d.position,-2.,0.))
        initial=ball.BallState((50.28,34.171,ball.BALL_RADIUS))
        states=[]
        for stability in (0.,1.):
            # The body itself carries both ratings where real contact is on.
            d=replace(d,strength=99*stability,balance=99*stability)
            _,players,result=trace_ground_duel(initial,{'a':a,'d':d},'a','d',
                target=(56,34),technique='shoulder',quality={'a':1,'d':1},delays={'a':.05,'d':.15},
                limits=self.limits,max_ticks=48,stability={'a':.5,'d':stability})
            self.assertTrue(result['incidents'])
            states.append(players['a'].state)
        self.assertNotEqual(states[0],states[1])


class DirtinessTests(unittest.TestCase):
    """Dirtiness sets what a player means to do, not what his body can do or
    what the referee makes of it."""
    def will(self, kind='shirt pull', judgement=.75, composure=.7, **how):
        from discipline import temptation
        character=dict(dirtiness=8,professionalism=14,temperament=14,aggression=55)
        context={k:how.pop(k) for k in ('booked','stake','own_box') if k in how}
        return temptation({**character,**how},kind,judgement=judgement,composure=composure,**context)

    def test_each_trait_moves_the_will_to_break_the_rules(self):
        usual=self.will()
        self.assertGreater(self.will(dirtiness=19),usual); self.assertLess(self.will(dirtiness=1),usual)
        self.assertGreater(self.will(aggression=90),usual); self.assertGreater(self.will(temperament=4),usual)
        self.assertLess(self.will(professionalism=20),usual)
        # Never certain, never out of the question.
        self.assertLess(self.will(dirtiness=20,professionalism=5,temperament=4,aggression=90)*.14,1.)
        self.assertGreater(self.will(dirtiness=0),0.)
        # Temper matters more to a kick off the ball than to a dive.
        hot=lambda kind: self.will(kind,temperament=4)/self.will(kind)
        self.assertGreater(hot('off-ball retaliation'),hot('simulation'))

    def test_punishment_and_the_match_weigh_on_it(self):
        for kind in ('tactical trip','shirt pull','deliberate handball','simulation'):
            self.assertLess(self.will(kind,booked=True),self.will(kind))
            self.assertGreater(self.will(kind,stake=1.),self.will(kind))
        self.assertLess(self.will('holding',own_box=True),self.will('holding'))
        # Good decisions mind the booking more; without composure it is forgotten late on.
        minds=lambda **how: self.will(booked=True,**how)/self.will(**how)
        self.assertLess(minds(judgement=.95),minds(judgement=.3))
        self.assertGreater(minds(stake=1.,composure=.3),minds(stake=1.,composure=.95))

    def test_the_referee_and_the_body_do_not_know_who_is_dirty(self):
        import discipline, movement, physics
        self.assertEqual(list(inspect.signature(discipline.sees).parameters),['kind','strictness','roll'])
        for judge in (discipline.physical_challenge,discipline.arm_challenge,discipline.foul_type):
            self.assertNotIn('dirt',source(judge))
        for body in (movement,physics): self.assertNotIn('dirtiness',source(body))
        self.assertTrue(discipline.sees('shirt pull',1.,.6)); self.assertFalse(discipline.sees('shirt pull',1.,.8))


class Law12FactsTests(unittest.TestCase):
    def test_foul_restart_uses_offence_location_and_type(self):
        from discipline import law12_decision as decide
        for team, own_line in ((0,0.),(1,105.)):
            way=1 if team==0 else -1
            box=(own_line+way*16.5,34.)  # penalty-area line belongs to the area
            outside=(own_line+way*16.51,34.)
            with self.subTest(team=team):
                for point, restart in ((box,'penalty'),(outside,'direct_free_kick')):
                    for severity,card in (('careless',None),('reckless','yellow'),('excessive','red')):
                        self.assertEqual(decide(team,point,'direct_foul',severity=severity),dict(restart=(restart,1-team),card=card))
                self.assertEqual(decide(team,box,'indirect_foul')['restart'],('indirect_free_kick',1-team))
                self.assertEqual(decide(team,box,'keeper_handling')['restart'],('indirect_free_kick',1-team))
                self.assertEqual(decide(team,box,'keeper_time'),dict(restart=('corner',1-team),card=None))
                self.assertEqual(decide(team,box,'direct_foul',severity='excessive',ball_in_play=False),dict(restart=None,card='red'))

    def test_handball_and_keeper_restrictions_from_evidence(self):
        from discipline import handball_offence as hand, keeper_illegal_handling as keeper
        self.assertFalse(hand())   # contact alone (including a teammate's accidental contact)
        self.assertTrue(hand(deliberate=True))
        self.assertTrue(hand(unjustified_enlargement=True))
        self.assertTrue(hand(scorer_direct_or_immediate=True))
        self.assertFalse(keeper())
        self.assertTrue(keeper(teammate_kick=True))
        self.assertTrue(keeper(direct_teammate_throw=True))
        self.assertFalse(keeper(teammate_kick=True,attempted_clearance=True))
        self.assertTrue(keeper(released_without_other_touch=True,attempted_clearance=True))

    def test_dogso_spa_penalty_and_advantage_sanctions(self):
        from discipline import law12_decision as decide
        box=(95.,34.); outside=(80.,34.)
        def card(p,kind='direct_foul',**facts): return decide(1,p,kind,**facts)['card']
        self.assertEqual(card(outside,opportunity='dogso',challenge_for_ball=True),'red')
        self.assertEqual(card(box,opportunity='dogso',challenge_for_ball=True),'yellow')
        self.assertEqual(card(box,opportunity='dogso',challenge_for_ball=False),'red')
        self.assertEqual(card(box,'deliberate_handball',opportunity='dogso'),'red')
        self.assertEqual(card(box,'non_deliberate_handball',opportunity='dogso'),'yellow')
        self.assertEqual(card(outside,'non_deliberate_handball',opportunity='dogso'),'red')
        self.assertIsNone(card(box,opportunity='spa',challenge_for_ball=True))
        self.assertEqual(card(box,opportunity='spa',challenge_for_ball=False),'yellow')
        self.assertIsNone(card(box,'non_deliberate_handball',opportunity='spa'))
        self.assertEqual(card(outside,opportunity='dogso',advantage=True),'yellow')
        self.assertIsNone(card(outside,opportunity='dogso',advantage=True,goal_scored=True))
        self.assertEqual(card(outside,opportunity='dogso',advantage=True,goal_scored=True,severity='reckless'),'yellow')
        self.assertEqual(card(outside,opportunity='dogso',advantage=True,goal_scored=True,severity='excessive'),'red')
        self.assertIsNone(card(outside,opportunity='spa',advantage=True))
        self.assertEqual(decide(1,box,'direct_foul',advantage=True)['restart'],None)
        self.assertEqual(decide(1,box,'direct_foul',advantage=False)['restart'],('penalty',0))

    def test_existing_caution_dismissal_and_minimum_roster(self):
        from discipline import caution_player, dismiss, minimum_players_met
        players={k:dict(name=k,ban=0,yellows=0) for k in ('a','b')}
        stats={k:dict(yellow=0,second_yellow=0,red=0,straight_red=0) for k in players}
        line=[['a'],['b']]; events=[]; sides=['home','away']
        self.assertFalse(caution_player(stats,players.get,events,1,sides,line,'a',0,'reckless'))
        self.assertTrue(caution_player(stats,players.get,events,2,sides,line,'a',0,'reckless'))
        self.assertEqual((stats['a']['yellow'],stats['a']['red'],stats['a']['second_yellow']),(2,1,1))
        self.assertNotIn('a',line[0])
        dismiss(stats,players.get,events,3,sides,line,'b',1,'serious foul play')
        self.assertEqual((stats['b']['straight_red'],stats['b']['red']),(1,1))
        self.assertNotIn('b',line[1])
        self.assertTrue(minimum_players_met((7,11)))
        self.assertFalse(minimum_players_met((6,11)))
        self.assertTrue(minimum_players_met((6,11),temporarily_excused=(1,0)))
