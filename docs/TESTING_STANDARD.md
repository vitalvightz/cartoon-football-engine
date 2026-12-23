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

The table above is the fallback. Where an attribute has its own scale below, use
that. A measured capability beats competitive level, and no attribute is implied
by another: a weightlifter may be 95 strength and 20 dribbling.

### What kind of rating each attribute is

| Kind | Attributes | What a higher number means |
|---|---|---|
| Direct measurement | height | metres; not a rating |
| Measurable ability | pace, acceleration, strength, jumping_reach, stamina, agility, balance, shot_power, gk_reflexes, gk_diving | a better measured result |
| Football ability, technical | finish, long_shots, passing, long_passing, delivery, first_touch, dribbling, technique, heading, defend, marking, free_kicks, penalty, gk_handling, gk_kicking | smaller error or more success at that one task |
| Football ability, mental | decision, vision, anticipation, composure, concentration, positioning, off_the_ball, teamwork, leadership, gk_positioning | better judgement, or less lost under load |
| Behaviour | aggression, flair, bravery, work_rate, determination, dirtiness, ambition, temperament, professionalism | more of the behaviour, **not** a better footballer |
| Susceptibility or response | injury_proneness, consistency, important_matches, pressure, adaptability | see "Behaviour and hidden attributes" |

### Physical scales

Adult men. **Bold** = measured in the group named below; the choice of rating for
that group is still a judgement. Everything else is interpolated or estimated:
never use a plain number as a benchmark's expected value.

| Rating | Top speed m/s (flying 10 m, s) | 20 m from first movement, s | 5 m / 10 m through gates, s | Leg force N/kg | Horizontal push N/kg | Jump cm (take-off m/s) | VO2max ml/kg/min | Yo-Yo IR1 m | Ball speed m/s |
|---|---|---|---|---|---|---|---|---|---|
| 99 | **12.3** (0.81) | 2.85 | 0.90 / 1.52 | 50 | 20 | 62 (3.5) | 85 | 3400 | 36 |
| 90 | 9.9 (1.01) | **3.14** | 0.95 / 1.62 | 44 | 15 | 52 (3.2) | 71 | 2900 | 34 |
| 80 | 9.4 (1.06) | 3.27 | 0.98 / 1.68 | **40.9** | 12.5 | **46** (3.0) | 67 | 2550 | 32 |
| 70 | 8.9 (1.12) | **3.38** | 1.02 / 1.73 | **36.7** | 11 | 42 (2.9) | 64 | **2260** | **30** |
| 65 | 8.8 (1.14) | **3.42** | **1.03 / 1.75** | **35.5** | **10.1** | **40** (2.8) | **62** | **2040** | 29 |
| 60 | 8.5 (1.18) | **3.50** | 1.05 / 1.79 | **33.1** | 8.8 | 38 (2.7) | 58 | 1850 | 28 |
| 50 | 7.9 (1.27) | **3.67** | **1.09** / 1.88 | **28.3** | **6.2** | **37** (2.7) | 53 | 1450 | 26 |
| 40 | 7.4 (1.35) | 3.85 | 1.13 / 1.96 | 26 | 5.6 | 32 (2.5) | 50 | 1150 | 24 |
| 30 | 6.8 (1.47) | 4.1 | 1.19 / 2.07 | 24 | 5.0 | 28 (2.3) | **47** | 850 | 21 |
| 20 | 6.2 (1.61) | 4.4 | 1.27 / 2.2 | 21 | 4.2 | 23 (2.1) | 41 | 600 | 18 |
| 10 | 5.5 (1.82) | 4.9 | 1.4 / 2.45 | 18 | 3.4 | 17 (1.8) | **35** | 350 | 15 |
| 1 | 4.8 (2.1) | 5.5 | 1.6 / 2.8 | 14 | 2.5 | 10 (1.4) | 25 | 100 | 12 |

The two sprint columns start their clocks differently and must not be mixed.

- **Sprint speed.** 99 is Bolt's peak, 12.32 m/s [1]. World-championship and
  Olympic 100 m sprinters peak at 11.39 ± 0.33 (n 82) and the slower third at
  11.02, about 95 on this scale [2]. The 50 to 90 values follow the theoretical
  top speeds of students 8.26, semi-professional footballers 8.89,
  professionals 9.17, internationals 9.25 and trained sprinters 10.3 [3], less
  about 4% for speed actually reached. Check: Norway's national footballers cover
  30–40 m at 8.9 m/s [4].
- **Acceleration.** The 20 m times are of the same groups (SD .08–.18) [3]. 5 m and
  10 m at 65 are B1 and B2; 5 m at 50 is sports students, 1.09 ± .08 (Altmann
  2015, 0.3 m start). National sprinters lead national footballers by 0.11 s at
  10 m [4]. State the start distance and timing in every benchmark: it moves the
  5 m time by 0.1 s.
- **Strength** has five parts; name the one a test needs:
  1. *Relative strength*: leg force per kg from loaded jumps (students 28.3,
     semi-professionals 33.1, professionals 35.5, internationals 36.7, sprinters
     40.9, weightlifters 47.5 ± 2.6, about 95) [3]. The same weightlifters'
     sprint is a student's (3.63 s), so strength does not imply pace.
  2. *Pushing force*: a fixed push from a sprint-start crouch, professional youth
     footballers 10.1 ± 1.6, active students 6.2 ± .9 N/kg [5]. Rugby players
     alone on a scrum machine average 1000–2000 N, very roughly 10–20 N/kg [6];
     that is a lower, stronger posture, so 99 is only a guide.
  3. *Absolute force* = relative × body mass.
  4. *Leverage*: a hand push standing is far weaker (B4: 233 N, 3.2 N/kg).
  5. *Resistance* to being moved: mass, stance and grip decide it as much as force.

  So a 60 kg player at 10.1 N/kg pushes 606 N and loses to an 85 kg player at
  8.8 N/kg, 748 N, who has the lower rating.
- **Jumping.** Countermovement jump, hands on hips. Professionals 38–41;
  professional keepers 46 (Belgium) and 49 (Croatia) [7]; active students 36.9 ± 3.1 [5]. Squat jumps rise
  29, 33, 35, 38 cm from student to international [3]. Arms add a lot: elite
  volleyball players 37.9 without, 52.2 with [8]. Always state arms and run-up.
  Jump height does not separate professional levels (Castagna 2012).
- **Stamina.** VO2max of 62–64 is typical of professionals and does **not** separate
  their levels (n 1545) [9]; prefer Yo-Yo distance: moderate professionals 2040,
  top class 2260 m [10]. 30 is the median and 10 the third percentile of men aged
  25 (47.4 and 35.4, cycling, which reads lower than running) [11].
- **Shot power.** Maximal instep, still ball: under-19 club players 30.2 ± 2.1 [12],
  seven players 28.6–34.5 [13], under-20s 27.4 ± 4.5 [14]; reviews span 18–35 [15].
  Aiming costs about 15% [13]. No adult beginner measurement was found.
- **Agility: no number per rating.** Results depend on the turn, entry speed and
  test. Compare one named test: entry speed, angle, time or lost speed. Reference
  points: stopping, Lin 4.87 ± .70 (B3); university players 4.39 ± .63 from 7.2
  m/s, academy 4.33 ± .41 from 8.1 m/s (PMC12913331). Quick accelerators lose
  *more* time turning (Loturco 2019), so never infer agility from pace.
- **Balance: two anchors only.** Largest forward lean recovered in one step: young
  men 32.5°, older men 23.9° [16]; young women 30.7°, older women 16.2° [17].
  Untrained young adults are 30. No study of footballers was found. National players
  sway less than regional ones (Paillard 2006); reach tests do not rise steadily
  with level (Butler 2012, González-Fernández 2022), so do not use them.
- **Height** is metres and is matched to the population, never rated.

### Goalkeeping scales

| Rating | 99 | 90 | 80 | 70 | 65 | 60 | 50 | 40 | 30 | 20 | 10 | 1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Reaction to a shot, ms | 200 | 225 | 240 | 250 | **255** | 265 | 285 | **310** | 330 | 355 | 390 | 450 |

- **Reflexes.** Senior keepers 250–260, youth keepers 300–320 (30 each, 22 and 15 y,
  two against one) [18]. The paper is unclear whether the time runs to the start or
  the end of the save. Floor: pressing a button at a flash takes people of 18–24
  218 ± 20 ms [19]. An earlier dive is anticipation, not reflexes.
- **Diving.** One anchor: ten elite keepers at 90 (B7). The far leg gives 2.7 m/s
  sideways and 3.1 up; the near leg adds 1.2 and 0.4 (Ibrahim). Report push-off
  velocity, time to the ball and reach together. Other ratings are provisional.
- **Handling**: share of shots held, spilled and parried at matched ball speed,
  distance and reach. **Keeper positioning**: distance from the best spot for the
  ball's position when the shot is struck. **Kicking**: distance, and miss from the
  target, reported separately. No measurement by level was found for these three.

### Technical criteria

Ratings keep the general technical column. Judge each attribute by its own
measure, at a fixed distance, ball speed and pressure. Numbers are reference points
at the level tested, not a scale.

| Attribute | Measure | Known reference |
|---|---|---|
| finish | miss from the aimed spot inside the box, and ball speed | under-19s missed by 63 ± 28 cm on best full-power kicks, and were most accurate at 80–90% speed [12] |
| long_shots | the same against distance | none by level |
| passing | miss from the target and arrival speed | 16-pass test: better university players 43.6 ± 3.8 s, weaker 52.5 ± 7.4 [20] |
| long_passing | miss against distance | none by level |
| delivery | miss from the target zone, share reaching it | none by level |
| first_touch | ball speed or distance after contact, by arriving speed | unskilled leave 1.4 m/s of 3.5–5 m/s (Tahara 2013) |
| dribbling | time lost against the same run without the ball; touch distance by speed | cone test separates professionals from recreational players [21] |
| technique | success at stated hard actions (volley, curl, outside foot) | none; qualitative |
| heading | direction error, and ball speed separately | none by level |
| defend | ball won, missed and fouled; timing error | none by level |
| marking | distance and delay behind the runner | none by level |
| free_kicks | miss from the target, and bend | none by level |
| penalty | spread of repeated kicks at one target | spread grows as a power of ball speed; side-foot and low kicks are tighter [22] |

Two shots may score the same accuracy while the better player hits harder: the
university groups did not differ in points (1.34 and 1.28) but did in speed (22.2
and 20.6 m/s) [20]. Always report accuracy with speed.

### Mental criteria

No study found converts these to a number, so they keep the general mental column.
Experts are more accurate and quicker at reading play (42 studies) [23], but
laboratory percentages must not be used as match success rates.

| Attribute | Judge by | 1 | 50 | 99 |
|---|---|---|---|---|
| decision | value of the chosen option against those he could see | near random | usually sound, slow when crowded | nearly always the best, at speed |
| vision | share of real openings noticed | only the nearest option | common passes | openings others miss |
| anticipation | error and lead time in predicting ball or opponent | reacts after it happens | reads common patterns | reads disguised play early |
| composure | share of unpressured quality kept under pressure | collapses | clear loss | almost none |
| concentration | lapses per match, late against early | drifts constantly | some late lapses | almost none |
| positioning | distance from the best defensive spot | lost | right in settled play | right in transition too |
| off_the_ball | space gained and timing of runs | static | finds obvious space | constantly free |
| teamwork | keeping to the plan, cover given | ignores it | follows it in settled play | adjusts for teammates |
| leadership | change in teammates' composure and shape | none, or unsettling | steadies those near | steadies the team |

Scanning (Premier League, about .44 looks a second; Jordet 2020) is a habit behind
vision, not a score for it. In shoot-outs, kicks where a miss loses go worse than
kicks where a goal wins (359 kicks) [24]: a measure for composure or big matches,
not a scale.

### Behaviour and hidden attributes

These say how much or how often, at any standard. A Sunday player can be 99
aggression. Judge a behaviour against others in the same role.

| Attribute | 1 | 50 | 99 |
|---|---|---|---|
| aggression | avoids contact | contests what is his | goes hard into every battle; still legal |
| flair | always the simple option | mixes | constantly tries the unexpected; success is `technique` |
| bravery | pulls out | accepts normal risk | puts head and body in anywhere |
| work_rate | walks when he can | average for the role | relentless; how long it lasts is `stamina` |
| determination | gives up when behind | persists | never eases off |
| dirtiness | almost never fouls on purpose | tactical fouls | fouls, provokes and cheats freely |
| injury_proneness | rarely hurt | about 8 injuries per 1000 h | about three times that |
| ambition | content where he is | wants to progress | pushes for the top at any cost |
| temperament | loses his head easily | reacts to real provocation | nothing upsets him |
| professionalism | neglects training and rest | does what is asked | exemplary |
| consistency | anything from best to worst | some poor days | always near his level |
| important_matches | shrinks | plays his normal level | rises to them |
| pressure | crushed by expectation | copes with most | unaffected |
| adaptability | long to settle, one role | a season or so | settles at once, learns roles |

- **Injury.** Elite European squads average 8.0 per 1000 h, about 2 a season [25];
  players hurt one season had 2.7 times the risk the next (95% CI 1.7–4.3) [26].
  The 1 and 99 ends are estimates.
- **Work rate.** High-intensity running was 2.52 ± .68 km a match (n 100) and varies
  strongly by role (centre-backs 2.03, wide midfielders 3.24) [27]. It also depends
  on stamina and tactics, so it is never a measure of work rate alone.
- **Stored scale.** In the code every hidden attribute except `pressure` is 1–20.
  Convert with stored = 1 + 19 × (rating − 1) / 98: 1 → 1, 50 → 10.5, 99 → 20.

### Sources

Read in the original: 1 Štuhec 2023 10.3390/bioengineering10111254; 2 Healy 2019 10.1016/j.jshs.2019.10.002; 3 Jiménez-Reyes 2018 10.7717/peerj.5937
(333 men, table 2); 4 Haugen 2019 10.1371/journal.pone.0215551; 5 PMC9331346 (its
20 m sprint times are impossible against its 10 m times, so none of its sprint
times are used); 8 Vaverka 2016 10.1515/hukin-2016-0009; 11 van der Steeg 2021
10.1007/s00421-021-04596-6; 18 Piechota 2023 10.3390/s23094483; 19 Woods 2015
10.3389/fnhum.2015.00131.
Reviews, read for their summaries: 6 Martin 2020 10.1186/s13102-020-00174-z;
7 White 2018 10.1007/s40279-018-0977-2; 15 Kellis 2007 PMC3786235; 23 Mann 2007
10.1123/jsep.29.4.457.
Abstract only; read the paper before using it as a benchmark: 9 Tønnessen 2013
10.1123/ijspp.8.3.323; 10 Mohr 2003 10.1080/0264041031000071182; 12 Ižovská 2016
10.7752/jpes.2016.02070; 13 Andersen 2011 10.1111/j.1600-0838.2009.01024.x; 14
Palucci Vieira 2018 10.1080/02701367.2018.1439569; 16 Thelen 1997
10.1093/gerona/52a.1.m8; 17 Wojcik 1999 10.1093/gerona/54.1.m44; 20 Ali 2007
10.1080/02640410601150470; 21 Russell 2010 10.1080/02640414.2010.511247; 22 Hunter
2018 10.1016/j.jbiomech.2018.03.003; 24 Jordet 2008 10.1123/jsep.30.4.450; 25
Ekstrand 2009 10.1136/bjsm.2009.060582; 26 Hägglund 2006 10.1136/bjsm.2006.026609;
27 Bradley 2010 10.1519/jsc.0b013e3181aeb1b3.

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
   own scale above. A measured capability beats the football standard. Do not assume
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

## Where the game and the evidence disagree (2026-12-23)

Read from the code, not simulated. Nothing was changed.

| What | Game now | Evidence | Recommended later |
|---|---|---|---|
| Keeper reaction | 220 ms at 65, 170 at 90, 152 at 99 | 250–260 for senior keepers; about 218 for a button press | slow the scale; let `anticipation` give the earlier dives |
| Pushing force | 7.4 N/kg at 50, 9.0 at 65, 12.8 at 99 | 6.2 and 10.1 | steeper; see B4, where strength 75 pushes only 12% more than 30 |
| Top speed at 99 | 10.6 m/s; 8.1–10.2 from 50 to 90 agrees within 4% | 12.3 | decide whether 99 means the best human or the best footballer |
| Weakest balance | recovers .88 of a young adult's lean at 1 | older men .74, older women .53 | lower the floor; 30 already matches |
| Hidden attributes | 1–20 except `pressure` | one 1–99 scale asked for | convert on reading, or store 1–99 |
| Ratings filled in for players (`players.py`) | each starts from a few others, then strays about 10 points: acceleration from pace, aggression from dirtiness, bravery from ambition and big matches | separate abilities and behaviours | loosen the links the evidence does not support, aggression and dirtiness first |
| Braking | follows acceleration | measured separately | keep noted; no new attribute |

Jump height looks right once arms are counted: standing, 65 gives 50 cm, against 40
without arms and an arm gain of 14 cm in volleyball players. It is still untested.

### Benchmark ratings to revisit

None was changed, and none explains away a failure.

- **B1, B2:** strength 75 for average professionals. The scale now puts their push
  at 65, like their other ratings. It affects body mass and push, so rerun if changed.
- **B3:** all 50. The study does not state the players' standard; still provisional.
- **B4:** 30 holds (untrained young men); keep.
- **B5, B6:** 30 holds for healthy adults.
- **B7:** 90 rests on one group of ten, and covers the far leg only.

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
  definition possible. Check this next. (Since verified: 38–41 cm without arms;
  see "Where the game and the evidence disagree".)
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
