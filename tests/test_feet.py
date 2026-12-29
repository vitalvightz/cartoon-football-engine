"""Feet, boots and ankles."""
import math
import unittest
from dataclasses import replace
from tests import test_contacts
from tests.body_helpers import (
    BALL_IN, BALL_OUT, HEEL, TIP, TOE_IN, TOE_OUT, _ankle_angles, _boot_pitch, _ends, _gait_run, _knee_flexion, _steady, standing)
from tests.swap import source
from unittest.mock import patch


class FootTests(unittest.TestCase):
    def test_boot_matches_foot_anthropometry(self):
        from body import boot_parts, ankle_height, FOOT, TOE_ROOM, BOOT_UPPER, ANKLE
        for height in (1.66,1.8,1.99):
            fl=FOOT*height
            ends=[(*end,r) for *two,r,_,stud in boot_parts(height,'left') if not stud for end in two]
            back=min(x-r for x,y,z,r in ends); front=max(x+r for x,y,z,r in ends)
            wide=max(y+r for x,y,z,r in ends)-min(y-r for x,y,z,r in ends)
            self.assertAlmostEqual(front-back,fl+TOE_ROOM+2*BOOT_UPPER,delta=1e-9)
            self.assertAlmostEqual(wide,.38*fl+2*BOOT_UPPER,delta=.01*fl)
            self.assertAlmostEqual(min(z-r for x,y,z,r in ends),-ankle_height(height),delta=1e-12)
            self.assertAlmostEqual(ankle_height(height)-.012,ANKLE*height)
        # ANSUR II men's medians at a median-height 1.76 m man: foot 27.1 cm,
        # breadth 10.2 cm, lateral malleolus 7.3 cm (the ankle sits just below).
        self.assertAlmostEqual(FOOT*1.76,.271,delta=.005)
        self.assertAlmostEqual(.38*FOOT*1.76,.102,delta=.003)
        self.assertLess(ANKLE*1.76,.073)

    def _probe(self,parts,start,way):
        """Where a line from ``start`` along the unit vector ``way`` meets a posed boot."""
        from ball import MovingContact, room
        zones=[MovingContact('p',tuple((p+q)/2 for p,q in zip(a,b)),(0.,0.,0.),r,'left_foot',1.,axis=tuple((p-q)/2 for p,q in zip(a,b))) for a,b,r in parts]
        gone=0.
        while gone<.6:
            at=tuple(s+gone*w for s,w in zip(start,way)); left=min(room(z,at) for z in zones)
            if left<1e-6: return at
            gone+=left
        return None

    def test_boot_is_as_high_and_as_wide_as_a_foot_along_its_length(self):
        from body import pose_boot, ankle_height, FOOT, BOOT_SOLE, BOOT_UPPER, ANKLE_FROM_HEEL
        height=1.8; fl=FOOT*height
        boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,ankle_height(height)),(1.,0.,0.),0.,0.,0.,height,'left')
        # 91 feet scanned under full body weight (Schuster et al., doi
        # 10.48610/a559c92), as shares of foot length: the mean height, and how
        # far the inner and outer edges lie from the middle. One foot differs
        # from another by about 4 mm. A boot adds its sole and upper; further
        # back than half way the shin stands on it.
        for share,top in ((.50,.273),(.60,.223),(.72,.165),(.80,.130),(.90,.095)):
            tops=[self._probe(boot,(share*fl,y/200,.3),(0.,0.,-1.)) for y in range(-14,15)]
            self.assertAlmostEqual(max(p[2] for p in tops if p),BOOT_SOLE+top*fl+BOOT_UPPER,delta=.006,msg=share)
        for share,inner,outer in ((.13,.122,.126),(.30,.156,.140),(.40,.159,.158),(.50,.162,.179),(.60,.172,.192),(.72,.194,.184),(.80,.191,.173)):
            for out,edge in ((-1,inner),(1,outer)):
                sides=[self._probe(boot,(share*fl,out*.3,z/200),(0.,-out,0.)) for z in range(1,14)]
                self.assertAlmostEqual(max(out*p[1] for p in sides if p),edge*fl+BOOT_UPPER,delta=.005,msg=(share,out))

    def test_the_inside_of_the_boot_leaves_the_sole_for_the_arch(self):
        from body import pose_boot, ankle_height, FOOT, ANKLE_FROM_HEEL
        height=1.8; fl=FOOT*height
        for side,out in (('left',1),('right',-1)):
            boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,ankle_height(height)),(1.,0.,0.),0.,0.,0.,height,side)
            under=lambda share: self._probe(boot,(share*fl,-out*.1*fl,-.1),(0.,0.,1.))[2]
            self.assertGreater(under(.45),under(.72)+.005)

    def _edges(self,share,height=1.8):
        """How far out a left boot reaches (inner, outer; m) at a share of its length."""
        from body import boot_parts
        bars=[row[:3] for row in boot_parts(height,'left') if not row[4]]
        back,front=min(e[0]-r for *two,r in bars for e in two),max(e[0]+r for *two,r in bars for e in two)
        x=back+share*(front-back); out=[]
        for a,b,r in bars:
            for n in range(201):
                c=[p+n/200*(q-p) for p,q in zip(a,b)]; w=r*r-(c[0]-x)**2
                if w>0: out+=[c[1]-math.sqrt(w),c[1]+math.sqrt(w)]
        return min(out),max(out),front-back

    def test_every_stud_grows_out_of_the_sole_inside_its_edge(self):
        import importlib.util, os
        from body import boot_parts
        spec=importlib.util.spec_from_file_location('soles',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'tools/viz/soles.py'))
        soles=importlib.util.module_from_spec(spec); spec.loader.exec_module(soles)
        bars=[row[:3] for row in boot_parts(1.8,'left') if not row[4]]; back=min(e[0]-r for *two,r in bars for e in two); long=self._edges(.5)[2]
        own=[(a,b,r,r) for a,b,r,_,stud in boot_parts(1.8,'left') if stud]
        for name in (*soles.SOLES,'the engine'):
            for a,b,r,q in own if name=='the engine' else [bar for _,stud in soles.studs(name,1.8,'left') for bar in stud]:
                for (x,y,_),w in ((a,r),(b,q)):
                    low,high,_=self._edges((x-back)/long); self.assertGreater(min(y-w-low,high-y-w),0.,(name,x,y))

    def test_ten_soles_are_drawn_and_none_plays_differently(self):
        import importlib.util, inspect, os, physics, body, ball
        from body import boot_parts, STUDS, FOOT, ankle_height
        spec=importlib.util.spec_from_file_location('soles',os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'tools/viz/soles.py'))
        soles=importlib.util.module_from_spec(spec); spec.loader.exec_module(soles)
        self.assertEqual(len(soles.SOLES),10); self.assertEqual({soles.sole_of(f'p{n}') for n in range(200)},set(soles.SOLES))
        fl=FOOT*1.8; sole=-ankle_height(1.8)
        for name,studs in soles.SOLES.items():
            self.assertTrue(10<=len(studs)<=13,name); self.assertEqual(sum(at<.35 for at,*_ in studs),4 if name!='forked' else 5,name)
            for n,(at,across,*_) in enumerate(studs):
                for a,b,*_ in studs[:n]: self.assertGreater(math.hypot(at-a,across-b)*fl,.02,name)
            for side in ('left','right'):
                parts=[bar for _,bars in soles.studs(name,1.8,side) for bar in bars]
                self.assertAlmostEqual(min(min(a[2]-r,b[2]-q) for a,b,r,q in parts),sole-STUDS)       # as long as the engine's own
                self.assertGreater(max(max(a[2],b[2]) for a,b,*_ in parts),sole)                    # and grown out of the plate
        for module in (physics,body,ball): self.assertFalse('sole_of' in source(module))    # the match never asks which

    def test_studs_stand_out_of_the_sole_and_sink_into_the_turf(self):
        from body import fit_boot, boot_parts, ankle_height, STUDS
        for side in ('left','right'):
            studs=[row[4] for row in boot_parts(1.8,side)]
            for lift in (0.,.1):
                boot=fit_boot((0.,0.,ankle_height(1.8)+lift),(1.,0.,0.),0.,0.,0.,1.8,side)
                low={kind:min(end[2]-r for (*ends,r),stud in zip(boot,studs) if stud==kind for end in ends) for kind in (False,True)}
                self.assertAlmostEqual(low[False],lift); self.assertAlmostEqual(low[True],lift-STUDS)

    def _meets(self,parts,swing,ball,speed=15.):
        """How a ball is met by a boot moving at ``speed`` along ``swing``."""
        from ball import MovingContact, BallState, step_ball_with_events
        zones=tuple(MovingContact('p',tuple((p+q)/2 for p,q in zip(a,b)),tuple(speed*w for w in swing),r,'left_foot',1.,
                                  axis=tuple((p-q)/2 for p,q in zip(a,b))) for a,b,r in parts)
        state=BallState(ball)
        for _ in range(24):
            state,events=step_ball_with_events(state,players=zones)
            hit=next((e for e in events if e['kind']=='player_contact'),None)
            if hit: return hit
        return None

    def test_a_flat_side_foot_pass_leaves_as_it_does_off_real_feet(self):
        # A ball on the turf met by the inside of a flat foot, swung square to
        # that edge: the foot's own slopes push it towards the toes and up. How
        # far, in degrees, on the mean of 91 scanned feet in a boot; one foot
        # differs from another by 2-8. Friction then takes up to 11 off that.
        from ball import BALL_RADIUS
        from body import pose_boot, ankle_height, FOOT, ANKLE_FROM_HEEL
        height=1.8; fl=FOOT*height
        for side,out in (('left',1),('right',-1)):
            boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,ankle_height(height)),(1.,0.,0.),0.,0.,0.,height,side)
            inner=[max((p for p in (self._probe(boot,(share*fl,-out*.3,z/200),(0.,out,0.)) for z in range(1,12)) if p),key=lambda p:-out*p[1]) for share in (.13,.72)]
            along=math.atan2(out*(inner[1][1]-inner[0][1]),inner[1][0]-inner[0][0]); swing=(math.sin(along),-out*math.cos(along),0.)
            for share,aside,rise in ((.3,5.7,3.5),(.4,15.6,3.8),(.5,21.2,9.2),(.6,16.3,22.),(.7,4.7,31.9)):
                ball=(share*fl+.3*swing[0],inner[0][1]+.3*swing[1],BALL_RADIUS)
                x,y,z=self._meets(boot,swing,ball)['normal']
                off=math.degrees(math.atan2(out*(y*swing[0]-x*swing[1]),x*swing[0]+y*swing[1]))
                self.assertLess(abs(off-aside),9.,(side,share)); self.assertLess(abs(math.degrees(math.asin(z))-rise),13.,(side,share))

    def test_a_centimetre_along_the_boot_changes_a_strike_only_a_little(self):
        # A foot has no dents a ball can drop into. The sharpest turn a ball
        # takes from one spot to the next a centimetre on is 11 degrees at the
        # median of 91 scanned feet and 18 at nine in ten of them.
        from body import pose_boot, boot_parts, ankle_height, FOOT, ANKLE_FROM_HEEL
        height=1.8; fl=FOOT*height
        flat=pose_boot((ANKLE_FROM_HEEL*fl,0.,1.+ankle_height(height)),(1.,0.,0.),0.,0.,0.,height,'left')
        flat=[part for part,row in zip(flat,boot_parts(height,'left')) if not row[4]]      # studs do stand out
        surfaces=dict(inside=((0.,-1.,0.),lambda s: (s*fl,-.3,1.03)),outside=((0.,1.,0.),lambda s: (s*fl,.3,1.03)),
                      instep=((0.,0.,1.),lambda s: (s*fl,-.02,1.35)))
        for name,(swing,at) in surfaces.items():
            was=None
            for mm in range(round(200*fl),round(650*fl),10):
                normal=self._meets(flat,swing,at(mm/1000/fl))['normal']
                if was: self.assertLess(math.degrees(math.acos(min(1.,sum(a*b for a,b in zip(normal,was))))),15.,(name,mm))
                was=normal

    def test_the_toes_meet_a_ball_as_one_rounded_cap(self):
        # A boot closes round the toes. How far (degrees) a toe poke pushes a
        # ball on the turf to the side of the little toe, by how far across the
        # foot it meets it, on the mean of 91 scanned feet in a boot; scooping
        # under one, a step of 5.5 mm turns the push by 15 at most on nine in ten.
        from ball import BALL_RADIUS
        from body import pose_boot, ankle_height, FOOT, ANKLE_FROM_HEEL
        fl=FOOT*1.8
        for side,out in (('left',1),('right',-1)):
            boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,ankle_height(1.8)),(1.,0.,0.),0.,0.,0.,1.8,side)
            aside=lambda swing,ball: math.degrees(math.asin(out*self._meets(boot,swing,ball)['normal'][1]))
            for across,push in ((-.16,-4.),(-.08,6.),(0.,14.),(.06,18.),(.10,18.),(.14,21.)):
                self.assertLess(abs(aside((1.,0.,0.),(1.6*fl,out*across*fl,BALL_RADIUS))-push),8.,(side,across))
            under=[aside((0.,0.,1.),(1.02*fl,out*n/50*fl,.3)) for n in range(-10,9)]
            self.assertLess(max(abs(p-q) for p,q in zip(under,under[1:])),15.,side)

    def test_a_ball_under_the_ball_of_the_foot_is_not_pushed_sideways(self):
        # The studs reach it first, level from one edge of the sole to the other.
        from body import pose_boot, ankle_height, FOOT, ANKLE_FROM_HEEL
        fl=FOOT*1.8
        for side in ('left','right'):
            boot=pose_boot((ANKLE_FROM_HEEL*fl,0.,1.+ankle_height(1.8)),(1.,0.,0.),0.,0.,0.,1.8,side)
            for share in (.6,.7,.8):
                for across in (-.08,-.04,0.,.04,.08):
                    normal=self._meets(boot,(0.,0.,-1.),(share*fl,across*fl,.7))['normal']
                    self.assertLess(abs(math.degrees(math.asin(normal[1]))),8.,(side,share,across))

    def test_a_touch_is_planned_from_the_tip_of_the_boot_not_its_middle(self):
        # The ball in front of a standing player lies against the boot's toes,
        # not inside the boot.
        import physics as pc
        from ball import BALL_RADIUS, room
        from movement import PhysicalPlayer
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',PhysicalPlayer.stationary(0,0,20/105,0.,1.8),0.)
            x,y=player.position; ahead=pc.ball_goal('k',player,(x,y),0.,0.,(x+2.,y+.15))
            boots=[z for z in pc.body_zones('k',player,0.) if z.zone.endswith('_foot')]
            # Nor from a stud, which is only an edge of the sole.
            self.assertGreater(min(z.radius for z in pc.foot_points(boots)),.01)
            self.assertGreater(min(room(z,(*ahead,z.centre[2])) for z in boots),BALL_RADIUS-.001)

    def test_a_standing_player_can_put_the_sole_on_the_ball(self):
        import physics as pc
        from ball import BallState, BALL_RADIUS
        from movement import PhysicalPlayer, PlayerIntent
        limits=test_contacts.PlayerContactTests.limits
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',PhysicalPlayer((20.,34.,0.,0.),0.,PlayerIntent((20.,34.),0.,0.,0.),mass=76.),0.)
            for ahead,aside in ((.45,-.12),(.45,.05),(.6,-.12),(.6,.05)):
                ball=BallState((20.+ahead,34.+aside,BALL_RADIUS))
                planned,_=pc.plan_sole_touch(ball,player,'k',lambda point:(0.,0.,0.),duration=.4,swing_limit=6.,quality=.8,
                                             delay=.05,limits=limits,time_origin=0.,surface=pc.DEFAULT_SURFACE)
                self.assertIsNotNone(planned.control,(ahead,aside))
                _,_,touch=pc.trace_live_pass(ball,{'k':planned},limits=limits,time_origin=0.,stop_at_rest=False,
                                             surface=pc.DEFAULT_SURFACE,max_ticks=120)
                self.assertEqual(touch['action'],'sole_control'); self.assertLess(touch['normal'][2],-.99)

    def test_left_and_right_boots_mirror(self):
        from body import boot_parts
        for (a,b,*kind),(a2,b2,*kind2) in zip(boot_parts(1.8,'left'),boot_parts(1.8,'right')):
            for (x,y,z),end in ((a,a2),(b,b2)): self.assertEqual((x,-y,z),end)
            self.assertEqual(kind,kind2)

    def test_shoe_size_follows_iso_conversions(self):
        from body import shoe_size
        self.assertEqual(shoe_size(1.8),dict(foot_mm=274,mondopoint=275,uk=9.5,us=10.5,eu=43.))
        sizes=[shoe_size(h/100) for h in range(160,206)]
        for a,b in zip(sizes,sizes[1:]):
            self.assertLessEqual(a['uk'],b['uk']); self.assertLessEqual(a['eu'],b['eu'])
        self.assertEqual((shoe_size(1.66)['uk'],shoe_size(1.99)['uk']),(7.,12.5))

    def test_a_boot_pressed_into_the_turf_is_still_posed(self):
        # A falling body can hold an ankle lower than any boot fits under.
        from body import fit_boot, boot_parts, ankle_height
        for side in ('left','right'):
            for low in (0.,.03,.06):
                for pitch,roll in ((0.,0.),(-.8,.3),(.3,-.3)):
                    boot=fit_boot((0.,0.,low),(1.,0.,0.),pitch,roll,0.,1.8,side)
                    self.assertEqual(len(boot),len(boot_parts(1.8,side)))
                    self.assertTrue(all(math.isfinite(v) for *ends,r in boot for end in ends for v in end))

    def test_a_foot_tipped_past_upright_keeps_its_toes_out_of_the_turf(self):
        from body import STUD_TIP, fit_boot, ankle_height
        for degrees in range(-130,-60,2):
            for lift in (.02,.06,.1,.14,.18):
                boot=fit_boot((0.,0.,ankle_height(1.8)+lift),(1.,0.,0.),math.radians(degrees),0.,0.,1.8,'left')
                self.assertGreater(min(end[2]-r for end,r in _ends(boot) if r!=STUD_TIP),-1e-6,(degrees,lift))

    def test_standing_boot_rests_flat_and_turned_boot_stays_rigid(self):
        from body import fit_boot, pose_boot, boot_parts, TOE_EXTENSION
        for side in ('left','right'):
            self._boot_on_turf(side)

    def _boot_on_turf(self,side):
        from body import fit_boot, pose_boot, boot_parts, TOE_EXTENSION
        height=1.8; ankle=(0.,0.,.0822)
        toes,studs=([row[n] for row in boot_parts(height,side) for _ in (0,1)] for n in (3,4))
        flat=_ends(fit_boot(ankle,(1.,0.,0.),0.,0.,0.,height,side))
        for end in (BALL_IN,BALL_OUT,TIP,HEEL): self.assertAlmostEqual(flat[end][0][2],flat[end][1])
        lifted=(0.,0.,.2)
        for pitch in (-.8,-.3,.3):
            for roll in (-.3,0.,.3):
                for ankle_at in (ankle,lifted):
                    boot=_ends(fit_boot(ankle_at,(.6,.8,0.),pitch,roll,0.,height,side))
                    self.assertTrue(all(c[2]-r>=-1e-9 for (c,r),stud in zip(boot,studs) if not stud))
                    straight=_ends(pose_boot(ankle,(1.,0.,0.),0.,0.,0.,height,side))
                    rigid,ref=([c for (c,_),toe in zip(ends,toes) if not toe] for ends in (boot,straight))
                    for i in range(len(rigid)):
                        for j in range(i):
                            self.assertAlmostEqual(math.dist(rigid[i],rigid[j]),math.dist(ref[i],ref[j]))
                    # toes turn about the ball of the foot, never past 70°
                    # However far they bend, the toes stay on the foot at their roots.
                    for root,at in ((TOE_IN,BALL_IN),(TOE_IN,HEEL),(TOE_OUT,BALL_OUT),(TOE_OUT,HEEL),(TOE_IN,TIP)):
                        self.assertAlmostEqual(math.dist(boot[root][0],boot[at][0]),math.dist(straight[root][0],straight[at][0]))
        bent=_ends(pose_boot(ankle,(1.,0.,0.),-.8,0.,TOE_EXTENSION,height,side))
        over=_ends(pose_boot(ankle,(1.,0.,0.),-.8,0.,TOE_EXTENSION+.3,height,side))
        self.assertNotEqual(bent[TIP][0],over[TIP][0])
        # Bending the toes lifts them, on either foot.
        level=_ends(pose_boot(ankle,(1.,0.,0.),0.,0.,0.,height,side))
        raised=_ends(pose_boot(ankle,(1.,0.,0.),0.,0.,.5,height,side))
        self.assertGreater(raised[TIP][0][2],level[TIP][0][2]+.01)


class AnkleTests(unittest.TestCase):
    """The boot moves on its shin as an ankle lets it, planted or swinging."""

    def test_a_swinging_boot_hangs_from_its_shin(self):
        # Runners' ankles go from about 20 degrees pointed at toe-off to near
        # neutral by mid-swing and stay there (Fukuchi et al. 2017).
        for top in (1.4,3.5,8.):
            for r in _steady(top):
                for side in ('left','right'):
                    foot=getattr(r[2],side)
                    if foot.lift is None: continue
                    s=(r[2].phase-foot.lift)/(foot.land-foot.lift); bend,_=_ankle_angles(r[4],side)
                    self.assertTrue(-50.5<bend<20.5,(top,s,bend))
                    if .5<s<.6: self.assertLess(abs(bend),10,(top,s))

    def test_a_heel_coming_up_to_push_off_does_not_dip(self):
        for kwargs in (dict(seconds=3.),dict(turn=(2.,(40.,60.)),seconds=4.5),dict(top=3.,seconds=4.)):
            highest={'left':0.,'right':0.}; dips=[]
            for t,_,gait,feet,_ in _gait_run(**kwargs):
                for side in highest:
                    foot=getattr(gait,side)
                    # (Landing on its toes it does come down.)
                    if foot.lift is not None or foot.landed is not None and t-foot.landed<.1: highest[side]=0.; continue
                    up=-_boot_pitch(feet[side]); highest[side]=max(highest[side],up)
                    dips.append((highest[side]-up,round(t,3),side))
            self.assertLess(max(dips)[0],1.5,(kwargs,max(dips)))

    def test_a_planted_heel_rises_before_the_ankle_runs_out(self):
        from body import stance_pitch, heel_up, roll_ankle, solve_limb, THIGH, SHIN
        height=1.8
        def bend(hip,pitch):
            ankle=roll_ankle((0.,0.),0.,pitch,height,'left')
            knee,end=solve_limb(hip,ankle,(1.,0.,0.),THIGH*height,SHIN*height)
            return math.degrees(pitch+math.atan2(knee[0]-end[0],knee[2]-end[2]))
        was=0.
        for i in range(60):
            # Deep over the foot, the hip coming forward past it.
            hip=(-.2+.01*i,0.,.62)
            pitch=heel_up(stance_pitch(hip,(0.,0.),0.,height,'left'),hip,(0.,0.),0.,height,'left')
            self.assertLessEqual(bend(hip,pitch),30.1,hip)
            # Its heel stays down while the ankle has range left, and comes up evenly.
            if bend(hip,0.)<30: self.assertEqual(pitch,0.)
            self.assertLess(abs(pitch-was),math.radians(6)); was=pitch
        self.assertLess(pitch,math.radians(-20))
        # A sharp turn at a run bends it no further either.
        rows=_gait_run(top=6.,target=(60.,34.),turn=(2.,(29.,60.)),seconds=3.2)
        for r in rows[430:]:
            for side in ('left','right'):
                if getattr(r[2],side).lift is None: self.assertLess(_ankle_angles(r[4],side)[0],36,r[0])

    def test_the_knee_points_over_the_boot(self):
        from body import Foot
        for side,out in (('left',1),('right',-1)):
            for turn,left in ((0,0),(20,0),(40,0),(70,25),(-30,0)):
                # Its hips down 15 cm, so that the knees are bent.
                feet={leg: Foot((20.,34.+(.09 if leg=='left' else -.09)),yaw=math.radians(out*turn) if leg==side else 0.) for leg in ('left','right')}
                posed=standing(gait=dict(feet,rise=(-.15,0.,1.,None)))
                # The hip turns 45 degrees each way; the ankle takes the rest.
                self.assertAlmostEqual(_ankle_angles(posed,side)[1],out*left,delta=3,msg=(side,turn))

    def test_after_a_jump_the_body_runs_on(self):
        import physics as pc
        from movement import Jump, PhysicalPlayer
        limits=dict(top=5.,accel=4.,brake=5.,turn_rate=4.,side_speed=4.,back_speed=3.); dt=1/240
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            player=pc.with_gait('k',replace(PhysicalPlayer.stationary(0,0,20/105,0.,1.8),state=(20.,34.,5.,0.)).target((80.,34.),0.,0.),0.)
            jump=Jump(1.,2.6,.25); player=replace(player,jump=jump)
            knees,hands={'before':[],'after':[]},{'before':[],'after':[]}
            for i in range(480):
                t=i*dt
                # The jump it makes: it leaves off the step nearest the moment meant.
                jump=player.jump or jump
                when='before' if t<jump.launched_at else 'after' if t>=jump.landing_at else None
                # It waits out its recovery before it can jump again.
                self.assertEqual(player.jump is None,t>=jump.ready_at-1e-9,t)
                if when:
                    zones=pc.body_zones('k',player,t)
                    knees[when].append(_knee_flexion(zones,'left'))
                    hands[when].append(next(z.centre[0] for z in zones if z.zone=='left_hand')-player.position[0])
                player=player.advance(t,t+dt,**limits)
        for when in knees:
            self.assertGreater(max(knees[when])-min(knees[when]),60,when)
            self.assertGreater(max(hands[when])-min(hands[when]),.15,when)
