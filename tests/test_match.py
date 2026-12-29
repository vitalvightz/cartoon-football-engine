"""Short physical matches."""
import ball
import math
import unittest
from tests import test_ball_control
from unittest.mock import patch


class RestartLawTests(unittest.TestCase):
    def test_restart_spots_in_both_directions(self):
        from match.restarts import restart_spot
        # IFAB Laws 1, 8, 14–17: metres, the goal area is 5.5 m deep.
        for team, own, far in ((0,0.,105.),(1,105.,0.)):
            way=1 if team==0 else -1
            with self.subTest(team=team):
                self.assertEqual(restart_spot('kick_off',team,(own,5.)),(52.5,34.))
                self.assertEqual(restart_spot('goal_kick',team,(own,5.)),(own+way*5.5,34.))
                self.assertEqual(restart_spot('penalty',team,(far,5.)),(far-way*11.,34.))
                self.assertEqual(restart_spot('corner',team,(far+way*.11,-.11)),(far,0.))
                self.assertEqual(restart_spot('corner',team,(far+way*.11,68.11)),(far,68.))
                self.assertEqual(restart_spot('throw_in',team,(40.,-.11)),(40.,0.))
                self.assertEqual(restart_spot('throw_in',team,(70.,68.11)),(70.,68.))


    def test_normal_restart_position_restrictions(self):
        from match.restarts import restart_player_ready as ready
        # Mirror every case; non-takers, excluding defending keeper at penalties.
        for team in (0,1):
            mirror=lambda p: p if team==0 else (105.-p[0],68.-p[1])
            def check(kind,spot,player_team,position,want):
                with self.subTest(team=team,kind=kind,position=position):
                    self.assertEqual(ready(kind,team,mirror(spot),team if player_team==0 else 1-team,mirror(position)),want)
            check('kick_off',(52.5,34.),0,(50.,34.),True)
            check('kick_off',(52.5,34.),0,(53.,34.),False)
            check('kick_off',(52.5,34.),1,(61.65,34.),True)
            check('kick_off',(52.5,34.),1,(60.,34.),False)
            check('goal_kick',(5.5,34.),1,(16.5,34.),False)
            check('goal_kick',(5.5,34.),1,(16.51,34.),True)
            check('goal_kick',(5.5,34.),0,(9.,34.),True)
            check('corner',(104.89,.11),1,(95.,0.),False)
            check('corner',(104.89,.11),1,(94.8,0.),True)
            check('throw_in',(40.,.11),1,(40.,1.99),False)
            check('throw_in',(40.,.11),1,(40.,2.),True)
            check('direct_free_kick',(30.,34.),1,(38.,34.),False)
            check('direct_free_kick',(30.,34.),1,(40.,34.),True)
            check('direct_free_kick',(5.,34.),1,(15.,34.),False)
            check('indirect_free_kick',(99.5,34.),1,(105.,34.),True)
            check('indirect_free_kick',(99.5,34.),1,(104.9,34.),False)
            check('penalty',(94.,34.),0,(84.,34.),True)
            check('penalty',(94.,34.),0,(84.9,34.),False)
            check('penalty',(94.,34.),1,(95.,60.),False)
            check('penalty',(94.,34.),1,(94.,60.),False)
            check('dropped_ball',(50.,34.),0,(53.9,34.),False)
            check('dropped_ball',(50.,34.),1,(54.,34.),True)


    def test_dropped_ball_recipient_and_interference(self):
        from match.restarts import dropped_ball_restart as drop
        for team in (0,1):
            goal_x=5. if team==0 else 100.
            with self.subTest(team=team):
                self.assertEqual(drop((goal_x,34.),1-team,possession_team=1-team),(team,(goal_x,34.),True))
                self.assertEqual(drop((50.,34.),1-team,possession_team=team),(team,(50.,34.),False))
                self.assertEqual(drop((50.,34.),team),(team,(50.,34.),False))
                self.assertEqual(drop((goal_x,34.),1-team,possession_team=team,interference_at=(50.,34.)),(team,(50.,34.),False))

    def test_repeat_touch_and_countdown_consequences(self):
        from match.restarts import restart_double_touch, delayed_restart
        for team in (0,1):
            with self.subTest(team=team):
                for kind in ('kick_off','goal_kick','corner','throw_in','direct_free_kick','indirect_free_kick','penalty'):
                    self.assertEqual(restart_double_touch(kind,team),('indirect_free_kick',1-team))
                self.assertIsNone(restart_double_touch('dropped_ball',team))
                self.assertEqual(restart_double_touch('penalty',team,accidental_penalty=True,scored=True),('penalty',team))
                self.assertEqual(restart_double_touch('penalty',team,accidental_penalty=True,scored=False),('indirect_free_kick',1-team))
                self.assertEqual(delayed_restart('throw_in',team),('throw_in',1-team))
                self.assertEqual(delayed_restart('goal_kick',team),('corner',1-team))
                with self.assertRaises(ValueError): delayed_restart('corner',team)

    def test_existing_match_uses_the_legal_goal_kick_spot(self):
        import engine, random
        from match import Match
        from match.state import Attack
        home,away=engine.fixtures()[0][0]
        match=Match(engine.new(),home,away,random.Random(0),True,False,None,True,None,False)
        match.minute=1
        for team, spot in ((0,(5.5,34.)),(1,(99.5,34.))):
            with self.subTest(team=team):
                match.attack=Attack()
                match.attack.from_restart=('goal_kick',team,'test')
                match.attack.goal_kick=team
                match.restart_play()
                self.assertEqual(match.ball_state.position[:2],spot)

    def test_attacking_indirect_free_kick_inside_goal_area(self):
        from match.restarts import restart_spot
        # Law 13: move to the closest point of the goal-area line parallel to goal.
        for team, far, way in ((0,105.,1),(1,0.,-1)):
            with self.subTest(team=team):
                self.assertEqual(restart_spot('indirect_free_kick',team,(far-way*1.,40.)),(far-way*5.5,40.))
                self.assertEqual(restart_spot('indirect_free_kick',team,(far-way*6.,40.)),(far-way*6.,40.))
                self.assertEqual(restart_spot('indirect_free_kick',team,(far-way*1.,44.)),(far-way*1.,44.))
                self.assertEqual(restart_spot('indirect_free_kick',1-team,(far-way*1.,40.)),(far-way*1.,40.))
                self.assertEqual(restart_spot('direct_free_kick',team,(50.,30.)),(50.,30.))


class PhysicalFrameTests(unittest.TestCase):
    limits=test_ball_control.ContinuousExecutionTests.limits

    def received_frame(self):
        from physics import PhysicalFrame
        player,_,(end,players,terminal,_)=test_ball_control.PhysicalControlTests().receive(2,1)
        initial=ball.BallState((51.,34.171,ball.BALL_RADIUS),(-2.,0.,0.))
        return PhysicalFrame.from_trace(initial,end,{'p':player},players,terminal,
                                        time_origin=100.,last_touch='p',teams={'p':0})

    def test_controlled_reception_then_physical_launch_preserves_state(self):
        from physics import PhysicalFrame,trace_live_pass
        frame=self.received_frame()
        self.assertEqual(frame.holder,'p')
        launch,origin=frame.launch('p',(35.,0.,2.))
        self.assertEqual(launch.position,frame.ball.position)
        self.assertEqual(origin,frame.clock)
        end,players,terminal=trace_live_pass(launch,frame.players,limits=self.limits,
                                             time_origin=origin,passer='p')
        next_frame=PhysicalFrame.from_trace(launch,end,frame.players,players,terminal,
                                           time_origin=origin,last_touch='p',teams={'p':0})
        self.assertGreater(next_frame.clock,frame.clock)
        self.assertIsNone(next_frame.holder)
        self.assertEqual(next_frame.restart,ball.boundary_restart(terminal,0))
        with self.assertRaises(ValueError): next_frame.launch('p',(10.,0.,0.))
        self.assertEqual(frame.players['p'].position,players['p'].position)

    def test_loose_ball_preserves_fractional_clock_and_momentum(self):
        from physics import PhysicalFrame,advance_tick
        from movement import PhysicalPlayer
        player=PhysicalPlayer.stationary(0,0,10/105,120).target((12,34),0,120)
        initial=ball.BallState((50,34,1),(3.,0.,0.),ticks=1,tick_fraction=.5)
        players={'p':player}
        state,updated,events=advance_tick(initial,players,limits=self.limits,time_origin=120.)
        frame=PhysicalFrame.from_trace(initial,state,players,updated,None,time_origin=120.,
                                        last_touch='p',teams={'p':0})
        self.assertIsNone(frame.holder)
        self.assertIsNone(frame.restart)
        with self.assertRaises(ValueError): frame.launch('p',(5.,0.,0.))
        with self.assertRaises(TypeError): frame.players['p']=player
        end,after,_=advance_tick(frame.ball,frame.players,limits=self.limits,time_origin=frame.time_origin)
        expected,expected_players,_=advance_tick(state,updated,limits=self.limits,time_origin=120.)
        self.assertEqual((end,after),(expected,expected_players))
        self.assertAlmostEqual(frame.clock,120.+state.elapsed)

    def test_reject_disconnected_frames(self):
        from physics import PhysicalFrame
        frame=self.received_frame()
        terminal=dict(kind='controlled',player='p',time=frame.ball.elapsed,position=frame.ball.position)
        with self.assertRaises(ValueError):
            PhysicalFrame.from_trace(frame.ball,frame.ball,frame.players,{},terminal,time_origin=100.,last_touch='p',teams={'p':0})
        with self.assertRaises(ValueError):
            PhysicalFrame.from_trace(frame.ball,frame.ball,frame.players,frame.players,
                    dict(terminal,position=(1.,1.,.11)),time_origin=100.,last_touch='p',teams={'p':0})
        with self.assertRaises(ValueError): frame.launch('other',(5.,0.,0.))


class BoundedPhysicalMatchTests(unittest.TestCase):
    def test_consecutive_actions_preserve_ownership_clock_and_roster(self):
        import engine, random
        from copy import deepcopy
        state=engine.new()
        before=deepcopy(state)
        rng=random.Random(2)
        rng_before=rng.getstate()
        h,a=engine.fixtures()[0][1]
        frames=[]
        launch=engine.PhysicalFrame.launch
        def observe(frame,*args,**kwargs):
            frames.append(frame)
            return launch(frame,*args,**kwargs)
        with patch.object(engine.PhysicalFrame,'launch',observe):
            result=engine.match(state,h,a,rng,physical_pass_limit=4,physical_possession_phase=False)
        self.assertEqual(state,before)
        self.assertEqual(rng.getstate(),rng_before)
        self.assertEqual(result['mode'],'physical_pass_validation')
        actions=result['actions']
        self.assertEqual(len(actions),4)
        self.assertTrue(any(event['completed'] for event in actions))
        self.assertTrue(all(event['actual_holder']!=event['player_id'] for event in actions))
        self.assertEqual(actions[0]['restart_type'],'kick_off')
        self.assertEqual(actions[0]['wyscout_event_name'],'Pass')
        for event in actions:
            if event['completed']:
                self.assertEqual(event['recipient_id'],event['actual_holder'])
                self.assertEqual(event['actual_holder'].split('/')[0],event['player_id'].split('/')[0])
                self.assertNotEqual(event['actual_holder'],event['player_id'])
        self.assertEqual(result['stop_reason'],'pass_limit')
        self.assertEqual(result['holder'],actions[-1]['actual_holder'])
        self.assertEqual(len(frames),len(actions))
        # At kickoff all bodies are in their own half and opponents clear
        # the 9.15 m centre circle; clipping multiple rows cannot overlap them.
        kickoff=frames[0]
        team=kickoff.holder.split('/')[0]
        for key,player in kickoff.players.items():
            x,y=player.position
            if key.startswith(h+'/'):
                self.assertLessEqual(x,52.5+1e-8)
            else:
                self.assertGreaterEqual(x,52.5-1e-8)
            if not key.startswith(team+'/'):
                self.assertGreaterEqual(math.dist((x,y),(52.5,34)),9.15-1e-8)
            for other in kickoff.players:
                if other!=key:
                    self.assertGreaterEqual(math.dist(player.position,kickoff.players[other].position),.486-1e-8)
        self.assertEqual(result['reset_counts'],{'kick_off':1})

        self.assertEqual(len(result['players']),22)
        for index,(event,frame) in enumerate(zip(actions,frames)):
            self.assertEqual(len(frame.players),22)
            self.assertEqual(event['player_id'],frame.holder)
            self.assertGreaterEqual(math.dist(frame.players[frame.holder].position,
                                              frame.players[event['intended_receiver']].position),.486)
            self.assertEqual(event['physical_start'],frame.ball.position)
            self.assertEqual(event['start_clock'],frame.clock)
            self.assertAlmostEqual(event['intended_distance'],math.dist(event['physical_start'][:2],event['intended_target']))
            self.assertGreaterEqual(event['passer_nearest_defender'],0.)
            if event['first_contact'] and event['first_contact']['kind']=='player_contact':
                self.assertTrue(all(math.isfinite(v) for v in event['first_contact_velocity']))
                self.assertLessEqual(event['start_clock']+event['first_contact']['time'],event['physical_clock']+1e-8)
            self.assertGreater(event['physical_clock'],frame.clock)
            if index:
                previous=actions[index-1]
                self.assertEqual(event['player_id'],previous['actual_holder'])
                self.assertEqual(event['physical_start'],previous['physical_end'])
                self.assertEqual(event['start_clock'],previous['physical_clock'])
                self.assertEqual(set(frame.players),set(frames[index-1].players))
                for key,player in frame.players.items():
                    prior=frames[index-1].players[key]
                    # Each body is bounded by its own top speed (individual limits).
                    self.assertLessEqual(math.dist(player.position,prior.position),
                                         (prior.capacity or {'top':8})['top']*(frame.clock-frames[index-1].clock)+1e-6)
        self.assertEqual(result['ball']['position'],actions[-1]['physical_end'])
        self.assertEqual(result['clock'],actions[-1]['physical_clock'])
        for key,player in result['players'].items():
            self.assertTrue(all(math.isfinite(v) for v in (*player['state'],player['facing'])))
            self.assertLessEqual(math.dist(player['state'][:2],frames[-1].players[key].position),
                                 (frames[-1].players[key].capacity or {'top':8})['top']*(result['clock']-frames[-1].clock)+1e-6)

    def test_physical_possession_phase_advances_shared_clock_after_kickoff(self):
        import engine, random
        h,a=engine.fixtures()[0][0]
        frames=[]; launch=engine.PhysicalFrame.launch
        def observe(frame,*args,**kwargs):
            frames.append(frame)
            return launch(frame,*args,**kwargs)
        with patch.object(engine.PhysicalFrame,'launch',observe):
            result=engine.match(engine.new(),h,a,random.Random(0),physical_pass_limit=2,physical_possession_phase=True)
        self.assertGreaterEqual(len(frames),2)
        self.assertEqual(frames[0].clock,result['actions'][0]['start_clock'])
        self.assertGreater(frames[1].clock,result['actions'][0]['physical_clock'])
        self.assertEqual(frames[1].holder,result['actions'][0]['actual_holder'])
        self.assertLessEqual(math.dist(frames[1].ball.position[:2],frames[1].players[frames[1].holder].position),1.2)

    def test_actual_touchline_exit_sets_correct_restart(self):
        import engine,random
        h,a=engine.fixtures()[0][0]
        launch=engine.PhysicalFrame.launch
        launch_frames=[]
        # Force an overhit delivery, not its outcome; use the real shared solver.
        # Towards the touchline no defender can reach first: with individual
        # movement limits a quick defender intercepts the overhit to the other side.
        def overhit(frame,kicker,velocity):
            launch_frames.append(frame)
            return launch(frame,kicker,(0.,-35.,0.))
        with patch.object(engine.PhysicalFrame,'launch',overhit):
            result=engine.match(engine.new(),h,a,random.Random(0),physical_pass_limit=3)
            replay=engine.match(engine.new(),h,a,random.Random(0),physical_pass_limit=3)
        key=lambda r: (r['stop_reason'],r['actions'],r['restart_setups'],r['physical_frame'])
        self.assertEqual(key(result),key(replay))
        self.assertNotEqual(result['stop_reason'],'restart_unresolved')
        self.assertEqual(len(result['actions']),3)
        self.assertGreaterEqual(len(result['restart_setups']),1)
        event=next(e for e in result['actions'] if e['restart'] is not None)
        self.assertEqual(event['terminal']['kind'],'touchline')
        last_team=0 if event['last_touch'].startswith(h+'/') else 1
        self.assertEqual(event['restart'],('throw_in',1-last_team))
        after_restart=next(frame for frame in launch_frames if frame.clock==result['restart_setups'][0]['restart_clock'])
        self.assertEqual(after_restart.holder,result['restart_setups'][0]['taker'])
        self.check_ready_players(after_restart,result['restart_setups'][0],h)
        frame=result['physical_frame']
        self.assertEqual(frame.clock,result['clock'])
        self.assertIsNone(frame.restart)
        self.assertEqual(set(frame.players),set(result['players']))
        self.assertEqual(frame.last_touch,result['last_touch'])
        self.assertGreaterEqual(frame.clock,event['start_clock'])
        y=result['restart_setups'][-1]['spot'][1]
        self.assertTrue(ball.BALL_RADIUS<=y<=68-ball.BALL_RADIUS)
        restart_team=result['restart_setups'][-1]['team']
        opponent=a if restart_team==0 else h
        self.assertTrue(all(math.dist(player.position,result['restart_setups'][-1]['spot'])>=1.98
                            for key,player in frame.players.items() if key.startswith(opponent+'/') and not key.endswith('/GK')))
        self.assertEqual(result['reset_counts'],{'kick_off':1})

    def check_ready_players(self,frame,setup,home):
        from match.restarts import restart_player_ready
        for key,player in frame.players.items():
            if key!=setup['taker']:
                self.assertTrue(restart_player_ready(setup['kind'],setup['team'],setup['spot'],
                                                     0 if key.startswith(home+'/') else 1,player.position),
                                (setup['kind'],key,player.position))

    def check_restarts_resume_on_persistent_clock(self,seed,kinds,at_goal=False):
        import engine,random
        h,a=engine.fixtures()[0][0]; launch=engine.PhysicalFrame.launch; launches=[]
        def overhit(frame,kicker,velocity):
            launches.append(frame)
            if at_goal and len(launches)%3==1:       # the first of each run of three, lofted
                x,y=105-frame.ball.position[0],34-frame.ball.position[1]; far=math.hypot(x,y)
                return launch(frame,kicker,(35*x/far,35*y/far,9.))
            return launch(frame,kicker,(35.,0.,0.))
        with patch.object(engine.PhysicalFrame,'launch',overhit):
            result=engine.match(engine.new(),h,a,random.Random(seed),physical_pass_limit=3)
            first_launches=tuple(launches)
            replay=engine.match(engine.new(),h,a,random.Random(seed),physical_pass_limit=3)
        self.assertEqual([setup['kind'] for setup in result['restart_setups']],kinds)
        self.assertEqual([(e['terminal']['kind'],e['restart']) for e in result['actions']],
                         [(e['terminal']['kind'],e['restart']) for e in replay['actions']])
        self.assertEqual(result['restart_setups'],replay['restart_setups'])
        self.assertEqual(len(first_launches),3)
        resumed_any=False
        for setup in result['restart_setups']:
            if setup['kind']=='goal_kick':
                self.assertEqual(tuple(setup['spot']),(5.5 if setup['team']==0 else 99.5,34.))
            # The next physical launch after a restart resumes it, on the
            # same persistent clock, by its taker.
            resumed=next((f for f in first_launches if f.clock==setup['restart_clock']),None)
            if resumed is None: continue
            resumed_any=True
            self.assertEqual(resumed.holder,setup['taker'])
            self.check_ready_players(resumed,setup,h)
            self.assertEqual(set(resumed.players),set(result['players']))
        self.assertTrue(resumed_any)
        self.assertEqual(result['physical_frame'].clock,result['clock'])
        self.assertEqual(result['physical_frame'].holder,result['holder'])
        self.assertIsNone(result['physical_frame'].restart)


    # Which seed gives which restarts changes with the engine: if one no longer does, find another.
    def test_corner_and_goal_kick_resume_on_persistent_clock(self):
        self.check_restarts_resume_on_persistent_clock(9,['corner','goal_kick'])

    def test_goal_and_kick_off_resume_on_persistent_clock(self):
        self.check_restarts_resume_on_persistent_clock(1,['kick_off'],at_goal=True)


    def play_rule_pass(self,origin,receiver_xy,velocity,restart_kind=None):
        """Set a controlled starting scene, then run actual bounded launch/tick/restart.

        Only the scene and strike are fixed. Never mock contact or the boundary outcome.
        """
        import engine,random
        from dataclasses import replace
        from movement import PhysicalPlayer
        from match.bounded import Bounded
        from physics import PhysicalFrame
        from types import MappingProxyType
        h,a=engine.fixtures()[0][0]
        original_setup=Bounded.set_up_bounded
        original_launch=PhysicalFrame.launch
        selected={}
        def setup(match):
            run=original_setup(match)
            kicker=next(k for k in match.line[0] if (match.role(k)=='GK')==(restart_kind=='goal_kick'))
            receiver=next(k for k in match.line[0] if k!=kicker and match.role(k)!='GK')
            selected.update(kicker=kicker,receiver=receiver)
            for t in (0,1):
                for n,k in enumerate(match.line[t]):
                    # Keep every other body genuinely outside the delivery lane.
                    x,y=((30.+n*1.4,4.+n*2.) if t==0 else (70.-n*.7,64.-n*2.))
                    if t==1 and match.role(k)=='GK': x,y=90.,63.
                    if k==kicker: x,y=origin[0]-.09,origin[1]+.17
                    if k==receiver: x,y=receiver_xy
                    p=PhysicalPlayer.stationary(t,(y-34)/34*(1 if t==0 else -1),
                                               (x if t==0 else 105-x)/105,match.clock,**match.physique(k))
                    match.physical_players[k]=replace(p,**match.abilities(k))
            match.attacking=0;match.defending=1;match.holder=kicker
            match.ball_state=ball.BallState((*origin,ball.BALL_RADIUS))
            run.frame=PhysicalFrame(match.ball_state,MappingProxyType(dict(match.physical_players)),match.clock,kicker,kicker,None)
            run.restart_kind=restart_kind
            return run
        def choose(match,run):
            run.receiver=selected['receiver'];run.target=receiver_xy;run.delivery=None
        def strike(frame,kicker,ignored): return original_launch(frame,kicker,velocity)
        with patch.object(Bounded,'set_up_bounded',setup),patch.object(Bounded,'choose_action',choose),patch.object(PhysicalFrame,'launch',strike):
            result=engine.match(engine.new(),h,a,random.Random(1),physical_pass_limit=1,
                                physical_scenario='midfield_possession',physical_possession_phase=False)
        return result,selected

    def test_actual_offside_first_touch_awards_indirect_restart(self):
        result,players=self.play_rule_pass((60.,34.),(80.,34.),(16.,0.,0.))
        event=result['actions'][0]
        self.assertEqual(event['first_contact']['player'],players['receiver'])
        self.assertIn(players['receiver'],event['offside_candidates'])
        self.assertEqual(event['offside_first_touch'],players['receiver'])
        self.assertEqual(event['terminal']['kind'],'offside')
        self.assertEqual(event['restart'],('indirect_free_kick',1))
        self.assertFalse(event['completed'])
        self.assertEqual(result['restart_setups'][0]['kind'],'indirect_free_kick')
        self.assertEqual(result['restart_setups'][0]['whistle_clock'],event['physical_clock'])

        onside,players=self.play_rule_pass((60.,34.),(68.,34.),(12.,0.,0.))
        event=onside['actions'][0]
        self.assertEqual(event['first_contact']['player'],players['receiver'])
        self.assertIsNone(event['offside_first_touch'])
        self.assertNotEqual((event['terminal'] or {}).get('kind'),'offside')

    def test_ball_crosses_goal_from_restart_without_other_touch(self):
        for origin,receiver_xy,velocity,kind,want in (
            ((1.,34.),(10.,34.),(-25.,0.,0.),'goal_kick',('corner',1)),
            ((99.5,34.),(90.,34.),(25.,0.,0.),'indirect_free_kick',('goal_kick',1)),
        ):
            with self.subTest(kind=kind):
                result,players=self.play_rule_pass(origin,receiver_xy,velocity,kind)
                event=result['actions'][0]
                self.assertEqual(event['terminal']['kind'],'goal')
                self.assertFalse(any(e['player']!=players['kicker'] for e in event['touches']))
                self.assertEqual(event['restart'],want)
                self.assertEqual(result['score'],[0,0])
                self.assertEqual(result['restart_setups'][0]['kind'],want[0])

    def test_mixed_actions_commit_and_replay_physical_endpoints(self):
        import engine, random
        teams=engine.fixtures()[0][1]
        def run():
            return engine.match(engine.new(),*teams,random.Random(0),physical_pass_limit=4,
                                physical_scenario='midfield_possession',physical_mixed_actions=True)
        endpoints=[]
        commit=engine.PhysicalFrame.from_trace
        def observed(initial,final,before,after,terminal,**kwargs):
            endpoint=commit(initial,final,before,after,terminal,**kwargs)
            for k,player in before.items():
                self.assertLessEqual(math.dist(player.position,after[k].position),
                                     player.capacity['top']*(final.elapsed-initial.elapsed)+1e-8)
            if endpoints and endpoints[-1].restart is None:
                previous=endpoints[-1]
                self.assertEqual(previous.ball.position,initial.position)
                self.assertEqual(previous.clock,kwargs['time_origin'])
                for k,player in before.items():
                    self.assertEqual(player.state,previous.players[k].state)
                    self.assertEqual(player.facing,previous.players[k].facing)
            endpoints.append(endpoint)
            return endpoint
        with patch.object(engine.PhysicalFrame,'from_trace',observed):
            result=run()
        replay=run()
        self.assertEqual(result['actions'],replay['actions'])
        self.assertEqual(result['physical_frame'],replay['physical_frame'])
        actions=result['actions']
        self.assertGreaterEqual(len(actions),2)
        self.assertTrue(any(a['action'] in ('carry','dribble') for a in actions))
        for before,after in zip(actions,actions[1:]):
            if any(r['whistle_clock']==before['physical_clock'] for r in result['restart_setups']):
                continue
            self.assertEqual(before['actual_holder'],after['carrier'])
            self.assertEqual(before['physical_end'],after['physical_start'])
            self.assertEqual(before['physical_clock'],after['start_clock'])
            self.assertGreater(after['physical_clock'],after['start_clock'])

    def test_mixed_mode_uses_shared_support_intelligence(self):
        import engine, movement, random
        home,away=engine.fixtures()[0][0]
        with patch.object(movement,'support_targets',wraps=movement.support_targets) as support:
            result=engine.match(engine.new(),home,away,random.Random(42),
                                physical_pass_limit=2,physical_mixed_actions=True)
        self.assertTrue(support.called)
        self.assertEqual(len(result['actions']),2)
        self.assertEqual(result['mode'],'physical_mixed_actions')

    def test_long_ground_pass_can_target_beyond_thirty_metres(self):
        import passing, movement, ball
        from dataclasses import replace
        stationary=movement.PhysicalPlayer.stationary
        players={'carrier':stationary(0,0,50/105,0),
                 'receiver':stationary(0,0,95/105,0),
                 'defender':stationary(1,.75,.3,0)}
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        origin=(50.3,34.171,ball.BALL_RADIUS)
        targets,clear,_=passing.physical_pass_options(origin,players,'carrier',
            ['receiver'],['defender'],players['carrier'].position,0,limits,
            lambda _: (.2,.8),replace(ball.DEFAULT_SURFACE,sliding=True),max_distance=60)
        self.assertGreater(math.dist(origin[:2],targets['receiver']),40)
        self.assertEqual(clear,['receiver'])


    def test_receiver_selection_uses_proximity_and_room(self):
        import passing
        def weights(geometries, room, skill):
            return passing.select_receiver(geometries.__getitem__, lambda *a, **kw: .9,
                [.5, .5], 0, None, lambda k, a: skill, lambda options, weights: weights,
                'carrier', list(geometries), receiver_space=room)
        geometries={'near': (10, 0, 0), 'far': (40, 0, 0)}
        low=weights(geometries, {'near': .5, 'far': .5}, 10)
        high=weights(geometries, {'near': .5, 'far': .5}, 90)
        self.assertGreater(high[0]/high[1], low[0]/low[1])
        self.assertGreater(low[0]/low[1], 1)
        marked, free=weights({'marked': (20, 0, 0), 'open': (20, 0, 0)}, {'marked': .1, 'open': .9}, 80)
        self.assertGreater(free, marked)

    def test_ratings_are_a_players_own(self):
        import players, statistics as stats
        P=[q for q in players.new()['players'].values() if q['pos']!='GK' and q['ovr']>=60]
        def beyond_level(attr):
            level=[q['ovr'] for q in P]; own=[q[attr] for q in P]
            slope,start=stats.linear_regression(level,own); return [o-slope*l-start for l,o in zip(level,own)]
        # No rating follows another so closely that it says nothing new.
        for one,other in (('passing','dribbling'),('passing','first_touch'),('passing','delivery'),('finish','long_shots'),('finish','penalty'),
                          ('defend','marking'),('decision','vision'),('aerial','jumping_reach'),('strength','jumping_reach')):
            self.assertLess(stats.correlation(beyond_level(one),beyond_level(other)),.8,(one,other))
        # What one body does stays together (Hornikova et al. 2021: .39-.65 and .60-.74).
        self.assertGreater(stats.correlation(beyond_level('acceleration'),beyond_level('agility')),.39)
        self.assertGreater(stats.correlation(beyond_level('pace'),beyond_level('agility')),.6)
        # A rating given to a player is kept.
        given=dict(P[0],dribbling=31); players.add_universal_attributes(given,'anyone'); self.assertEqual(given['dribbling'],31)

    def test_every_rating_has_one_place_on_the_card(self):
        import attributes, pathlib, players
        P=players.new()['players']; listed=[a for group in attributes.GROUPS.values() for a in group]+list(attributes.TOTALS)
        self.assertEqual(len(listed),len(set(listed)))
        # mass is body mass in kg, not a 1-99 rating.
        about={'ovr','fitness','form','ban','injury','yellows','goals','assists','apps','rating_sum','rated_apps','mass'}
        for q in P.values(): self.assertEqual({a for a,v in q.items() if isinstance(v,(int,float))}-about,set(listed))
        for parts in (*attributes.HEADLINES.values(),*attributes.KEEPER_HEADLINES.values()):
            self.assertEqual(sum(parts.values()),100); self.assertLessEqual(set(parts),set(listed))
        level=dict.fromkeys(listed,70)
        self.assertEqual(set(attributes.headline(dict(level,pos='ST')).values()),{70})
        self.assertEqual(attributes.headline(dict(level,pos='ST',pace=90))['Pace'],81)
        self.assertEqual(list(attributes.headline(dict(level,pos='GK'))),list(attributes.KEEPER_HEADLINES))
        self.assertEqual(pathlib.Path(attributes.__file__).with_name('ATTRIBUTES.md').read_text(),attributes.guide())

    def test_mood_changes_the_mind_and_not_the_body(self):
        import players, squads
        q=dict(players.new()['players']['Omnitrix/Ben 10'],important_matches=4,adaptability=4)
        def value(attr,**state):
            now=dict(q,**state); return squads.eff(lambda _:now,[0,0],{'k':state.get('luck',0)},{},70,lambda _:now['pos'],'k',attr)
        calm,low=dict(traits=[],important_matches=10,adaptability=10),dict(traits=['nervous'],form=-6,luck=-5)
        for attr in ('pace','acceleration','agility','balance','strength','stamina','jumping_reach','shot_power','gk_diving'):
            self.assertEqual(value(attr,**calm),value(attr,**low),attr)
            self.assertLess(value(attr,fitness=50),value(attr),attr)
        for attr in ('first_touch','composure','decision','finish'): self.assertLess(value(attr,**low),value(attr,**calm)-10,attr)

    def test_striking_power_is_physical(self):
        import players
        P=players.new()['players']
        for k,q in P.items():
            if 'shot_power' in players.PROFILES[k]:
                self.assertEqual(q['shot_power'],players.PROFILES[k]['shot_power'])
                continue
            # Derived from strength, pace and aerial (the core jump base), not overall or finishing ability.
            self.assertLessEqual(abs(q['shot_power']-(.5*q['strength']+.3*q['pace']+.2*q['aerial'])),17)
        weak=P['Omnitrix/Grey Matter']
        self.assertLess(weak['shot_power'],weak['ovr']-40)

    def test_delivery_routes_race_receiver_against_opponents_on_forecast_path(self):
        import passing, movement, ball
        from dataclasses import replace
        stationary=movement.PhysicalPlayer.stationary
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        surface=replace(ball.DEFAULT_SURFACE,sliding=True)
        origin=(30.,34.,ball.BALL_RADIUS)
        def routes(defender_x,power=35.):
            players={'k':stationary(0,0,29.7/105,0),'r':stationary(0,0,50/105,0),
                     'd':stationary(1,0,1-defender_x/105,0)}
            return passing.delivery_routes(origin,players,'k',['r'],['d'],{'r':(49.5,34.)},0.,limits,
                                           lambda _:(.2,.8),{'r':3.,'d':3.},surface,power)
        blocked=routes(40.)
        # A defender standing in the lane can touch the ground pass first;
        # the lofted ball clears them and stays playable for the receiver.
        self.assertLess(blocked['r',None]['margin'],0)
        self.assertGreater(blocked['r','chipped']['margin'],blocked['r',None]['margin'])
        self.assertTrue(math.isinf(routes(80.)['r',None]['margin']))
        self.assertNotIn(('r','chipped'),routes(40.,1.))

    def test_passive_obstruction_needs_no_reaction_and_is_not_a_certain_loss(self):
        import passing, movement, ball
        from dataclasses import replace
        P,I=movement.PhysicalPlayer,movement.PlayerIntent
        stationary=P.stationary
        limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.,back_speed=3.)
        surface=replace(ball.DEFAULT_SURFACE,sliding=True)
        origin=(30.,34.,ball.BALL_RADIUS)
        def route(others,opponents):
            players={'k':stationary(0,0,29.7/105,0),'r':stationary(0,0,50/105,0),**others}
            team=[k for k in others if k not in opponents]
            # Slow reactions: no deliberate touch is possible in the first half second.
            return passing.delivery_routes(origin,players,'k',['r',*team],opponents,{'r':(49.5,34.),**{k:(60.,10.) for k in team}},0.,
                limits,lambda _:(.4,.8),{},surface,35.)['r',None]
        def at(x,y,v=(0.,0.)):
            return P((x,y,*v),0.,I((x+v[0],y+v[1]),0.,0.,0.))
        # A body standing in the ball's line is hit before anyone could react.
        blocked=route({'d':at(31.2,34.)},['d'])
        self.assertEqual(blocked['obstructed'],'d')
        self.assertLess(blocked['obstruction_time'],.25)
        # Bounded by the race horizon: the perceived value must never become NaN.
        self.assertTrue(math.isfinite(blocked['margin']))
        # The same body beside the line is not an obstruction.
        self.assertIsNone(route({'d':at(31.2,37.)},['d'])['obstructed'])
        # Momentum counts: a body already running into the line meets the ball.
        self.assertEqual(route({'d':at(32.,35.,(0.,-6.))},['d'])['obstructed'],'d')
        # A block deflects the ball; possession then follows the reach race,
        # so a teammate in the line is not scored as a turnover.
        own=route({'t':at(31.2,34.),'d':at(45.,60.)},['d'])
        self.assertEqual(own['obstructed'],'t')
        self.assertGreater(own['margin'],0)

    def test_invalid_limit(self):
        import engine,random
        h,a=engine.fixtures()[0][0]
        for limit in (0,-1,True,1.5,'3'):
            with self.subTest(limit=limit),self.assertRaises(ValueError):
                engine.match(engine.new(),h,a,random.Random(8),physical_pass_limit=limit)


class ShotBlockTests(unittest.TestCase):
    """Software behaviour: a shot is blocked by the outfield defender it meets first, and by nobody else."""

    def settle(self,*touched,end='goal_line',position=None):
        from collections import Counter
        from types import SimpleNamespace
        from unittest.mock import Mock
        from match.duelling import Duelling
        from match.shooting import Shooting
        match=Mock(line=[['shooter','mate'],['defender','other','keeper']],attacking=0,defending=1,minute=1,
                   holder=None,stats={k:Counter() for k in ('shooter','mate','defender','other','keeper')},
                   attack=SimpleNamespace(shooter='shooter',set_piece=None),record=SimpleNamespace(defending=[]))
        match.intervention=lambda *args: Duelling.intervention(match,*args)
        touches=tuple(dict(kind='player_contact',player=k,time=1.+i) for i,k in enumerate(touched))
        terminal=dict(kind=end) if position is None else dict(kind=end,position=position,side='x_max')
        first=touches[0] if touches else terminal
        diagnostic=dict(terminal=first,keeper_contact='keeper' if first.get('player')=='keeper' else None,
                        classification='interceptions' if first.get('player') in match.line[1] else None,
                        outcomes=dict(mid_mass=dict(terminal=terminal,restart=None,touches=touches)))
        shot=SimpleNamespace(gk='keeper',quality=.1,record=dict(physics_shadow={},contact_shadow=diagnostic))
        Shooting.settle_shot(match,shot)
        self.assertEqual(sum(s['shot_blocks'] for s in match.stats.values()),len(match.record.defending))
        if shot.record['outcome']=='blocked':
            self.assertEqual(shot.record['block_player_id'],touched[0])
        return shot.record['outcome'],[e['player'] for e in match.record.defending if e['technique']=='shot_blocks']

    def test_the_first_defender_hit_is_credited(self):
        self.assertEqual(self.settle('defender','other'),('blocked',['defender']))

    def test_collecting_a_shot_someone_else_met_is_not_a_block(self):
        for first in ('keeper','mate'):
            with self.subTest(first=first): self.assertEqual(self.settle(first,'defender'),('mishit',[]))

    def test_an_untouched_shot_is_not_blocked(self):
        self.assertEqual(self.settle(end='wide'),('wide',[]))

    def test_goal_line_exit_reports_over_or_wide_from_physical_position(self):
        self.assertEqual(self.settle(position=(105.11,34.,3.)),('over',[]))
        self.assertEqual(self.settle(position=(105.11,28.,1.)),('wide',[]))
        self.assertEqual(self.settle('defender',position=(105.11,34.,3.)),('blocked',['defender']))


    def test_confirmed_keeper_save_records_one_shot_and_one_save(self):
        from collections import Counter
        from types import SimpleNamespace
        from unittest.mock import Mock
        from match.shooting import Shooting
        match=Mock(line=[['shooter'],['keeper']],attacking=0,defending=1,holder='keeper',
                   stats={k:Counter() for k in ('shooter','keeper')},
                   attack=SimpleNamespace(shooter='shooter',set_piece=None))
        terminal=dict(kind='controlled',mode='held',player='keeper')
        diagnostic=dict(terminal=dict(kind='player_contact',player='keeper'),keeper_contact='keeper',
                        outcomes=dict(mid_mass=dict(terminal=terminal,restart=None,save_candidate=True,keeper_outcome='caught')))
        shot=SimpleNamespace(gk='keeper',quality=.2,record=dict(physics_shadow={},contact_shadow=diagnostic))
        Shooting.settle_shot(match,shot)
        self.assertEqual(shot.record['outcome'],'saved')
        self.assertEqual(shot.record['save_player_id'],'keeper')
        self.assertEqual(match.stats['shooter']['on_target'],1)
        self.assertEqual(match.stats['keeper']['saves'],1)
        self.assertEqual(match.stats['keeper']['save_caught'],1)
        self.assertAlmostEqual(match.stats['keeper']['xg_faced'],.2)

    def test_goal_crossing_at_shooters_own_end_is_counted_once(self):
        from collections import Counter
        from types import SimpleNamespace
        from unittest.mock import Mock
        from ball import BallState
        from match.restarts import Restarts
        from match.shooting import Shooting
        match=Mock(line=[['shooter','home_gk'],['other','keeper']],attacking=0,defending=1,
                   minute=1,holder=None,score=[0,0],sides=['Home','Away'],next_restart=None,
                   stats={k:Counter() for k in ('shooter','home_gk','other','keeper')},
                   attack=SimpleNamespace(shooter='shooter',set_piece=None),
                   record=SimpleNamespace(goals=[],events=[],ball_paths=[]),
                   ball_state=BallState((-.11,34.,.5)))
        match.player=lambda k:dict(name=k)
        match.role=lambda k:'GK' if k.endswith('gk') or k=='keeper' else 'ST'
        match.award=lambda *a: Restarts.award(match,*a)
        match.physical_path=lambda *a,**kw: Restarts.physical_path(match,*a,**kw)
        terminal=dict(kind='goal',side='x_min',position=(-.11,34.,.5))
        diagnostic=dict(terminal=terminal,keeper_contact=None,
                        outcomes=dict(mid_mass=dict(terminal=terminal,restart=('kick_off',0),last_touch='shooter')))
        shot=SimpleNamespace(gk='keeper',quality=.1,technique='placed',
                             record=dict(physics_shadow={},contact_shadow=diagnostic,shot_xy=[50.,34.]))
        Shooting.settle_shot(match,shot)
        self.assertEqual(match.score,[0,1])
        self.assertEqual(match.stats['shooter']['own_goals'],1)
        self.assertEqual(match.stats['shooter']['goals'],0)
        self.assertEqual(match.stats['home_gk']['goals_conceded'],1)
        self.assertEqual(match.record.goals[0]['player_id'],'shooter')
        self.assertEqual(len(match.record.goals),1)
        self.assertEqual(match.next_restart[:2],('kick_off',0))
        self.assertTrue(shot.record['goal_against'])

    def test_own_net_shot_report_does_not_invent_a_mishit_or_missed_chance(self):
        import random
        import engine
        from match import Match
        from ratings import match_rating

        home, away = engine.fixtures()[0][0]
        for own in (True, False):
            with self.subTest(own=own):
                match = Match(engine.new(), home, away, random.Random(0),
                              False, False, None, True, None, False)
                shooter = match.line[0][0]
                last = shooter if own else match.line[1][0]
                match.score = [0, 1]
                st = match.stats[shooter]
                st.update(shots=1, shots_mishit=1, big_chances=1, big_chances_missed=1)
                match.record.shots.append(dict(player_id=shooter, team=home, xg=.4,
                    type='open_play', outcome='mishit', goal_against=True,
                    contact_shadow=dict(outcomes=dict(mid_mass=dict(last_touch=last)))))
                expected = round(match_rating(st, match.player(shooter)['pos'], 0, 1), 1)
                report = match.report()
                self.assertEqual(report['shot_events'][0]['outcome'], 'own_goal' if own else 'goal_against')
                self.assertEqual(report['stats'][shooter]['shots_mishit'], 0)
                self.assertEqual(report['stats'][shooter]['shots_off_target'], 0)
                self.assertEqual(report['team_stats'][home].get('shots_off_target', 0), 0)
                self.assertEqual(report['stats'][shooter]['big_chances_missed'], 0)
                self.assertEqual(report['stats'][shooter]['shots'], 1)
                self.assertEqual(report['ratings'][shooter], expected)
                self.assertEqual(st['big_chances_missed'], 1)
                self.assertEqual(st['shots_mishit'], 1)
                self.assertEqual(st['shots_off_target'], 1)
                self.assertEqual(match.record.shots[0]['outcome'], 'mishit')


class PenaltyRecordingTests(unittest.TestCase):
    def test_penalty_is_attributed_to_the_fouler_not_the_shot_marker(self):
        import random
        from types import SimpleNamespace
        from unittest.mock import patch

        import engine
        from ball import BallState
        from match import Match

        home, away = engine.fixtures()[0][0]
        match = Match(engine.new(), home, away, random.Random(107000),
                      False, False, None, True, None, False)
        scorer = match.line[0][-1]
        offender, marker = match.line[1][1:3]
        match.minute = 80
        match.attacking, match.defending = 0, 1
        match.ball_state = BallState((94., 34., .11))
        with patch.object(match.dice.detail, 'random', return_value=0.):
            self.assertTrue(match.challenge_foul(offender, scorer, 'holding', 0, 1, meant=True))
        self.assertEqual(match.next_restart, ('penalty', 0, 'physical foul'))

        match.attack = SimpleNamespace(creator=scorer, shooter=scorer, marker=marker,
                                       cross=False, second_ball=False, set_piece='penalty',
                                       zone=0, zone_name='centre', delivery=None, rebound=None)
        match.size_up_shot()
        report = match.report()
        self.assertEqual(report['stats'][offender].get('penalties_conceded', 0), 1)
        self.assertEqual(report['stats'][marker].get('penalties_conceded', 0), 0)
        self.assertEqual(report['team_stats'][away]['penalties_conceded'], 1)
        self.assertEqual(match.stats[marker]['penalties_conceded'], 1)


class CrossRecordingTests(unittest.TestCase):
    def test_launched_cross_interrupted_by_foul_still_records_attempt(self):
        from collections import Counter
        from types import SimpleNamespace
        from unittest.mock import Mock, patch
        from ball import BallState
        from match.crossing import Crossing
        from match.passes import Passes
        attack=SimpleNamespace(creator='c',shooter='s',marker='d',defenders=['d'],
                               set_piece='corner',aerial_edge=0.,overload=0.,zone=0,restart_pass_recorded=False)
        state=BallState((88.,34.,.5))
        execution=dict(terminal=None,reachable=True,end_xyz=state.position)
        match=Mock(attack=attack,attacking=0,defending=1,line=[['c','s'],['d']],
                   sides=['Home','Away'],minute=3,clock=10.,holder='c',
                   ball_state=BallState((104.8,1.,.11)),stats={k:Counter() for k in ('c','s','d')},
                   record=SimpleNamespace(counts=Counter(),passes=[],dribbles=[],shots=[]),shadow_contacts=False,
                   press=[.5,.5],next_restart=('free_kick',1,'foul'))
        match.player=lambda k:dict(name=k)
        match.role.return_value='CM'
        match.position.return_value=('CM',0.,.85)
        match.defensive_depth.return_value=.15
        match.defensive_width.return_value=0.
        match.attack_width.return_value=0.
        match.eff.return_value=75
        match.anticipation.return_value=.75
        match.coverage.return_value=1.
        match.width_preference=[.5,.5]
        match.dice.passes.choices.return_value=['lofted_cross']
        match.dice.match.random.return_value=0.
        match.dice.aerials.random.return_value=0.
        match.aerial_skill.return_value=75.
        match.aerial_duel.return_value=(None,None)
        match.record_pass=lambda *a,**kw: Passes.record_pass(match,*a,**kw)
        with patch('match.crossing.ball_logic.trace_cross',return_value=(state,execution)):
            self.assertTrue(Crossing.cross_ball(match))
        self.assertEqual(match.stats['c']['crosses'],1)
        self.assertEqual(len(match.record.passes),1)
        event=match.record.passes[0]
        self.assertFalse(event['completed'])
        self.assertEqual(event['outcome'],'interrupted_by_foul')
        self.assertEqual(event['recipient_id'],'s')
        self.assertEqual(event['end_xy'],list(state.position[:2]))
        self.assertEqual(match.holder,'c')
        self.assertEqual(match.next_restart,('free_kick',1,'foul'))


class OffsideLawTests(unittest.TestCase):
    def test_offside_geometry_excludes_arms_and_uses_tapered_extents(self):
        from match.passes import offside_extent
        # Existing collision-zone format, including an outstretched arm.
        for team,way in ((0,1),(1,-1)):
            flip=lambda x: 52.5+way*x
            zones=[ball.MovingContact('p',(flip(2.),34.,1.),(0.,0.,0.),.1,'head'),
                   ball.MovingContact('p',(flip(2.),34.,.2),(0.,0.,0.),.1,'left_foot',axis=(way*.2,0.,0.),taper=.05),
                   ball.MovingContact('p',(flip(3.),34.,1.),(0.,0.,0.),.2,'right_arm'),
                   ball.MovingContact('p',(flip(4.),34.,1.),(0.,0.,0.),.1,'right_hand')]
            self.assertAlmostEqual(offside_extent(zones,team),flip(2.35))
        # Use actual player body queries too, without starting/changing physics.
        from physics import body_zones
        from movement import PhysicalPlayer
        p=PhysicalPlayer.stationary(0,0,.5,0.)
        extent=offside_extent(body_zones('p',p,0.),0)
        self.assertGreater(extent,p.position[0])
        self.assertLess(extent,p.position[0]+1.)

    def test_positions_at_touch_in_both_directions(self):
        from match.passes import offside_positions
        for team,way in ((0,1),(1,-1)):
            at=lambda x: 52.5+way*x
            attackers={k:at(x) for k,x in {'passer':12.,'level':10.,'ahead':10.01,'back':9.,'half':0.}.items()}
            opponents={k:at(x) for k,x in {'gk':2.,'d1':15.,'d2':10.,'d3':3.}.items()}
            self.assertEqual(offside_positions(team,at(5.),attackers,opponents,toucher='passer'),{'ahead'})
            # Second-last opponent isn't necessarily the keeper; ball front may govern.
            self.assertEqual(offside_positions(team,at(10.),attackers,opponents,toucher='passer'),set())
            ball_front={'level_ball':at(10.+ball.BALL_RADIUS),'past_ball':at(10.+ball.BALL_RADIUS+.01)}
            self.assertEqual(offside_positions(team,at(10.),ball_front,opponents,toucher='passer'),{'past_ball'})
            own_half={k:at(x) for k,x in {'level':0.,'ahead':.01,'behind':-.01}.items()}
            deep={k:at(x) for k,x in {'d1':-1.,'d2':-2.}.items()}
            self.assertEqual(offside_positions(team,at(-2.),own_half,deep,toucher='passer'),{'ahead'})
            for restart in ('goal_kick','throw_in','corner'):
                self.assertFalse(offside_positions(team,at(5.),attackers,opponents,toucher='passer',direct_restart=restart))
            self.assertEqual(offside_positions(team,at(5.),attackers,opponents,toucher='passer',direct_restart='indirect_free_kick'),{'ahead'})

    def test_position_only_and_deliberate_play_exception(self):
        from match.passes import offside_after_opponent_play, offside_involvement
        candidates=frozenset({'a'})
        self.assertFalse(offside_involvement(candidates,'a'))
        self.assertFalse(offside_involvement(candidates,'b',touched=True))
        self.assertTrue(offside_involvement(candidates,'a',touched=True))
        self.assertTrue(offside_involvement(candidates,'a',interfered=True))
        for play in ('deflection','rebound','save'):
            self.assertTrue(offside_involvement(offside_after_opponent_play(candidates,play),'a',touched=True))
        for play in ('deliberate_play','deliberate_handball'):
            self.assertFalse(offside_involvement(offside_after_opponent_play(candidates,play),'a',touched=True))
