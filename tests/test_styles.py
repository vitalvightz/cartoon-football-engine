"""Players' own ways of moving."""
import math
import unittest
from ball import room
from tests.body_helpers import _gait_run, _lowest


class StyleTests(unittest.TestCase):
    def test_styles_cluster_near_the_norm_within_bounds(self):
        from body import movement_style, STYLE_SPREAD, MAX_ASYMMETRY
        styles=[movement_style(f'p{i}') for i in range(3000)]
        for name,(norm,spread,limit) in STYLE_SPREAD.items():
            values=[getattr(s,name) for s in styles]
            z=[(v-norm)/spread for v in values]
            self.assertLessEqual(max(map(abs,z)),limit+1e-9,name)
            self.assertLess(abs(sum(z)/len(z)),.08,name)
            # Most players near the norm, few at the edges.
            self.assertGreater(sum(abs(x)<1 for x in z)/len(z),.62,name)
            self.assertLess(sum(abs(x)>1.5 for x in z)/len(z),.16,name)
        self.assertTrue(all(abs(s.arm_asymmetry)<=MAX_ASYMMETRY for s in styles))
        # Left-dominant swing is the more common, as measured.
        self.assertGreater(sum(s.arm_asymmetry>0 for s in styles),1.3*sum(s.arm_asymmetry<0 for s in styles))
        self.assertTrue(all(s.arm_width>=0 for s in styles))

    def test_independent_arms_and_stride_timing(self):
        from body import Style, steady_gait, arm_swing, gait_timing
        style=Style(shoulder_width=.2, elbow_difference=.1, arm_phase=.03, stride=1.08)
        for speed in (1.4, 3.5, 8.):
            gait=steady_gait((30.,34.),(speed,0.),0.,1.8,.25,style=style)
            arms=arm_swing(gait,1.8)
            self.assertAlmostEqual(arms['left'][1]-arms['right'][1],.1)
            self.assertAlmostEqual(arms['left'][3],.2)
            self.assertNotAlmostEqual(arms['left'][0],-arms['right'][0])
            stride,period,_=gait_timing(speed,1.8,style)
            self.assertAlmostEqual(stride,1.08*gait_timing(speed,1.8)[0])
            self.assertAlmostEqual(stride/period,speed)

    def test_style_is_fixed_per_player(self):
        from body import movement_style
        self.assertEqual(movement_style('Peppa'),movement_style('Peppa'))
        self.assertNotEqual(movement_style('Peppa'),movement_style('Finn'))

    def test_style_shapes_every_gait_within_anatomy(self):
        from body import Style, SHOULDER_FLEXION
        lopsided=Style(arm_swing=1.6,arm_asymmetry=.25,walk_elbow=math.radians(43),
                       run_elbow=math.radians(116),arm_width=math.radians(9.8),pelvis=1.4)
        for top in (1.4,3.5,8.):
            rows=_gait_run(top=top,target=(90.,34.),seconds=9.,style=lopsided)
            steady=[r for r in rows if abs(r[1]-top)<1e-3][-240:]
            left=[r[2].arms[0] for r in steady]; right=[r[2].arms[1] for r in steady]
            # The left arm swings 25% more than the right at every speed.
            ratio=(max(right)-min(right))/(max(left)-min(left))
            self.assertAlmostEqual(ratio,.75,delta=.02)
            elbow=steady[-1][2].arms[2]
            self.assertAlmostEqual(elbow,lopsided.walk_elbow if top<2 else lopsided.run_elbow,delta=.01)
            for r in rows:
                for angle in r[2].arms[:2]:
                    self.assertTrue(SHOULDER_FLEXION[0]<=angle<=SHOULDER_FLEXION[1])
                # The hands never pass into the trunk.
                trunk=[z for z in r[4] if z.zone in ('torso','chest')]
                for side in ('left','right'):
                    hand=next(z for z in r[4] if z.zone==side+'_hand')
                    self.assertTrue(all(room(z,hand.centre)>0 for z in trunk),(top,r[0],side))
        # Through a sprint start, a stop and a turn the style stays continuous.
        for kw in (dict(target=(30.,34.),seconds=4.),dict(turn=(2.,(40.,60.)))):
            rows=_gait_run(style=lopsided,**kw)
            for a,b in zip(rows,rows[1:]):
                for s in ('left','right'):
                    ha=next(z.centre for z in a[4] if z.zone==s+'_hand'); hb=next(z.centre for z in b[4] if z.zone==s+'_hand')
                    self.assertLess(math.dist(ha,hb)*240,2*8.)


class GaitStyleTests(unittest.TestCase):
    def test_fifteen_presets_stay_inside_the_athlete_spread(self):
        from body import GAIT_STYLES, STYLE_SPREAD, MAX_ASYMMETRY, movement_style, STYLE
        self.assertEqual(len(GAIT_STYLES),15)
        for preset,centre in GAIT_STYLES.items():
            self.assertTrue(set(centre)<=set(STYLE_SPREAD),preset)
            for i in range(200):
                s=movement_style(f'p{i}',preset)
                for name,(norm,spread,limit) in STYLE_SPREAD.items():
                    self.assertLessEqual(abs(getattr(s,name)-norm),spread*limit+1e-12,(preset,name))
                self.assertLessEqual(abs(s.arm_asymmetry),MAX_ASYMMETRY)
            # Players of one style vary around its centre, not at it.
            self.assertNotEqual(movement_style('a',preset),movement_style('b',preset))
        self.assertEqual(movement_style('Peppa',None),movement_style('Peppa'))

    def test_body_and_standout_ability_tilt_the_style(self):
        from players import gait_weights
        # Position alone changes nothing.
        self.assertEqual(gait_weights(dict(pos='LW')),gait_weights(dict(pos='CB')))
        plain=gait_weights(dict(acceleration=80,flair=60))
        self.assertEqual(plain,gait_weights(dict(acceleration=50)))
        quick=gait_weights(dict(acceleration=99,flair=99))
        self.assertAlmostEqual(quick['quick_stepper']/plain['quick_stepper'],3.)
        self.assertAlmostEqual(quick['loose_elbows']/plain['loose_elbows'],3.)
        self.assertEqual(quick['stiff_hips'],plain['stiff_hips'])
        tall,short=gait_weights(dict(height=1.95)),gait_weights(dict(height=1.69))
        self.assertGreater(tall['long_strider']/short['long_strider'],3.)
        self.assertLess(tall['quick_stepper'],short['quick_stepper'])
        self.assertGreater(gait_weights(dict(traits=['physical']))['powerful'],gait_weights({})['powerful'])

    def test_every_squad_player_has_a_fixed_style(self):
        import collections
        from players import new, choose_gait_style
        from body import GAIT_STYLES
        players=new()['players']
        styles=collections.Counter(p['gait_style'] for p in players.values())
        self.assertTrue(set(styles)<=set(GAIT_STYLES))
        self.assertEqual(styles.most_common(1)[0][0],'textbook')
        self.assertGreaterEqual(len(styles),12)
        k,p=next(iter(players.items()))
        self.assertEqual(choose_gait_style(p,k),p['gait_style'])

    def test_style_reaches_the_moving_body(self):
        from movement import PhysicalPlayer
        from physics import with_gait
        from body import movement_style
        player=PhysicalPlayer.stationary(0,0,.2,0.,1.8,'loose_elbows')
        self.assertEqual(with_gait('k',player,0.).gait.style,movement_style('k','loose_elbows'))

    def test_distinct_presets_stay_continuous_and_anatomical(self):
        from body import movement_style, SHOULDER_FLEXION
        for preset in ('powerful','quick_stepper','loose_elbows','off_beat'):
            style=movement_style('edge',preset)
            for kw in (dict(target=(30.,34.),seconds=4.),dict(turn=(2.,(40.,60.)),seconds=4.)):
                rows=_gait_run(style=style,**kw)
                for a,b in zip(rows,rows[1:]):
                    for angle in b[2].arms[:2]:
                        self.assertTrue(SHOULDER_FLEXION[0]<=angle<=SHOULDER_FLEXION[1])
                    for s in ('left','right'):
                        ha=next(z.centre for z in a[4] if z.zone==s+'_hand'); hb=next(z.centre for z in b[4] if z.zone==s+'_hand')
                        self.assertLess(math.dist(ha,hb)*240,2*8.,(preset,s))
                    self.assertTrue(all(_lowest(z)>=-1e-9 for z in b[4]),preset)
