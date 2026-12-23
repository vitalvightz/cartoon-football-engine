"""Body shape, mass, spine and firmness."""
import math
import os
import shutil
import sys
import unittest
from ball import thick
from dataclasses import replace
from tests import test_contacts
from tests.body_helpers import _bone
from tests.swap import swap
from unittest.mock import patch


class BodyShapeTests(unittest.TestCase):
    """The collision body is one capsule per bone, as big as the player."""

    def body(self, height=1.8, mass=76.):
        import physics as pc
        from movement import PhysicalPlayer, PlayerIntent
        player=pc.with_gait('a',PhysicalPlayer((20.,34.,0.,0.),0.,PlayerIntent((20.,34.),0.,0.,0.),height=height,mass=mass),0.)
        with unittest.mock.patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            return pc.body_zones('a',player,0.)

    def volume(self, zones, step=.02):
        """Litres inside any part, counted on a grid."""
        from ball import room
        inside=0
        spans=[[(min(z.centre[k]-abs((z.axis or (0.,)*3)[k])-z.radius for z in zones),max(z.centre[k]+abs((z.axis or (0.,)*3)[k])+z.radius for z in zones))][0] for k in range(3)]
        counts=[int((b-a)/step)+1 for a,b in spans]
        cells=set()
        for z in zones:
            axis=z.axis or (0.,)*3
            lo,hi=([math.floor((z.centre[k]-abs(axis[k])-z.radius-spans[k][0])/step) for k in range(3)],
                   [math.ceil((z.centre[k]+abs(axis[k])+z.radius-spans[k][0])/step) for k in range(3)])
            for i in range(lo[0],hi[0]+1):
                for j in range(lo[1],hi[1]+1):
                    for k in range(lo[2],hi[2]+1):
                        if (i,j,k) in cells: continue
                        p=tuple(spans[n][0]+(c+.5)*step for n,c in enumerate((i,j,k)))
                        if room(z,p)<0: cells.add((i,j,k))
        return len(cells)*step**3*1000

    def test_a_body_fills_as_much_space_as_its_mass(self):
        # A lean man's density is about 1.07 kg/L; hands and boots are a little big.
        for height,mass in ((1.8,62.),(1.8,76.),(1.8,95.),(1.68,64.),(1.95,90.)):
            with self.subTest(height=height,mass=mass):
                self.assertAlmostEqual(self.volume(self.body(height,mass))/(mass/1.07),1.,delta=.08)

    def test_shoulders_are_as_broad_as_a_mans(self):
        # 517 mm at 1.80 m (ANSUR II men), clear of the arms' swing.
        zones=[z for z in self.body() if z.zone=='chest']
        across=[abs(z.centre[1]-34.)+abs(z.axis[1])+z.radius for z in zones]
        self.assertAlmostEqual(2*max(across),.517,delta=.03)

    def test_a_shin_narrows_evenly_to_an_ankle_that_lies_to_the_inside(self):
        from ball import room
        from body import SHIN_INSIDE
        import physics as pc
        real=pc.bones
        with swap(pc,bones=lambda zones,height,mass,limbs: real(zones,height,mass)): zones=self.body()  # the norm's limbs
        for side,out in (('left',1.),('right',-1.)):
            shin,=(z for z in zones if z.zone==side+'_shin')
            low,top=pc.on_bone(shin,-1.),pc.on_bone(shin,1.); low=(low[0],low[1]+out*SHIN_INSIDE*1.8,low[2])
            def reach(up,way):
                at=tuple(a+up/math.dist(low,top)*(b-a) for a,b in zip(low,top)); far=0.
                while room(shin,(at[0],at[1]+far*way,at[2]))<0: far+=.0005
                return far
            # 91 scanned feet reach 43 mm to the inside and 30 to the outside of the
            # ankle 70-110 mm over the sole (Schuster et al.); the joint is 70 over it.
            for up in (.02,.04):
                self.assertAlmostEqual(reach(up,-out),.043,delta=.004); self.assertAlmostEqual(reach(up,out),.030,delta=.004)
            wide=[reach(.04*k,1.)+reach(.04*k,-1.) for k in range(1,11)]
            for a,b in zip(wide,wide[1:]): self.assertTrue(.001<b-a<.008,wide)

    def test_a_thigh_narrows_evenly_to_the_knee(self):
        from ball import room
        import physics as pc
        real=pc.bones
        with swap(pc,bones=lambda zones,height,mass,limbs: real(zones,height,mass)): zones=self.body()  # the norm's limbs
        thigh,=(z for z in zones if z.zone=='left_thigh'); shin,=(z for z in zones if z.zone=='left_shin')
        knee,hip=pc.on_bone(thigh,-1.),pc.on_bone(thigh,1.); long=math.dist(knee,hip)
        def girth(share):
            at=tuple(a+share*(b-a) for a,b in zip(knee,hip)); far=0.
            while room(thigh,(at[0]+far,at[1],at[2]))<0: far+=.0005
            return math.tau*far
        # Men of this size: 38.7 cm just above the knee and 57.9 just under the crotch (ANSUR II).
        self.assertAlmostEqual(girth(.11),.387,delta=.015); self.assertAlmostEqual(girth(.75),.579,delta=.02)
        self.assertLess(abs(pc.thick(thigh,-1.)-pc.thick(shin,1.)),.005)       # and no step at the knee

    def test_a_forearm_narrows_evenly_to_the_wrist(self):
        import physics as pc
        real=pc.bones
        with swap(pc,bones=lambda zones,height,mass,limbs: real(zones,height,mass)): zones=self.body()  # the norm's limbs
        upper,fore=(z for z in zones if z.zone=='left_arm')
        # Professionals' forearms are 27.2 cm round, a quarter of the way down, and their wrists 16.8 (JSMT 2019).
        self.assertAlmostEqual(math.tau*pc.thick(fore,.5),.272,delta=.01); self.assertAlmostEqual(math.tau*pc.thick(fore,-.9),.168,delta=.01)
        self.assertLess(0.,pc.thick(fore,1.)-pc.thick(upper,-1.)); self.assertLess(pc.thick(fore,1.)-pc.thick(upper,-1.),.007)     # an elbow is slimmer than the forearm's bulge below it

    def test_an_upper_arm_narrows_to_the_elbow_and_the_trunk_to_the_waist(self):
        # 1,774 men (ANSUR 1988): the arm is 33.5 cm round at the armpit and 27.7 at the
        # elbow; the trunk 99.1 at the chest, 92.6 below it and 86.2 at the waist.
        import physics as pc
        for height,mass in ((1.7,66.),(1.8,76.),(1.92,90.)):
            zones=self.body(height,mass); upper=next(z for z in zones if z.zone=='left_arm')
            self.assertAlmostEqual(pc.thick(upper,-1.)/pc.thick(upper,.56),27.7/33.5,delta=.02)
            girth=lambda z: math.tau*z.radius+4*math.hypot(*z.axis)
            _,waist,ribs,chest=(girth(z) for z in zones if z.zone in ('torso','chest') and z.axis is not None and z.zone!='shoulders' and z.radius>.08)
            self.assertAlmostEqual(ribs/chest,92.6/99.1,delta=.015); self.assertAlmostEqual(waist/chest,86.2/99.1,delta=.03)

    def test_the_thighs_stand_out_no_wider_than_the_pelvis(self):
        import physics as pc
        for height,mass in ((1.8,62.),(1.8,76.),(1.7,80.),(1.92,95.)):
            zones=self.body(height,mass)
            out=lambda z: max(abs(pc.on_bone(z,s)[1]-34.)+pc.thick(z,s) for s in (-1.,1.))
            pelvis=next(z for z in zones if z.zone=='torso')
            for thigh in (z for z in zones if z.zone.endswith('_thigh')):
                self.assertLess(abs(pc.on_bone(thigh,1.)[1]-34.)+pc.thick(thigh,1.),out(pelvis)+.004)

    def test_a_heavier_player_is_bigger_everywhere_but_no_taller(self):
        light,heavy=self.body(mass=62.),self.body(mass=95.)
        self.assertEqual([z.zone for z in light],[z.zone for z in heavy])
        for a,b in zip(light,heavy):
            if not a.zone.endswith(('_foot','_hand')): self.assertGreater(b.radius,a.radius,a.zone)
        top=lambda zones: max(z.centre[2]+abs((z.axis or (0.,)*3)[2])+z.radius for z in zones)
        self.assertAlmostEqual(top(light),top(heavy),delta=.01)

    def test_no_gap_between_a_bone_and_the_next(self):
        from ball import nearest_part
        zones=self.body()
        for side in ('left','right'):
            bones=[z for part in ('_thigh','_shin') for z in zones if z.zone==side+part]+[z for z in zones if z.zone==side+'_arm']
            thigh,shin,upper,fore=bones
            hand=next(z for z in zones if z.zone==side+'_hand')
            ends=lambda z,s: tuple(c+s*a for c,a in zip(z.centre,z.axis))
            for a,b in ((ends(thigh,-1),ends(shin,1)),(ends(upper,-1),ends(fore,1)),(ends(fore,-1),ends(hand,1))):
                self.assertLess(math.dist(a,b),1e-9)
            boot=[z for z in zones if z.zone==side+'_foot']
            self.assertLess(min(math.dist(ends(shin,-1),z.centre)-z.radius-thick(shin,-1.) for z in boot),0.)
        head,neck=(next(z for z in zones if z.zone==name) for name in ('head','neck'))
        self.assertLess(math.dist(nearest_part(neck,head.centre).centre,head.centre),head.radius)

    def test_players_of_one_size_differ_a_little_as_men_do(self):
        import statistics as st, physics as pc
        from body import movement_style, LIMB_SPREAD
        from movement import PhysicalPlayer, PlayerIntent
        own=[movement_style(f'p{i}').limbs for i in range(1500)]
        for spread,values in zip(LIMB_SPREAD.values(),zip(*own)):
            self.assertAlmostEqual(st.mean(values),1.,delta=.004); self.assertAlmostEqual(st.pstdev(values),spread,delta=.006)
            self.assertLess(max(abs(v-1) for v in values),2*spread+1e-9)
        def radii(key,**more):
            player=pc.with_gait(key,PhysicalPlayer((20.,34.,0.,0.),0.,PlayerIntent((20.,34.),0.,0.,0.),**more),0.)
            with unittest.mock.patch('physics.settings.CONNECTED_LEG_GEOMETRY',True): return {z.zone:z.radius for z in pc.body_zones(key,player,0.)}
        self.assertNotEqual(radii('Finn')['left_shin'],radii('Peppa')['left_shin'])
        self.assertEqual(radii('Finn'),radii('Finn',strength=99))       # its attributes have no say
        self.assertGreater(radii('Finn',mass=90.)['left_shin'],radii('Finn')['left_shin'])


    def test_the_arms_alone_are_the_whole_body_s(self):
        import physics as pc
        from body import arm_joints
        from movement import Jump
        t=test_contacts.PlayerContactTests()
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for speed,more in ((0.,{}),(1.5,{}),(7.,{}),(4.,dict(jump=Jump(.4,2.8,.25,(0.,0.))))):
                p=replace(pc.with_gait('k',t.player(20.,34.,speed,0.,(90.,34.) if speed else (20.,34.)),0.),**more)
                for i in range(192):
                    p=p.advance(i/240,(i+1)/240,**t.limits); now=(i+1)/240
                    if i%8: continue
                    whole=pc.body_zones('k',p,now); alone=pc.arms_alone('k',p,now)
                    self.assertEqual(alone,tuple(arm_joints(whole,side) for side in ('left','right')))

    def test_stride_and_arms_in_c_are_the_python_ones_to_the_last_bit(self):
        import physics as pc
        from movement import Jump
        if not shutil.which(os.environ.get('CC','cc')): self.skipTest('no C compiler')
        t=test_contacts.PlayerContactTests()
        def runs():
            rows=[]
            for speed,facing,more in ((0.,0.,{}),(1.5,0.,{}),(4.,2.,{}),(7.,0.,{}),(8.5,.4,{}),(4.,0.,dict(jump=Jump(.4,2.8,.25,(0.,0.)))),(0.,0.,dict(jump=Jump(.4,2.8,.25,(0.,0.))))):
                p=replace(pc.with_gait('k',t.player(20.,34.,speed,facing,(90.,50.) if speed else (20.,34.)),0.),**more)
                for i in range(160):
                    p=p.advance(i/240,(i+1)/240,**t.limits); arms=pc.arms_alone('k',p,(i+1)/240)
                    p=pc.use_wrists(p,arms,(i+1)/240,1/240); rows.append(repr((p.gait,p.wrists,arms)))
            return rows
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            for where in ('body.rise','body.hands','physics.zones'): self.assertIsNotNone(sys.modules[where]._C)
            quick=runs()
            with patch('body.rise._C',None),patch('body.hands._C',None),patch('physics.zones._C',None): slow=runs()
            self.assertIsNone(next((i for i,(a,b) in enumerate(zip(quick,slow,strict=True)) if a!=b),None))

class WeightTests(unittest.TestCase):
    """Balance and spin come from where the body's parts are."""

    def _weighed(self, speed=0., **more):
        """What the body weighs up to over a second of standing or running: [Weight]."""
        import physics as pc
        from body import weigh
        t=test_contacts.PlayerContactTests()
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',t.player(20.,34.,speed,0.,(90.,34.) if speed else (20.,34.),**more),0.); out=[]
            for i in range(240):
                p=p.advance(i/240,(i+1)/240,**t.limits); w=weigh(pc.body_zones('k',p,(i+1)/240),p.height)
                out.append((p,w))
        return out

    def test_a_standing_body_weighs_up_as_measured(self):
        player,(at,turn,_)=self._weighed()[-1]
        self.assertAlmostEqual(at[2]/player.height,.565,delta=.02)          # Winter: .55, and the boots' soles
        self.assertLess(math.dist(at[:2],player.position),.06)
        self.assertTrue(1.<turn*player.mass<1.7,turn*player.mass)           # 1.2-1.4 kg m^2 (de Leva; Winter)

    def test_a_running_body_is_harder_to_turn(self):
        still=self._weighed()[-1][1][1]; runs=[w[1] for _,w in self._weighed(6.)[120:]]
        self.assertGreater(sum(runs)/len(runs),1.4*still)

    def test_a_hit_turns_a_compact_body_more_than_a_spread_one(self):
        t=test_contacts.PlayerContactTests(); p=t.player(20.,34.,0.,0.,(20.,34.))
        small,wide=(replace(p,weight=((0.,0.,1.),i,.12)).pushed([((0.,10.),1.,5.)],0.,1/240).spin for i in (.016,.048))
        self.assertAlmostEqual(small,3*wide,places=6)

    def test_drawing_its_limbs_in_speeds_up_a_turn_in_the_air(self):
        from movement import Jump
        t=test_contacts.PlayerContactTests(); a=t.player(20.,34.,0.,0.,(20.,34.)); b=t.player(40.,34.,0.,0.,(40.,34.))
        def go(n,players):
            if n==24: return {**players,'a':replace(players['a'],jump=Jump(.6,2.8,.25,(0.,0.)))}
            return {**players,'a':replace(players['a'],spin=3.)} if n==160 else players
        rows=[p['a'] for _,p,_ in t.run_pair(a,b,1.2,go)]
        fly=[p for p in rows[165:] if p.gait.hop and len(p.gait.hop)>2]
        turning=[p.spin*p.weight[1] for p in fly]; self.assertGreater(len(fly),40)
        self.assertLess(max(turning)-min(turning),1e-6*max(turning)+1e-9)
        self.assertGreater(max(p.weight[1] for p in fly),1.1*min(p.weight[1] for p in fly))
        self.assertGreater(max(p.spin for p in fly),1.1*min(p.spin for p in fly))


class SpineTests(unittest.TestCase):
    """Pelvis, waist and neck: the trunk bends and twists between hips and head."""
    LIMITS=dict(top=8.5,accel=5.5,brake=7.,lateral_accel=6.,turn_rate=math.radians(400),side_speed=4.5,back_speed=5.5)

    def _seen(self, secs, ball, speed=0., low=None, face=None):
        """[(time, player, zones)] of a player with the ball at ``ball`` (x, y from it), who
        runs on at ``speed``, stands bent by ``low`` or turns to ``face`` at .2 s."""
        import physics as pc
        from ball import BallState,BALL_RADIUS
        from movement import BodyPose,PhysicalPlayer
        from dataclasses import replace
        from unittest.mock import patch
        x,y=30.,34.; player=PhysicalPlayer.stationary(0,0.,x/105,0.,1.8); rows=[]
        if speed: player=replace(player,state=(x,y,speed,0.)).target((x+60.,y),0.,0.,0.)
        if low is not None: player=replace(player,pose=BodyPose(0.,(low,0.),(.2,.25)))
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            players={'k':player}
            for i in range(round(secs*240)):
                if face is not None and i==48: players={'k':players['k'].target((x,y),face,i/240,0.)}
                at=BallState(tuple(p+b for p,b in zip(players['k'].position,ball))+(BALL_RADIUS,),(0.,0.,0.))
                _,players,_=pc.advance_tick(at,players,limits=self.LIMITS,time_origin=i/240,body_contacts=True)
                t=(i+1)/240; rows.append((t,players['k'],pc.body_zones('k',players['k'],t)))
        return rows

    @staticmethod
    def _turned(player, line):
        """How far a (right end, left end) line across the body is turned to the left, degrees."""
        right,left=line
        return math.degrees(math.remainder(math.atan2(left[1]-right[1],left[0]-right[0])-player.facing-math.pi/2,math.tau))

    @staticmethod
    def _across(zones, name, n=-1):
        """[right end, left end] of the trunk's ``n``th bone of that name."""
        from physics import on_bone
        zone=[z for z in zones if z.zone==name][n]
        return sorted((on_bone(zone,-1.),on_bone(zone,1.)),key=lambda p: math.dist(p,next(z.centre for z in zones if z.zone=='left_arm')),reverse=True)

    def test_shoulders_turn_against_the_hips_in_a_run(self):
        # Men's shoulders turn 23 degrees in all (22.6 +- 3.5, Ford et al. 2013; 23.8 at 3 m/s, Pontzer et al. 2009).
        rows=self._seen(2.,(6.,0.),3.)[240:]
        chest=[self._turned(p,self._across(z,'chest')) for _,p,z in rows]
        hips=[self._turned(p,self._across(z,'torso',0)) for _,p,z in rows]
        self.assertTrue(16<max(chest)-min(chest)<32,max(chest)-min(chest))
        self.assertTrue(8<max(hips)-min(hips)<20,max(hips)-min(hips))
        self.assertLess(sum(a*b for a,b in zip(chest,hips)),0.)
        # The arms' swing carries the shoulders: each goes forward with its own arm.
        from body import arm_swing
        ahead=[arm_swing(p.gait,1.8) for _,p,_ in rows]
        self.assertLess(sum(c*(a['left'][0]-a['right'][0]) for c,a in zip(chest,ahead)),0.)

    def test_the_pelvis_lies_across_its_hips(self):
        for _,p,z in self._seen(1.5,(6.,0.),6.)[240::7]:
            hips=[_bone(z,s+'_thigh')[1] for s in ('right','left')]; pelvis=self._across(z,'torso',0)
            self.assertAlmostEqual(self._turned(p,hips),self._turned(p,pelvis),delta=1.)
            slope=lambda q: math.degrees(math.asin((q[1][2]-q[0][2])/math.dist(*q)))
            self.assertAlmostEqual(slope(hips),slope(pelvis),delta=1.)

    def test_the_head_turns_to_the_ball_and_the_body_does_not(self):
        for side in (1,-1):
            rows=self._seen(1.2,(0.,side*8.))
            looks=[math.degrees(math.remainder(p.gaze[0]-p.facing,math.tau)) for _,p,_ in rows]
            self.assertTrue(55<side*looks[-1]<90,looks[-1])
            self.assertLess(abs(math.degrees(rows[-1][1].facing)),1.)
            # Heads turn at some 300 degrees a second when hurried.
            self.assertTrue(150<max(abs(b-a)*240 for a,b in zip(looks,looks[1:]))<320)
            # The neck turns 71 degrees (JTSS 2023); the ribs do a little of it.
            trunk=self._turned(rows[-1][1],self._across(rows[-1][2],'chest'))
            self.assertTrue(0<side*trunk<35,trunk); self.assertLess(abs(looks[-1]-trunk),71.)

    def test_a_ball_behind_is_not_looked_at_through_its_own_neck(self):
        p=self._seen(1.,(-8.,.1))[-1][1]
        self.assertLess(abs(math.degrees(math.remainder(p.gaze[0]-p.facing,math.tau))),1.)

    def test_the_head_looks_down_to_a_ball_at_its_feet(self):
        near,far=(self._seen(1.,(d,0.))[-1] for d in (.6,20.))
        self.assertTrue(20<math.degrees(near[1].gaze[1])<50); self.assertLess(abs(math.degrees(far[1].gaze[1])),5.)
        head=lambda row: next(z.centre for z in row[2] if z.zone=='head')
        self.assertGreater(head(near)[0],head(far)[0]+.02)

    def test_in_a_turn_the_head_goes_first_then_the_chest_then_the_hips(self):
        # Head, then trunk, then pelvis (Khobkhun et al. 2021).
        rows=self._seen(1.4,(0.,8.),face=math.radians(100)); rows=rows[48:]
        when=lambda angles: next(i for i,a in enumerate(angles) if a>45)
        head=when([math.degrees(p.gaze[0]) for _,p,_ in rows])
        chest=when([math.degrees(p.facing)+self._turned(p,self._across(z,'chest')) for _,p,z in rows])
        hips=when([math.degrees(p.facing)+self._turned(p,self._across(z,'torso',0)) for _,p,z in rows])
        self.assertTrue(head<chest<hips,(head,chest,hips))

    def test_bent_over_the_back_rounds_and_the_head_stays_up(self):
        low=self._seen(1.,(20.,0.),low=math.radians(35))[-1][2]
        mid=lambda name,n: [z.centre for z in low if z.zone==name][n]
        pelvis,waist,ribs,shoulders=mid('torso',0),mid('torso',1),mid('chest',0),mid('chest',2)
        tilt=lambda a,b: math.degrees(math.atan2(b[0]-a[0],b[2]-a[2]))
        # Of 98 degrees people bend forward, 55 are the back's and 43 the hips' (J Biomech 2018).
        self.assertGreater(tilt(waist,ribs),tilt(pelvis,waist)+3.); self.assertGreater(tilt(ribs,shoulders),tilt(pelvis,waist)+5.)
        self.assertAlmostEqual(tilt(pelvis,shoulders),35.,delta=2.)
        neck=_bone(low,'neck'); self.assertLess(tilt(*neck),25.)

    def test_the_spine_never_jumps_or_overturns(self):
        import physics as pc
        for rows in (self._seen(1.5,(0.,6.),7.),self._seen(1.4,(-3.,4.),face=math.radians(-150))):
            twist=[]; heads=[]
            for _,p,z in rows:
                chest,hips=self._turned(p,self._across(z,'chest')),self._turned(p,self._across(z,'torso',0))
                twist.append(chest-hips); self.assertLess(abs(twist[-1]),46.)
                self.assertLess(abs(math.degrees(pc.look_round(p))-chest),75.)
                head=next(q.centre for q in z if q.zone=='head'); heads.append([h-c for h,c in zip(head,p.position)])
            self.assertLess(max(abs(b-a)*240 for a,b in zip(twist,twist[1:])),600.)
            self.assertLess(max(math.dist(a,b)*240 for a,b in zip(heads,heads[1:])),2.5)

    def test_a_hit_turns_the_shoulders_square(self):
        # Two runners meeting shoulder first sink no deeper than square ones: 3 kN on a shoulder outdoes the waist.
        from unittest.mock import patch
        pair=test_contacts.PlayerContactTests()
        rows=pair.run_pair(pair.player(18.1,34.15,4.,0.,(60.,34.15)),pair.player(21.4,34.,-4.,0.,(0.,34.),math.pi),.5)
        self.assertGreater(max(p['a'].squared for _,p,_ in rows),.5)
        from physics import meeting
        import physics as pc
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            trunks=lambda t,p,k: [z for z in pc.body_zones(k,p[k],t) if z.zone in ('torso','chest')]
            deep=max(a.radius+b.radius-m[3] for t,p,_ in rows[60::3] for a in trunks(t,p,'a') for b in trunks(t,p,'b') for m in meeting(a,b,math.inf))
        self.assertLess(deep,.15)

    def test_a_hurt_neck_is_held_as_a_head_is(self):
        from unittest.mock import patch
        import physics as pc
        from dataclasses import replace
        pair=test_contacts.PlayerContactTests()
        rows=pair.run_pair(pair.player(18.1,34.,4.,0.,(60.,34.)),pair.player(21.4,34.,-4.,0.,(0.,34.),math.pi),1.)
        t,p=next((t,p['a']) for t,p,_ in reversed(rows) if p['a'].dive)
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            neck,head=(pc.body_zones('a',replace(p,hurt=(part,1.,p.dive.launched_at)),t) for part in ('neck','head'))
        self.assertEqual(neck,head)


class FirmnessTests(unittest.TestCase):
    """How hard the body is depends on exactly where it is touched."""

    def _body(self, speed=0., **more):
        import physics as pc
        t=test_contacts.PlayerContactTests()
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            p=pc.with_gait('k',t.player(20.,34.,speed,0.,(90.,34.) if speed else (20.,34.),**more),0.)
            for i in range(60): p=p.advance(i/240,(i+1)/240,**t.limits)
            return p,pc.body_zones('k',p,.25)

    def _at(self, speed=0.):
        """firm(part, way, s, n): N/m where the skin faces ``way``, at ``s`` along the part's nth bone."""
        from body import firmness
        p,zones=self._body(speed); firm=firmness(zones,p.height,(1.,0.,0.))
        def at(part,way,s=0.,n=0):
            z=[z for z in zones if z.zone==part][n]
            return firm(z,tuple(c+s*a+z.radius*w for c,a,w in zip(z.centre,z.axis,way)))
        return p,zones,at

    def test_only_the_point_of_the_elbow_is_hard(self):
        from body import arm_joints
        for speed in (0.,6.):
            _,zones,at=self._at(speed)
            for side in ('left','right'):
                shoulder,elbow,wrist=arm_joints(zones,side)
                out=[(e-a)/math.dist(shoulder,elbow)+(e-b)/math.dist(wrist,elbow) for a,e,b in zip(shoulder,elbow,wrist)]; size=math.hypot(*out)
                self.assertGreater(size,.2)     # bent enough to say which side is out
                tip=tuple(v/size for v in out); inside=tuple(-v for v in tip)
                hard,soft=at(side+'_arm',tip,1.,1),at(side+'_arm',inside,1.,1)
                self.assertGreater(hard,100e3); self.assertLess(soft,30e3)
                self.assertLess(at(side+'_arm',tip,.5,1),50e3)      # a few cm down the forearm

    def test_the_kneecap_is_hard_and_the_back_of_the_knee_soft(self):
        _,_,at=self._at()
        for side in ('left','right'):
            self.assertGreater(at(side+'_shin',(1.,0.,0.),1.),100e3)
            self.assertLess(at(side+'_shin',(-1.,0.,0.),1.),30e3)
            for s in (.6,.4,.2,0.): self.assertEqual(at(side+'_shin',(1.,0.,0.),s),60e3)        # shinbone, all the way down
            self.assertLess(at(side+'_shin',(-1.,0.,0.),.4),30e3)                               # calf

    def test_the_forehead_is_harder_than_the_face_and_the_belly_softest(self):
        _,_,at=self._at()
        self.assertGreater(at('head',(.8,0.,.6)),1.8*at('head',(.9,0.,-.4),-1.))
        self.assertLess(at('torso',(1.,0.,0.),0.,1),at('chest',(1.,0.,0.),0.,0))

    def test_a_ball_springs_off_the_forehead_as_measured_and_dies_on_the_belly(self):
        from body import rebound
        self.assertAlmostEqual(rebound(150e3),.7,delta=.05)    # .7 +- .11 off players' heads
        self.assertAlmostEqual(rebound(25e3),.55,delta=.06)    # what the engine gave every part
        self.assertLess(rebound(10e3),.45)

    def test_a_ball_leaves_as_hard_as_the_spot_it_hits(self):
        import physics as pc
        from ball import BallState, BALL_RADIUS
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            p,zones=self._body()
            def off(part,n,way):
                z=[z for z in zones if z.zone==part][n]; at=tuple(c+(z.radius+BALL_RADIUS)*w for c,w in zip(z.centre,way))
                ball=BallState(at,tuple(-15.*w for w in way))
                event=dict(kind='player_contact',player='k',zone=part,normal=way,surface_velocity=(0.,0.,0.),body_mass_range=(1e6,1e6),position=at)
                return [math.hypot(*pc.resolve_contact(ball,event,'mid_mass',**more).velocity)/15 for more in ({},dict(players={'k':p},time=.25))]
            plain,brow=off('head',0,(.8,0.,.6)); _,belly=off('torso',1,(1.,0.,0.))
            self.assertAlmostEqual(plain,.55,places=4); self.assertGreater(brow,.65); self.assertLess(belly,.45)
            foot=off('left_foot',0,(0.,0.,1.)); self.assertEqual(*foot)       # boots are not skin

    def test_an_arm_strikes_as_fast_as_it_moves_not_as_the_body_does(self):
        import physics as pc
        t=test_contacts.PlayerContactTests(); a=t.player(20.,34.,0.,0.,(20.,34.)); b=t.player(20.,34.52,0.,0.,(20.,34.52))
        def hurts(swing):
            with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
                players={'a':pc.with_gait('a',a,0.),'b':pc.with_gait('b',b,0.)}
                # A tick ago its limbs were that much further back.
                before={**players,'a':replace(players['a'],state=(20.,34.-swing/240,0.,0.))}
                return pc.press_players(players,.25,1/240,before,t.limits)
        still,swung=hurts(0.),hurts(8.)
        self.assertIsNone(still['b'].hurt); self.assertEqual(swung['b'].hurt[0].split('_')[1],'arm')
        self.assertEqual(still['b'].state[2:],swung['b'].state[2:])      # it hurts more; it does not shove more

    def test_heads_and_elbows_hurt_at_speeds_a_shoulder_does_not(self):
        from physics import hurts_like
        self.assertAlmostEqual(hurts_like(4.,35e3,25e3),4.,delta=.2)
        self.assertGreater(hurts_like(4.,150e3,150e3),8.)
        self.assertLess(hurts_like(4.,10e3,25e3),3.)


class CapsuleTests(unittest.TestCase):
    def test_a_ball_meets_a_bone_anywhere_along_it(self):
        from ball import MovingContact, earliest_player_contact, BALL_RADIUS
        bone=MovingContact('a',(0.,0.,1.),(0.,0.,0.),.05,axis=(0.,0.,.4))
        for z in (.7,1.,1.3):
            hit,zone,normal=earliest_player_contact((-1.,0.,z),(1.,0.,z),0.,1.,(bone,))
            self.assertAlmostEqual(-1+2*hit,-BALL_RADIUS-.05,places=6)
            self.assertAlmostEqual(zone.centre[2],z,places=6)
            self.assertAlmostEqual(normal[0],-1.,places=6)
        self.assertIsNone(earliest_player_contact((-1.,0.,1.4+BALL_RADIUS+.051),(1.,0.,1.4+BALL_RADIUS+.051),0.,1.,(bone,)))

    def test_an_upper_arm_gives_way_below_the_shoulder_but_not_at_it(self):
        import physics as pc
        from ball import MovingContact
        a=test_contacts.PlayerContactTests().player(20.,34.,0.,0.,(20.,34.),0.); b=replace(a,state=(20.,34.5,0.,0.))
        with patch('physics.settings.CONNECTED_LEG_GEOMETRY',True):
            a=pc.with_gait('a',a,0.); own=pc.body_zones('a',a,0.)
            arm=next(z for z in own if z.zone=='left_arm')
            for s,gives in ((-.6,True),(.95,False)):
                x,y,z=pc.on_bone(arm,s)
                block=MovingContact('b',(x,y+arm.radius+.01,z),(0.,0.,0.),.05,zone='chest')
                out=pc.give_way({'a':a,'b':b},{'a':['b']},lambda key: own if key=='a' else (block,),0.,1/240)
                self.assertEqual(out['a'].aside[0] is not None,gives,s)
                if gives: self.assertLess(out['a'].aside[0][1],0.)       # away from it

    def test_a_ball_meets_a_tapering_bone_on_its_sloping_side(self):
        from ball import MovingContact, earliest_player_contact, room, nearest_part, BALL_RADIUS
        cone=MovingContact('a',(0.,0.,1.),(0.,0.,0.),.05,axis=(0.,0.,.4),taper=.02)
        # The surface nearest a point is that of the nearest of all the spheres along it.
        for point in ((.3,0.,1.),(.1,.05,.7),(.2,0.,1.5),(0.,.4,.55),(.06,0.,1.2)):
            spheres=min(math.dist(point,(0.,0.,1.+.4*k/5000))-.05-.02*k/5000 for k in range(-5000,5001))
            self.assertAlmostEqual(room(cone,point),spheres,places=6)
        near=nearest_part(cone,(.3,0.,1.)); self.assertEqual((near.axis,near.taper),(None,0.))
        gaps=[]
        for z in (.7,1.,1.3):
            hit,zone,normal=earliest_player_contact((-1.,0.,z),(1.,0.,z),0.,1.,(cone,))
            at=(-1+2*hit,0.,z); gaps.append(-at[0]-BALL_RADIUS)
            self.assertAlmostEqual(room(cone,at),BALL_RADIUS,places=6)
            self.assertAlmostEqual(normal[2],-.02/.4,places=6)       # square to the slope
            self.assertAlmostEqual(math.dist(at,zone.centre),BALL_RADIUS+zone.radius,places=6)
        self.assertLess(gaps[0],gaps[1]-.01); self.assertLess(gaps[1],gaps[2]-.01)
        thick=.05+.02+BALL_RADIUS       # its thick end counts where the ball only just reaches it
        self.assertIsNotNone(earliest_player_contact((-1.,0.,1.4+thick-.001),(1.,0.,1.4+thick-.001),0.,1.,(cone,)))
        self.assertIsNone(earliest_player_contact((-1.,0.,1.4+thick+.001),(1.,0.,1.4+thick+.001),0.,1.,(cone,)))

    def test_bodies_meet_a_tapering_bone_where_it_is(self):
        import physics as pc
        from ball import MovingContact
        cone=MovingContact('a',(0.,0.,1.),(0.,0.,0.),.05,axis=(0.,0.,.4),taper=.02)
        for z,thick in ((.65,.0325),(1.35,.0675)):
            other=MovingContact('b',(thick+.045,0.,z),(0.,0.,0.),.05)
            self.assertAlmostEqual(pc.pressing((cone,),(other,))[0],.005,delta=.0005)
            self.assertIsNone(pc.pressing((cone,),(replace(other,centre=(thick+.052,0.,z)),)))

    def test_a_turning_bone_hits_with_the_speed_of_the_part_that_hits(self):
        from ball import MovingContact, earliest_player_contact, BALL_RADIUS
        # Pivoting about its top, its bottom end comes at the ball.
        dt=1/240; speed=12.
        bone=MovingContact('a',(0.,0.,.5),(speed/2,0.,0.),.05,axis=(0.,0.,.3),turn=(-speed/2,0.,0.))
        ball=(BALL_RADIUS+.05+.02,0.,.2)
        hit,zone,_=earliest_player_contact(ball,ball,0.,dt,(bone,))
        self.assertAlmostEqual(hit*dt,.02/speed,places=5)
        self.assertAlmostEqual(zone.velocity[0],speed,places=2)


class CopyTests(unittest.TestCase):
    def test_a_quick_copy_is_the_ordinary_one_checks_and_all(self):
        import utils
        from ball import MovingContact
        zone=MovingContact('a',(1.,2.,3.),(0.,0.,0.),.1,'torso',axis=(0.,0.,.1))
        self.assertEqual(utils.replace(zone,centre=(1.,2.,4.)),replace(zone,centre=(1.,2.,4.)))
        self.assertEqual(zone.centre,(1.,2.,3.))
        with self.assertRaises(ValueError): utils.replace(zone,radius=math.nan)
        with self.assertRaises(TypeError): utils.replace(zone,middle=(1.,2.,4.))

    @patch('physics.settings.CONNECTED_LEG_GEOMETRY',True)
    def test_a_remembered_body_is_the_one_asked_for(self):
        import physics as pc
        from physics import zones
        from movement import PhysicalPlayer
        one=pc.with_gait('a',PhysicalPlayer.stationary(0,.1,.5,0.),0.); other=replace(one,facing=one.facing+.5)
        for player in (one,other,one):
            self.assertEqual(pc.body_zones('a',player,0.),zones._body_zones('a',player,0.))
