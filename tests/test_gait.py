"""Walking, running, turning and foot placement."""
import itertools, math
import unittest
from dataclasses import replace
from physics import meeting
from tests.body_helpers import TIP, _ankle_angles, _bone, _boot_pitch, _ends, _gait_run, _knee_flexion, _lowest, _pelvis, _steady, _support, footballer, sprint_splits
from unittest.mock import patch


class GaitTests(unittest.TestCase):
    def test_a_sliver_of_a_tick_moves_a_runner_no_differently(self):
        # A ball met just before a tick ends splits it there.
        from body import step_gait, steady_gait
        for n in range(40):
            gait=steady_gait((20.,34.),(3.,0.),0.,1.8,n/40)
            for past in (0.,.1,.3):         # as far as over a foot at its very end
                after=step_gait(gait,(20.+past,34.),(3.,0.),0.,1.8,1.,1.+2e-11)
                self.assertAlmostEqual(after.rise[0],gait.rise[0],delta=1e-6,msg=n); self.assertAlmostEqual(after.rise[1],gait.rise[1],delta=1e-6,msg=n)

    def test_shorter_players_take_shorter_more_frequent_strides(self):
        from body import gait_timing, Style
        for speed in (1.4, 3., 6., 9.):
            for style in (Style(stride=.92), Style(), Style(stride=1.08)):
                short_stride, short_period, _ = gait_timing(speed, 1.65, style)
                tall_stride, tall_period, _ = gait_timing(speed, 2., style)
                self.assertLess(short_stride, tall_stride)
                self.assertGreater(1/short_period, 1/tall_period)
                self.assertAlmostEqual(short_stride/short_period, speed)
                self.assertAlmostEqual(tall_stride/tall_period, speed)

    def test_timing_matches_published_gait(self):
        from body import gait_timing
        for height in (1.66,1.8,1.99):
            for speed in (3.,4.,6.,8.,9.):
                stride,period,duty=gait_timing(speed,height)
                self.assertAlmostEqual(stride/period,speed)
                # Swing time stays near .37 s at every running speed (Weyand 2000).
                self.assertTrue(.33<(1-duty)*period<.47,(height,speed))
        # Walking at 1.4 m/s keeps a foot down about 60% of the stride.
        self.assertTrue(.55<gait_timing(1.4,1.8)[2]<.68)
        # Professional footballers at top speed: about 4.5 steps/s, 109 ms contact.
        stride,period,duty=gait_timing(9.,1.8)
        self.assertLess(abs(2/period-4.49)/4.49,.06)
        self.assertTrue(.08<duty*period<.13)

    def test_walk_turns_to_run_near_froude_one_half_and_later_when_taller(self):
        from body import gait_timing, HIP
        def transition(height):
            lo,hi=.5,5.
            for _ in range(40):
                mid=(lo+hi)/2
                lo,hi=(mid,hi) if gait_timing(mid,height)[2]>.5 else (lo,mid)
            return lo
        for height in (1.66,1.8,1.99):
            froude=transition(height)**2/(9.81*HIP*height)
            self.assertTrue(.4<froude<.6,froude)
        self.assertGreater(transition(1.99),transition(1.66))

    def test_planted_feet_roll_without_sliding(self):
        from body import STUD_TIP
        for kwargs in (dict(stop_at=4.),dict(turn=(2.,(40.,60.))),dict(height=1.66),dict(height=1.99)):
            rows=_gait_run(**kwargs)
            for (t,_,before,a,_),(_,_,after,b,_) in zip(rows,rows[1:]):
                for side in ('left','right'):
                    first,second=getattr(before,side),getattr(after,side)
                    if second.lift is None:
                        # A planted boot rests on the turf.
                        self.assertAlmostEqual(min(c[2]-r for c,r in b[side] if r!=STUD_TIP),0.,places=9)
                    if first.lift is None and second.lift is None and first.anchor==second.anchor:
                        # It may roll on heel or ball, never slide: a point along
                        # its sole touching the turf before or after stays put.
                        touching=[(p,q) for (h,r),(k,_),(l,_),(m,_) in zip(a[side][::2],a[side][1::2],b[side][::2],b[side][1::2])
                                  for f in range(11) for p,q in [[tuple(u+f/10*(v-u) for u,v in zip(*bar)) for bar in ((h,k),(l,m))]]
                                  if r!=STUD_TIP and min(p[2],q[2])-r<1e-3]
                        self.assertTrue(touching,(kwargs,t,side))
                        # (over the turf: rocking from heel to ball within a tick lifts one as it sets down the other)
                        # 1.5 mm a tick (1.2 until 24 December 2026; raised with the user's yes): one tick reaches 1.3, and the same run
                        # started a billionth of a metre to one side .64 to 1.30. Nobody sees it, it does not add up and changes no outcome.
                        self.assertLess(min(math.dist(p[:2],q[:2]) for p,q in touching),1.5e-3,(kwargs,t,side))

    def test_steady_rhythm_matches_timing(self):
        from body import gait_timing
        rows=_gait_run(seconds=5.)
        lands=[t for (t,v,g,_,_),(_,_,h,_,_) in zip(rows,rows[1:]) if abs(v-8.)<1e-3 and g.left.lift is not None and h.left.lift is None]
        _,period,_=gait_timing(8.,1.8)
        gaps=[b-a for a,b in zip(lands,lands[1:])]
        self.assertGreaterEqual(len(gaps),3)
        self.assertTrue(all(abs(g-period)<2/240 for g in gaps),(gaps,period))

    def test_walking_always_keeps_a_foot_down(self):
        rows=_gait_run(top=1.4,target=(40.,34.),seconds=8.)
        steady=[g for t,v,g,_,_ in rows if abs(v-1.4)<1e-3]
        self.assertGreater(len(steady),240*3)
        self.assertTrue(all(g.left.lift is None or g.right.lift is None for g in steady))
        self.assertTrue(any(g.left.lift is not None for g in steady) and any(g.right.lift is not None for g in steady))

    def test_feet_move_continuously_and_settle_when_stopped(self):
        rows=_gait_run(target=(30.,34.),seconds=8.)
        for (_,_,_,a,_),(_,_,_,b,_) in zip(rows,rows[1:]):
            for side in ('left','right'):
                # A swinging foot peaks near twice body speed in sprinting.
                for (p,_),(q,_) in zip(a[side],b[side]):
                    self.assertLess(math.dist(p,q)*240,2.5*8.)
        t,v,gait,feet,zones=rows[-1]
        self.assertLess(v,1e-3)     # (it sways to rest over its feet)
        self.assertTrue(gait.left.lift is None and gait.right.lift is None)
        self.assertTrue(all(_lowest(z)>=-1e-9 for z in zones))

    def test_gait_is_off_without_the_connected_body(self):
        from movement import PhysicalPlayer
        limits=dict(top=8.,accel=4.,brake=5.,turn_rate=4.,side_speed=4.,back_speed=3.)
        player=PhysicalPlayer.stationary(0,0,20/105,0.).target((80.,34.),0.,0.)
        self.assertIsNone(player.advance(0.,1.,**limits).gait)
        self.assertIsNone(player.advance_many(0.,[.5,1.],**limits)[-1].gait)


class StanceTests(unittest.TestCase):
    def test_spring_mass_bounce_is_continuous_and_matches_morin(self):
        from body import bounce, gait_timing, Gait, Foot
        foot=Foot((0.,0.))
        for speed in (3.,5.,8.,9.):
            _,period,duty=gait_timing(speed,1.8)
            z=[bounce(Gait(i/2000,foot,foot),speed,1.8) for i in range(2001)]
            self.assertLess(max(abs(a-b) for a,b in zip(z,z[1:])),.002)
            self.assertAlmostEqual(min(z),0.,places=4)          # mid-flight peak
        # Footballers' sprint: 109 ms contact at 4.49 steps/s gives about 4 cm.
        _,period,duty=gait_timing(9.,1.8)
        travel=max(bounce(Gait(i/1000,foot,foot),9.,1.8) for i in range(1000))
        self.assertTrue(.03<travel<.05,travel)

    def test_running_is_highest_in_flight_and_lowest_in_stance(self):
        # Pelvis travel: about 6-10 cm jogging, 4-6 cm sprinting.
        for top,low,high in ((3.5,.05,.09),(8.,.035,.06)):
            rows=_steady(top)
            z=[_pelvis(r) for r in rows]
            self.assertTrue(low<max(z)-min(z)<high,(top,max(z)-min(z)))
            self.assertEqual(_support(rows[z.index(max(z))]),'flight')
            self.assertEqual(_support(rows[z.index(min(z))]),'single')

    def test_walking_vaults_over_the_stance_leg(self):
        rows=_steady(1.4)
        z=[_pelvis(r) for r in rows]
        self.assertEqual(_support(rows[z.index(max(z))]),'single')
        # Measured walking travel is 4-5 cm (COM 4.4-4.8 cm at 1.2-1.6 m/s).
        self.assertTrue(.04<max(z)-min(z)<.055,max(z)-min(z))
        # Lowest around heel strike, when weight passes to the new leg.
        low=rows[z.index(min(z))][2]
        self.assertLess(min(abs(math.remainder(low.phase-at,1.)) for at in (0.,.5)),.1)
        # The weight transfer is smooth: vertical velocity changes gradually,
        # with the knee flexing up to 25° in the loading response.
        v=[(b-a)*240 for a,b in zip(z,z[1:])]
        self.assertLess(max(abs(b-a) for a,b in zip(v,v[1:])),.35)
        # Then, once the other foot bears weight, the trailing knee folds to
        # about 40° before its foot leaves (pre-swing, Perry & Burnfield).
        loading,trailing=[],[]
        for r in rows:
            for s,o in (('left','right'),('right','left')):
                foot,other=getattr(r[2],s),getattr(r[2],o)
                if foot.lift is None:
                    last=other.lift is None and other.landed>foot.landed
                    (trailing if last else loading).append(_knee_flexion(r[4],s))
        self.assertTrue(15<max(loading)<=25.5,max(loading))
        self.assertTrue(35<max(trailing)<45,max(trailing))

    def test_starting_from_standing_has_no_pelvis_jolt(self):
        # The first steps rephase the stride; the pelvis follows the new
        # rhythm smoothly and running takes over from walking without a kink.
        for top in (1.4,8.):
            rows=_gait_run(top=top,target=(90.,34.),seconds=1.5)
            z=[_pelvis(r) for r in rows]
            v=[(b-a)*240 for a,b in zip(z,z[1:])]
            self.assertLess(max(abs(x) for x in v),1.2,top)
            self.assertLess(max(abs(b-a) for a,b in zip(v,v[1:])),.45,top)

    def test_running_knee_bends_in_stance(self):
        rows=_steady(3.5)
        flexion=[_knee_flexion(r[4],s) for r in rows for s in ('left','right') if getattr(r[2],s).lift is None]
        # Runners peak near 45° at mid-stance, landing nearly under the body.
        self.assertTrue(38<max(flexion)<50,max(flexion))

    def test_stance_knee_never_locks_straight(self):
        # About 10° walking; running 17° at 2.78 m/s to 23° at 8.33 m/s at
        # touchdown and 17-20° at push-off (Willer et al. 2024), the same or
        # less at top speed: never straighter than those less a deviation.
        for top,least,most in ((1.4,9.5,12.),(3.5,14.5,21.),(8.,16.,26.2)):
            rows=_steady(top)
            flexion=[_knee_flexion(r[4],s) for r in rows for s in ('left','right') if getattr(r[2],s).lift is None]
            self.assertTrue(least<min(flexion)<most,(top,min(flexion)))

    def test_boot_strikes_on_its_heel_and_pushes_off_its_ball(self):
        from body import pose_boot
        level=_boot_pitch(_ends(pose_boot((0.,0.,.1),(1.,0.,0.),0.,0.,0.,1.8,'left')))
        # Foot-ground angle at touchdown: about 20° walking; joggers landing
        # under the body 5.5 ± 7.6° (Heiderscheit et al. 2011), and rearfoot
        # strikers over 8° (Altman & Davis 2012). The boot now rolls flat over
        # 50 ms, so this is the angle it lands at, not the one it snapped to.
        for top,low,high in ((1.4,10,20.001),(3.5,-2.,14.)):
            rows=_steady(top)
            pairs=list(zip(rows,rows[1:]))
            lands=[_boot_pitch(b[3]['left'])-level for a,b in pairs if a[2].left.lift is not None and b[2].left.lift is None]
            offs=[(_boot_pitch(a[3]['left'])-level,a[3]['left']) for a,b in pairs if a[2].left.lift is None and b[2].left.lift is not None]
            self.assertTrue(lands and offs)
            self.assertTrue(all(low<p<=high for p in lands),lands)
            for pitch,spheres in offs:
                self.assertLess(pitch,-5)
                # The toes stay on the turf, bent up at the ball of the foot.
                self.assertLess(spheres[TIP][0][2]-spheres[TIP][1],1e-4)


class TurnTests(unittest.TestCase):
    """Turning on the spot, the feet step round and the body stays over them."""

    def _turned(self, degrees, rate=420):
        import physics as pc
        from movement import PhysicalPlayer
        dt=1/240; rows=[]; body={}
        if rate is None: limits,body=footballer(30),dict(strength=30,balance=30)
        else: limits=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(rate),side_speed=4.,back_speed=5.)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',replace(PhysicalPlayer.stationary(0,0.,.3,0.,1.8),**body),0.); spot=player.position
            for i in range(480):
                t=i*dt
                if i==48: player=player.target(spot,math.radians(degrees),t)
                player=player.advance(t,t+dt,**limits)
                rows.append((t+dt-.2,player,pc.body_zones('k',player,t+dt)))
        return rows

    def test_the_feet_step_round_with_the_body(self):
        # Healthy adults turn 180 degrees in 2-3 steps of about 120 degrees
        # when hurried, the foot on the side they turn to first (Khobkhun et al. 2023;
        # B5 of docs/TESTING_STANDARD.md).
        for degrees in (90,-90,170,-170):
            rows=self._turned(degrees,rate=None); first=None; steps=0
            for (_,was,_),(t,now,zones) in zip(rows,rows[1:]):
                for side in ('left','right'):
                    a,b=getattr(was.gait,side),getattr(now.gait,side)
                    if a.lift is None and b.lift is not None: first,steps=first or side,steps+1
                    if b.lift is not None: continue
                    # A planted boot stays as it was put and the hips go no further than they turn.
                    if a.lift is None: self.assertEqual(a.yaw,b.yaw,(degrees,t,side))
                    self.assertLess(abs(math.degrees(math.remainder(now.facing-b.yaw,math.tau))),45.5,(degrees,t,side))
                    # (The plane of a leg all but straight is not to be told.)
                    if _knee_flexion(zones,side)>5: self.assertLess(abs(_ankle_angles(zones,side)[1]),11,(degrees,t,side))
            self.assertEqual(first,'left' if degrees>0 else 'right',degrees)
            self.assertIn(steps,(2,3,4),degrees)
            for t,player,_ in rows:
                off=abs(math.degrees(math.remainder(player.facing-math.radians(degrees),math.tau)))
                if t>1.: self.assertLess(off,1,(degrees,t))
                if t>1.3:
                    for side in ('left','right'):
                        self.assertIsNone(getattr(player.gait,side).lift)
                        self.assertLess(abs(math.degrees(math.remainder(player.facing-getattr(player.gait,side).yaw,math.tau))),23,(degrees,side))

    def test_a_turning_foot_clears_the_turf(self):
        rows=self._turned(170)
        for side in ('left','right'):
            low=[min(_lowest(z) for z in zones if z.zone==side+'_foot') for _,_,zones in rows]
            self.assertGreater(max(low),.03,side)
            self.assertGreater(min(low),-.005,side)

    def test_the_body_turns_evenly_and_its_arms_go_with_it(self):
        from physics import _from_frame
        for degrees in (90,170):
            rows=self._turned(degrees)
            # (over 12.5 ms: one foot takes over from the other between two ticks)
            rates=[math.degrees(math.remainder(b[1].facing-a[1].facing,math.tau))*80 for a,b in zip(rows,rows[3:])]
            on=[r for r in rates if r>1]
            self.assertGreater(min(on[5:-5]),60,degrees)      # it does not stop to wait for a foot
            for side in ('left','right'):
                hand=[]
                for _,p,zones in rows:
                    x,y,_=(a-b for a,b in zip(next(z.centre for z in zones if z.zone==side+'_hand'),(*p.position,0.)))
                    c,s=math.cos(p.facing),math.sin(p.facing); hand.append((c*x+s*y,c*y-s*x))
                self.assertGreater(max(math.dist(h,hand[0]) for h in hand),.1,(degrees,side))
                self.assertLess(math.dist(hand[-1],hand[0]),.03,(degrees,side))


class LeanTests(unittest.TestCase):
    def test_trunk_leans_with_the_push(self):
        from body import RUNNING_LEAN
        rows=_gait_run(target=(30.,34.),seconds=8.)
        peak=max(range(len(rows)),key=lambda i:rows[i][1])
        # Speeding up from 3 m/s, over its strides: what its feet give it, a, as
        # atan(a/g) plus the running lean (the feet push in pulses, the trunk
        # follows within about a step).
        up=[r for r in rows[:peak] if r[1]>3.]; a=(up[-1][1]-up[0][1])/(up[-1][0]-up[0][0])
        self.assertGreater(a,2.5)
        self.assertAlmostEqual(sum(r[2].lean[0] for r in up)/len(up),math.atan(a/9.81)+RUNNING_LEAN,delta=math.radians(5))
        # Braking leans it back, as far as the trunk extends (20°).
        back=min(r[2].lean[0] for r in rows[peak:])
        self.assertLess(back,math.radians(-15)); self.assertGreaterEqual(back,math.radians(-20)-1e-9)
        # Standing still it is upright.
        self.assertLess(abs(rows[-1][2].lean[0]),math.radians(.5))
        for a,b in zip(rows,rows[1:]):
            heads=[next(z.centre for z in r[4] if z.zone=='head') for r in (a,b)]
            self.assertLess(math.dist(*heads)*240,2*8.)

    def test_steady_running_leans_slightly_forward_and_walking_stays_upright(self):
        from body import RUNNING_LEAN
        self.assertAlmostEqual(_steady(8.,10)[-1][2].lean[0],RUNNING_LEAN,delta=math.radians(.5))
        self.assertLess(abs(_steady(1.4,10)[-1][2].lean[0]),math.radians(.5))

    def test_body_leans_into_a_turn(self):
        rows=_gait_run(turn=(2.,(40.,60.)))
        turning=[r for r in rows if 2.75<r[0]<4.]
        for r in turning:
            # Turning left: the trunk tilts left (negative right lean), and
            # the head sits inside the pelvis on the turn's side.
            self.assertLess(r[2].lean[1],math.radians(-10))
            head=next(z.centre for z in r[4] if z.zone=='head')
            torso=next(z.centre for z in r[4] if z.zone=='torso')
            facing=math.atan2(*reversed(r[2].velocity))
            left=(-math.sin(facing),math.cos(facing))
            self.assertGreater(sum((h-t)*l for h,t,l in zip(head,torso,left)),.1)


class PlacementTests(unittest.TestCase):
    def test_touchdown_distance_follows_walking_jogging_and_sprint_data(self):
        from body import touchdown_share, gait_timing
        # Sprint: the toe .24 of stature ahead (Garden et al., ISBS 2022),
        # the ankle .77 of a .152-stature foot behind it. Jogging: the heel 9 cm
        # ahead (Heiderscheit et al. 2011), the ankle .23 of a foot before it.
        # Both are measured from the centre of mass, which a runner's lean
        # carries .016 (jogging) and .024 (sprinting) of stature past the hip.
        for speed,ahead in ((1.34,.19),(3.,.085+.016),(9.,.123+.024)):
            _,period,duty=gait_timing(speed,1.8)
            self.assertAlmostEqual(touchdown_share(speed,1.8)*duty*period*speed/1.8,ahead,places=6)

    def test_body_inclines_over_its_feet(self):
        from body import placement, braking, HIP, RUNNING_LEAN
        v=(8.,0.)
        # Turning left at a/g = .5: the foot lands outside (right of) the body
        # by the hip height times a/g (a runner's steady lean pushes nothing).
        x,y=placement((RUNNING_LEAN,-math.atan(.5)),0.,v,1.8)
        self.assertAlmostEqual(y,-HIP*1.8*.5); self.assertAlmostEqual(x,0.)
        accelerating=placement((RUNNING_LEAN+math.atan(.4),0.),0.,v,1.8)[0]
        slowing=placement((RUNNING_LEAN-math.atan(.3),0.),0.,v,1.8)[0]
        self.assertLess(accelerating,0.); self.assertGreater(slowing,-accelerating)
        # Leaning back while backpedalling speeds the body up: not braking.
        self.assertEqual(braking((-math.atan(.3),0.),(-3.,0.),0.,1.8),0.)
        self.assertGreater(braking((-math.atan(.3),0.),(3.,0.),0.,1.8),.8)

    def test_both_feet_land_outside_a_body_leaning_into_a_curve(self):
        # The inside foot too: held to its side of the upright midline, neither side's feet would carry the lean.
        from body import landing_point, STYLE, RUNNING_LEAN, Gait, Foot
        for turn in (1,-1):
            gait=Gait(0.,Foot((0.,0.)),Foot((0.,0.)),(6.,0.),(RUNNING_LEAN,-turn*math.atan(.5)),style=STYLE)
            left,right=(turn*landing_point(gait,side,(0.,0.),(6.,0.),0.,1.8,0.)[1] for side in ('left','right'))
            self.assertLess(max(left,right),-.2,turn)
            self.assertGreater(turn*(left-right),0.)        # and do not cross

    def test_a_cut_drops_the_hips_in_and_tips_the_boots_on_edge(self):
        # Footballers' chests stay within about 10 degrees of upright in a 90 degree cut (PMC12952934), the
        # waist bending about 20 (PMC8766617); their boots meet the turf on edge (Driscoll, side-cut).
        from body import STUD_TIP, _unit
        from physics import on_bone
        bends,tilts,ankles=[],[],[]
        for t,speed,gait,_,zones in _gait_run(turn=(2.,(40.,60.))):
            if not 2.<t<4.5: continue
            hips=[_bone(zones,side+'_thigh')[1] for side in ('left','right')]
            left=_unit((hips[0][0]-hips[1][0],hips[0][1]-hips[1][1],0.))
            angle=lambda v,way: math.atan2(sum(a*b for a,b in zip(v,way)),v[2])
            low,high=([sum(v)/2 for v in zip(*ends)] for ends in (hips,_bone(zones,'chest',1)))
            bends.append((t,-gait.lean[1],angle([b-a for a,b in zip(low,high)],left)))
            for side in ('left','right'):
                foot=getattr(gait,side)
                if foot.lift is not None: continue
                heel=[z for z in zones if z.zone==side+'_foot' and z.radius==STUD_TIP][0]
                a,b=on_bone(heel,1.),on_bone(heel,-1.); v=[y-x for x,y in zip(a,b)]
                if min(a[2],b[2])-STUD_TIP>.004: continue           # up on its toes
                if v[0]*left[0]+v[1]*left[1]<0: v=[-x for x in v]
                ankle,knee=_bone(zones,side+'_shin'); shin=[k-e for k,e in zip(knee,ankle)]
                tilts.append(abs(math.asin(v[2]/math.hypot(*v))))
                ankles.append(math.asin(sum(a*b for a,b in zip(shin,v))/math.hypot(*shin)/math.hypot(*v))*(1 if side=='left' else -1))
                self.assertGreater(min(_lowest(z) for z in zones if z.zone==side+'_foot'),-1e-3)
        self.assertGreater(max(tilts),math.radians(5))
        # The ankle's own range: about 23 degrees rolled in and 12 out, a little more as the heel comes up.
        self.assertLess(max(ankles),math.radians(18)); self.assertGreater(min(ankles),math.radians(-26))
        hard=max(b for _,b,_ in bends); first=next(row for row in bends if row[1]>.8*hard)
        self.assertLess(first[2],first[1]-math.radians(8))

    def test_turning_feet_land_outside_the_turn(self):
        rows=_gait_run(turn=(2.,(40.,60.)))
        pairs=list(zip(rows,rows[1:]))
        outside=[]
        for a,b in pairs:
            if 2.75<b[0]<4.25:
                for s in ('left','right'):
                    if getattr(a[2],s).lift is not None and getattr(b[2],s).lift is None:
                        foot=getattr(b[2],s).anchor
                        facing=math.atan2(*reversed(b[2].velocity))
                        left=(-math.sin(facing),math.cos(facing))
                        body=next(z.centre for z in b[4] if z.zone=='torso')
                        outside.append(sum((f-p)*l for f,p,l in zip(foot,body,left)))
        self.assertTrue(outside)
        # Turning left, the planted feet sit on the right, out of the turn.
        self.assertLess(sum(outside)/len(outside),-.05)

    def test_braking_lowers_the_body_and_plants_feet_ahead(self):
        rows=_gait_run(target=(30.,34.),seconds=5.)
        peak=max(range(len(rows)),key=lambda i:rows[i][1]); top=rows[peak][1]
        up=[r for r in rows[:peak] if r[1]>3.]
        # Once it has a foot ahead of it to brake from, until it all but stands.
        on=next(i for i in range(peak,len(rows)) if rows[i][1]<.85*top)
        slows=rows[on:next(i for i in range(on,len(rows)) if rows[i][1]<1.)]
        mean=lambda part: sum(_pelvis(r) for r in part)/len(part)
        # Half a degree forward for a moment (.47 at worst) does not show.
        self.assertLess(max(r[2].lean[0] for r in slows),math.radians(.5))
        self.assertLess(mean(slows),mean(up)-.015)


class DirectionTests(unittest.TestCase):
    def test_steps_shorten_sideways_and_backwards_within_step_rate(self):
        from body import heading_style, gait_timing, STYLE, SIDE_REACH, BACK_REACH, MAX_STEP_RATE
        reach=lambda d: heading_style(STYLE,(2*math.cos(d),2*math.sin(d)),0.).reach
        self.assertAlmostEqual(reach(0.),1.); self.assertAlmostEqual(reach(math.pi/2),SIDE_REACH)
        self.assertAlmostEqual(reach(math.pi),BACK_REACH)
        self.assertTrue(SIDE_REACH<reach(math.pi/4)<1.)
        for d in (0.,math.pi/4,math.pi/2,math.pi):
            for v in (1.,2.,4.,9.):
                stride,period,_=gait_timing(v,1.8,heading_style(STYLE,(v*math.cos(d),v*math.sin(d)),0.))
                self.assertLessEqual(2/period,MAX_STEP_RATE+1e-9)
                self.assertAlmostEqual(stride/period,v)

    def test_shuffle_backpedal_and_diagonal_keep_the_feet_apart_and_smooth(self):
        for target in ((20.,44.),(20.,24.),(10.,34.),(28.,40.)):
            rows=_gait_run(target=target,top=4.,seconds=4.)
            for a,b in zip(rows,rows[1:]):
                # Facing stays along +x: the left foot keeps left of the right.
                left,right=(sum(c[1] for c,_ in b[3][s])/len(b[3][s]) for s in ('left','right'))
                # A shuffle keeps its base; pulling up on a diagonal the feet may
                # pass as close as a walker's (8-9.5 cm between the ankles,
                # Arellano & Kram 2011) but never touch; so may the foot that
                # drives a body into a shuffle, which has to be on its far side.
                self.assertGreater(left-right,.14 if target[0]<=20. and b[1]>3. else .08,(target,b[0]))
                legs=lambda s:[z for z in b[4] if z.zone.startswith(s) and z.zone.endswith(('foot','shin'))]
                self.assertTrue(not any(meeting(p,q) for p in legs('left_') for q in legs('right_')),(target,b[0]))
                for s in ('left','right'):
                    self.assertLess(max(math.dist(p,q) for (p,_),(q,_) in zip(a[3][s],b[3][s]))*240,20.,(target,b[0],s))
                # From the first step on, the pelvis never jolts: it moves at
                # most about 2 m/s, sinking into a stop (a jolt shows 3-8 m/s).
                self.assertLess(abs(_pelvis(b)-_pelvis(a))*240,2.5,(target,b[0]))
            # Shuffling and backpedalling hold a low, level athletic stance.
            quick=max(r[1] for r in rows); steady=[_pelvis(r) for r in rows if r[1]>.99*quick]
            if target[0]==20.:
                self.assertLess(max(steady)-min(steady),.045,target)
                self.assertGreater(1.-sum(steady)/len(steady),.06,target)


def _curve_run(radius, top, turn, seconds=8.):
    """Run a steady curve (turn +1 left, -1 right), facing along the travel.

    Returns the stance times of each foot after 5 s and the player at the end."""
    import physics as pc
    from unittest.mock import patch
    from movement import PhysicalPlayer
    from dataclasses import replace
    from body import STYLE
    cx, cy = 50., 34.+turn*radius
    dt = 1/240
    limits = dict(top=top, accel=4., brake=5., turn_rate=None, side_speed=4., back_speed=5.6)
    player = pc.with_gait('k', PhysicalPlayer.stationary(50/105, 0., 34/68, 0., 1.8), 0.)
    player = replace(player, gait=replace(player.gait, style=STYLE))
    contacts, down = {'left': [], 'right': []}, {}
    with patch('physics.settings.CONNECTED_LEG_GEOMETRY', True):
        for i in range(round(seconds/dt)):
            t = i*dt
            (x, y), (vx, vy) = player.position, player.state[2:]
            a = math.atan2(y-cy, x-cx)+turn*.6
            target = (cx+radius*math.cos(a), cy+radius*math.sin(a)) if t > 2 else (x+20, y)
            facing = math.atan2(vy, vx) if math.hypot(vx, vy) > .5 else 0.
            player = player.target(target, facing, t)
            before = player.gait
            player = player.advance(t, t+dt, **limits)
            for side in contacts:
                was, now = getattr(before, side), getattr(player.gait, side)
                if was.lift is not None and now.lift is None: down[side] = t+dt
                if was.lift is None and now.lift is not None and down.get(side, 0) > 5:
                    contacts[side].append(t+dt-down[side])
        zones = pc.body_zones('k', player, t+dt)
    return contacts, player, zones


class CurveTests(unittest.TestCase):
    def test_inside_foot_stays_down_longer_in_a_curve(self):
        # Inside contact 6-12% longer than outside (Churchill et al. 2015;
        # Chang & Kram 2007; footballers 0.148 against 0.137 s, Filter et
        # al. 2020).
        for turn, inside, outside in ((1, 'left', 'right'), (-1, 'right', 'left')):
            contacts, _, _ = _curve_run(12., 6., turn)
            mean = lambda s: sum(contacts[s])/len(contacts[s])
            self.assertGreater(mean(inside), 1.05*mean(outside), turn)
            self.assertLess(mean(inside), 1.2*mean(outside), turn)

    def test_trunk_turns_into_the_curve_above_the_hips(self):
        from body import trunk_turn, gait_timing, TRUNK_ROTATION
        stride = gait_timing(6., 1.8)[1]
        for turn in (1, -1):
            # Over a stride the arms' swing turns the shoulders as far one way as the other.
            off = []
            for part in range(8):
                _, player, zones = _curve_run(12., 6., turn, 6.+part/8*stride)
                yaw = trunk_turn(player.gait)
                self.assertGreater(turn*yaw, math.radians(2)); self.assertLess(abs(yaw), TRUNK_ROTATION)
                right, left = _bone(zones, 'chest', 1)
                angle = math.atan2(left[1]-right[1], left[0]-right[0])-(player.facing+math.pi/2)
                off.append(math.remainder(angle-yaw, math.tau))
            # (The sideways lean tilts that axis too, by up to about 2°.)
            self.assertAlmostEqual(sum(off)/8, 0., delta=math.radians(2))
        # Running straight it stays square.
        from body import Gait, Foot
        self.assertEqual(trunk_turn(Gait(0., Foot((0., 0.)), Foot((0., 0.)), (8., 0.), (.1, 0.))), 0.)


class TractionTests(unittest.TestCase):
    @staticmethod
    def _runner(speed=7.05):
        from movement import PhysicalPlayer, PlayerIntent
        from physics import with_gait

        runner = PhysicalPlayer(
            (10., 34., speed, 0.), 0., PlayerIntent((10.01, 34.), 0., 0., 0.),
            height=1.95, mass=75., strength=40, balance=65, gait_style='long_strider',
        )
        return with_gait('k', runner, 0.), footballer(65, pace=40, acceleration=90)

    def test_slip_path_history_does_not_change_the_current_force(self):
        """Software behaviour: same contact position and motion give the same response."""
        player, limits = self._runner()
        for tick in range(330):
            player = player.advance(tick/240, (tick+1)/240, **limits)
        foot = player.gait.left
        self.assertIsNotNone(foot.slip)
        self.assertGreater(abs(foot.slip[1]), .1)
        same_contact = replace(foot, slip=(*foot.slip[:3], 0.))
        replay = replace(player, gait=replace(player.gait, left=same_contact))
        actual = player.advance(330/240, 331/240, **limits)
        counterfactual = replay.advance(330/240, 331/240, **limits)
        self.assertEqual(actual.state, counterfactual.state)
        self.assertEqual(actual.sway, counterfactual.sway)
        self.assertEqual(actual.gait.lean_rate, counterfactual.gait.lean_rate)

    def test_a_sliding_runner_can_recover_during_a_stop(self):
        """Software behaviour: the actual displacement matters over a full braking sequence."""
        from ball import BallState, BALL_RADIUS
        from physics import advance_tick

        deepest_slide = 0.
        # Which entry speed makes a boot slide depends on where in the stride it is told to stop.
        for speed in (7.05, 7.65):
            player, limits = self._runner(speed)
            ball = BallState((80., 60., BALL_RADIUS))
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY', True):
                for _ in range(720):
                    ball, players, _ = advance_tick(ball, {'k': player}, limits=limits, body_contacts=True)
                    player = players['k']
                    self.assertIsNone(player.dive)
                    for foot in (player.gait.left, player.gait.right):
                        if foot.slip:
                            deepest_slide = max(deepest_slide, foot.slip[3])
        self.assertGreater(deepest_slide, .15)


class FootDrivenTests(unittest.TestCase):
    """Nothing but its feet moves a player, and it stands only over them."""
    LIMITS=dict(top=8.,accel=6.,brake=7.,turn_rate=math.radians(420),side_speed=4.,back_speed=5.)

    def _run(self, speed=0., to=(90.,34.), then=None, at=.6, seconds=2., gait=None, limits=None, **more):
        """(s, player) of one at ``speed`` making for ``to``, and from ``at`` s for ``then`` (dx, dy) of where it is."""
        import physics as pc
        from movement import PhysicalPlayer, PlayerIntent
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',replace(PhysicalPlayer((30.,34.,speed,0.),0.,PlayerIntent(to,0.,0.,0.)),**more),0.)
            if gait: p=replace(p,gait=gait(p.gait))
            rows=[(0.,p)]
            for i in range(round(seconds*240)):
                t=i/240
                if then and i==round(at*240): p=replace(p,active=PlayerIntent(tuple(q+d for q,d in zip(p.position,then)),0.,t,0.))
                p=p.advance(t,t+1/240,**(limits or self.LIMITS)); rows.append((t+1/240,p))
        return rows

    def test_its_feet_give_every_change_of_velocity(self):
        for then in ((0.,20.),(-20.,0.),(.01,0.)):
            for (_,a),(_,b) in zip(rows:=self._run(5.,then=then),rows[1:]):
                push=math.dist(a.state[2:],b.state[2:])*240; load=a.gait.rise[2]
                # In the air it flies on; on the turf no push is over what grips there.
                self.assertLessEqual(push,(load*a.trusts*9.81*1.05 if load>0 else 0.)+1e-6)

    def test_a_runner_coasts_ballistically_between_contacts(self):
        """Universal: gravity conserves mechanical energy during free flight."""
        from movement import GRAVITY

        free_ticks = 0
        for (_, before), (_, after) in zip(rows := self._run(seconds=3.), rows[1:]):
            if any(foot.lift is None for player in (before, after) for foot in (player.gait.left, player.gait.right)):
                continue
            z0, v0, force0, _ = before.gait.rise
            z1, v1, force1, _ = after.gait.rise
            self.assertEqual((force0, force1), (0., 0.))
            self.assertEqual(after.state[2:], before.state[2:])
            self.assertAlmostEqual((v1-v0)*240, -GRAVITY, places=9)
            self.assertAlmostEqual((v1*v1-v0*v0)/2+GRAVITY*(z1-z0), 0., places=12)
            free_ticks += 1
        self.assertGreater(free_ticks, 0)

    def test_a_sliding_boot_grips_again_when_its_slide_stops(self):
        """Software behaviour: a planted foot leaves the sliding state at rest."""
        def slid(gait):
            return replace(gait, left=replace(gait.left, slip=(0., .01, 0., 0.)))

        rows = self._run(to=(30., 34.), gait=slid, seconds=1/240, turf=(0., 0.))
        foot = rows[-1][1].gait.left
        self.assertIsNone(foot.lift)
        self.assertIsNone(foot.slip)

    def test_a_runner_stops_as_hard_as_footballers_do(self):
        # B3 of docs/TESTING_STANDARD.md (Lin et al. 2025).
        rows=self._run(7.05,then=(.01,0.),at=.1,seconds=3.4,limits=footballer(50),height=1.8,mass=71.28,strength=50,balance=50)
        v=[p.state[2] for t,p in rows if t>=.1]
        still=next(i for i,u in enumerate(v) if u<.7)
        began=max(i for i in range(still) if v[i]>=.99*v[0])
        mean=(v[began]-v[still])/(still-began)*240
        self.assertTrue(4.63<=mean<=5.57,mean)

    B3=dict(limits=footballer(50),height=1.8,mass=71.28,strength=50,balance=50)
    def test_a_runner_stops_as_hard_wherever_its_stride_was(self):
        # B3 of docs/TESTING_STANDARD.md, on average over when in the stride it is told to stop.
        means=[]
        for beat in range(12):
            v=[p.state[2] for t,p in self._run(7.05,then=(.01,0.),at=.1+beat*.04,seconds=3.4,**self.B3) if t>=.1+beat*.04]
            still=next(i for i,u in enumerate(v) if u<.7); began=max(i for i in range(still) if v[i]>=.99*v[0])
            means.append((v[began]-v[still])/(still-began)*240)
        self.assertTrue(4.63<=sum(means)/12<=5.57,means)

    def test_a_braking_runner_steps_quicker_than_it_ran(self):
        """Universal: a leg wanted sooner does not come through slower (it once did, held to the running rhythm)."""
        def steps(then):
            gaps=[]
            for beat in range(6):
                rows=self._run(7.05,to=(37.05+90,34.),then=then,at=.1+beat*.04,seconds=1.1,**self.B3)
                down=[t for (_,a),(t,b) in zip(rows,rows[1:]) for q in ('left','right') if getattr(a.gait,q).lift is not None and getattr(b.gait,q).lift is None]
                down=[t for t in down if t>.1+beat*.04]; gaps+=[b-a for a,b in zip(down,down[1:3])]
            return sum(gaps)/len(gaps)
        ran,braked=steps(None),steps((.01,0.))
        self.assertLess(braked,ran,(braked,ran))

    def test_a_runner_setting_off_picks_its_feet_up_for_the_step_it_makes(self):
        """Universal: the third swing of a sprint clears the turf by more than a slow run's, and no foot is flung up."""
        from physics import body_zones
        rows=self._run(at=0.,seconds=.8,limits=footballer(65),**self.B1); last={}; high=0.
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for t,p in rows:
                zones={z.zone:z for z in body_zones('k',p,t)}; now={q:zones[f'{q}_foot'].centre[2] for q in ('left','right')}
                for q in last: self.assertLess(abs(now[q]-last[q])*240,6.,(t,q))
                last=now
                if t>.5 and p.gait.right.lift is not None: high=max(high,now['right'])
        self.assertGreater(high,.17)

    def _sent_back(self,speed,degrees,turns):
        """Who of 24 bodies running at ``speed`` falls within 2.1 s of being sent ``degrees`` round, turning to run there or still facing ahead."""
        from movement import PlayerIntent
        to=math.radians(degrees); order=PlayerIntent((30.+50*math.cos(to),34.+50*math.sin(to)),to if turns else 0.,.1,0.); fell=[]
        for (h,m),strength,style,pace in itertools.product(((1.65,60.),(1.8,75.)),(40,90),('compact_arms','tucked','long_strider'),(40,90)):
            limits=footballer(65,pace=pace,acceleration=90)
            p=replace(self._run(speed,seconds=.1,limits=limits,height=h,mass=m,strength=strength,balance=65,gait_style=style)[-1][1],active=order)
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                for i in range(24,528):
                    p=p.advance(i/240,(i+1)/240,**limits)
                    if p.dive: fell.append((h,strength,style,pace,speed,degrees)); break
        return fell

    def test_turning_back_does_not_throw_a_player_over(self):
        """Universal: nobody falls on dry turf for turning round to run back (135 and 150 degrees, 14 and 25 km/h)."""
        self.assertEqual(self._sent_back(4.,135,True)+self._sent_back(7.05,150,True),[])

    def test_a_player_turning_right_round_is_not_stopped_by_its_own_foot(self):
        """Universal: once pushed back the way it came, its next foot does not land in its way and lose that speed again."""
        for told in (2.1,2.2,2.3):
            back=[row[2].velocity[0] for row in _gait_run(turn=(told,(5.,34.)),seconds=5.) if row[0]>told]
            back=back[next(i for i,v in enumerate(back) if v<-.25):][:72]
            self.assertLess(max(v-min(back[:i+1]) for i,v in enumerate(back)),.1,told)

    def test_backing_off_at_an_angle_does_not_throw_a_player_over(self):
        """Universal: nor for backing off that way while still facing play, as a defender does."""
        self.assertEqual(self._sent_back(4.,135,False)+self._sent_back(4.,150,False)+self._sent_back(7.05,150,False),[])

    def test_backing_off_sits_back_with_the_trunk_up(self):
        """Universal: a player backing off flat out folds at the hips over bent knees instead of going over backwards, and is running by 1.5 s."""
        limits=footballer(65); p=self._run(0.,seconds=.1)[-1][1].target((-60.,34.),0.,.1,0.); tilt=[]
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for i in range(24,384):
                p=p.advance(i/240,(i+1)/240,**limits)
                if i>120: tilt.append(math.degrees(p.gait.lean[0]+p.gait.posture[0]))
        self.assertIsNone(p.dive); self.assertGreater(min(tilt),-8.); self.assertLess(max(tilt),20.); self.assertLess(p.state[2],-3.)

    B1=dict(height=1.78,mass=75.4,strength=75,balance=65)
    @unittest.expectedFailure   # see "Open failures" in docs/TESTING_STANDARD.md
    def test_a_footballer_covers_its_first_metres_as_footballers_do(self):
        # B1 of docs/TESTING_STANDARD.md, on the connected body.
        five,=sprint_splits(footballer(65),.3,(5.,),connected=True,**self.B1)
        self.assertTrue(.98<=five<=1.06,five)

    def test_a_footballer_covers_ten_and_twenty_metres_as_footballers_do(self):
        # B2 of docs/TESTING_STANDARD.md, on the connected body.
        ten,twenty=sprint_splits(footballer(65),.5,(10.,20.),connected=True,**{**self.B1,'height':1.8,'mass':74.})
        self.assertTrue(1.67<=ten<=1.78,ten); self.assertTrue(2.93<=twenty<=3.06,twenty)

    def test_a_standing_player_sets_a_foot_back_to_drive_off_at_once(self):
        """Universal rule: no push without a foot behind, so it goes there as fast as a leg steps straight back, not sideways."""
        rows=self._run(to=(90.,34.),at=0.,seconds=.4,limits=footballer(65),**self.B1); moved=False
        for t,p in rows:
            feet=[f for f in (p.gait.left,p.gait.right) if f.lift is None]; moved|=len(feet)<2
            if moved and max(p.position[0]-f.anchor[0] for f in feet)>.25: break
        self.assertLess(t,.2)

    def test_a_walker_told_to_stop_does_in_a_step_or_two(self):
        rows=self._run(1.5,then=(.01,0.),at=0.); went=[p.position[0] for t,p in rows]
        still=next(t for t,p in rows if p.state[2]<=.05)
        self.assertTrue(.3<still<1.,still); self.assertTrue(.3<max(went)-went[0]<.9,max(went)-went[0])

    def test_a_starting_player_sets_its_feet_behind_it(self):
        rows=self._run(to=(90.,34.),at=9.,seconds=1.)
        down=[getattr(b.gait,s).anchor[0]-b.position[0] for (_,a),(_,b) in zip(rows,rows[1:]) for s in ('left','right')
              if getattr(a.gait,s).lift is not None and getattr(b.gait,s).lift is None]
        # Footballers' first steps land about level with the hips, sprinters' .1-.2 m behind.
        for x in down[1:3]: self.assertTrue(-.25<x<0,down)
        self.assertGreater(rows[-1][1].state[2],3.1,down)

    def test_an_order_may_come_into_force_within_a_tick(self):
        """Software behaviour: reaction times end between ticks; this once stopped every full-body match."""
        from movement import PlayerIntent
        end=self._run(to=(30.,34.),seconds=.6,pending=PlayerIntent((40.,34.),0.,0.,.1013))[-1][1]
        self.assertEqual(end.active.target,(40.,34.)); self.assertGreater(end.state[2],.2)

    def test_a_foot_may_lift_right_on_its_beat(self):
        """Software behaviour: a look .2 s ahead in one step can land a foot and lift it; this once stopped full-body matches."""
        from body import Foot, step_gait, steady_gait
        for n in range(40,80,3):
            for speed in (.8,1.6,2.5):
                gait=replace(steady_gait((94.,33.9),(0.,0.),0.,1.7,n/40),
                             left=Foot((93.8,34.),n/40-.1,2.,0.),right=Foot((93.7,33.8),None,None,0.,18.3))
                gait=step_gait(gait,(94.+.2*speed,33.9),(speed,0.),0.,1.7,18.4,18.6)
                for foot in (gait.left,gait.right): self.assertTrue(foot.lift is None or foot.land>foot.lift)

    def test_a_look_ahead_to_standing_still_after_a_knock(self):
        """Software behaviour: a knocked player planned for coming to rest within one step; this once stopped full-body matches."""
        import physics as pc
        from movement import PhysicalPlayer, PlayerIntent
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for n in range(12):
                p=pc.with_gait('k',PhysicalPlayer((30.,34.,1.,0.),0.,PlayerIntent((30.2,34.),0.,0.,0.),sway=(.3,0.,0.,0.,0.,0.)),0.)
                p=replace(p,gait=replace(p.gait,phase=n/12,left=replace(p.gait.left,lift=n/12-.1,land=n/12+.4)))
                self.assertEqual(p.advance(0.,1.,**self.LIMITS).state[2:],(0.,0.))

    def test_one_off_its_feet_does_not_stand_there(self):
        # Its feet a third of a metre to one side of it, it goes over that way until it steps under itself.
        aside=lambda g: replace(g,**{s:replace(getattr(g,s),anchor=(getattr(g,s).anchor[0],getattr(g,s).anchor[1]+.5)) for s in ('left','right')})
        rows=self._run(to=(30.,34.),gait=aside,seconds=4.)
        self.assertGreater(max(math.hypot(*p.state[2:]) for t,p in rows if t<.3),.2)
        end=rows[-1][1]; feet=(end.gait.left,end.gait.right)
        self.assertTrue(all(f.lift is None for f in feet)); self.assertLess(math.hypot(*end.state[2:]),.05)
        self.assertLess(abs(sum(f.anchor[1] for f in feet)/2-end.position[1]),.15)

    def test_a_wider_stance_takes_one_step_once_its_weight_is_over_the_other_foot(self):
        from movement import BodyPose
        rows=self._run(to=(30.,34.),pose=BodyPose(0.,(0.,0.),(.2,.25),((0.,.5),(0.,-.2)),.1))
        lifts=[(s,a[1].position[1]) for a,b in zip(rows,rows[1:]) for s in ('left','right') if getattr(a[1].gait,s).lift is None and getattr(b[1].gait,s).lift is not None]
        self.assertLessEqual(len(lifts),2,lifts); self.assertEqual(lifts[0][0],'left')
        g=rows[-1][1].gait; self.assertGreater(g.left.anchor[1]-g.right.anchor[1],.55)
        self.assertLess(math.hypot(*rows[-1][1].state[2:]),.05)

    def test_a_hard_start_swings_the_arms_from_its_first_steps(self):
        arms=[p.gait.arms for t,p in self._run(seconds=.8) if t>.15]
        self.assertGreater(max(a[0] for a in arms)-min(a[0] for a in arms),math.radians(20))
        self.assertGreater(arms[-1][2],math.radians(70))        # elbows bent as a runner's
        # Stepping aside it has them for its balance.
        self.assertLess(max(p.gait.arms[2] for t,p in self._run(to=(30.,35.8),seconds=.8)),math.radians(70))
