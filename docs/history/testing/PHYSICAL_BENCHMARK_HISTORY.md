# Physical benchmarks: historical measurements and test audit

Historical and case-specific evidence migrated from the testing standard. Dates, pre-registered criteria, results, uncertainties and rejected variants are retained; they are not current status unless the [roadmap](../../MASTER_ROADMAP.md) says so. For numbered scientific sources and rated anchors see [attribute calibration](../../ATTRIBUTE_CALIBRATION.md#sources); for B1–B8, P1–P6 and current measurements see [benchmarks](../../BENCHMARKS.md); for permanent rules see [testing standard](../../TESTING_STANDARD.md).

## Results (2026-12-23)

"Match" is the movement matches use. "Connected" is the foot-driven body
(`physics/settings.CONNECTED_LEG_GEOMETRY`, off in matches).

| id | Actual | Verdict |
|---|---|---|
| B1 match | 5 m 1.11 s | short of 1.06 |
| B1 connected | 5 m 1.21 s | short of 1.06 |
| B2 match | 10 m 1.73 s, 20 m 2.92 s | 10 m passes; 20 m 9 ms past the fast bound |
| B2 connected | 10 m 1.85 s, 20 m 3.07 s | short on both |
| B3 match (measured, no test) | 4.44 m/s² | 0.19 under 4.63 |
| B3 connected | was 2.42 m/s², 2.6 s and 12.6 m to under 0.7 m/s; now 3.69 over 8 starts (3.54–4.13), 1.9 s and 9.0 m | still short of 4.63 |
| B4 | was 275 N on a free player; now 303 N on a held one | 12 N over the range, inside the men's own spread |
| B5 | passes | |
| B6 | passes | |
| B7 | 3.56 m/s sideways, 3.24 up (3.84 and 2.59 before 2026-12-24) | sideways passes; up fails, 1 too fast |
| B8 | 5.11 m/s sideways, 2.51 up (4.22 and 2.02 before 2026-12-24) | both fail: .5 and 2 too fast |

The old stopping test accepted 2.41–6.01 and quoted 4.21 ± 1.80 and "4.9 at
their utmost"; Lin's table gives a mean of 4.87 ± 0.70 and a peak of 6.15. The
old sprint test used its own copy of the rating mapping (not the game's) and an
unsourced "elite" target.

## Phase 1A rerun

On the isolated `physics/phase-1a-locomotion` branch based on `0b99d7b`,
B1 connected was 1.166 → 1.169 s (above 1.06); B2 connected was
1.780 → 1.785 s at 10 m (above 1.78) and 2.977 → 2.982 s at
20 m (passes). B3 connected was 4.136 → 4.612 m/s² for the existing
test's single phase (below 4.63). These measurements use the existing
configurations and acceptance ranges. See the [Phase 1A report](../../PHASE_1A_LOCOMOTION.md)
for the current default-integrator results and separate controlled probes.

### Traction and braking follow-up

The original connected B3 fixture passes with the gait-blended swing clock
(4.612 → 4.709 m/s²). The 4.63–5.57 m/s² range is unchanged. The sample
across 24 phases and the separate pose-weighted shared-clock trial still
include slow stops. See the [Phase 1A report](../../PHASE_1A_LOCOMOTION.md) for
the phase spread and for results from the unchanged B1 and B2 fixtures.

### Driving off from standing

With the first step timed for the way the player means to go, and lean spent
while driving on, B1 connected is 1.131 s (above 1.06) and B2 connected is
1.756 s at 10 m and 2.954 s at 20 m: both pass, and B2 is no longer an expected
failure. Ranges, ratings and fixtures are unchanged.

## Open failures

Kept as expected failures, so they stay visible and report when fixed. None is
acceptable as a final state.

- **Connected stopping (B3).** The original isolated fixture passes. Across 24
  initial phases, the mean is 4.585 m/s² and 13 meet the acceptance range.
  The pose-weighted shared-clock trial reaches 4.449 m/s². See the
  [Phase 1A follow-up](../locomotion/TRACTION_AND_BRAKING.md#traction-braking-and-energy-follow-up-from-57c8b20).
- **Standing shove (B4).** 303 N against 291 at most. How far back the foot stands sets the
  push; strength hardly does.
- **Five tests that pass on `Mainn` and fail with the new stopping, starting and shoving**
  (2026-12-24; limits not changed, connected body only):
  - An overpowered shielder gives ground: .70 m against .77, and leaning in holds more
    ground: .42 m against .51. Same cause: in one or two of the starts the opponent arrives
    while the shielder's back foot is in the air. It looks plausible but costs the shielder
    ground, so it is a real weakness, not a rounding matter.
  - A held player is slowed: .915 or .922 m (either, by a billionth of a metre at the start)
    against .904. One or two centimetres over 1.6 s, not visible.
  - A shove from a set-back leg: B4 above.
  - A shuffling foot swings at 20.6 m/s against 20 for a tick: not visible.
- **Keeper crosses too fast for a low ball (B8 sideways).** New on 2026-12-24: 18.4 km/h
  (5.1 m/s) against 14.7 measured and 16.6 allowed. Forecasts used to let a player turn past the
  way it meant to go, which slowed a keeper's step by accident; without that he leaves the ground
  .2 s sooner, already moving at 8.8 km/h. For the high ball (B7) he now has time to jump off
  both feet: 12.8 km/h sideways, inside its range. Likely cause: he speeds up from standing at the
  full rate at once, as in "Connected start" below but the other way. Effect on saves not measured.
- **Connected start (B1).** 1.131 s against 1.06. It now sets a foot back at once and spends its
  lean (B2 passes), but still starts upright with feet level, where the tested players start in a
  split stance already leaning. The rated force law alone, with no body, gives 1.114 s.
- **Three checks that miss since the quicker start** (limits not changed): a released player, a
  guarding arm and the lean into a turn. Reasons in the
  [Phase 1A report](../locomotion/START_BRAKE_AND_TURN.md#driving-off-from-standing).
- **Two checks that miss since the quicker braking step** (limits not changed): a walker told to
  stop (.280 m against .30) and who is behind it. Reasons in the
  [Phase 1A report](../locomotion/START_BRAKE_AND_TURN.md#bringing-the-next-braking-foot-down).
- **Connected B3 since then:** 4.706 m/s² over 24 stride phases (passes on average, 10 of 24 alone);
  4.566 m/s² and 8.05 m over 10 stop lines in the sandbox, still short.
- **Match 5 m (B1).** 0.08 s slow. The acceleration from the rating (5.8 m/s² at
  65) with `falloff=2` is a little weak early and already quick by 20 m, so
  raising acceleration alone would worsen B2; the curve shape needs to change.
  Unmatched condition: a real beam is broken by a leaning trunk, ahead of the
  centre. With 0.6 m of run-in for the centre instead of 0.3 m the model gives
  1.03 s (connected 1.11 s), so settle where the centre is at the gate first.
- **Match 20 m (B2).** Faster than the German sample by 0.11 s (one SD is
  0.10). Within credible human limits.
- **Keeper dives go too high (B7, B8).** Unresolved, for later work on the dive; no mechanics were
  changed. A professional leaves the ground at 2.6 m/s upward for a high ball where people
  reach 1.7, so the body's centre rises .34 m, not .15; for a low ball 2.0 against .4.
  Sideways speed is right once the step before the push is counted. Likely cause: the push
  angles, 27–49° in `physics/keeper.py`, and `PUSH_FLAT` in `movement/jump.py` were fitted to
  the far leg's share, and comments there and `docs/PHYSICS_AUTHORITY_AUDIT.md` still quote it
  as the push. The game also adds the step's speed to a full push, so flattening the angle
  alone makes sideways too fast (4.9 at a trial 20°). `PUSH_FLAT` also shapes ordinary jumps:
  check those with any fix. Effect on saves not measured.

## Where the game and the evidence disagree (2026-12-23)

Read from the code, not simulated, except the keeper dives (B7). Nothing was changed.

| What | Game now | Evidence | Recommended later |
|---|---|---|---|
| Keeper dive, high ball, 65 | 3.8 m/s sideways, 2.6 up | 3.4 and 1.7 [28] | less upward speed; see "Open failures" |
| Keeper dive, low ball, 65 | 4.2 sideways, 2.0 up | 4.1 and .4 [28] | much less upward speed |
| Keeper reaction | 250 ms at 50, 220 at 65, 170 at 90, 152 at 99 | 211 ± 25 at 65 [28]; above that nothing measured | right at 65; perhaps 10 ms quick at the top and 25 slow at 50, but those are estimates: leave it |
| Pushing force | 7.4 N/kg at 50, 9.0 at 65, 12.8 at 99 | 6.2 and 10.1; about 15.7 at 99, estimated | not on this evidence (see Strength above); B4 still shows 75 pushing only 12% more than 30 |
| Top speed | 8.1 m/s at 50, 8.9 at 65, 10.2 at 90, 10.6 at 99 | tracked peak 8.2, 9.15, 10.0, 10.5 | none: settled in the game's favour, within 3% |
| Weakest balance | recovers .73 of a young adult's lean at 1 (.88 before 29 December 2026) | older men .73, older women .53 | done for the men's figure; 30 already matches |
| Hidden attributes | 1–20 except `pressure` | one 1–99 scale asked for | convert on reading, or store 1–99 |
| Ratings filled in for players (`players.py`) | each starts from a few others, then strays about 10 points: acceleration from pace, aggression from dirtiness, bravery from ambition and big matches | FM27: pace and acceleration .60, aggression and dirtiness .66, bravery and big matches .50, bravery and ambition .20 [46] | loosen bravery from ambition; the others are fair |
| Braking | follows acceleration | measured separately | keep noted; no new attribute |

**Jumping is higher than measured** (an earlier version said it looked right, using
volleyball's arm gain). `jump_height` gives a rating-65 player, fresh, 50 cm standing and
63 cm from a controlled run-up, against about 46 and 53 with arms (see Jumping): about 4
and 10 cm high. At 99: 68 and 85 against about 65 and 72. The footballer values are
estimates, so measure again before changing anything.

### Benchmark ratings to revisit

None was changed, and none explains away a failure.

- **B1, B2:** strength 75 for average professionals. The scale now puts their push
  at 65, like their other ratings. It affects body mass and push, so rerun if changed.
- **B3:** all 50. The study does not state the players' standard; still provisional.
- **B4:** 30 holds (untrained young men); keep.
- **B5, B6:** 30 holds for healthy adults.
- **B7: corrected.** Now 65 and the whole body's speed. An earlier version of this section said
  the game's dive was also short sideways; that left out the step before the push.
  Still uncertain: one laboratory, ten keepers and no top-level ones; speeds are mean momentum
  over mean mass, not each keeper's own; the sideways spread of left dives (85 kg·m/s against
  35 for right) looks odd; and the leg shares in the paper's text (2.7, 3.1) and table (2.0,
  2.4) differ without explanation, though neither is used.

## Audit of the existing tests

| File | Universal | Software | Research |
|---|---|---|---|
| `test_anatomy`, `test_feet`, `test_body_shape` | body dimensions, masses, joint ranges (Winter, ANSUR II, de Leva) at the stated size | posing and culling | head-trunk-pelvis order, shoulder and neck turn (patterns; ratings do not bear) |
| `test_arms_hands` | wrist stiffness, hand size | holding and reaching | grip and brace timing (patterns) |
| `test_ball_flight`, `test_ball_contact` | ball flight, bounce, contact against measured balls and turf | solver, culling, classification | header power (see below) |
| `test_ball_control`, `test_touches` | contact and reach rules | intentions, continuity | Tahara 2013 unskilled traps (see below) |
| `test_movement` | integrator invariants, braking to a mark | intentions, takeoff plans, fatigue applied once | B1, B2 |
| `test_gait`, `test_jumps` | grip, joint and turf constraints | style, planning | B3, B5; swing time, cadence, boot angles, foot placement, curve contact, arm swing |
| `test_contacts`, `test_tackles_fouls` | momentum, flesh, falls | pushes, holds, fouls | B4, B6; shoulder tackle impact (Seminati, a contact law, no rating) |
| `test_match`, `test_shared_clock`, `test_styles`, `test_keeper` | shared clock | rosters, determinism, ratings moving results | B7, B8 (`test_keeper`); link between abilities (Hornikova, a relation across ratings) |

Gait, joint-angle and timing patterns are measured at a matched speed with the
default body (strength and balance 75); ratings were not found to bear on the
quantity, but that was judged, not measured.

### Not calibrated, and why (provisional)

- **Gait cadence and contact time** cite professional footballers; no rating was
  assigned to their gait-only runs.
- **Unskilled trapping (Tahara 2013):** the test assumes a 6 cm miss in place of
  a technical rating (about 20); no data ties miss distance to a rating.
- **Walking stop:** cites nothing.
- **Missing: jump height.** Nothing checks `leap` against people. Rating 65 gives
  0.63 m, above the roughly 0.4–0.5 m usually quoted for professional
  countermovement jumps (figure not verified here), with a different measurement
  definition possible. (Since checked: see "Where the game and the evidence disagree".)
- **Missing: technical and mental benchmarks** (pass and shot speed and accuracy,
  first touch by level, decision and anticipation timing). Decision work is
  paused until anatomy, locomotion and ball physics are done.
- Deceleration ability comes from the `acceleration` rating; there is no rating
  of its own. Body mass comes from height and `strength`, so matching a
  population's mass and its strength separately needs both set by hand.

## Full run (2026-12-23)

494 tests, 6 failures and 1 unexpected success, all also on the commit before
this work (65c885a). None was looked into here. (On 2026-12-24 only the skill 55 carry
is left: the contact two were fixed, the `test_match` tests relied on old seeds and on one
top speed for everybody, and the unexpected success is no longer marked as a failure.)

- `test_contacts`: a slide seen early still catches the player; tangled limbs
  come free at 66 (limit 35).
- `test_match`: the two restart tests record no restarts; the mixed-actions
  replay moves a player 13.2 m where 11.8 is allowed.
- `test_touches`: the standing-start carry and turn (skill 55) does not reach
  its target; "running carrier stops at the target" is marked expected failure
  in the file but is reported as an unexpected success by the run.
