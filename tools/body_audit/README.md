# Body module audit (2026-12-22)

The audit covers the body in pull request #10 (`b8e3c8c`), before any fix. What has been fixed since is just below; the rest describes the body as it was.

## Fixed since

Recommendations 1-9. Harder elbows, knees and heads are in too. Still open: 10.

| | Before | Now |
|---|---|---|
| Swinging ankle, 5 m/s run | bent up to 84° | 6° |
| Planted ankle, 90° cut | 57° | 32° |
| RMS ankle error against runners, 2.5/3.5/4.5 m/s | 33/40/46° | 8/10/12° |
| Foot twisted on the shin, hips backed in | 50° | 9° |
| 180° turn on the spot | feet slide round, 2 mm off the turf | three steps, 4-9 cm off the turf, about .7 s |
| Standing jump | frozen, straight legs | dips to about 90° at the knee, arms back then up, tucks to 68°, lands and gives to about 55° |
| Jump off a run | frozen, feet together | off one foot, leading thigh about 45° up, trailing leg 30° back, runs on |
| Collision body, 1.80 m: 62 / 78 / 95 kg | 121 L for everyone | 60 / 77 / 93 L (real bodies: about 58 / 73 / 89) |
| Shoulder width, 1.80 m, 78 kg | 648 mm | 530 mm (517 measured) |
| Gaps at the elbow, knee, ankle and neck | 20-34% of each bone bare | none |
| Boot | six separate balls, instep 1.6 cm too low | seven joined bars and studs, 1.5 mm off the mean of 91 scanned feet where a level foot meets a ball |
| Where a level foot pushes the ball, 48 spots along both sides, 0-9 cm up | not compared | 5° sideways and 7° up from the mean real foot (rms); one real foot is 4° from another |
| Going over on bent legs with the feet turned out 25-45° | knees jump 5-13 cm in one tick | none |
| Trunk push in a charge at 3.7 m/s | 2.7-3.1 kN, 137-151 N s | 2.9 kN, 141-147 N s (measured, Seminati et al. 2016: 2.8 kN, 170 N s) |

![Run and cut](images/fix_ankles.jpg)
![Turning on the spot](images/fix_turn.jpg)
![Standing jump](images/fix_jump.jpg)
![Jump off a run](images/fix_run_jump.jpg)
![Collision body by weight](images/fix_body.jpg)
![Shielding, collision bodies](images/fix_body_shield.jpg)
![Sliding tackle, collision bodies](images/fix_body_slide.jpg)

The body is one capsule per bone (five across the trunk), with girths fitted to 1,807 men under 36 of BMI 18.5-28 (ANSUR II) and scaled by height and weight.

![Three scanned feet, the boot before and after](images/fix_boot.jpg)
![Boot through a running step, from outside and inside](images/fix_boot_run.jpg)

**Boots** (`body.boot_parts`) are seven bars: inside, outside, instep, heel, big toe, little toes and a cap round the toe tips, with three rows of studs under the heel, the ball of the foot and the toes. The toes bend at their roots, and the inside bar leaves the sole for the arch. Sizes are fitted to 91 feet scanned in 3D under full body weight (Schuster et al.), in a boot; more bars came no closer. The studs, 12 mm (firm-ground boots: 10-12), sink into the turf, so they hold nobody up and no touch is planned from them, but a ball under the sole or a leg meets them first.

- A real foot flat on the turf does not push the ball straight: swung square to its inside edge it pushes it 5-21° towards the toes and 4-32° up, depending on where along the foot. The boot is within 9 and 13° of that, and is not made to push straight.
- Moving that contact a centimetre along the inside of the foot turns the push by up to 12°; real feet, 11° at the median and 18° at nine in ten.
- Every player wears one of ten soles (`tools/viz/soles.py`): blades, arrowheads, triangles, crescents or round studs, 10 to 12 a boot, read off photos of ten popular boots; where a photo hid the heel, its four are an estimate. They are only drawn. In the engine everyone has the same studs, as long, met the same and gripping the same, so no boot gives an edge.

![Ten soles](images/soles.jpg)

- Estimates: the sole's 12 mm, and where the studs sit. The upper's 3 mm is leather (1.75-2.6 mm measured) and a sock. The plate has a groove of up to 3 mm between its bars. A ball dropped on the outer half of the forefoot can turn 17° over half a centimetre (real feet: 14° at nine in ten).
- A tick takes 5% less for a player alone and 10% less for two pressing than before the boot, and 4% more dribbling: parts out of each other's reach are no longer compared.

Scanned feet: R. Schuster, "Foot shape, deformation and plantar aponeurosis stiffness", The University of Queensland (data collection, doi [10.48610/a559c92](https://doi.org/10.48610/a559c92)), re-used with acknowledgement; drawn here from the scans. Studs: [Appl Bionics Biomech 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC5480019). Upper: doi 10.1088/1757-899X/50/1/012028.

![Hands](images/fix_hands.jpg)

A hand bends, tilts and twists at the wrist within measured ranges, has its own weight, and is held by muscles of 1.2 N m/rad when loose and 26 locked. It is loose with nothing to do, locks to push, grip, land, stop a ball or brace, opens wide on its way to a grab and shuts on contact. How firm, closed, spread and turned it is belongs to each player's running style and own variation (`body.STYLE_SPREAD`): those spreads are estimates from photos, not measurements. To the solver a hand is one capsule; the fingers are drawn from its state. The forearm's taper at the wrist is only drawn.

![Arms and lean in the air: jumps each way, and two header duels](images/fix_arms_lean.jpg)

**In the air** the arms are up, bent about square and uneven, ahead as the body rises and driven back as it falls. Each player has their own way, and no two jumps are alike: the less balance and freshness and the harder the jump, the wilder. A free arm holds off a rival alongside, as hard as its player is brave. **Shielding**, a guarding arm folds to a forearm bar once the other's body is too near for a hand, and pushes only where the forearm touches.

**A jump's push along the turf** is given by the legs over the drive, no harder than the boots grip, in any direction and on top of a run. The trunk leans the way it jumps because of that push, not by a rule: 9-13° for 1.5 m/s sideways (measured in headers to the side: about 10°, J-STAGE jssfenfs 5-7). Springing beside a rival they see or feel, brave and strong players tip up to about 16° into them and timid ones a little away. How the attributes count, and the size of the variation, are estimates.

![Balance and spin, before and after](images/fix_balance.jpg)

**Balance and spin** come from the pose (`body.weigh`): each part's share of the mass, centre and radii of gyration from de Leva 1996, on the collision bones, every tick. A standing 76 kg body comes to 1.30 kg m² about its long axis (measured: 1.2-1.4) with its centre at 56.6% of its height in boots; running, 1.4-4.5 as its limbs go out and in. That inertia replaces the fixed 1.2, and an estimate for bodies in the air. Pushes turn a body about its real centre, how far its feet can hold it is measured from there, and a turn speeds up as the limbs come in. A jogger clipped from the side used to spin at 2-4 rad/s and now does at 0.2-1.1; a player holding another back leans away and keeps his feet, where both used to go down. How hard a knock topples a standing player has not moved: about 2 m/s, give or take a few tenths by where in the stride it lands. A foot stopped in mid-swing also stays where it is, where its ankle used to jump by up to 20 cm in one tick.

![How hard the body is, front, side and back](images/fix_firm.png)

**How hard each spot is** (`body.firmness`, drawn by `draw.py firm`): 10 kN/m on the belly to 150 on the skull, by region from ISO/TS 15066. Bone lies under the skin only at the elbow's point and the kneecap (44 mm across, measured); the inside of the elbow, the back of the knee and the calf are muscle. Estimates: that those two are as hard as the skull, the elbow point's 25 mm, how far the soft spots reach.

- The ball (35 kN/m, springs back with .8 of its speed) and the spot it hits are squashed by the same push, and only the ball gives it back. That makes .72 off a forehead, where players' headers gave .7 +- .11, with nothing fitted; every part gave .55 before. A 15 m/s ball now leaves a kneecap at 9.4 m/s (was 7.0), a forehead at 8.8 (6.4), a chest at 7.2 (7.7) and a belly at 5.4 (7.9). `ball.py` is unchanged. Boots keep the one value the touches are planned with.
- A knock hurts as the push it would make: by its speed, by how hard both spots are, and by the limb's own swing. Heads meeting at 4 m/s hurt as a shoulder does at 9. Bodies push each other as hard as before, as an elbow folds.

![Pelvis, waist and neck, before and after](images/fix_spine.jpg)

**Pelvis, waist and neck** (`body.spine`, `body.shoulders_turn`, `physics.use_neck`): the pelvis turns and tilts with the hips, the ribs turn against it with the arms (up to 43°), the back rounds when a player chooses to bend, and the head looks at the ball, leads a turn, and brings the ribs along past 50°. Ranges are measured (J Biomech 2018, S0021929018300356; JTSS 2023, 33042; Ford et al. 2013; Pontzer et al. 2009). Estimates: the eyes' first 20°, the neck's easy 50°, how far the head levels itself, and that the waist holds about 150 N m: an off-centre hit harder than that turns the shoulders square. An arm folds to a forearm bar only where the forearm reaches the rival; it used to hover short of one drifting away.

**Players of one height and weight** differ a little in how thick their limbs are, as men do: 3% in the thigh, 4% in shin and forearm, 5% in the upper arm (one standard deviation; ANSUR II), at most twice that, drawn once per player. Strength and pace have no say in it, except that weight already grows with strength.

![The legs, before and after, and at a run](images/fix_shin.jpg)

**The shin** (`body.SHIN_TAPER`, `MovingContact.taper`): one bar that thins evenly from below the knee to an ankle set a little to the inside, which reaches 43 mm to the inside and 30 to the outside at 1.80 m, as 91 scanned feet do (doi 10.48610/a559c92); it was 44 mm all round. The ball, other bodies and the turf all meet the sloping surface itself, so the ball gets about 14 mm nearer the outside of the ankle before it touches. The calf's bulge is left out: the shin is thickest just below the knee, not a third of the way down.

**The thigh** (`body.THIGH_TAPER`) thins the same way, from 57.9 cm round under the crotch to 38.7 above the knee at 1.80 m and 76 kg (ANSUR II); it was 50 all along. Its middle is as thick as before, and it now meets the shin without a step. At the hip a thigh is deeper than wide; as a round bar it lies further in instead, so that it stands out no wider than the pelvis (35 cm; 33 measured).

**Where the feet land** (`body.leaned`). A runner leans into a curve from the feet, but the inside foot was held to its own side of the upright midline: it landed 2° short of straight under him, while the outside one was 20° out. Now both keep to their side of the leaning line: 11° and 18° in a 9 m curve. The hips' real height sets how far out that is, and a runner's step ends when the leg runs out, not when the body passes over the foot. A 90° turn at 7 m/s is done about .3 s sooner.

The audit called 25-36° between shin and sole a fault. Part of that was the measure, which also counted the shin's forward lean: against the boot's own axis the ankle never rolled in more than 24°, about its range (23°).

**The boot's edge** (`body.on_edge`). Leaning further than the ankle rolls (23° in, 12° out), the shin now tips the boot onto its edge, as boots meet the turf in a side-cut (38° on landing, 25° soon after; Driscoll, Sheffield Hallam thesis). It lies flat again as the heel comes up. With the feet out to the side the inside ankle would roll out 28° in a 9 m curve; it rolls 17° and the boot tips up to 15°. A foot does not yet land further on its edge than that.

**Hips first, chest after** (`body.trunk_tilt`). Sideways the hips lean with the push and the chest follows more slowly (`CHEST_TIME`, .5 s, an estimate). In a 90° cut the chest is 4-11° off upright while the body leans up to 23°, the waist bending up to 18°; measured: chest 9 ± 4° (PMC12952934), waist 20 ± 6° (PMC8766617). In those the chest tips back over the pushing foot; here it still leans a little into the turn. Round a long curve the whole body leans as one.

**The heel at push-off** (`body.hold_heels`). Between the ankle running out and the leg running out the heel dropped and rose again: 15° to 9° to 19° within about 20 ms at a run. Once up it now stays up, coming down no faster than 40°/s (`HEEL_LOWERS`, an estimate).

**The hip's range** (`body.hip_angles`). How far a thigh is out or behind now counts from the pelvis, not from upright: in a 9 m curve a leaning runner's inside leg read as 30° across him, its limit, when most of that was his lean, and the foot was pulled up after half its contact. The check for whether a leg still reaches its foot also uses the knee the player is drawn with.

**Inside foot in a curve** (`body.contact_share`). It stays down longer and the outside one shorter, 4-8% apart in 9-15 m curves at 6-7 m/s. Footballers: .148 s against .137 (Filter et al. 2020); bend sprinters 6-12% (Churchill et al. 2015). The share per g (`BEND_CONTACT`) is an estimate between them.

**No longer held to their own speed.** A runner whose hips sat slightly low was capped at the speed he already had, so he gained almost none: 4.0 m/s where he should have had 4.7 after 1.2 s.

**A swinging foot stays put** when the other foot leaves or meets the turf, or a jump begins, instead of being moved to a new path at once. **The boot's edge** counts only the roots of the big and little toes; the bar across the toe tips had held it about 5 mm off the turf.

**Jumps from a walk** (`movement._gathers`). A walker left on whichever step came round, up to 280 ms and 47 cm off the moment meant. Now it steps up to 15% quicker (as people keep to a beat, doi 10.1371/journal.pone.0127894; jumpers fit their last steps to the time left, doi 10.1016/j.humov.2005.07.002), holds back (3 m/s², an estimate) or stops and springs off both feet, whichever comes nearest. At .8-3 m/s it is mostly within 100 ms and 10 cm; the worst of 56 were 217 ms and 17 cm. It also drives off its front leg after a dip, where a spring begun with both feet down could leave at half the speed meant.

**A thigh at its limit** (`body.solve_leg`) turns the knee aside before it gives up where the foot is; the foot of a trapped leg could jump 27 cm in a tick.

**Studs** (`tools/viz/soles.py`, drawing only). Every stud of the ten soles now lies at least 4 mm inside the edge of the boot; the front outside ones hung over it and moved in by up to 16 mm. A real boot is rounder there than the engine's (up to about 5% of its length further out near the tip, four soles photographed from below).

**Wide arms.** An arm held out for balance takes its forearm out with it, where it used to hang (from match photos).

**Feet that drive the body.** It used to move first and place its feet afterwards. Now the planted feet limit every start, stop and turn, and a body off its feet leans until it steps under itself. Share of moments pushed more than 3 m/s² beyond what the feet could give: 5 m/s cut 52% to 10%, 7 m/s cut 77% to 2%, start 48% to 0%. It costs time: 5 m from standing takes 1.8 s (was 1.3), slower than footballers, and stops average 2.9–3.0 m/s² (was 7.1; measured 4.2 ± 1.8). Strength counts for less in a push, weight for more. Thighs still sink up to 11 cm into each other when pressed from behind at 2 m/s (was 5).

![Feet in a curve](images/fix_feet.jpg)

**The forearm** (`body.FORE_TAPER`) thins from the elbow to the wrist: 27.2 cm round at its thickest and 16.8 at the wrist, as professionals' (JSMT 2019, aid1047); it was 22.6 all along.

**The upper arm and trunk** (`body.UPPER_TAPER`, `GIRTH`). The arm is 33.5 cm round at the armpit and 27.7 at the elbow, the trunk 99.1 at the chest, 92.6 below it and 86.2 at the waist (1,774 men, ANSUR 1988); each narrows in those shares. The trunk is still four bars across the body, so it shows rolls between them.

**A body right behind** (`physics.turns_to_bar`). The shielder turns side-on as it comes, waist first (30° at most) and then the hips, stepping round, no further than its near forearm needs to bar it; coaches ask for about 45° and a bent arm. The arm folds ready before it touches; before, the hand was sent to a place behind the shoulder and flew up over the head. Running faster than 3 m/s it does not turn (an estimate).

**Falling with no foot down** (`body.swung`) the trunk turns against the swing of arms and legs, so that all of it together turns no more than it did: about 35° in a fall at 6 m/s. On the turf, or with a foot down, the ground holds it.

Not right yet:

- A hurt shows only once a player is down; standing, nobody winces yet.
- A body rolling on the turf still has fixed inertias, more or less by how far it is curled up.
- The arms do not themselves add height to a jump (measured: 6-10% of its speed); the leap already includes it.
- A runner leaves on its nearest step, up to about 90 ms from the moment meant; its height at that moment is within about 10 cm up to 6 m/s and up to 15 cm short at 7 m/s.

## Finding

The skeleton is sound: bone lengths, joint joins, knee, hip and toe ranges all hold in 40 movements. The unnatural foot and shin angles come from movement targets, plus an ankle limit that `connected_leg` computes and then overwrites when `foot_pitch` is given.

![One leg through a stride at 3.5 m/s: engine, test and measured runners](images/legs.jpg)

![Ankle angle over a stride at 2.5, 3.5 and 4.5 m/s](images/ankle.jpg)

Red: engine. Blue: test with the shin leading the boot. Black with grey band: 28 measured runners, mean ± 1 SD. RMS ankle error falls from 33/40/46° to 8/10/12°.

## Causes

The same recorded states were re-posed with one cause removed at a time.

| Fault | Cause | Now | Cause removed |
|---|---|---|---|
| Foot folded under the shin in swing | Target: `gait_foot` levels the boot to the turf. Limit: bypassed | up to 90° | in line with runners |
| Shin too far over a planted foot | Target: `stance_pitch` lifts the heel only when leg length runs out | 57° in a 90° cut | 30° (test limit, an estimate) |
| Foot twisted on the shin | Knee plane follows the body, not the planted boot | 50° backing the hips in | 9° |
| Boot left behind in turns on the spot | Step timing | 89° in a 90° turn | not fixed by any test |
| Sole rolled outward | Foot placement | 36° shielding (24° at most against the boot's own axis) | 17-22°, the boot tipping onto its edge past the ankle's range |
| Legs and arms frozen after a jump | A finished `player.jump` is never cleared | knees 0° for good | 20–126° |
| Rigid upper body | No waist or neck joint | shoulders turn 0° in a sprint | not tested |

![Sprint](images/sprint.jpg)
![90° cut](images/cut90.jpg)
![Running on after a jump](images/jump_run.jpg)
![Shielding, from the front](images/shield_hold.jpg)
![Turning on the spot](images/turn180.jpg)

## Shape and mass

- Collision spheres fill 121 L; a 76 kg man fills about 72 L. At 1.80 m the shoulders are 648 mm against 517 mm measured (924 men, ANSUR II).
- No collision cover on 31% of the upper arm, 25% of the forearm, 20% of the shin and 34% of the neck.
- 62 kg and 95 kg players of the same height have identical shapes and poses.
- Long-axis inertia is fixed at 1.20 kg·m². From the actual poses it averages 2.8 in a sprint and reaches 4.9 in a cut.
- The true centre of mass is up to 97 mm from the point the engine balances.
- Trunk stiffness (15 kN/m) agrees with measured shoulder checks (12.8 kN/m).

Twelve bodies (1.65–2.00 m, 60–100 kg, varied attributes) show the same joint faults.

## Recommended order

1. Clear a jump once it has landed.
2. Set the swinging boot's angle on the shin, using the existing `on_shin` mode, and apply the ankle limit last.
3. Raise the heel when the ankle reaches its limit.
4. Point the knee over the planted boot, up to 45° of hip rotation.
5. One capsule per bone, sized from body measurements and weight, with its own relative stiffness.
6. Place and time steps by what the ankle allows (shielding, turning on the spot).
7. Move headers onto the existing hop mechanics and delete the frozen jump pose.
8. Take centre of mass and inertia from the pose.
9. Pelvis, waist and neck joints. (done)
10. A real kicking swing, with ball control.

1–4 are small edits to existing rules. Not recommended: a multi-bone foot, OpenSim or a ragdoll solver.

## Limits

Re-posing shows causes, not knock-on effects on balance or contact. Runners were on a treadmill at 2.5–4.5 m/s; other movements were judged against joint limits.

Sources: Fukuchi 2017 (doi 10.7717/peerj.3298), Willer 2024 (doi 10.1111/sms.14690), ANSUR II (TR-15/007), de Leva 1996, Aguiar 2021, Tang 2025 (Leather and Footwear Journal 25(3)), Sacco 2023 (doi 10.3390/bioengineering10080968), Allan 2023 (doi 10.1186/s13047-023-00617-z), Ishii & Maruyama 2008 (doi 10.32226/jjbse.2008_002).

## Re-running

The numbers above, apart from *Fixed since*, are from the pull request #10 tree. Results are cached in `~/.cache/body_audit` (or `$BODY_AUDIT_CACHE`); delete it after changing the engine.

    python3 cause.py                 # which cause explains which fault
    python3 matrix.py                # twelve bodies
    python3 fetch_runners.py ~/.cache/body_audit/human
    python3 cycles.py; python3 vd.py # stride curves against measured runners
