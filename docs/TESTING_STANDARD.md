# Testing and attribute calibration standard

Applies to every new and existing test, implementation, debugging session and
validation. This is the one shared reference; `CLAUDE.md` points here.

## Attribute reference scales

Technical, physical and mental attributes are rated on separate scales. These
anchors are initial; refine them where credible research allows.

| Rating | Technical | Physical | Mental |
|---|---|---|---|
| 99 | Human performance ceiling | Human performance ceiling | Exceptional football cognition |
| 90 | World-class | Elite athletic ability | Elite football intelligence |
| 80 | Top-flight professional | Excellent athletic ability | Excellent decision-making |
| 70 | Good professional | Highly athletic | Strong football intelligence |
| 65 | Average professional | Well-trained athlete | Good decision-making |
| 50 | Strong semi-professional | Moderately trained athlete | Competent decision-making |
| 40 | Average semi-professional | Recreational athlete | Developing football intelligence |
| 30 | Competitive amateur | Average healthy adult | Basic football understanding |
| 20 | Recreational player | Below-average physical ability | Limited football understanding |
| 10 | Beginner | Very low physical ability | Minimal football understanding |
| 1 | Minimum technique | Minimum modelled capability | Minimum modelled capability |

## Three kinds of test

- **Universal**: a mathematical invariant or physical law (momentum, grip,
  joint limits, body dimensions). No player ratings; never loosen it for one.
- **Software**: behaviour of the code (determinism, sharing one clock, legality,
  one rating moving one result). Ratings only as inputs to compare.
- **Research benchmark**: a number or pattern measured in people. Everything
  below applies.

## Benchmark method

1. Record the population: age, sex, training, competitive standard, measured
   capabilities.
2. Name the attributes that bear on the result and give each one rating from its
   own scale. A measured capability beats the football standard. Do not assume
   technical, physical and mental ratings are equal.
3. Match conditions: starting speed, body mass, height, direction, effort,
   surface, task, measurement definition. Write down what cannot be matched.
4. Write the expected result and tolerance, and the reason, **before running**.
5. One configuration per benchmark. Add another only for a different behaviour,
   boundary or physical limit.
6. Run, then record the actual result. A miss is investigated in the mechanics:
   never change a rating or widen a tolerance to pass, never hardcode an outcome.
7. No defensible rating or source: mark it **provisional**.

Capabilities come from the game's own mapping (`match/players.py`), through
`tests/body_helpers.footballer`, never from a copy of it in a test.

## Which way to miss

For a capability, aim at the central value; if exact is impractical, beat it
slightly rather than fall short. Falling short is acceptable only within
measurement uncertainty or for a stated difference in conditions. Beating it must
stay credible for the rating. "Better" depends on the quantity: a shorter sprint
time is better, a higher joint load or an impossible speed is not.

## Benchmarks

Expected values and ratings below were fixed on 2026-12-23 before the runs.

| id | Source and population | Ratings (mass, height) | Expected | Accept | Why this tolerance |
|---|---|---|---|---|---|
| B1 | Loturco 2019, PLoS One 0216806: 49 male professionals, 24 y; indoor track, standing 0.3 m behind the first gate | pace, acceleration, agility, balance, stamina 65; strength 75 (their measured push) (75.4 kg, 1.78 m) | 5 m 1.03 s (from 0-5 m acceleration 4.39 and 4.98 m/s² of its two halves) | 0.98–1.06 | slow side: 5 m repeatability (CV 2.8%); fast side: one SD |
| B2 | Reinhardt 2019, PLoS One 0217782: German club professionals, 20 y, artificial turf, 0.5 m behind the first gate | as B1 (74 kg, 1.80 m) | 10 m 1.75 s, 20 m 3.03 s | 1.67–1.78, 2.93–3.06 | slow side: single-beam error .03 s; fast side: one SD |
| B3 | Lin 2025, Eur J Sport Sci 10.1002/ejsc.70014: 32 male team-sport players, 22 y, standard not stated, stop after a 15 m sprint from 7.05 m/s | all 50 (71.3 kg, 1.80 m) | mean deceleration 4.87 ± 0.70 m/s², peak speed to stop | 4.63–5.57 | low side: radar CV 5%; high side: one SD |
| B4 | Halim et al. 2022, Mal J Med Health Sci 18(5) (read in the original): 24 men, 25.7 y, university engineers and postgraduates, training not reported; two-handed push on a fixed handle at elbow height, feet staggered | strength 30 (73.3 kg, 1.70 m) | peak hand force 233 N (mean; SD 57, range 145–357) | 233–291 | not under the mean; above it at most one SD |
| B5 | Khobkhun 2023, healthy adults turning 180° on the spot | agility, balance, strength 30 | 2–3 steps, foot on the turning side first | as the test states | a pattern |
| B6 | Young adults answering a sideways knock (lateral step, PMC7815571): foot off after .13 s, step of .27 s | balance, strength 30; reaction the model's average (.28) | off .10–.18 s, step .22–.34 s | as before | the spread the test already allowed |
| B7 | Ibrahim 2019, J Sports Sci 10.1080/02640414.2018.1499413: ten elite goalkeepers, far-leg push on a high dive | gk_diving 90 (the game's dive speed for it) | 2.7 m/s sideways, 3.1 m/s up at 49° | each ± .3 | as before |

Conditions not matched: gate crossings are read at the body's centre, not the
beam; surfaces are the model's dry turf; Lin's deceleration is measured from the
last moment within 1% of approach speed to under 0.7 m/s.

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
| B3 connected | 2.42 m/s²; 2.6 s and 12.6 m to under 0.7 m/s | far short |
| B4 | 275 N | passes, 18% over the mean; pushes a free player, not a fixed handle. A strength 75 player gives 306 N, only 12% more |
| B5 | passes | |
| B6 | passes | |
| B7 | passes | |

The old stopping test accepted 2.41–6.01 and quoted 4.21 ± 1.80 and "4.9 at
their utmost"; Lin's table gives a mean of 4.87 ± 0.70 and a peak of 6.15. The
old sprint test used its own copy of the rating mapping (not the game's) and an
unsourced "elite" target.

## Open failures

Kept as expected failures, so they stay visible and report when fixed. None is
acceptable as a final state.

- **Connected stopping (B3).** 41% of the stop is spent off the turf, braking
  feet land 0.4–0.6 m ahead of the centre, and the trunk takes over a second to
  lean back. Raising the planned limit (`STOPS`) to .5 or .6 changes nothing, so
  the limit is what the feet do. Smallest correction to try: while braking
  hard, shorter flight and an earlier lean back and further-ahead footfall
  (`movement/player_strides.py`, `movement/player_footing.py`). Not tried.
- **Connected start (B1, B2).** About 1 m/s² for the first 0.6 s: it starts
  upright with feet level and must build its lean, where the tested players
  start in a split stance already leaning. Smallest correction: let a player who
  means to sprint set one foot back and lean before or with the first push.
- **Match 5 m (B1).** 0.08 s slow. The acceleration from the rating (5.8 m/s² at
  65) with `falloff=2` is a little weak early and already quick by 20 m, so
  raising acceleration alone would worsen B2; the curve shape needs to change.
  Unmatched condition: a real beam is broken by a leaning trunk, ahead of the
  centre. With 0.6 m of run-in for the centre instead of 0.3 m the model gives
  1.03 s (connected 1.11 s), so settle where the centre is at the gate first.
- **Match 20 m (B2).** Faster than the German sample by 0.11 s (one SD is
  0.10). Within credible human limits.

## Audit of the existing tests

| File | Universal | Software | Research |
|---|---|---|---|
| `test_anatomy`, `test_feet`, `test_body_shape` | body dimensions, masses, joint ranges (Winter, ANSUR II, de Leva) at the stated size | posing and culling | head-trunk-pelvis order, shoulder and neck turn (patterns; ratings do not bear) |
| `test_arms_hands` | wrist stiffness, hand size | holding and reaching | grip and brace timing (patterns) |
| `test_ball_flight`, `test_ball_contact` | ball flight, bounce, contact against measured balls and turf | solver, culling, classification | header power (see below) |
| `test_ball_control`, `test_touches` | contact and reach rules | intentions, continuity | Tahara 2013 unskilled traps (see below) |
| `test_movement` | integrator invariants, braking to a mark | intentions, takeoff plans, fatigue applied once | B1, B2; goalkeeper push speeds |
| `test_gait`, `test_jumps` | grip, joint and turf constraints | style, planning | B3, B5; swing time, cadence, boot angles, foot placement, curve contact, arm swing |
| `test_contacts`, `test_tackles_fouls` | momentum, flesh, falls | pushes, holds, fouls | B4, B6; shoulder tackle impact (Seminati, a contact law, no rating) |
| `test_match`, `test_shared_clock`, `test_styles`, `test_keeper` | shared clock | rosters, determinism, ratings moving results | link between abilities (Hornikova, a relation across ratings) |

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
  definition possible. Check this next.
- **Missing: technical and mental benchmarks** (pass and shot speed and accuracy,
  first touch by level, decision and anticipation timing). Decision work is
  paused until anatomy, locomotion and ball physics are done.
- Deceleration ability comes from the `acceleration` rating; there is no rating
  of its own. Body mass comes from height and `strength`, so matching a
  population's mass and its strength separately needs both set by hand.

## Full run (2026-12-23)

494 tests, 6 failures and 1 unexpected success, all also on the commit before
this work (65c885a). None was looked into here:

- `test_contacts`: a slide seen early still catches the player; tangled limbs
  come free at 66 (limit 35).
- `test_match`: the two restart tests record no restarts; the mixed-actions
  replay moves a player 13.2 m where 11.8 is allowed.
- `test_touches`: the standing-start carry and turn (skill 55) does not reach
  its target; "running carrier stops at the target" is marked expected failure
  in the file but is reported as an unexpected success by the run.
