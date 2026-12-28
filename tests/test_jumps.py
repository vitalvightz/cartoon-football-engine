"""Jumps and landings."""
import math
import unittest
from dataclasses import replace
from tests.body_helpers import _knee_flexion, _lowest
from unittest.mock import patch


class JumpTests(unittest.TestCase):
    """A jumping body springs, flies and lands with its legs and arms."""

    def _jumped(self, speed, up=2.8, ahead=.6, push=(0.,0.)):
        """(s, player, zones) of a jump meant to leave ``ahead`` s after .5 s."""
        import physics as pc
        from movement import Jump, PhysicalPlayer, PlayerIntent
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.); dt=1/240; rows=[]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            player=PhysicalPlayer((30.,34.,speed,0.),0.,PlayerIntent((90. if speed else 30.,34.),0.,0.,0.))
            player=pc.with_gait('k',replace(player,capacity=dict(top=speed,side_speed=speed/2,back_speed=speed/2)) if speed else player,0.)
            for i in range(480):
                t=i*dt
                if i==120: player=replace(player,jump=Jump(t+ahead,up,.25,push))
                player=player.advance(t,t+dt,**limits)
                rows.append((t+dt,player,pc.body_zones('k',player,t+dt)))
        return rows

    def _flight(self, rows):
        """The rows between the last foot leaving the turf for the jump and the first one back."""
        air=[i for i,(t,p,_) in enumerate(rows) if t>.6 and p.gait.hop and len(p.gait.hop)>2]
        self.assertTrue(air)
        self.assertEqual(air,list(range(air[0],air[-1]+1)))
        return air[0],air[-1]

    def test_a_standing_jump_dips_springs_and_lands_softly(self):
        rows=self._jumped(0.); off,on=self._flight(rows)
        knee=[max(_knee_flexion(z,s) for s in ('left','right')) for _,_,z in rows]
        hips=[p.gait.rise[0] for _,p,_ in rows]
        # Push-offs bend the knee 70-97 degrees at the deepest and all but straighten it.
        self.assertTrue(55<max(knee[:off])<105,max(knee[:off]))
        self.assertLess(knee[off],35)
        # In the air it bends again, and reaches for the turf nearly straight
        # (19-24 degrees at contact, 69-93 at the deepest after headers).
        self.assertGreater(max(knee[off:on]),40)
        self.assertLess(knee[on],40)
        self.assertTrue(50<max(knee[on:on+120])<110,max(knee[on:on+120]))
        # As high as it was meant to go, and a jump's flight long.
        self.assertAlmostEqual(max(hips),2.8**2/2/9.81,delta=.04)
        self.assertTrue(.45<rows[on][0]-rows[off][0]<.65)
        self.assertLess(abs(hips[-1]),.03)

    def test_both_boots_hang_alike_in_a_standing_jump(self):
        rows=self._jumped(0.); off,on=self._flight(rows)
        for _,_,zones in rows[off:on]:
            low=[min(_lowest(z) for z in zones if z.zone==s+'_foot') for s in ('left','right')]
            self.assertAlmostEqual(*low,delta=.01)

    def test_a_foot_already_due_as_it_meets_the_turf_lands(self):
        # A jumping body's stride runs to its first landing beat just before the turf and waits there, standing still: the
        # touchdown then has no rate to time it by (seen in a full match as "Invalid moving contact zone").
        for speed in (3.,6.):
            rows=self._jumped(speed,2.6); off,on=self._flight(rows)
            down=next(i for i in range(off,len(rows)) if rows[i][1].gait.left.lift is None or rows[i][1].gait.right.lift is None)
            t,player,_=rows[down-1]; gait=player.gait
            due=replace(player,gait=replace(gait,phase=min(gait.left.land,gait.right.land)))
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                after=due.advance(t,t+1/240,top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.)
            feet=(after.gait.left,after.gait.right)
            self.assertTrue(any(f.lift is None for f in feet),speed)
            self.assertTrue(all(math.isfinite(v) for f in feet for v in f.anchor),(speed,feet))

    def test_a_jump_swings_the_arms(self):
        # Back as the body dips and up as it leaves the turf (Lees et al. 2004).
        for speed in (0.,5.):
            rows=self._jumped(speed,2.6); off,on=self._flight(rows)
            for side in ('left','right'):
                hand=[tuple(a-b for a,b in zip(next(z.centre for z in zones if z.zone==side+'_hand'),(*p.position,p.gait.rise[0]))) for _,p,zones in rows]
                if not speed: self.assertLess(min(h[0] for h in hand[120:off]),-.12,side)
                self.assertGreater(max(h[2] for h in hand[off:on]),1.05,(speed,side))
                self.assertGreater(max(math.dist(h,hand[off]) for h in hand[off:on]),.1,(speed,side))

    def _elbows(self, zones):
        """(how far the upper arm is up from hanging, how far the elbow is bent), degrees, left and right."""
        from body import arm_joints
        out=[]
        for side in ('left','right'):
            shoulder,elbow,wrist=arm_joints(zones,side)
            upper,fore=(tuple(b-a for a,b in zip(*ends)) for ends in ((shoulder,elbow),(elbow,wrist)))
            out.append((math.degrees(math.acos(-upper[2]/math.hypot(*upper))),math.degrees(math.acos(max(-1.,min(1.,sum(u*f for u,f in zip(upper,fore))/math.hypot(*upper)/math.hypot(*fore)))))))
        return out

    def test_arms_are_up_and_bent_in_the_air(self):
        # For balance and to keep others off (Kristensen et al. 2004; the upper
        # arm at or above the shoulder in most elbows to the head, BJSM 2004).
        for speed in (0.,4.):
            rows=self._jumped(speed,2.8); off,on=self._flight(rows)
            for up,bent in self._elbows(rows[(off+on)//2][2]):
                self.assertGreater(up,35.,speed); self.assertLess(up,125.,speed)
                self.assertGreater(bent,45.,speed); self.assertLess(bent,130.,speed)

    def test_no_two_players_hold_their_arms_alike_in_the_air(self):
        from body import Gait, arm_swing, movement_style, steady_gait
        def held(key):
            gait=replace(steady_gait((0.,0.),(0.,0.),0.,1.8,0.,0.,movement_style(key)),thrown=(1.,0.,0.),aloft=1.,hop=(2.8,0.,1.))
            swing=arm_swing(gait,1.8); return [swing[side][3] for side in ('left','right')]
        players=[held(f'p{n}') for n in range(40)]
        lifts=[l for pair in players for l in pair]
        self.assertGreater(max(lifts)-min(lifts),math.radians(40))
        self.assertGreater(sum(abs(l-r)>math.radians(10) for l,r in players),15)

    def test_the_elbows_drive_back_through_the_flight(self):
        from body import arm_joints
        for speed in (0.,4.):
            rows=self._jumped(speed,2.8); off,on=self._flight(rows)
            for side in ('left','right'):
                early,late=(arm_joints(rows[i][2],side) for i in (off+(on-off)//5,off+(on-off)*4//5))
                self.assertGreater((early[1][0]-early[0][0])-(late[1][0]-late[0][0]),.06,(speed,side))

    def _held_in_the_air(self, at=1., up=2.8, **player):
        """How (lifted, bent) each arm is halfway up a standing jump that leaves about ``at`` s."""
        import physics as pc
        from movement import Jump, PhysicalPlayer, PlayerIntent
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.); dt=1/240
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',PhysicalPlayer((30.,34.,0.,0.),0.,PlayerIntent((30.,34.),0.,0.,0.),**player),0.); top=0.
            for i in range(round((at+.9*up/9.81)*240)):
                if i==round((at-.5)*240): p=replace(p,jump=Jump(at,up,.25,(0.,0.)))
                p=p.advance(i*dt,(i+1)*dt,**limits)
            return self._elbows(pc.body_zones('k',p,(i+1)*dt))

    def test_no_two_jumps_by_one_player_are_the_same(self):
        def spread(**player):
            held=[self._held_in_the_air(at,luck=n,**player) for n,at in enumerate((.8,.95,1.1,1.25,1.4))]
            return sum(max(h[s][n] for h in held)-min(h[s][n] for h in held) for s in (0,1) for n in (0,1))/4
        clumsy,steady=spread(balance=25,freshness=.7),spread(balance=95)
        self.assertGreater(clumsy,12.)
        self.assertGreater(steady,1.)
        self.assertGreater(clumsy,1.8*steady)       # precise ones are more controlled

    def test_a_harder_jump_swings_the_arms_higher(self):
        # The arms give a jump about a tenth of its speed (Lees et al. 2004).
        little,big=(sum(a[0] for at in (.8,.95,1.1,1.25) for a in self._held_in_the_air(at,up=up,balance=90))/8 for up in (1.4,3.))
        self.assertGreater(big,little+10.)

    def test_a_knock_in_the_air_does_not_drop_the_arms(self):
        rows=self._jumped(0.,2.8); off,on=self._flight(rows); player=rows[off+30][1]; t=rows[off+30][0]
        import physics as pc
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            player=player.pushed([((0.,20.),1.2,0.)],t,1/240)
            self.assertIsNotNone(player.sway)
            for n in range(30): player=player.advance(t+n/240,t+(n+1)/240,**limits)
            for up,_ in self._elbows(pc.body_zones('k',player,t+30/240)): self.assertGreater(up,35.)

    def _pushed_off(self, push, speed=0., **player):
        """(time, player, trunk's lean (ahead, left) degrees) of a jump with that sideways push."""
        import physics as pc
        from tests.body_helpers import trunk_axis
        from movement import Jump, PhysicalPlayer, PlayerIntent
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.); rows=[]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',PhysicalPlayer((30.,34.,speed,0.),0.,PlayerIntent((60.,34.) if speed else (30.,34.),0.,0.,speed),**player),0.)
            for i in range(360):
                if i==96: p=replace(p,jump=Jump(.9,2.8,.25,push))
                p=p.advance(i/240,(i+1)/240,**limits); up=trunk_axis(pc.body_zones('k',p,(i+1)/240))
                rows.append(((i+1)/240,p,[math.degrees(math.atan2(up[n],up[2])) for n in (0,1)]))
        return rows

    def test_the_legs_build_a_push_to_the_side_before_they_leave_the_turf(self):
        for push in ((0.,1.5),(-1.5,0.),(1.,-1.)):
            rows=self._pushed_off(push)
            fly=[n for n,(_,p,_) in enumerate(rows) if p.gait.hop and len(p.gait.hop)>2]
            got=rows[fly[0]+2][1].state[2:]
            for v,w in zip(got,push): self.assertAlmostEqual(v,w,delta=.12*math.hypot(*push),msg=push)
            jolts=[math.dist(b[1].state[2:],a[1].state[2:]) for a,b in zip(rows[:fly[2]],rows[1:])]
            self.assertLess(max(jolts),.15*math.hypot(*push),push)

    def test_a_pushed_jump_goes_where_it_was_foretold(self):
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.)
        for push in ((0.,1.5),(1.5,0.),(-.8,0.)):
            rows=self._pushed_off(push); t,top,_=next(r for r in rows if r[1].gait.hop and len(r[1].gait.hop)>2 and r[1].gait.rise[1]<=0)
            for n in (100,150,172):         # before, in the dip and as it drives
                at,p,_=rows[n]; said=p.advance(at,t,**limits).position
                self.assertLess(math.dist(said,top.position),.06,(push,n))

    def test_the_trunk_leans_the_way_it_jumps(self):
        def lean(push):
            rows=self._pushed_off(push); fly=[r for r in rows if r[1].gait.hop and len(r[1].gait.hop)>2]
            return fly[len(fly)//2][2]
        for push in ((1.5,0.),(-1.5,0.),(0.,1.5),(0.,-1.5)):
            tilt=lean(push); along=sum(t*v for t,v in zip(tilt,push))/1.5; across=abs(tilt[0]*push[1]-tilt[1]*push[0])/1.5
            self.assertTrue(5.<along<25.,(push,tilt)); self.assertLess(across,3.,(push,tilt))
        self.assertLess(math.hypot(*lean((0.,0.))),2.)

    def test_a_running_jump_leaves_off_one_foot_with_its_legs_apart(self):
        for speed in (3.,5.):
            rows=self._jumped(speed,2.6); off,on=self._flight(rows)
            was=rows[off-1][1].gait
            self.assertEqual(sum(f.lift is None for f in (was.left,was.right)),1,speed)
            feet=[[next(z.centre[0] for z in zones if z.zone==s+'_foot') for s in ('left','right')] for _,_,zones in rows[off:on]]
            self.assertGreater(max(abs(a-b) for a,b in feet),.35,speed)
            # The player keeps running once it is down.
            self.assertGreater(rows[-1][1].state[2],.9*speed)

    def test_a_jump_is_as_high_as_meant_when_it_is_meant_to(self):
        # A runner can only leave off a foot it has down, so it goes a little
        # sooner or later than the moment asked for and is still near its top.
        for speed in (0.,3.,5.):
            for ahead in (.5,.7):
                rows=self._jumped(speed,2.6,ahead); top=.5+ahead+2.6/9.81
                then=min(rows,key=lambda r:abs(r[0]-top))[1].gait.rise[0]
                self.assertAlmostEqual(then,2.6**2/2/9.81,delta=.08,msg=(speed,ahead))

    def test_a_walker_fits_its_last_steps_to_the_moment_it_jumps(self):
        # It steps quicker, holds back or stops rather than leaving on
        # whichever step comes round: up to 280 ms and 47 cm off before.
        for speed,ahead in ((.8,.75),(1.2,.75),(1.2,.8),(1.6,1.),(2.,1.2),(2.4,1.3)):
            rows=self._jumped(speed,2.6,ahead); off,on=self._flight(rows)
            then=max(r[1].gait.rise[0] for r in rows[off:on+1])     # as high as it meant to
            self.assertLess(abs(rows[off][0]-.5-ahead),.16,(speed,ahead)); self.assertAlmostEqual(then,2.6**2/2/9.81,delta=.1,msg=(speed,ahead))

    def test_only_jumps_there_is_time_and_force_for_are_planned(self):
        # Legs need about half a second to dip and spring from standing, a
        # step to come to it running, and have less of a contact the faster they go.
        import physics as pc
        from body import running_spring
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            stands,runs=(self._jumped(speed)[100][1] for speed in (0.,7.))
        self.assertTrue(.3<stands.jump_lead(2.6)<.6,stands.jump_lead(2.6))
        self.assertTrue(.1<runs.jump_lead(2.6)<.3,runs.jump_lead(2.6))
        self.assertEqual(replace(stands,gait=None).jump_lead(2.6),0.)
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420))
        plan=lambda player: pc.takeoff_jump(player,.42,1.2,.4,3.,'one',limits)
        self.assertLessEqual(plan(runs).speed,running_spring(7.,runs.height,runs.gait.style)+1e-6)
        self.assertGreater(plan(replace(runs,gait=None)).speed,2.7)

    def test_one_with_no_time_to_spring_leaves_later(self):
        rows=self._jumped(0.,2.6,0.); off,_=self._flight(rows)
        self.assertTrue(.25<rows[off][0]-.5<.6,rows[off][0])

    def test_nothing_jumps_as_a_jump_starts_or_ends(self):
        for speed in (0.,3.,6.):
            rows=self._jumped(speed,2.6)
            for (_,a,za),(t,b,zb) in zip(rows,rows[1:]):
                for one,two in zip(za,zb):
                    moved=math.dist([y-x for x,y in zip((*a.position,0.),one.centre)],[y-x for x,y in zip((*b.position,0.),two.centre)])
                    self.assertLess(moved,.09,(speed,round(t,3),two.zone))

    def test_a_jump_looked_ahead_to_is_the_one_it_makes(self):
        # Headers are planned from a look ahead.
        import physics as pc
        limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.)
        for speed in (0.,5.):
            rows=self._jumped(speed,2.6)
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                start=rows[120][1]; at=.5+.6+2.6/9.81
                ahead=pc.body_zones('k',start.advance(rows[120][0],at,**limits),at)
            live=min(rows,key=lambda r:abs(r[0]-at))[2]
            one,two=(next(z.centre for z in zones if z.zone=='head') for zones in (ahead,live))
            self.assertLess(math.dist(one,two),.08,speed)
