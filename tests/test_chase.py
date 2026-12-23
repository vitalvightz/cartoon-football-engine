"""Going after a ball nobody has."""
import ball
import math
import unittest
from dataclasses import replace
from movement import PhysicalPlayer, PlayerIntent
from physics import Chase
from unittest.mock import patch


class ChaseTests(unittest.TestCase):
    """Each player goes for a ball, adjusts or gives up on what he himself has seen."""
    limits=dict(top=8.,accel=4.,brake=6.,turn_rate=None,side_speed=4.5,back_speed=5.5)

    def at(self,x,y,facing=0.,vx=0.,vy=0.,**more):
        return PhysicalPlayer((x,y,vx,vy),facing,PlayerIntent((x,y),facing,0.,0.),**more)

    def minds(self,teams,homes=None,**more):
        return {k:Chase(.25,(0.,)*4,t,home=(homes or {}).get(k),**more) for k,t in teams.items()}

    def pass_along(self,v=10.,x=40.,**more):
        self.surface=replace(ball.DEFAULT_SURFACE,sliding=True)
        return ball.BallState((x,34.,ball.BALL_RADIUS),(v,0.,0.),**more)

    def look(self,initial,players,minds):
        from physics import chases
        return chases(initial,players,minds,limits=self.limits,time_origin=0.,surface=ball.DEFAULT_SURFACE)

    def run_on(self,initial,players,minds,seconds=4.):
        from physics import trace_live_pass
        return trace_live_pass(initial,players,limits=self.limits,time_origin=0.,max_ticks=round(seconds*240),surface=self.surface,minds=minds,stop_at_rest=any(initial.velocity))

    def test_a_ball_he_has_not_seen_struck_changes_nothing(self):
        # His back to it, wherever it goes he does as he would had it stayed.
        def does(v):
            return self.look(ball.BallState((40.,34.,ball.BALL_RADIUS),v),{'a':self.at(55.,34.,0.)},self.minds({'a':0},{'a':(55.,30.)}))['a']
        self.assertEqual(does((12.,0.,0.)),does((0.,12.,0.))); self.assertEqual(does((12.,0.,0.)),does((0.,0.,0.)))

    def test_what_the_ball_will_do_is_not_known_only_guessed(self):
        # Swerve, a wet pitch and a post in its way all lie in the future: the first decision is the same.
        from physics import chases
        start=self.pass_along(); players={'a':self.at(55.,36.,math.pi)}
        first=self.look(start,players,self.minds({'a':0}))
        self.assertNotEqual(first['a'],players['a'])
        self.assertEqual(first,self.look(replace(start,spin=(0.,0.,60.)),players,self.minds({'a':0})))
        self.assertEqual(first,chases(start,players,self.minds({'a':0}),limits=self.limits,time_origin=0.,surface=replace(ball.DEFAULT_SURFACE,friction=.02,rolling_decel=.1)))

    def test_he_knows_nothing_of_another_he_cannot_see_nor_of_what_another_means_to_do(self):
        start=self.pass_along()
        def goes(mate,**more):
            minds=self.minds({'a':0,'b':0},{'a':(60.,20.)})
            return self.look(start,{'a':self.at(52.,37.,math.pi),'b':mate},minds)['a'].pending
        behind=goes(self.at(66.,36.)); self.assertEqual(behind,goes(self.at(60.,50.,vx=5.)))
        # A mate stood nearer the ball, in view, is left it; what that mate intends shows nowhere.
        near=self.at(47.,34.5,math.pi); left=goes(near)
        self.assertEqual(left.target,(60.,20.)); self.assertNotEqual(behind.target,(60.,20.))
        self.assertEqual(left,goes(near.target((30.,10.),0.,0.)))

    def test_each_decides_alone_so_two_may_go(self):
        start=self.pass_along(); teams={'a':0,'b':0}; homes={'a':(60.,20.),'b':(60.,50.)}
        players={'a':self.at(55.,37.,math.pi),'b':self.at(55.,31.,math.pi)}
        after=self.look(start,players,self.minds(teams,homes))
        for k in teams: self.assertLess(abs(after[k].pending.target[1]-34.),1.5,k)
        # The one who cannot see the other goes; the other, seeing him nearer, leaves it.
        players={'a':self.at(50.,35.5,math.pi),'b':self.at(56.,34.,math.pi)}
        after=self.look(start,players,self.minds(teams,homes))
        self.assertLess(abs(after['a'].pending.target[1]-34.),1.5); self.assertEqual(after['b'].pending.target,homes['b'])

    def test_a_player_who_knows_that_passes_die_runs_to_a_nearer_place(self):
        def meets(reading): return self.look(self.pass_along(14.),{'a':self.at(62.,40.,math.pi,reading=reading)},self.minds({'a':0}))['a'].pending.target[0]
        self.assertGreater(meets(.2),meets(.95)+.5)

    def test_he_corrects_as_he_sees_more_and_takes_the_ball(self):
        for reading in (.4,.95):
            end,players,event=self.run_on(self.pass_along(11.),{'a':self.at(58.,37.,math.pi,reading=reading)},self.minds({'a':0}))
            self.assertEqual((event or {}).get('player'),'a',reading); self.assertEqual(event.get('action'),'ground_receive',reading)

    def test_he_pulls_out_when_the_ball_goes_elsewhere(self):
        from physics import chases,wake
        start=self.pass_along(11.); minds=self.minds({'a':0,'b':0},{'a':(60.,30.)}); mate=self.at(52.,42.,-math.pi/2)
        players=self.look(start,{'a':self.at(56.,35.,math.pi),'b':mate},minds)
        self.assertNotEqual(players['a'].pending.target,(60.,30.)); self.assertIsNotNone(minds['a'].goes)
        # Off someone's shin it goes to the mate.
        off=replace(start,position=(46.,34.,ball.BALL_RADIUS),velocity=(5.,7.,0.),ticks=132)
        wake(minds,off.elapsed)
        players=chases(off,players,minds,limits=self.limits,time_origin=0.,surface=ball.DEFAULT_SURFACE)
        self.assertIsNone(minds['a'].goes); self.assertEqual(players['a'].pending.target,(60.,30.))
        self.assertAlmostEqual(players['a'].pending.ready_at,off.elapsed+.25)    # and no sooner than he reacts

    def test_he_looks_round_before_he_sets_off_after_a_ball_behind_him(self):
        away=self.pass_along(8.); minds=self.minds({'a':0},{'a':(30.,34.)}); minds['a'].seen=(-.3,away.position,away.velocity)
        after=self.look(away,{'a':self.at(34.,34.,math.pi)},minds)['a']
        self.assertIsNone(minds['a'].goes); self.assertEqual(after.pending.target,(30.,34.)); self.assertGreater(after.pending.watch[0],34.)
        # Already after it, he keeps going though it is out of his sight.
        minds['a'].goes=((45.,34.,ball.BALL_RADIUS),2.,True,True)
        self.look(away,{'a':self.at(34.,34.,math.pi)},minds); self.assertIsNotNone(minds['a'].goes)

    def test_a_ball_is_his_to_play_until_all_of_it_is_over_the_line(self):
        on_the_line=ball.BallState((-.05,20.,ball.BALL_RADIUS),(0.,6.,0.)); minds=self.minds({'a':0})
        self.look(on_the_line,{'a':self.at(.5,26.,-math.pi/2)},minds); self.assertIsNotNone(minds['a'].goes)

    def test_he_allows_for_pulling_up(self):
        # A cross-field ball that he is already running to: he gets a touch, whatever his pace.
        for pace in (0.,2.,4.,6.):
            for off in (2.,4.,6.):
                with self.subTest(pace=pace,off=off):
                    coming=self.pass_along(12.,x=35.); players={'a':self.at(52.,34.-off,math.pi/2,0.,pace)}
                    minds=self.minds({'a':0}); meant=[]
                    decide=Chase.chase
                    def noted(mind,*seen,**kw):
                        after=decide(mind,*seen,**kw); meant.append(mind.goes and mind.goes[0][0]); return after
                    with patch.object(Chase,'chase',noted): _,_,event=self.run_on(coming,players,minds,5.)
                    self.assertEqual(event and event.get('player'),'a')
                    # He goes to one place, give or take: no darting up and down its line.
                    self.assertNotIn(None,meant); turns=[b-a for a,b in zip(meant,meant[1:]) if abs(b-a)>1.]
                    self.assertLessEqual(len(turns),2)

    def test_he_puts_a_leg_out_to_a_ball_that_would_go_by_him(self):
        # Standing a metre off its line, he steps across: it would run between
        # his feet, or on to his shin, did he not reach for it.
        import physics
        self.surface=ball.Surface(sliding=True)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for facing in (math.pi/2,math.pi):
                player=physics.with_gait('a',self.at(28.,33.,facing),0.); start=ball.BallState((20.,34.,ball.BALL_RADIUS),(9.,0.,0.),(0.,9./ball.BALL_RADIUS,0.))
                _,_,event=self.run_on(start,{'a':player},self.minds({'a':0}),2.)
                self.assertEqual(event and event['zone'].split('_')[-1],'foot',facing)

    def test_he_plans_no_foot_for_when_he_will_be_falling(self):
        import physics as pc
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            # Shoved back as he runs, he staggers on for a quarter of a second, then goes down.
            player=pc.with_gait('a',self.at(50.,34.,0.,3.,0.),0.).pushed([((-170.,0.),1.2,0.)],0.,1/240); self.assertIsNone(player.dive)
            away=ball.BallState((90.,60.,ball.BALL_RADIUS)); then={'a':player}
            for _ in range(75): away,then,_=pc.advance_tick(away,then,limits=self.limits,body_contacts=True)
            self.assertIsNotNone(then['a'].dive); x,y=then['a'].position
            coming=ball.BallState((x+6*75/240+.1,y+.25,ball.BALL_RADIUS),(-6.,0.,0.),(0.,-6/ball.BALL_RADIUS,0.))
            self.assertIsNone(pc.plan_receiving_control(coming,player,'a',limits=self.limits,time_origin=0.,reaction_delay=0.,max_ticks=105).control)

    def test_he_looks_round_when_it_is_not_where_he_thought(self):
        self.surface=ball.DEFAULT_SURFACE; minds=self.minds({'a':0},{'a':(54.,34.)})
        # It lies a stride behind him; he took it to have stopped in front.
        minds['a'].seen=(-1.,(55.,34.,ball.BALL_RADIUS),(0.,0.,0.)); minds['a'].goes=((55.,34.,ball.BALL_RADIUS),0.,True,True)
        _,_,event=self.run_on(ball.BallState((52.5,34.,ball.BALL_RADIUS)),{'a':self.at(54.,34.,0.)},minds)
        self.assertEqual(event and event.get('player'),'a')

    def test_a_ball_each_leaves_to_the_other_is_not_left_for_ever(self):
        # Both slow, and each takes the other for an ordinary runner.
        slow=dict(self.limits,top=5.,accel=2.,side_speed=3.,back_speed=3.); self.surface=ball.DEFAULT_SURFACE
        players={'a':self.at(46.,34.,0.,capacity=slow),'b':self.at(54.,34.,math.pi,capacity=slow)}
        minds=self.minds({'a':0,'b':0},{'a':(46.,34.),'b':(54.,34.)}); still=ball.BallState((50.,34.,ball.BALL_RADIUS))
        self.look(still,players,minds); self.assertEqual([m.goes for m in minds.values()],[None,None])
        _,_,event=self.run_on(still,players,minds,8.); self.assertIsNotNone(event)

    def test_he_cannot_guide_his_foot_to_a_ball_he_does_not_see(self):
        def foot(facing):
            coming=self.pass_along(9.)
            minds=self.minds({'a':0}); minds['a'].seen=(0.,coming.position,coming.velocity)
            return self.look(coming,{'a':self.at(coming.position[0]+3.,coming.position[1],facing)},minds)['a'].control
        self.assertIsNotNone(foot(math.pi)); self.assertIsNone(foot(0.))

    def test_a_tired_player_overrates_his_legs(self):
        # The same legs: he who does not feel how tired they are goes for one he will not reach.
        from physics import chases
        tired=dict(self.limits,top=6.,accel=3.2)
        def goes(freshness,y):
            minds=self.minds({'a':0,'b':1},{'a':(80.,60.)})
            rival=self.at(57.,34.,math.pi)
            self.look(self.pass_along(11.),{'a':self.at(50.,y,-math.pi/2,capacity=tired,freshness=freshness),'b':rival},minds)
            return minds['a'].goes is not None and minds['a'].goes[2]
        reach=lambda f: max((y for y in [34.5+.05*n for n in range(60)] if goes(f,y)),default=0.)
        self.assertGreater(reach(.4),reach(1.))

    def test_a_beaten_man_closes_the_receiver_down_or_holds(self):
        # He sees the receiver will be there first: as many as his side presses with stand off him, the rest hold.
        start=self.pass_along(11.); homes={'near':(70.,34.),'next':(72.,40.)}
        players={'r':self.at(52.,34.2,math.pi),'near':self.at(58.,36.,math.pi),'next':self.at(60.,39.,math.pi)}
        teams={'r':0,'near':1,'next':1}
        for crowd,expected in ((1,(True,False)),(2,(True,True))):
            after=self.look(start,players,self.minds(teams,homes,crowd=crowd))
            self.assertEqual(tuple(after[k].pending.target!=homes[k] for k in ('near','next')),expected,crowd)
        self.assertGreater(math.dist(after['near'].pending.target,after['r'].pending.target),.8)

    def test_a_defender_in_the_lane_takes_a_pass_meant_for_another(self):
        players={'receiver':self.at(63.,34.,math.pi),'lane':self.at(55.,34.3,math.pi),'near':self.at(64.,40.,math.pi),'far':self.at(92.,60.,math.pi)}
        teams={'receiver':0,'lane':1,'near':1,'far':1}
        _,_,event=self.run_on(self.pass_along(8.,50.),players,self.minds(teams,{k:p.position for k,p in players.items()}))
        self.assertEqual(event['player'],'lane')

    def test_a_high_ball_is_jumped_for(self):
        # It would pass just over him to the one behind.
        start=ball.BallState((35.,34.,.11),(16.,0.,6.5)); self.surface=ball.DEFAULT_SURFACE
        players={'a':self.at(47.5,34.,math.pi),'b':self.at(49.5,34.,math.pi)}
        end,after,event=self.run_on(start,players,self.minds({'a':0,'b':1},jump=3.4))
        self.assertEqual(event['kind'],'player_contact'); self.assertGreater(end.position[2],1.7)
        jump=after[event['player']].jump; self.assertGreater(jump.sample(end.elapsed)[0],0.); self.assertGreaterEqual(jump.launched_at,.25)
