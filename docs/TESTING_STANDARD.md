# Testing and attribute calibration standard

This is the binding source for test classification, attribute calibration, acceptance limits and benchmark results. Development rules live in [AGENTS.md](../AGENTS.md); research lookup and known conflicts in [RESEARCH_INDEX.md](RESEARCH_INDEX.md).

**Read before testing:** [Three kinds of test](#three-kinds-of-test), [Benchmark method](#benchmark-method), [Which way to miss](#which-way-to-miss), and the relevant scale below. Use the [benchmark tables](#benchmarks) and [open failures](#open-failures) only as needed. Do not load the entire evidence record for every task.

## Attribute reference scales

Ratings compare **footballers with footballers**, one attribute at a time. 65 is the
middle professional and 99 is the best in the world game at that one thing. Other
sports show what lies beyond the scale; they do not set it. Technical, physical and
mental attributes are rated separately.

| Rating | Professionals this good or better | Technical | Physical | Mental |
|---|---|---|---|---|
| 99 | the best one or two alive | best in the world at it | fastest, strongest... in football | best reader of the game at it |
| 95 | about 1 in 1000 | world-class specialist | exceptional even among internationals | exceptional |
| 90 | 1 in 50 | elite | elite footballer | elite |
| 85 | 1 in 20 | a clear strength in a top league | clearly quicker, stronger... than team-mates | clear strength in a top league |
| 80 | 1 in 7 | good for a top league | very good professional | very good |
| 75 | 1 in 4 | usual starter in a top league, in his role's skills | good professional | usual starter in a top league |
| 70 | 1 in 3 | usual second-tier starter | above the middle professional | usual second-tier starter |
| 65 | half | average professional | average professional | average professional |
| 60 | 3 in 4 | usual fourth-tier starter | slower or weaker professional | usual fourth-tier starter |
| 50 | nearly all | strong semi-professional | active student, recreational player | competent |
| 40 | | average semi-professional | occasional player | developing |
| 30 | | competitive amateur | average healthy adult | basic understanding |
| 20 | | recreational player | below-average adult | limited |
| 10 | | beginner | very low | minimal |
| 1 | | minimum technique | least the model handles | least the model handles |

The shares are a judgement: from 65 up they sit close to how EA FC spreads its ratings (see
"Football Manager and EA FC"), below 65 they follow measured sprint and jump percentiles.
A real professional can sit far below 50 in an attribute his role does not need: a centre-back's finishing, or a slow playmaker's pace.

Where an attribute has its own scale below, use that. A measured capability beats
competitive level, and no attribute is implied by another: a weightlifter may be 99
strength and 20 dribbling.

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

Adult men. **Bold** = measured in footballers or the group named below; the rating
given to that group is still a judgement. Everything else is provisional, either
between measured points or worked out from a group's mean and spread using the shares
in the first table: never use a plain number as a benchmark's expected value.

| Rating | Top speed, best 10 m average, m/s | Top speed, tracked peak, m/s | 20 m from first movement, s | 5 m / 10 m through gates, s | Leg force N/kg | Horizontal push N/kg | Jump cm (take-off m/s) | VO2max ml/kg/min | Yo-Yo IR1 m | Ball speed m/s |
|---|---|---|---|---|---|---|---|---|---|---|
| 99 | 10.2 | **10.5** | 3.15 | 0.93 / 1.57 | 46.5 | 15.7 | 58 (3.4) | 76 | 3500 | **36** |
| 95 | 9.9 | 10.3 | 3.19 | 0.95 / 1.60 | 45 | 15 | 55 (3.3) | 74 | 3250 | **35** |
| 90 | 9.6 | 10.0 | 3.25 | 0.97 / 1.63 | 42 | 13.4 | 50 (3.1) | 70 | 2950 | 33.5 |
| 85 | **9.4** | 9.8 | 3.27 | 0.98 / 1.65 | 40.7 | 12.7 | **47** (3.0) | 68 | 2750 | 32.5 |
| 80 | 9.2 | 9.6 | 3.31 | 1.00 / 1.68 | 38.8 | 11.8 | 44 (2.9) | 66 | 2550 | 31.5 |
| 75 | **9.1** | 9.4 | 3.35 | 1.01 / 1.71 | 37.7 | 11.2 | **42** (2.9) | 65 | 2400 | 30.5 |
| 70 | 8.95 | 9.3 | **3.38** | 1.02 / 1.73 | **36.7** | 10.7 | 40 (2.8) | 63.5 | **2300** | **30** |
| 65 | **8.8** | **9.15** | **3.42** | **1.03 / 1.75** | **35.5** | **10.1** | **39** (2.8) | **62** | **2130** | 29 |
| 60 | 8.5 | 8.8 | **3.50** | 1.05 / 1.79 | **33.1** | 8.8 | **36** (2.6) | 58 | **1890** | 28 |
| 50 | 7.9 | 8.2 | **3.67** | **1.09 / 1.87** | **28.3** | **6.2** | **33** (2.6) | 53 | **1340** | 26 |
| 40 | 7.4 | 7.7 | 3.85 | 1.13 / 1.96 | 26 | 5.6 | 30 (2.4) | 50 | 1050 | 24 |
| 30 | 6.8 | 7.1 | 4.1 | 1.19 / 2.07 | 24 | 5.0 | 28 (2.3) | **47** | 800 | 21 |
| 20 | 6.2 | 6.4 | 4.4 | 1.27 / 2.2 | 21 | 4.2 | 23 (2.1) | 41 | 600 | 18 |
| 10 | 5.5 | 5.7 | 4.9 | 1.4 / 2.45 | 18 | 3.4 | 17 (1.8) | **35** | 350 | 15 |
| 1 | 4.8 | 5.0 | 5.5 | 1.6 / 2.8 | 14 | 2.5 | 10 (1.4) | 25 | 100 | 12 |

Beyond the football scale, for reference only: Bolt's peak 12.32 m/s [1];
championship 100 m sprinters 11.39 ± .33 [2]; trained sprinters 3.14 s over 20 m and
40.9 N/kg, about 99 and 85 here [3]; weightlifters 47.5 N/kg, just past 99 [3];
without arms, elite volleyball players jump no higher than footballers, 37.9 cm [8].

The 20 m and the 5 m / 10 m columns start their clocks differently and must not be mixed.

- **Sprint speed.** Two definitions that must not be mixed. *10 m average*: Norwegian
  professionals over 30–40 m (n 628), 10th, 25th, 50th, 75th, 90th, 95th and 99th
  percentiles 8.36, 8.55, 8.81, 9.10, 9.30, 9.43, 9.71 [39]. The national team averages
  8.9 [4]. *Tracked peak*: 20 Portuguese top-division players 9.1 ± .4 in matches [40];
  195 Serie A players 9.2 ± .4 in a timed 30 m test, centre-backs 9.0 and full-backs 9.4
  [41]. The top end is football's own: the fastest Premier League player since 2020/21 ran
  10.38 (21st fastest 10.18) [42], the Bundesliga record is 10.32 [43] and the fastest found
  in Champions League tracking is 10.53 [44]. One tracked peak can be a measuring error, so
  99 is good to about ± .2.
- **Acceleration.** The 20 m times are of the same groups (SD .08–.18) [3]. 5 m and
  10 m at 65 are B1 and B2; 5 m at 50 is sports students, 1.09 ± .08 (Altmann
  2015, 0.3 m start); recreationally trained men agree, 1.10 ± .07 and 1.87 ± .11 at
  10 m [31]. National sprinters lead national footballers by 0.11 s at
  10 m [4]. State the start distance and timing in every benchmark: it moves the
  5 m time by 0.1 s.
  **Do not add timing-gate times to the first-movement column.** A start pad under the
  front foot starts the clock late: over 40 m it gave times 0.52 s faster than a hand
  release from a three-point stance and 0.69 s faster than blocks with reaction [51].
  So Haugen's footballer percentiles (pad start; 20 m 2.76 median, 2.58 at the 99th)
  give only *differences*.
  **Is 3.15 s at 99 too slow? Possibly, by up to about 0.15 s; unresolved.**
  Footballers' percentile spread puts 99 at 3.09–3.15 (median 3.42 less .27 to .33;
  their 1-in-100 player comes to 3.24, matching 3.25 at 90). The force and speed of
  elite players, extrapolated 2.5 to 3 spreads with 10.5 m/s top speed, give about
  3.0 [3]. 3.15 is kept, as the slow end of 3.0–3.15; settling it needs first-movement
  times of very fast professionals.
- **Strength** has five parts; name the one a test needs:
  1. *Relative strength*: leg force per kg from loaded jumps (students 28.3,
     semi-professionals 33.1, professionals 35.5, internationals 36.7, sprinters
     40.9, weightlifters 47.5 ± 2.6) [3]. Professionals spread ± 3.2 (n 18), which
     sets 75 and up. The same weightlifters'
     sprint is a student's (3.63 s), so strength does not imply pace.
  2. *Pushing force*: a fixed push from a sprint-start crouch, professional youth
     footballers 10.1 ± 1.6, active students 6.2 ± .9 N/kg [5]. Rugby players
     alone on a scrum machine average 1000–2000 N, very roughly 10–20 N/kg [6];
     that is a lower, stronger posture, so it does not set 99, which comes from the
     youth players' spread.
     **The shape from 50 to 65 is not established.** The step is 63% (6.2 to 10.1),
     65 to 90 only 33%, because the first joins two groups and the second is one group's
     spread. It rests on one study of 16 against 16 [5] (the same data as Dello Iacono
     2022), whose sprint times contain an impossible error, and students are new to
     holding a sprint crouch. Other measures separate the same kinds of people far less:
     leg force +25% (28.3 to 35.5), sprint horizontal force +3 to 12% [3]. No second
     study of this test was found. Keep the two measured values, but do not reshape the
     game's curve to the kink on this evidence.
  3. *Absolute force* = relative × body mass.
     Trained regional amateurs matched to second-division professionals in size and
     training squat 8% less per kg (1.93 against 2.09, 72 each) [35], like the 7%
     from 60 to 65 here. The bigger push gap is against students, not amateurs.
  4. *Leverage*: a hand push standing is far weaker (B4: 233 N, 3.2 N/kg).
  5. *Resistance* to being moved: mass, stance and grip decide it as much as force.

  So a 60 kg player at 10.1 N/kg pushes 606 N and loses to an 85 kg player at
  8.8 N/kg, 748 N, who has the lower rating.
- **Jumping.** The column is a standing countermovement jump with **hands on the hips**,
  height of the body's centre from a force platform, best trial. Norwegian professionals
  (n 411): 10th, 25th, 50th, 75th, 90th, 95th and 99th percentile 33.3, 35.7, 38.7, 42.0,
  45.2, 47.0, 52.1 cm [39]. The same laboratory's procedure had knees bent to about 90°
  and hands on hips [30, 48]. 50 and 60 are now the 10th and 25th percentile; an earlier version used
  active students (36.9 ± 3.1 [5]) for 50, which put students above a tenth of
  professionals. Professional keepers 46 (Belgium) and 49 (Croatia) [7], about 84 to 89.
  Squat jumps rise 29, 33, 35, 38 cm from student to international [3].

  Three different jumps; never compare one with another:

  | Rating | 50 | 65 | 85 | 99 | Status |
  |---|---|---|---|---|---|
  | Standing, hands on hips | **33** | **39** | **47** | 58 | the column above |
  | Standing, arms swinging | 40 | 46 | 54 | 65 | estimate: +6.7 cm, measured as group means |
  | Running, arms swinging | 47 | 53 | 61 | 72 | estimate: a further +7 cm, one study |

  - Arms: eight samples of senior professionals in one review [49] report both jumps,
    free-arm 5.9–7.5 cm higher (mean 6.7). Volleyball players, who train it, gain 14 [8].
  - Running: ten male professionals [50] jumped 41 ± 7 cm standing with arms and 48 ± 7
    after a run-up, off the dominant leg, heading at a hung ball; centre-of-mass height
    from take-off speed on force plates. Their run-up length is not a football sprint.
  - Whether the increments are the same at every rating is unknown.
  - Jump height does not separate professional levels: Norway's national team 39.4,
    first division 39.0, second 38.8; third to fifth 36.7 (SD 4–5) [30]. Nor did it
    separate the professionals and amateurs of [35] (45.9 and 44.5). Broadcast figures
    such as Ronaldo's 2.93 m are the height of the head, not of the jump.
- **Stamina.** VO2max of 62–64 is typical of professionals and does **not** separate
  their levels (n 1545) [9]; prefer Yo-Yo distance. Samples disagree: 195 Serie A
  players average only 55–58 ± 4 by role [41]. 75 and up add a spread of about 4 to 62.
  Yo-Yo pooled over 248 studies, men: internationals 2302 ± 509,
  professionals 2126 ± 456, national level 1891 ± 466, amateur footballers 1743 ±
  529 (about 57), recreational 1339 ± 534, inactive 706 ± 584 (about 25) [29]. The
  spread inside a level is wider than the step between levels, so one player may sit
  15 points either side. 30 is the median and 10 the third percentile of men aged
  25 (47.4 and 35.4, cycling, which reads lower than running) [11].
  **VO2max 25 at rating 1** is the floor of the scale, about an inactive adult, like
  4.8 m/s top speed and a 10 cm jump beside it. No footballer is near it: give a
  professional 55 or more, and use 30 and below only for non-players.
- **Shot power.** Maximal instep, still ball: under-19 club players 30.2 ± 2.1 [12],
  seven players 28.6–34.5 [13], under-20s 27.4 ± 4.5 [14]; reviews span 18–35 [15].
  The hardest Bundesliga goals each season are tracked at 35–36 (125–130 km/h) [43];
  claims of 180–210 km/h come from old broadcasts and are not used.
  Aiming costs about 15% [13]. Students
  with no real football experience reach only 17.2 ± 2.9, college players 24.5 ± 3.3
  in the same laboratory [34]. That gap is `technique`, not leg power: do not rate
  shot_power low because a beginner's shot is slow. The column assumes a clean strike.
  **Power and technique.** `shot_power` is the ball speed of the player's own clean
  strike; `technique` is how often and how accurately they manage it. Set and test
  power from clean strikes of practised players (best of several). In the code
  (`ball/strikes.py`) technique only widens the scatter around that speed, the mean
  does not move (28.1 m/s at power 65 for technique 10, 50 and 90), so nothing is
  counted twice. Two faults for later: the scatter is symmetrical, so a poor striker
  sometimes hits well above their own power (SD 14% at technique 10); and
  `striking_speed` (15 + 20 × power/99) gives 28.1 and 35 at 65 and 99 where the table
  has 29 and 36.
- **Agility: two anchors, no full scale.** Use the 505 (one 180° turn, timed over
  5 m in and 5 m out) and always report the *deficit*, 505 less the 10 m sprint: it
  takes straight speed out. 50 = recreationally trained men, 2.54 ± .19 s, deficit .67
  ± .19 [31]. 65 = senior professionals, 2.31 ± .15 s (one study, seen only in a
  review [38]). Male footballers of unstated level: 2.37 ± .11, deficit .44 ± .09
  [32]. German juniors: top league 2.20 ± .09, lowest league 2.60 ± .14 [33]; their
  10 m times differ by .07 s and the turns by .40, so turning separates players far
  better than sprinting. Provisional top end: about 2.10 s at 90 and 2.0 at 99, two and
  three spreads of one level. The run-up (5 to 15 m) changes the time; match it.
  Engine at 65, 15 m run-up: 2.93-3.00 s over four stride phases, deficit 1.07-1.14; too slow.
  Stopping: Lin 4.87 ± .70 (B3); university players 4.39 ± .63 from 7.2 m/s, academy
  4.33 ± .41 from 8.1 m/s (PMC12913331). Quick accelerators lose *more* time turning
  (Loturco 2019), so never infer agility from pace.
- **Balance: anchors by age, none by training.** Largest forward lean recovered in one
  step: young men 32.2 ± 3.0°, older men 23.5 ± 2.6° [16], repeated at 32.5 and 23.9;
  young women 30.7°, older women 16.2° [17]. Over all directions the middle-aged
  reach .77 and older adults .52 of the young [37]. Untrained young adults are 30; in the
  engine 1 recovers .73 of their lean and 99 1.35 ("Collisions between players"). No
  study of athletes was found, so everything above 30 is an estimate. National players
  sway less than regional ones (Paillard 2006); reach tests do not rise steadily
  with level (Butler 2012, González-Fernández 2022), so do not use them.
- **Height** is metres and is matched to the population, never rated.

### Goalkeeping scales

| Rating | 99 | 95 | 90 | 85 | 80 | 75 | 70 | 65 | 60 | 50 | 40 | 30 | 20 | 10 | 1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Signal to start of the dive, ms | 165 | 170 | 180 | 188 | 195 | 201 | 206 | **211** | 215 | 223 | 232 | 245 | 270 | 300 | 350 |

- **Reflexes.** Ten keepers began the dive 211 ± 25 ms after one of four lights
  came on, by force plate [28]. The paper calls them elite, but two played in the Dutch top
  division, six in the second and two in the under-17 league, mean age 18: average
  professionals at best, so 65, not 90 as an earlier version had it. The rest is
  provisional: the top end counts most of their spread as real difference between keepers.
  Ordinary people press a button at a flash in 218 ± 20 ms [19], a smaller movement. A
  real shot is harder to read than a light. An earlier dive is anticipation, not reflexes.
  **Do not use** the 250–260 ms (senior) and 300–320 ms (youth) of [18]: that clock
  stops when the ball passes the keeper, so it is not a reaction time.
- **Diving.** One anchor: the same ten keepers, so 65 (B7, B8) [28]. Signal to ball 1.29 s
  (high) and 1.23 (low), of which the dive is 1.08 and 1.01. Whole-body speed, from the
  paper's momentum over the mean mass:

  | Dive | Sideways, m/s | Up, m/s | Rise of the body's centre |
  |---|---|---|---|
  | high ball (1.9 m) | 3.4 | 1.7 | .15 m |
  | low ball (.3 m) | 4.1 | .4 | under .01 m |

  **Do not use** the 2.7 sideways and 3.1 up of the abstract as a take-off speed. They are
  the far leg's *share* (its force less half of body weight, summed from the signal). The
  near leg's share is negative while that foot is stepping, so the peaks do not add up to the
  body's speed; and the paper itself finds more sideways than upward momentum at every moment.
  Under-19 first keepers reach a hung ball in 1.21–1.38 s, substitutes 1.24–1.44,
  under-14s 1.39–1.59 (Knoop, in PMC12551121). No measurement of a top keeper was found.
- **Handling**: share of shots held, spilled and parried at matched ball speed,
  distance and reach. **Keeper positioning**: distance from the best spot for the
  ball's position when the shot is struck. **Kicking**: distance, and miss from the
  target, reported separately. No measurement by level was found for these three.

### Technical criteria

Ratings keep the general technical column: the level a player shows in *that* skill, not
his club's. 95–99 needs a specialist, not a complete player: a full-back may cross at 95
and finish at 45. Judge each attribute by its own
measure, at a fixed distance, ball speed and pressure. Numbers are reference points
at the level tested, not a scale.

| Attribute | Measure | Known reference |
|---|---|---|
| finish | miss from the aimed spot inside the box, and ball speed | under-19s missed by 63 ± 28 cm on best full-power kicks, and were most accurate at 80–90% speed [12] |
| long_shots | the same against distance | none by level |
| passing | miss from the target and arrival speed | 16-pass test: better university players 43.6 ± 3.8 s, weaker 52.5 ± 7.4 [20] |
| long_passing | miss against distance | none by level |
| delivery | miss from the target zone, share reaching it | elite and sub-elite women, 25 m cross of a rolling ball, either foot: 4.9–6.5 m from the centre (SD 2.3–3.2) [36] |
| first_touch | ball speed or distance after contact, by arriving speed | unskilled leave 1.4 m/s of 3.5–5 m/s (Tahara 2013) |
| dribbling | time lost against the same run without the ball; touch distance by speed | cone test separates professionals from recreational players [21] |
| technique | success at stated hard actions (volley, curl, outside foot) | full-power instep at a small goal: experienced .37 ± .11 m from the centre at 20.6 m/s, novices .99 ± .26 at 13.2 (PMC12649761; distance not stated) |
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
FM and EA FC scores for them follow reputation (below), so they are weak evidence too.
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
aggression. Judge a behaviour against others in the same role. The shares in the first
table do not apply: 50 is the middle of the behaviour. In a sample of 42–50 FM27 players
the typical value was 12 of 20 (58 here) for most hidden attributes, 13 for
professionalism, 9 for dirtiness and 8 for injury proneness [46].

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

### Football Manager and EA FC

Both games are opinion, not measurement: club researchers score FM from 1 to 20, reviewers
score EA from 1 to 99. They show how football people spread ability between players, so they
inform the shares in the first table and nothing in bold. Individual attributes only; no
overall ratings. Figures are our own counts: EA from FIFA 23 (January 2023, the newest open
copy, 18,127 men) [45], FM from a public copy of the FM27 database (18,188 men with every
attribute filled in) [46]. Role skills count only players in that role.

Typical regular (median), by English division, tier 1 to 4:

| Attribute | EA FC | FM (of 20) |
|---|---|---|
| pace | 73, 70, 68, 68 | 14, 13, 12, 11.5 |
| strength | 73, 72, 70, 68 | 13, 12, 12, 10 |
| stamina | 74, 71, 71, 70 | 14, 13, 13, 13 |
| jumping | 73, 71, 71, 70 | 12, 12, 11, 9.5 |
| finishing (strikers) | 79, 71, 65, 62 | 14, 13, 13, 13 |
| passing (midfielders) | 79, 71, 66, 63 | 14, 13, 12, 12 |
| dribbling (wide players) | 82, 72, 66, 62 | 15, 13, 12, 12 |
| tackling (defenders) | 78, 69, 64, 60 | 14, 13, 12, 12 |
| composure | 76, 65, 61, 58 | 13, 12, 11, 11 |
| decisions | not rated | 13, 12, 11, 10 |
| goalkeeper reflexes | 81, 70, 66, 62 | not compared |

- **League says much about skill and little about the body.** From tier 1 to 4 EA drops 16–20
  points in role skills and 3–5 in physical ones. Research agrees for jumping and VO2max. So never
  set a physical rating from a player's league.
- **The top is rare, but reachable.** EA's 99th percentile is 90 for physical attributes and
  82–86 for most skills. Players at 95 or more: pace 9, strength 6, balance 5, finishing
  0. FM gives a 20 to between 0 and 5 players in most attributes. The best sit at 90–97 in
  EA, never 99; here the best footballer measured may be 99.
- **Converting.** Matching the two spreads, a rating here is about 5.2 × the FM value: 12 → 62, 14 → 73,
  16 → 83, 18 → 94, 20 → 99 (the cap). EA values carry over roughly as they are, less about 3 for
  physical attributes, whose middle is 68. Use this to suggest a rating, never to set an
  expected result. Stored hidden attributes keep their own formula, above.
- **Independence.** EA has 108 players with strength 88 or more and pace under 50. Pace barely
  relates to composure (.09) or strength (−.23), nor FM's to decisions (−.21). Pace and
  acceleration do go together (.86 EA, .60 FM). EA's composure follows the overall rating
  (.81): fame leaking into the score, not evidence that good players are calm.
- **How far to trust them.** Against tracking from ten Australian league matches, sprint speed
  correlates .38 with EA and .33 with FM, and stamina with almost nothing [47].

| Question | Research | EA FC | FM | Decision here |
|---|---|---|---|---|
| Is 99 pace a sprinter's? | fastest footballers 10.4–10.5 m/s, sprinters 11.4 | best 97 | best 19 | the fastest footballer |
| Do better leagues have fitter players? | jump and VO2max no; Yo-Yo and sprint slightly | slightly | clearly (strength 13 to 10) | follow research |
| Middle professional | the measured means | 67–69 physical, about 62–68 skills | 12 | 65 |
| Are strikers' levels far apart in finishing? | not measured | far (79 to 62) | close (14 to 13) | EA's spread, provisional |
| Is aggression an ability? | no | counted in the Physical score | separate, not better or worse | behaviour |
| Aggression and dirtiness | not measured | no dirtiness | related, .66 (48 players) | separate, may lean together |
| Mental skill numbers | none | follow reputation | wide spread | judgement, provisional |

What changed from the earlier scale: 99 in pace fell from Bolt's 12.3 to 10.5 m/s, and
the top of strength, push, jump and VO2max came down with it. The keepers of [28] moved from
90 to 65. The middle (50 to 70) barely moved, because it was already made of footballers.

### Sources

Read in the original: 1 Štuhec 2023 10.3390/bioengineering10111254; 2 Healy 2019 10.1016/j.jshs.2019.10.002; 3 Jiménez-Reyes 2018 10.7717/peerj.5937
(333 men, table 2); 4 Haugen 2019 10.1371/journal.pone.0215551; 5 PMC9331346 (its
20 m sprint times are impossible against its 10 m times, so none of its sprint
times are used); 8 Vaverka 2016 10.1515/hukin-2016-0009; 11 van der Steeg 2021
10.1007/s00421-021-04596-6; 16 Thelen 2000 10.1016/s1050-6411(99)00028-0; 18 Piechota 2023 10.3390/s23094483; 19 Woods 2015
10.3389/fnhum.2015.00131; 28 Ibrahim 2019 10.1080/02640414.2018.1499413; 31 Lockie
2019 10.3390/sports7020045; 32 Dos'Santos 2018 10.3390/sports6040174; 33 Keiner 2021
10.3390/sports9110149; 34 Shan 2012, Kinesiology 44:139–147; 35 Kaplan 2026
10.3390/app162211124; 36 Sommer 2018 10.3389/fnhum.2018.00311.
Reviews, read for their summaries: 6 Martin 2020 10.1186/s13102-020-00174-z;
7 White 2018 10.1007/s40279-018-0977-2; 15 Kellis 2007 PMC3786235; 23 Mann 2007
10.1123/jsep.29.4.457; 29 Schmitz 2018 10.3389/fphys.2018.00870 (figure 2); 38
Asimakidis 2025 10.1519/ssc.0000000000000894.
Tables read, text not: 30 Haugen 2013 10.1123/ijspp.8.2.148; 39 Haugen 2014
10.1123/ijspp.2013-0121 (table 1). 48 Haugen, doctoral thesis on sprint and jump testing of
footballers (core.ac.uk/download/pdf/225890385.pdf, excerpts). 49 Asimakidis 2024
10.1007/s40279-024-02071-8 (tables of countermovement and free-arm jumps). 50 PLoS One
10.1371/journal.pone.0336672 (2025, tables 10–11). Abstract only: 51 Haugen 2012
10.1519/JSC.0b013e318226030b.
Abstracts only (collisions, 29 December 2026): 52 Graham 2015 10.1016/j.exger.2015.04.006; 53 Wojcik 2001
10.1016/s0021-9290(00)00152-4; 54 Kadono 2013 10.1016/j.jbiomech.2012.08.046; 55 Karamanidis 2007
10.1007/s00421-006-0318-2; 56 Verniba 2014, J J Sport Med 1(1):003 (OpenAlex W2189356379); 57 Matrangola 2009
10.1249/mss.0b013e31819bd4bd; 58 Robinovitch 2002 10.1152/jn.2002.88.2.613; 59 Bhatt 2005
10.1016/j.gaitpost.2004.01.008; 60 Yang 2008 10.1016/j.jbiomech.2008.04.005; 61 Woodhouse 2022
10.1080/17461391.2022.2144765; 62 Hendricks 2014, J Sports Sci Med 13:557 (PMC4126292).
Read for the numbers used: 40 PMC11167479; 41 Physiological benchmarks in elite football, 2025,
Sports 13:181 (table 1).
League and tracking figures, not peer-reviewed: 42 premierleague.com, top speeds since
2020/21; 43 bundesliga.com and ligalive.net, top speeds and shot speeds; 44 CIES Football
Observatory, Champions League speeds.
Game data, opinion: 45 open-data-benchmarks/fifa-football-players-attributes-dataset on Hugging
Face (CC BY 4.0); 46 fm27database.wiki, December 2026, unofficial; 47 T. Aston, "The impossible
task of rating footballers", 2025, a blog.
Abstract only; read the paper before using it as a benchmark: 9 Tønnessen 2013
10.1123/ijspp.8.3.323; 12 Ižovská 2016
10.7752/jpes.2016.02070; 13 Andersen 2011 10.1111/j.1600-0838.2009.01024.x; 14
Palucci Vieira 2018 10.1080/02701367.2018.1439569; 17 Wojcik 1999 10.1093/gerona/54.1.m44; 20 Ali 2007
10.1080/02640410601150470; 21 Russell 2010 10.1080/02640414.2010.511247; 22 Hunter
2018 10.1016/j.jbiomech.2018.03.003; 24 Jordet 2008 10.1123/jsep.30.4.450; 25
Ekstrand 2009 10.1136/bjsm.2009.060582; 26 Hägglund 2006 10.1136/bjsm.2006.026609;
27 Bradley 2010 10.1519/jsc.0b013e3181aeb1b3; 37 Carbonneau 2014
10.1016/j.gaitpost.2013.08.013.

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

Ratings are benchmark inputs, not universal-test pass conditions. For attribute benchmarks use the attribute's own scale (general table only as a fallback); only bold measured anchors establish expected values. Anchors help choose ratings, not create a checklist of tests. Behaviour and hidden ratings describe tendencies rather than ability.

Never widen a tolerance just to pass. A test limit may only be raised with the user's approval, one at a time, with the reason recorded, when the miss is not visible, changes no outcome and does not accumulate.

Capabilities come from the game's own mapping (`match/players.py`), through
`tests/body_helpers.footballer`, never from a copy of it in a test.

### Real matches kept unseen (practice pitch)

Tune on the seven Bundesliga matches and on `learn`; check a finished step once on `reserved`. Write
the expected values and limits here before opening it, and the result after. The sets, the lock and how far to
trust them: [practice/README.md](../practice/README.md#the-real-matches). "Fitted on four, checked on the other three"
of the Bundesliga seven is still worth doing, but those three have been looked at in every step, so
they are not unseen.

In the A-League matches about a third of outfield positions are estimated, not tracked. The two are not equal
evidence: a limit may rest on them only for what happens within about 20 m of the ball, or on men really tracked.

### Player match ratings on real football

**Research benchmarks**, written on 29 December 2026 **before** any match of the unseen set was opened. Run by
`benchmarks/benchmark_playerank.py`; what each measure means, and the research behind it:
[PLAYER_RATING_VALIDATION.md](PLAYER_RATING_VALIDATION.md). No player ratings are involved: these judge a formula on real men.

- **Tuned on:** Wyscout 2017/18, five leagues, 1,826 matches. V7c was trained on it, so it is not a fair test of V7c either.
- **Unseen:** StatsBomb open data 2015/16, England, Spain, Italy and France, 1,517 matches: another season and
  another data company. Only its list of matches had been looked at. The encoding was set on the 64 matches of World Cup 2018, which both companies cover.
- **Population:** a man's season for one club, ten or more matches of at least 60 minutes, four or more of them in each half of the season's split, set against others of his role and league.
- **Intervals:** 95%, players redrawn 300 times. "Outfield" averages defenders, midfielders and forwards. Every limit is
  **provisional**: no paper gives a pass mark. They come from the tuning season, whose figures are in brackets, except R4's, which is a guess.

| id | Question | Expected on the unseen season | Accept |
|---|---|---|---|
| R1 | Does the candidate know a man's own quality better than V8? (`value_own`, outfield) | +.03 to +.08 (+.04 to +.08) | interval above 0, and no single role's interval wholly below 0 |
| R2 | Does it lose anything for it? (`repeats`, `growth`, `effect`, outfield) | no loss (+.01 to +.05, .00 to +.05, +.01 to +.04) | no interval wholly below 0 |
| R3 | Is it about quality, not style or club? (`value_own_not_style`, outfield) | about .2 (+.17 to +.26) | interval above 0 |
| R4 | Does the rating go with a man to a new club, two seasons on? (outfield) | above .2; not tried before | r of .2 or more |
| R5 | Is a keeper judged on keeping, not on how busy he is? (`style`, `effect`) | style share under .2 (.01, V8 .63); effect above V8 | both |
| R6 | May we say that a system knows good keepers? | no: none does on the tuning season | `value_own` .2 or more **and** `repeats` .3 or more |

If R1 or R2 fails, V8 stays as it is. Passing them allows the candidate to be proposed, not used: replacing the live rating needs the user's yes.

Results, 29 December 2026, first and only run on the unseen season:

| id | Result | Verdict |
|---|---|---|
| R1 | +.03 to +.07; defenders .00 to +.05, midfielders +.01 to +.07, forwards +.05 to +.14 | passes |
| R2 | `repeats` +.01 to +.04, `growth` .00 to +.04, `effect` −.01 to +.02 | passes |
| R3 | +.15 to +.26 | passes |
| R4 | .59 on 206 men | passes, but proves less than hoped: V7c, mostly style, gets .67 |
| R5 | style share .01; `effect` .15 to V8's −.15 (difference +.08 to +.53) | passes |
| R6 | Candidate .14 and .28, V8 .16 and .27, V7c −.01 and .58: no. Legacy .22 and .33 clears both limits | **legacy passes as the rule was written, so the prediction was wrong.** We still don't claim it knows good keepers: it had .12 and .30 on the tuning season, and its `value_own` interval here (−.01 to .43) reaches zero |

The limits were not touched. The candidate is now the opt-in model V8.1, same weights. This season is used up: any later model needs matches nobody has tuned on.

## Which way to miss

For a capability, aim at the central value. Small, credible deviations are
allowed on both sides, with slightly more leeway for beating human performance
than for falling short of it. Elite players may modestly exceed recorded human
performance without a separate source for each small deviation; exaggerated or
physically implausible performance is never acceptable. Do not chase an exact
match or artificially cap an emergent outcome. "Better" depends on the quantity:
a shorter sprint time is better, a higher joint load or an impossible speed is
not. This guides the tolerance fixed before running; it does not widen one after.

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
| B7 | Ibrahim 2019, J Sports Sci 10.1080/02640414.2018.1499413 (read in the original): ten male keepers, 18.4 ± 2.6 y, two in the Dutch top division, six in the second, two under-17; as fast as possible from a light to a hung ball, 1.9 m high and .7 m inside the post | all 65 (82.6 kg, 1.86 m) | whole body at take-off, step included: 3.41 m/s sideways, 1.73 up (peak momentum 281.5 and 143 kg·m/s, left and right averaged) | 3.2–4.2 sideways, 1.3–2.2 up | sideways: short side the error of the mean (.25), fast side one SD (.79). Up: one SD (.46) either way, since higher is not better |
| B8 | as B7, low ball, .3 m high (total time 1.23 s) | as B7 | 4.07 m/s sideways, .36 up (peak momentum 336.5 and 29.5 kg·m/s) | 3.9–4.6 sideways, 0–.5 up | as B7; up can hardly be below zero |

Conditions not matched: gate crossings are read at the body's centre, not the
beam; surfaces are the model's dry turf; Lin's deceleration is measured from the
last moment within 1% of approach speed to under 0.7 m/s.

B4's condition was corrected on 2026-12-23, before running it: the study's handle was
fixed, and the test had pushed a free player. It now pushes one held where it stands;
rating and range are as before. Result: 303 N, over the range (inside the men's own
145-357 N), so the test fails. The code before this work gives 319 N under the same
condition: its earlier pass, 275 N, came of stopping the clock at 1.2 s as the push still
rose. Over 2.4 s a rating of 30 averages more than one of 95: how far back its foot
stands sets the push, not its strength.

B7 was corrected later the same day; before that it compared the far leg's share with a
rating of 90.

**How the B7 and B8 ranges are made**, from the paper alone: each speed's between-keeper SD
is the two sides' SDs of peak momentum, pooled, over the mean mass (82.6 kg). Sideways is
a capability, so it takes the rule of B1 (short side the standard error, SD/√10; fast
side one SD). Upward speed is a choice of path, not a capability: one SD each way. High
ball: 3.41 SD .79 and 1.73 SD .46. Low ball: 4.07 SD .50 and .36 SD .16. These SDs include
differences of body mass (± 9.1 kg) and only two dives a side, so they are rough.
**Neither benchmark is blind**: the game's numbers had been seen before these ranges were
written. The upward misses do not depend on the choice (2.59 and 2.02 lie more than 1.8
and 10 SD from the mean). Not matched: the game's ball flies in to arrive at the same
place and time, where the study's hung still; goal width is taken as 7.32 m, the paper
gives only the distance from the post; body mass does not enter the dive.

### Collisions between players

Written on 29 December 2026, before the runs it judges (only a trial of 4 seeds a cell on the unchanged code had been
seen, and an earlier sweep of head-on runs). Tool: `tools/checks/collisions.py`. No study was found that counts how
often footballers fall when they run into each other, so **no fall rate below is a measured benchmark**: each is an
expectation about football, marked estimate. What is measured is how people regain balance, and how much body and
strength decide a collision in rugby.

**Evidence** (abstracts only, except [16]; numbers as the abstracts give them)

| What | Found | Who | Used for |
|---|---|---|---|
| Spread of recoverable lean | 32.2 ± 3.0°, so 9% between young men; older men 23.5° (.73 of the young) | untrained, laboratory [16] | how wide the balance scale may be |
| Strength and recovering | leg strength explains 8–19% of the furthest lean recovered; step length, hip push and an upright trunk together 69% | 117 older adults [52] | balance counts for more than strength |
| | joint strength did not predict it well | young and older, single step [53] | same |
| | ageing's loss of strength matters after a backward loss of balance only for very short or long steps | simulation [54] | same |
| Training | runners recover in one step more often than the inactive, with no stronger legs | 19 young, 30 older [55] | training moves balance, not only strength |
| | varsity ice hockey players let their centre of mass go 27% less far (1.03 against 1.41) than untrained men | 10 and 10, minor journal [56] | athletes above 1, by how much is not measured |
| Weight and strength, feet in place | 1° more lean takes 8.6% less weight or 15.3% more strength | 9 obese men, model [57] | both count, modestly |
| Bracing beforehand | ankles already pressing raise the lean recovered by 11 ± 14% | 23 young adults [58] | being ready helps, and little |
| Leaning and moving into it | a centre of mass further forward or faster is more stable against going over backwards | 47 young adults slipped while walking [59]; model and 927 slips of 99 [60] | a runner leaning into a knock is harder to knock back |
| Who wins a rugby collision | body and strength explain 21% (forwards) and 23% (backs) of it | 51 international women [61] | ratings should decide a part, not all |
| | mass, speed and momentum alone do not predict it well | 60 tackles [62] | no guaranteed winner |

**The balance scale** follows from this. 30 (untrained young adults) stays 1. At 1 it is .73, the older men's share:
young men's own spread puts their weakest 3% at .82. At 99 it is 1.35, an **estimate**: nearly four of the young men's
spreads, as far above them as the best jumpers and pushers are on their scales. A wider scale (.55 to 1.65 was tried
as a probe) has no support.

K11 and K12 were added after the run on the unchanged code and before any candidate's results had been read. There the
ratings explained .00 and the body .20.

**Expected** (24 stride phases a cell; ratings are strength/balance; speeds at impact, each player)

| id | Kind | What | Expected | Accept |
|---|---|---|---|---|
| K1 | software | equal players: neither side favoured | falls of a and b alike | within 10 points over all head-on cells |
| K2 | software | a better rating never harms its owner | 99/99 falls no more than 78/78 against the same player | not over 5 points more, over all ways and speeds |
| K3 | software | ratings are not passed on: the other player's falls hardly change | 78/78 against 99/99 as against 78/78 | within 15 points |
| K4 | estimate | the better player comes off better | 99/99 against 32/17: the weaker falls more in head-on, 45° and crossing runs | at least 20 points more over all speeds |
| K5 | estimate | nothing is guaranteed | the same pair | the better still falls sometimes; the weaker still stays up sometimes |
| K6 | estimate | faster is worse | falls rise from 7 to 22 km/h starts | each step at most 10 points back |
| K7 | estimate | two good players bumping at a jog (up to about 13 km/h) stay up; at a sprint most meetings floor someone | 78/78 head-on | up to 10% falls at the slowest; someone down in at least half at the fastest |
| K8 | [61] | who comes off better, in a league's spread of players | body and strength and balance explain a part | .05–.35 of the variance |
| K9 | estimate | heavier and equal in the rest: falls less | 90 against 64 kg | the lighter at least 10 points more |
| K10 | universal | leaning helps only against a push it leans into | the limit for a push from behind or the side is the same | exact |
| K11 | requirement | ability leads, body shapes it (the owner's rule, 29 December 2026: attributes are the primary driver; height, weight and proportions must not consistently overpower them) | in the league's spread, strength and balance together against weight and height together | the ratings' share of the variance at least the body's |
| K12 | requirement | the same, one thing changed at a time | against the same 78/78, 76 kg, 1.80 m player: how many points of falls 99/99 instead of 32/17 saves, against what 90 kg instead of 64, and 1.93 m instead of 1.68, save | the ratings save more than either |

**Results** (29 December 2026; 24 seeds a cell from 1000, not looked at while choosing; before → after)

What changed: the wider balance scale, and a runner with both feet in the air is credited for leaning into a push, as a
standing one already was. Each was run alone and then together. Points of own falls saved by 99/99 instead of 32/17, by
90 kg instead of 64 and by 1.93 m instead of 1.68: before 17, 19, 8; scale only 26, 19, 7; lean only 21, 24, 11; both 30,
21, 16 (seeds from 0).

| id | Result | |
|---|---|---|
| K1 | a and b within 5 points | met |
| K2 | 99/99 falls 3 points less than 78/78 | met |
| K3 | the other's falls change by 1 point | met |
| K4 | 17 → 20 points | just met |
| K5 | both ways, except that at a sprint both always fall | met |
| K6, K7 | 78/78 head-on by start speed 7, 10, 13, 17, 22 km/h: 4, 29, 67, 92, 96% → 4, 29, 25, 67, 100% | met |
| K8 | .23 → .26 | met |
| K9 | 12 → 15 points | met |
| K10 | exact (`test_contacts`) | met |
| K11 | ratings .19 → .20, body .22 → .25 | **not met** |
| K12 | ratings save 24 → 33, weight 12 → 19, height 3 → 10 | met |

- **K8 and K11 were run again** after review: splitting a run into parts drew other pairs for the same seed. The first draw gave
  ratings .18 → .23, body .25 → .30: the same verdict.
- **K11's population was changed before the final run.** The first was a guess (ratings 70 ± 10, 76 ± 7 kg, 1.81 ± .07 m).
  It is now the game's own 404 players: strength 70 ± 18, balance 73 ± 14, 48–140 kg, 1.55–2.15 m. In them strength goes
  with weight (.75), so the two shares overlap, and the weights reach far beyond real squads. With one thing changed at a
  time (K12) ratings lead. Not tuned further: the scale is as wide as the evidence allows.
- **Between good players ratings decide little.** Against the same 78/78, 360 meetings each: 78/78 falls 33%, 99/99 30%,
  strength alone 99 35%, balance alone 99 26%, 32/17 71% (its opponent 45%). Strength alone does nothing that can be told
  from chance here; [52] gives it 8–19% of recovery.
- **The same player opposite a better one can go down more**, about half a second later: nearly always by tripping over
  the one already lying there. His own rating is untouched.
- **One run proves nothing.** The scene `headon_both6` is dead in line, both in mirrored strides: 3 of 10 stride positions
  floor someone there, 8 to 10 of 10 from nearly any other distance. The first tables also mixed in running style, which
  the game picks by build and ratings, and the starting stride, which goes by the player's name; both are held fixed now.
- **Tried and left out:** counting a push only once it has turned the runner back. Head-on sprints then floored nobody
  (K6, K7).

**Contests** (`-only contests`, 16 seeds a cell; an observation, no expectation had been written). Side by side at 6 to
24 km/h hardly anyone falls; run into from behind, 32/17 falls 33% and 78/78 7%. A shielder side-on, low and with an arm
out, met by a defender starting at 6, 12, 18 and 24 km/h (about 9, 14, 19 and 25 as they meet): 78/78 falls 0, 94, 100,
94% (before 6, 94, 100, 94%), 32/17 44% at the slowest. So good players hold up at a jog, and nearly every shielder goes
down from about 14 km/h, whatever his ratings: whether that is too many is not known. How far he is driven back does not
follow his ratings (226, 206 and 171 cm for 99, 78 and 32/17, who falls sooner). This goes with the open failure
`test_the_stronger_player_wins_a_sustained_push`.

**Overlap in contests** is above the guideline, before and after alike: arms 5–7 cm in for up to 2 s, trunks 4–7 cm for .2 to
.55 s. Arms are dealt with [below](#arms-sinking-into-bodies). It follows from `LIMB_STIFFNESS` (2,000 N/m: 100 N presses 5 cm) and `FLESH` (each chest gives 3.5 cm). Not changed
here: every contact in the engine rests on them.

### Strength in shielding

Limits written on 29 December 2026 before any change to the engine, after measuring it as it was (`33381b3`).
Tool: `tools/checks/shielding.py` (64 starts a cell; only one strength changed at a time).

**The fault.** Strength 50, 78 and 99 are driven back the same: 83, 86, 87 cm at a walk, 95, 91, 92 at 5 km/h. A 78 could
push back with 9 m/s² and a 99 with 11, but from where their feet stand only 3.3 can come. The feet are set for the push
a player is already giving, and that is no more than his feet allow, so his strength never gets in.

**Evidence.** Pushing as hard as they can, people want about 70% of their height from front to back for their feet
([Lee 2018](https://doi.org/10.3233/wor-172671), 23 young adults, abstract). Of 25 rugby forwards those lower and with a wider stance pushed harder
(stance width r .54, pelvis height −.56 to −.59; [Green 2017](https://doi.org/10.1080/24748668.2017.1309094), abstract).
Body and strength explain about a fifth of who wins a rugby collision [61]. No study was found of how far a footballer is
driven back while shielding, so every number below is an **expectation**, not a benchmark.

| # | What | Limit |
|---|---|---|
| S1 | shielder 99 against 78, same opponent, at 2 and 5 km/h | driven back at least 10% less, and by more than two standard errors |
| S2 | shielder 50 against 78, same | at least 5% more, by more than two standard errors |
| S3 | no guaranteed winner | in at least 10% of the same starts the 99 gives more ground than the 78 |
| S4 | even players (78, 78) | driven back no further than before, and no less than 60% of it |
| S5 | falls at 2, 5 and 9 km/h | no cell over 5 points up; the weaker still fall more |
| S6 | face to face, 48 starts | 99 v 20 at least 10 cm (as the test asks), 99 v 75 more than two standard errors; 90 v 65 kg still ahead |
| S7 | falls in running collisions, by rating (`collisions.py`) | within 5 points |
| S8 | tests | none newly fails, no limit changed |
| S9 | time a tick | at most 10% more |
| S10 | the look, drawn from the side and the broadcast camera | a set, wide stance; no foot sliding, jumping or legs beyond their reach |

**State, 29 December 2026: the wrong order is fixed and merged, approved by the user with the limits it leaves (below).**
The causes, as found before the fix:

The limits above were written for a shielder met .15 s after the start, with a foot still in the air. Given time to set himself
(`-set`: the other starts 1.6-2.2 m off) it is worse: **more strength loses ground**. At 5 km/h a 50 gives 46 cm, a 78 67, a 99
72; at 9 km/h 106, 128, 136 (32 starts; again over 48: 46, 67, 71 and 110, 128, 134).

1. **Why it is the wrong way round.** `brace` drives a player back under his trunk when the push is more than his feet can answer.
   He feels a push up to his own strength, so a strong man counts as overpowered sooner, and he goes back with what strength he
   has left, so he goes back faster. With strength taken out of the whole engine, 50, 78 and 99 give the same to the centimetre; let
   into only one of these two places, it brings the wrong order back (13 and 8 cm at 5 km/h). Alone in the arms, legs or answer it does not.
2. **Why 50 to 99 hardly differ.** His feet, on average one of them down, can hold about 3.3 m/s² from where they stand; a 50 has 7,
   a 99 11 to give. Where a foot stands decides, as in B4.

| Tried | Result |
|---|---|
| Feet set further out, for .3, .5 or .7 of what he could give | nothing changes: he has passed over the foot before the other lands |
| No going back at all | the wrong order goes, but 78s fall in 47% instead of 9 (5 km/h): it is needed |
| Going back only as far as his balance is in danger | still the wrong way round, more falls |
| Both places limited by the turf's grip, the same for all (two lines) | the wrong order goes: 63, 63, 63 cm; a 20 now clearly loses ground (125 cm; face to face 99 v 20 gains 79 cm, before 40). **Not taken**: weak players fall less in running collisions (50 to 39%, S7), trunks sink 8.4 cm (limit 7.5) and a thigh 7.2 (limit 7), and a 99 is still no better than a 50 (S1, S2) |

`test_the_stronger_player_wins_a_sustained_push` looks at three distances. Over 24 of them and both ends the 99 already gains
.40 ± .05 m on the 20, against the .1 it asks; at those three he happens not to. The starting strides alone sway an even contest by up to .8 m.

**The fix** (`Player::yielding`, native/movement/player.hpp): a player feels a shove, and steps back under one, with his own
strength up to that of a 50, no more. Below that he is as before. **The 50 is an estimate**, chosen among the versions below: no study
found says from what strength a man stops giving ground sooner for being stronger. Measure it again if stance or footwork changes.

| Set shielder against a 78, 192 starts | Strength 20 | 50 | 78 | 99 |
|---|---|---|---|---|
| ground lost at 2 km/h, cm, before → after | 99 → 102 | 70 → 79 | 86 → 79 | 87 → 75 |
| 5 km/h | 91 → 93 | 52 → 56 | 70 → 54 | 73 → 56 |
| 9 km/h | 117 → 117 | 112 → 114 | 130 → 120 | 134 → 124 |
| falls, 2 km/h, % | 70 → 74 | 24 → 30 | 19 → 22 | 15 → 14 |
| 5 km/h | 67 → 67 | 16 → 17 | 18 → 14 | 16 → 9 |
| 9 km/h | 96 → 93 | 55 → 60 | 50 → 52 | 43 → 43 |

- At 9 km/h a small wrong order is left: a 50 loses 6 ± 1 cm less than a 78 (was 17), a 99 4 ± 1 more (as before). They also fall
  less: going back is how a player stays up, so there the ground buys balance.
- Running collisions: falls in every group of ratings within 3 points (S7); best v weak still 20 points apart (K4). Cost the same (S9).
- **Not met: S1, S2** (a 99 no better than a 50, why is next); S5 by one point in one cell (a 50 at 2 km/h, 24 to 30%, about 1.3
  standard errors); S6 for 99 v 75 (+7 ± 8 cm).
- **The two tests that newly failed at their single starts (S8)** now look at starts spread over one whole stride, on `Mainn` and
  the branch alike (user's yes, 29 December 2026). `test_a_swinging_thigh_does_not_sink_through_a_standing_one`: 40 starts, limit still a mean of 7 cm.
  `test_trunks_bend_rather_than_sink_into_each_other`: straight again in at least 95% of 120 starts (before: its one start), what is left under 1°;
  its 7.5 cm holds for the old start as before, and for the mean of 40.

  | Whole stride | `Mainn` | With the fix |
  |---|---|---|
  | thigh in thigh, 120 starts: mean; deepest | 4.60 ± .15; 8.0 cm | 4.73 ± .16; 8.5 cm |
  | trunk in trunk, 120 starts: mean; deepest | 6.78 ± .07; 10.7 cm | 6.74 ± .07; 9.4 cm |
  | trunks straight at the end, those 120 starts; 480 others | 120; 468 (97.5%) | 117; 475 (99.0%) |
  | most bend left | .37° | .1° |

  Everyone with some bend left is on the ground, and it cannot be seen: no defect. The first 40 starts tried for the trunks
  gave 37, one short; hence the 480 others, and all 120 in the test. Close to the three old thigh starts the fix does sink thighs
  .9 cm deeper (5.5 to 6.4 cm, 75 starts); over the whole stride it does not.
- **S10, how it looks: fine.** Strips of a 50 and a 99 at 5 km/h show the same lean into the contact as before, both on their feet.
  48 starts of each: planted feet slide less than .1 cm (before up to .5), no limb jumps further than before (most in 1/120 s 23 cm, before
  31), feet about 60 cm apart, head no lower. In the sandbox's shielding scene he stays closer, so an arm is over 3 cm in for .31 s
  instead of .22 (± .03); jostling and barging as before. In the side-on scene 5 of 24 starts have a fall, before 2.
- `test_a_player_knows_who_is_behind_it_by_memory_and_touch` (already on the known list) asks for 5 cm less movement by one who had
  looked. Over 48 starts there is no such effect, before (.2 ± 2.1 cm) or after (-3.7 ± 2.2).

| Other versions tried | Why not |
|---|---|
| Everyone feels and steps back as an ordinary (74) man would | best order of all, and face to face 99 v 20 gains 78 cm, but it lends the weak legs they do not have: K4 falls from 21 points to 12 (1200 new runs) |
| His own strength, up to an untrained adult's (30) | right order, but at 2 km/h a set 78 falls in 38% instead of 14 |
| Stepping back no harder than the push exceeds what his feet hold | right order, more falls for the strong at 9 km/h, K4 18 |
| Only one of the two places | half the wrong order stays |

**How strength and balance share the work.** Every mix of 30, 60, 78 and 99 was run, 48 starts each. Balance decides who stays up
(strength 99 met at 9 km/h: falls 62% with balance 30, 29% with 99) and hardly touches the ground lost (within 3 cm). Strength
counts .3 of the balance limit (`BALANCE_SHARE`), and sets how hard a player can answer. The two never meet beyond that: better
balance does not let a player hold a stance in which he could use his strength.

**Why strength above about 50 brings a shielder little.** What he gives back is the least of his strength (7 m/s² for a 50, 11 for a
99) and what his planted feet allow from where they stand (about 3.3). The second is the limit about 80% of the time, so the rest of
the strength is never used. Forwards push harder with a wider stance (r = .54) and lower hips (r = -.56 to -.59)
([Green et al. 2017](https://doi.org/10.1080/24748668.2017.1309094), 25 rugby forwards); the most push comes with the feet about 70% of
stature apart, front to back ([Lee 2018](https://doi.org/10.3233/wor-172671)). (Abstracts read.)

**What it would take** (posture and footwork, left alone by the user's decision, 29 December 2026): (1) a set player keeps both feet
down, or steps one at a time, instead of having on average one down while pushed; (2) how low and wide he can stay for a given time
follows from his strength, and holding it as he is moved from his balance; (3) his feet land where the coming push will need them.
Then S1 and S2 apply as they stand.

### Arms sinking into bodies

Written on 2026-12-29 **before** any change was run (branch `physics/arm-overlap`). Not blind: the depths above had been measured. An arm is to be moved aside by its joint
while flesh gives only what the same force presses in: two springs in a row (Hooke), as the joint's give is now drawn as arm inside chest.

**Evidence.** Fraunhofer IFF for the DGUV, over 100 people struck lightly with a 14 mm or 30 mm body ([report](https://www.dguv.de/medien/ifa/en/fac/kollaborierende_roboter/ifa-skl_final_report.pdf), table 2; an institute's report,
not peer reviewed): toe and then linear part, N/mm: chest muscle 3.5 to 6.1 mm, then 9.0; upper arm (humerus) 7.6 to 3.9 mm, then 23.7. At 120 N that is 17 and 8 mm.
**Estimates:** adding the two (25 mm); that a forearm, wider, sinks less for the same force and a slow lean more, the two roughly cancelling. The joint's stiffness stays the engine's own estimate.

| id | What | Accept |
|---|---|---|
| O1 | One arm on a held chest, by itself: depth at 120 N | 17-33 mm (a third either way) |
| O2 | The same against the exact answer for two springs, 120/240/480/960 Hz: depth and force; energy | within 5%; none added at any rate; peak force at each rate reported |
| O3 | `eng_jostle`, `eng_barge`, `eng_shield`, `shield_side`: time an arm is over 3 cm in | at most half of before, in each |
| O4 | The same: deepest an arm goes; trunks and legs | no deeper than before by over .5 cm; time over 3 cm no longer by over .1 s |
| O5 | Fastest any arm part goes in these and `tools/checks/solid.py` | no faster than before by over 10% |
| O6 | `tools/checks/collisions.py`, falls for each pair of ratings | within 5 points of before; K1-K10 as before |
| O7 | Tests that touch contacts, tackles and arms | none newly fails |
| O8 | Time per tick (`tools/checks/cost.py`) | under 3% slower |
| O9 | The scenes of O3: time the bodies touch at all. **Added after the first run, and stricter:** that run met O3 mostly by shoving the players apart (jostling touched for .90 s, before 2.19) | at least 80% of before, in each |

**Result: every limit met but two, and one test fails; the user accepted all three as known limitations and the merge (29 December 2026).** The shoulder's own stiffness is now used: 175 N m/rad tensed ([Yahya 2022](https://doi.org/10.1109/TBME.2021.3138398)) at an estimated .5 m, so 700 N/m
at the hand, and more nearer the shoulder, as the square of the lever. That players on their feet hold their arms tensed is an estimate; at rest it is 45. Flesh (`ARM_FLESH`) is what pushes. Jumping and falling
players are left as they were. A hand stopped at the skin of the body it goes for has landed (it used to count only once it had sunk in).
O3-O5 and O9 are judged on the mean of 24 starts a few cm apart (`tools/checks/overlap.py`), not one; this was decided **after** seeing single runs, then eight. "Before" is the same 24 starts.

| id | Before | Now | Verdict |
|---|---|---|---|
| O1 | - | 24 mm | passes |
| O2 | - | exact, no energy left over, at all four rates; peaks at 120/240/480/960 Hz, damped, closing at 7.2 km/h: at the hand 380, 377, 376, 375 N, halfway up the arm 546, 542, 538, 537 N | passes |
| O3 | shield .59, jostle 1.86, barge 1.41, side-on shield 1.03 s | .22, .75, .45, .60 s | **side-on shield misses** (58% of before), accepted by the user as a known limitation (29 December); the others pass (37, 40, 32%) |
| O4 | deepest arm 5.6, 6.9, 7.7, 6.5 cm | 4.5, 4.8, 5.0, 5.3 cm; trunks and legs no worse; an arm in its own body no longer either | passes |
| O5 | an arm's fastest 57, 24, 47, 23 km/h; `solid.py` 109.5 m/s | 28, 23, 45, 24 km/h; 97.2 m/s | passes. Jostling first gave 32 km/h: not a push, but a hand's target jumping 20-30 cm in one tick as a forearm went from barring to holding (the old engine did it too). A hand now goes to its new place no faster than an arm moves (`ARM_SPEED`) then as well |
| O6 | falls, first and second player, about 470 runs each on `Mainn` `3c59129`: even 24/23%, best v even 22/21, best v weak 29/43, weak v weak 45/43, strong v even 23/22, steady v even 21/23 | 22/21, 20/22, 27/43, 46/46, 23/22, 20/20 | passes, within 3 points. Barges and shielding within 6 (32 runs each). By body: within 7, but a small best man falls to a big weak one in 64% against 54 (96 runs) |
| O7 | - | one | **fails**, accepted by the user as a known limitation, below |
| O8 | .81 ms a tick (median of 5) | .79 ms | passes |
| O9 | 1.76, 2.25, 1.69, 1.60 s | 1.76, 1.90, 1.36, 1.63 s | barge 80%, on the line (79% before the last merge), accepted by the user as a known limitation; the others pass (84% or more) |

Of the tests that failed on the way, all pass but one:

- `test_leaning_into_a_push_holds_more_ground` passes, limit unchanged. With the user's yes it now averages 24 starts 3 cm apart, a whole stride of the one who pushes, not four starts within 15 cm. Leaning away gives .90 m against .54 leaning into it (before: .91, .52).
  Correction: it was first written here that the closest starts begin with the bodies in each other. They do not; none was left out. There he is met with a foot in the air and is driven back however he leans, before and now.
- `test_a_fall_and_getting_up_are_continuous` passes. The toes' bend was off by a whole turn once a foot tipped past upright (`fit_boot`), which put them up to 2.5 cm into the turf: over 48 falls 7 did it at first, now none.
- `test_an_off_centre_hit_turns_a_player_and_boots_stop_it` **fails and stays open**, limit unchanged at .5 rad/s. With the user's yes it now averages 64 points of the walker's stride, not eight. There `Mainn` itself gives .48 on one side and fails, this branch .38.
  Those averages scatter by .11 to .17. Over 256 runs a side: `Mainn` .69 ± .08 and 1.34 ± .04, now .51 ± .06 and .90 ± .04: **a quarter to a third less turn, really**. Where the bodies meet chest to chest the turn is as before (1.30 against 1.21);
  it is less where the walker's hand or arm gets there first, which now gives and softens the hit.

Also seen: in the three-man sandwich of `solid.py` two fallen men's thighs lie 16.4 cm in each other (10.6 before); its other scenes are as before or better.

Tried and dropped: a loose shoulder (45) for arms not reaching for anybody (players slide past each other more easily, and a jumper's arms block); the shoulder stiffening with load along its published curve (no better, two limits worse);
leaving arm against arm out (more overlap); counting a bar as landed from where it was going (nothing gained once jumpers were left out).

### The practice pitch's legs

Fixed on 2026-12-28 **before** the change to the practice pitch was run. Not blind: the old legs had been measured, and the sources are those above. Run by
`practice/bodies.py`; one rating for everything unless it says otherwise. The game's own movement is not judged here.

| id | Source | Ratings | Expected | Accept | Why |
|---|---|---|---|---|---|
| P1 | B2 (Reinhardt) | 65 | 10 m 1.75 s, 20 m 3.03 s | as B2: 1.67-1.78, 2.93-3.06 (.005 s for reading a clock 240 times a second) | as B2 |
| P2 | Students and recreational men [31] | 50 | 10 m 1.87 s ± .11 | 1.76-1.98 | one SD |
| P3 | Difference between levels, 10 m: scale above (1.87 at 50, 1.63 at 90) | 50 and 90 | .24 s | .16-.32 | a third either way; 90 is provisional |
| P4 | B3 (Lin), stopping after 15 m | 50 | 4.87 m/s² ± .70 | 4.63-5.57 | as B3 |
| P5 | 505 turn: recreational men [31]; senior professionals [38] | 50; 65 | 2.54 ± .19 s; 2.31 ± .15 s | 2.35-2.73; 2.16-2.46 | one SD. How far short of the line his middle turns (.6 m) is an estimate |
| P6 | Quick starters don't turn better (Loturco 2019); 505 differs between levels far more than 10 m does [33] | 65, one rating changed to 40 and to 95 | acceleration alone changes the 10 m, and stopping not at all; agility alone changes stopping and the 505, and the 10 m not at all | under 1% for "not at all" | software behaviour, not a benchmark: one job for each rating |

**P6 was corrected after its first run.** It let both men brake after 15 m, where the quicker starter is already going faster, so it measured two things (6.5% apart). Both now brake from 6 m/s; the limit is unchanged, and the old legs still fail it.

| id | Old legs | Now | Verdict |
|---|---|---|---|
| P1 | 1.73, 2.93 | 1.73, 2.93 | passes, fast side |
| P2 | 1.92 | 1.84 | passes |
| P3 | .36 | .23 | passes, failed before |
| P4 | 3.95 | 4.83 | passes, failed before |
| P5 | 2.75; 2.48 | 2.55; 2.44 | passes, failed before |
| P6 | acceleration changed stopping by over a third | each has its own job | passes, failed before |

Stopping at 90 comes to 6.5 m/s²; no study at that level was found, so it is provisional.

Known beforehand and accepted: the first 5 m from a gate stays about .08 s slow at 65 (B1). A softer or harder start curve doesn't mend it without spoiling the time from first movement (3.42 s over 20 m), so the two studies can't both be met.

### What a player expects (practice pitch, step 2)

**Research benchmarks**, written before the brain was changed (28 December 2026). Source: the seven real matches (`practice/convert.py`); sizes set on the first four, judged on the other three. Population: Bundesliga, so everyone is taken for a middling professional (65) with an anticipation of 75; no other rating plays a part. Provisional: seven matches, five pictures a second.
Read with care: real players **chose** these passes, so they are easier than average. E4 is the check for that.

"Wrong by" is the log loss: 0 is perfect, .69 a coin, and more than "only the average" means his guess is worse than none.

| id | What | Before | Expected | Limit |
|---|---|---|---|---|
| E1 | Ball in the air: how much too far he thinks it goes after 1.6 s | 3.1 m | 0 | within 1 m, as the pitch's own ball is (.7) |
| E2 | Air pass before it is struck: wrong by, on the three matches kept aside | 1.63 | .64 (only the average) | under .75 |
| E3 | Along the ground, the same | .28 | no worse | under .28 |
| E4 | Air passes **nobody chose**, on our pitch: what he says beside what comes off | .16 beside .49 | the same | within .15 |
| E5 | Who gets a ball just struck, in the air, kept aside: wrong by | 1.10 (.99 was written here first, by mistake) | .67 (only the average) | under .75 |
| E6 | Whole teams, 120 runs, same seeds | .304 | no worse | under .33, and no more than 10% dearer |

**Results on the final step 2 code** (28 December 2026):

| id | Result | |
|---|---|---|
| E1 | .85 m too far | passes |
| E2 | .616; says .61, really .66 | passes |
| E3 | .217 | passes |
| E4 | in the air says .59, .61 come off; along the ground .60 and .65 | passes |
| E5 | .677 (along the ground .134, was .142). Measured on the race in his head (`think.cpp`, `race`); the older numbers came from a copy of an earlier one, and the real one stood at .865 before it was mended | passes |
| E6 | distance .340 (.341, .358, .327 by batch), step 1 .304; 107% of the tenth version's time over 90 minutes | cost passes, **distance fails** |

**Weighing risk against reward (8.1, the part step 2 needs).** Written before the change, 28 December 2026. Same matches, population and split. A ball is only lost if somebody is there to take it, so his own small errors should weigh by who could punish them. These say nothing about long or short.

| id | What | Before | Expected | Limit |
|---|---|---|---|---|
| R1 | Real passes along the ground that no opponent can get to (he gives them all under .02 together): he says, beside really | .92 beside .99 | the same | within .02 |
| R2 | Real passes along the ground that would cost dear if lost (over .03 of a goal): he says, beside really | .91 beside .996 | the same | within .03 |
| R3 | What he pictures a real pass along the ground to be worth, beside what came of it | -.0027 beside .0051 | the same | within .003 |
| R4 | Along the ground, all, kept aside: wrong by | .278 | under .23 (only the average, .19, is out of reach while he can't know which ones a real player would pick) | under .278 |
| R5 | Real passes along the ground struck on our pitch, everyone starting near his own place: met by nobody within 4 s | .07 | .01 | under .04 |
| R14 | How sure a defender has to be before he goes in for the ball: the odds at which going in and staying are worth the same, with the same costs on both | .10, the least the code allows, every time | it differs with the moment | not at the least in most |
| R15 | Tackles on our pitch: how sure he was when he went in, beside how often he won it | .62 beside .32 | the same | within .1 |
| R16 | Anticipation 95 beside 35: reaction to something he had no sign of | .11 s apart | the same for both | the same |
| R17 | Anticipation 95 beside 35: out about where a rolling ball will be 2 s on, and about where a pass is going from how the kicker shapes | the 95 nearer in both | the 95 nearer in both | still so once reaction no longer counts it |
| R6 | How far out he takes his picture of an opponent to be, 1, 2 and 3.2 s ahead (one way, beside what it really is) | 0 beside .7, 1.9, 3.5 m | the same | within .3 m |
| R7 | Any pass at all, struck on our pitch from real scenes kept aside: the tenth he rates highest in the air, pictured beside what came of it (nobody chose these for him) | .016 beside .007 | the same | within 1.5 times |
| R9 | Real runs with the ball of 4 m or more, 1.4 s, that were kept (1,915): what he pictures the end of it to be worth, beside what it was. Whether he keeps it is his own choice; being tackled is counted apart | .0035 beside .0081 | the same | within a third |
| R10 | 4,218 real runs of 1.4 s: how sure he is of not being tackled, beside really; wrong by, kept aside | .74 beside .89; .40 | the same; .27 | within .03; under .30 |
| R11 | The same man still has it .8 to 2.4 s later (7,370 real moments): how hurried he pictures him, beside really | .39 to .52 beside .25 to .31 | the same | within .1 up to 1.4 s |
| R12 | A scene 2.4 s ahead, given who has the ball where (1,670 real moments): what he pictures it to be worth, beside what it was; and how much of a difference he pictures turns up | .0068 beside .0067; .7 to .9 | the same; 1 | within .001; .8 to 1.25 |
| R13 | Real men in front of the ball while it comes at them, 2.4 s ahead, kept aside: how far out he is about how far they drop, a man running with it / a pass to a mate | 2.6 / 2.5 m, 1.5 / 1.0 m too far up | 1.9 / 2.3 m, right on average | under 2.1 / 2.4 m, average within .4 m |
| R8 | Real passes: how much of a difference he pictures between two passes turns up (1 would be all of it) | .15 | more | no less |

**Results on the final code:**

| id | Result | |
|---|---|---|
| R1, R2 | .997 beside .992; .986 beside .996 | pass |
| R3 | .0026 beside .0056 | right at the limit |
| R4 | .219 | passes |
| R5 | .03 (.02 to .03 over three versions) | passes |
| R6 | the measured law is built in | passes, but it can't fail |
| R7 | .0141 beside .0062, and .0117 beside .0073 on a second draw: 1.9 times | **fails** |
| R8 | .14 | no better: his ranking of two passes is still weak |
| R9 | .0068 beside .0082 | passes |
| R10 | .88 beside .89; .27 | passes |
| R11 | .23 to .30 beside .26 to .31 | passes |
| R12 | .0074 beside .0075 (slope .95) for the same man, .0055 beside .0064 (1.11) for a mate | passes |
| R13 | 1.9 / 2.4 m; not measured again since, but nothing it rests on has changed | passes, only just for a pass |
| R14 | at the least allowed in .35 of moments, was .72 | passes |
| R15 | .46 beside .33, 54 tackles | **fails**, was .62 beside .32 |
| R16, R17 | .23 s for both; ball 2 s on out by .1 and 1.5 m, a 20 m pass by 1.5 and 5.1 m | Historical pass. The pre-kick part of R17 used the chosen target and is open again under [Step 6](#private-pass-plans-and-observable-evidence-practice-pitch-step-6-74). |

In whole matches a side of 95 for anticipation still has no sure advantage over one of 35 (ball .53 ± .06), so the rating is checked by its job, not by results.

Balls in the air, switches of side and crosses are **watched, not aimed at**: they may go up, and by how much is for the football to say.

### Choosing for himself (practice pitch, step 3)

Written before the change, 28 December 2026. Seven real Bundesliga matches (Bassek 2025); men's professionals, compared with ours at 75. Fitted on four, checked on the three kept aside. **The user's rule: step 3 is judged by choosing. Whole-team numbers inform it, they don't decide it.** Agreeing with a real player is a check, never something to fit: his choice isn't always the best one.

**His own body.** Real players hardly ever strike a ball while still going the other way, and when they do it comes off .66 of the time, not .91. Getting turned with the ball costs them 3.2 m/s of speed a second (211 cases over 1 s; the quickest tenth 4.8). Ours can on our pitch, and don't know they shouldn't be able to.

| id | What | Real | Before | Expected | Limit |
|---|---|---|---|---|---|
| C1 | Passes struck while going over 1 m/s the wrong way | .024 (3,239; .015 to .042 by match) | .29 (369) | .02 | under .05 |
| C2 | Passes over 90 degrees from how he was moving a second before | .25 | .49 | nearer, about .35 | under .40 |
| C3 | In the spot of a real passer, seeing everyone: the mate he played it to is our man's first pick / in his first three, kept aside | Published models .46 / .79 knowing how he is turned, about .26 / .59 not (Arbues-Sanguesa 2021, 10.1080/02640414.2021.1959176) | .19 / .60; always taking the nearest .25 / .65 | .28 / .68 | better than the nearest |
| C4 | Running over 2.5 m/s the wrong way: s until he strikes it | .6 to .8 (from 3.2 m/s of speed a second) | .4 | .6 | .4 to 1 |
| C5 | R1, R2, R4, R12 and E1 to E5, which rest on the same sums | | pass | the same | still pass |
| C6 | Is what a moment is worth still so 5 s later? Slope, 8,206 real moments | 1 is honest | .79 (aside .77) | the same | no less than .70 |

**Watched, not aimed at:** how often his best is a high ball in those real spots (.42 to .47, real men .11), and passing against keeping it (told apart .56, no idea is .50).

**Added while working.** These came up during the step, so their limits were set after a first look, not before it. The numbers marked *not set* were never used to choose anything.

| id | What | Real | Before | Limit |
|---|---|---|---|---|
| C7 | One of ours among 21 real men and the real ball for 10 s (2,058 runs): how fast he goes | 9.0 km/h | 11.5 | 8.1 to 9.9. **The price of running was set on this** |
| C8 | The same: still going the same way .8 s on, at 4 to 11 km/h (*not set*) | .92 | .79 | over .87 |
| C9 | The same: how far he is from the real man after 2, 5 and 10 s, kept aside (*not set*) | | 4.2, 8.6, 9.4 m | better than before |
| C10 | A man right in the way: the share of looks in which the man behind him is taken in, beside with nobody there (`SeesLikeAMan`) | | | under .8 of it, as it was |
| C11 | 700 real balls lost: what he says losing it costs, beside what it did | .0023 of a goal | .0090 | within 1.5 times |
| C12 | What a picture 2 s ahead says, beside what it was worth, kept aside: wrong by | | .0070 | under .0070 |

**Results on the final code (28 December 2026):**

| id | Result | |
|---|---|---|
| C1 | .006 (363) | passes |
| C2 | .29 | passes |
| C3 | .40 / .75; always the nearest .25 / .65 | passes. Short of the best published model (.46 / .79) |
| C4 | 1.4 s (42), and 1.3 to 1.4 with or without a man within 4 m | **fails**: too slow |
| C5 | R1, R2, R4 and E1 to E3, E5 rest on races and flights, which weren't touched: they stand. R12 likewise. E4 and R7 below | |
| C6 | .77 (aside .76) | passes |
| C7 | 9.0 km/h | passes |
| C8 | .92 | passes |
| C9 | 3.6, 7.3, 9.0 m | passes |
| C10 | taken in .00, with nobody there .73 | passes |
| C11 | .0028 | passes |
| C12 | .0059 | passes |
| R7 | along the ground .0106 beside .0106; **in the air .0155 beside .0076: 2.0 times** | **fails** in the air, as in step 2 (1.9) |

- **C4, looked into again on 28 December.** Its limit (.4 to 1 s) was worked out from how fast real men brake; nobody had timed them. With one stopwatch on both, 5 looks a second: 240 real passes, median **1.2 s** (single matches 1.0 to 1.4), quartiles .8 and 1.6; ours, 59 passes, **1.2 s**, quartiles .9 and 1.8. So the limit was wrong, not the player: real men miss it too. It stays down as failed against the limit written beforehand. **From now on C4 is: the median timed this way lies between 1.0 and 1.4 s, as in single real matches.** This was set after seeing ours, so it proves nothing about step 3; it is for later versions.
- **R7 in the air: still fails, cause only partly known.** It shows in our own matches too: balls over the top, he says .47, .22 come off (123), .12 of them offside. On 110 real ones he says .51 and .50 come off, so his judgement holds for real football. Looked into:
  - *Not* the pass straying, his eyesight, how long the ball is in the air, or giving up on it.
  - *Not the crowd:* over 225 real high balls, counting every defender there judges no better on the matches kept aside than counting the first.
  - *Headers:* our men keep a ball met at head height nearly always; real ones .16 of the time with an opponent within 2 m (79), .31 without (114), and the rest go off the head at .6 of the speed. Tried on our pitch: .18 come off, not .22, so that isn't the cause. Taken out again; the numbers are for the heading piece (step 7, layer 9).
  - *Mates standing still:* his favourite targets do 7 km/h, real ones 14. In the Bundesliga balls to men under 8 km/h came off .23 (22), in the A-League .49 (35): not settled, nothing built on it.
  - *Open:* our man covers 7 m in the 2.8 s the ball is up, though he could be there in 1.9 s.
- **C10 replaced a test that failed.** The old one counted men who seemed to be hidden in ordinary play, 183 of them, and gave .81 against a limit of .8 (.78 over 320 matches; .69 before the change). The code for the eyes was not touched. It moved because everybody runs differently now. The new one is the same opponent in the same spot, with a man in the way or without: that is the law itself, and the limit is the same.
- **He still walks too much and jogs too little:** under 7 km/h .55 of the time (real .44), 7 to 14 .25 (.39), over 20 .075 (.038).

**On matches the brain has never been near** (`practice/README.md`, "The real matches"), written down before anything was measured on them. Only moments where everybody within 25 m of the ball was really tracked, and only passes to a man who was. Other league, other cameras, so a little lower is no surprise.

| id | What | Seven Bundesliga matches | Expected | Limit |
|---|---|---|---|---|
| U1 | C3 again: his first pick is the real one / in his first three | .38 / .75 | .35 / .72 | better than always taking the nearest, on both |
| U2 | The same for step 2's brain | .19 / .60 | | step 3 is better on both |
| U3 | Tells passing from keeping it (.50 is no idea) | .596 | .58 | over .55 |

First on the 7 `learn` matches, then once on the 9 kept unseen, on the code to be merged. Whatever comes out is written here.

| | 7 `learn` matches (857 passes) | **9 unseen matches (1,326 passes)** | |
|---|---|---|---|
| U1, step 3 | .35 / .72 | **.40 / .75** | passes |
| Always the nearest | .24 / .67 | .23 / .66 | |
| U2, step 2 | .17 / .54 | .22 / .60 | passes: step 3 is better on both |
| U3 | .565 | .567 | passes, only just: when to pass is still judged weakly |

Nothing was changed because of them, so the nine still count as unseen for later steps, though a little less each time.

**Ratings, each by its own job** (whole matches of 90 s can't tell them apart: every difference was inside the noise):

| Rating | What it does now | |
|---|---|---|
| Decisions | Takes his very best option .67 of the time at 35, .76 at 75, .82 at 95, and gives away 1.5, .7 and .4 (1/10000 of a goal) a choice, where choosing blindly gives away 48 | Right way round, **too weak**. Studies agree on the direction (Basevitch 2020, 10.1123/jsep.2019-0118: skilled players rank their options better), none gives a size to set it by |
| Passing | 20 m pass off line by .49 m at 35, .26 at 75, .15 at 95 | Right |
| Finishing | From 16 m, aimed a metre inside the post: into that half .42, .61, .76 | Right |
| Positioning, off the ball | **Nothing measurable** on where he goes: the same distances to the real man at 35 and 95 | **No effect** |
| Work rate, teamwork | Among real men 8.2 to 9.6 km/h and 8.5 to 9.2 from 35 to 95; 7.5 at 35 for everything | Right way round, believable sizes |

How much each rating should count is step 8's work (layer 10).

### Defending in twos to fours (practice pitch, step 4)

Written on 28 December 2026, after measuring the brain of step 3 and before finishing any change. Pieces 8.4 with 3.1. The seven Bundesliga matches (Bassek 2025); men's professionals, compared with ours at 75. **Judged by defending; whole-team numbers inform it.**

**Real attackers and the real ball, our eleven defending** (`practice.replay`, attacks). The attackers can't answer, so a difference is the defending alone. Taken every .4 s from 1.6 s after the ball was lost, while an opponent has it. Every second attack is for building; the others are kept for the end.

| id | What | Real | Step 3 | Expected | Limit |
|---|---|---|---|---|---|
| D1 | **Closes down:** nearest man to the ball, m | 5.4 | 6.1 | 5.6 | 4.9 to 6.0 |
| D2 | **Holds:** the nearest man is goal side of the ball | .79 | .63 | .74 | .71 or more |
| D3 | **Holds:** somebody in front of the ball within 5 m | .39 | .21 | .32 | .30 or more |
| D4 | **Covers:** second man from the ball, m, and goal side | 10.0, .75 | 10.5, .66 | 10, .72 | 9 to 11, .70 or more |
| D5 | Men goal side of the ball | 6.7 | 6.5 | 6.7 | 6.4 to 7.2 |
| D6 | Doesn't swarm: men within 5 m of the ball | .77 | .73 | .8 | .6 to .95 |
| D7 | Keeps its shape: how long the side is, m | 32.6 | 29.4 | 31 | 29 to 36 |
| D8 | Attackers in the last 40 m: how far their nearest man is | 5.1 | 5.8 | 5.4 | 5.6 or less |

**Small scenes** (universal, so only which way round): D9 of two defenders one goes to the ball and the other doesn't. D10 one against two, he slows them down and doesn't dive in. D11 with a mate covering behind him he goes in for a tackle no less readily than alone.
**Beliefs:** D12 the chance he gives a tackle, beside how often he wins it: within .10 (step 2: .46 beside .33). **Rating:** D13 tackling (`defend`) 40 against 90, tackles won of those tried: at least .10 apart, the better one higher.
**Cost:** no more than 110% of the tenth version.

**Results on the final code (28 December 2026).** Building half, then the half kept aside, which was opened once the version was chosen. Get them again with `practice.replay FOLDER closing`, and `practice.experiments twos tackles`.

| id | Real | Step 3 | **Step 4** | Verdict |
|---|---|---|---|---|
| D1 closes down, m | 5.4; 5.5 | 6.1; 6.2 | **5.7; 5.7** | passes |
| D2 nearest is goal side | .79; .78 | .63; .59 | **.66; .62** | **fails**, a little better |
| D3 somebody in front within 5 m | .39; .36 | .21; .20 | **.26; .23** | **fails**, a little better |
| D4 second man, m; goal side | 10.0, .75; 10.2, .74 | 10.5, .66; 10.6, .68 | **9.5, .66; 9.5, .66** | distance passes, goal side **fails** |
| D5 men goal side | 6.7; 6.8 | 6.5; 6.5 | **6.5; 6.5** | passes |
| D6 men within 5 m | .77; .75 | .73; .73 | **.94; .92** | passes, near the limit |
| D7 how long, m | 32.6; 33.0 | 29.4; 29.5 | **29.8; 30.0** | passes |
| D8 last 40 m: attackers' nearest man, m | 5.1; 5.0 | 5.8; 5.9 | **6.1; 6.2** | **fails, and worse** |
| D9 two against two | one goes | 4.7 and 9.5 m | **3.9 and 8.6 m**; both within 3 m .04 | passes |
| D10 one against two | slows them | 7.0 km/h, 6.5 with nobody there | **6.6, 6.2** | **can't be judged:** our attackers don't run into open ground (real 10 km/h). He never dived in |
| D11 goes in, alone and with cover | no less with cover | 0, 0 | **0, .02 to .06** | passes, few cases |
| D12 gives a tackle, wins it | within .10 | | **.18, .16** on 49/191 | passes numerically on paired subset; provisional coverage. Previous .14/.18 on 72/193 used stale estimates |
| D13 tackling 40 against 90, won | .10 apart | .37, .41 | .28, .47 originally; **.36, .41** on recheck (105, 86 attempts) | **not met on recheck**, difference .05; accepted provisional for Step 4, revalidate at Step 8/full-body tackling integration; no threshold or outcome changes |
| D2, D3 again, 29 December, brain of #96 | .79, .39; .78, .36 | | .63, .27; .62, .24 | **fail.** Real men moved 3 m would get about .70 and .22, so part of the limits can't be reached in playback. The limits stay |
| Cost | 110% | | 96.6% of tenth, paired 40-minute recheck | **passes on the recheck machine**; earlier 121% by clock, see `PLAYER_INTELLIGENCE_ORDER.md` |

The D12/D13 recheck used `practice.experiments tackles` (all 160 original seeded 120 s runs, same engine logic). D12 counts only the last choice for the actual opponent in the same possession, consumes it at an attempt and ignores a thought recorded at the contact timestamp. The remaining 142 attempts are unmatched, not necessarily unweighed. D13 counts all events independently of pairing; its original pass did not reproduce on this machine. The targeted two-v-two scene (1, 2, 3, 5 m off the carrier; 16 matched seeds each, only tackling changed) produced no first-defender tackle attempts at either rating, so it cannot establish calibrated skill separation. User accepted D13 as provisional on 28 December 2026 for the scoped Step 4 merge. The .10 target stays unmet and must be revisited at Step 8 and on full-body tackle integration. Do not tune the outcomes or increase the rating influence merely to hit it.

One of ours among 21 real men (`practice.replay FOLDER alone`) runs 12.7, 12.4 and 10.5 km/h as the nearest man, the second and one far away (real 11.4, 10.8, 9.9; step 3: 12.5, 11.7, 9.9). That is up to 15% too fast.

### What teamwork does (practice pitch, step 4)

Written on 29 December 2026 after a trial of eight matches to see that the script runs, before the real ones. Piece 10.1 with 3.1. User, 29 December: teamwork must act through how a player understands, expects and fits in with his mates, not as a boost.

**Source.** Knowing what a mate is likely to do, and not needing to be told, is what training together builds (Blaser & Seiler 2019, 10.3389/fpsyg.2019.00077, 46 under-18 and under-21 players in pairs, abstract read; Malone & Lorimer 2020, 10.1080/21520704.2020.1760982, a practice paper). One man presses and the others cover the zone behind him in play that wins the ball (Fernandes and others 2021, 10.3389/fpsyg.2021.798201, 32 World Cup matches, abstract read). **None gives a size for a rating**, so every row is provisional and asks only which way round. Scale: "keeping to the plan, cover given": 1 ignores it, 50 follows it in settled play, 99 adjusts for teammates.

**Setup.** One side's ten at teamwork 40, 75 or 95, all else 75; the other side 75 at everything; 4-3-3 both; 64 seeds, the same for each level, sides swapped every other one; 120 s each. "Clear" is a difference beyond twice its standard error.

| id | Kind | What | Expected, 95 beside 40 |
|---|---|---|---|
| T1 | universal | No boost: the rating is read only where he thinks, never by the pitch, legs, passes or tackles | true in the code |
| T2 | benchmark | **Keeps to the plan:** m from his place beside the others | smaller |
| T3 | benchmark | **Covers:** a centre-back caught 22 m up; how much more the men beside him close the gap (`experiments covering`) | at least as much |
| T4 | benchmark | **Fits in:** two of ours side by side by the ball; men running at a loose ball | no more often |
| T5 | benchmark | **Understands:** how far out he is about where a mate is, when he hasn't seen him for 1.5 s | smaller |
| T6 | benchmark | **No gift:** shots for and against, and running | shots within what such matches differ by chance; running no more than 10% up |
| T7 | software | Everybody at 75: nothing changes; cost no more than 110% of the tenth version | same |

**Results, 29 December 2026.** Before: the rating did one thing, the price of leaving his place. Now it also sets how much he uses what he knows of his mates' jobs, for mates he hasn't seen for a while; from 75 up, all of it.

| id | Before: 40, 75, 95 | Now: 40, 75, 95 | Verdict |
|---|---|---|---|
| T1 no boost | read once, where he thinks | twice, where he thinks | passes |
| T2 m from his place, their ball | 5.62, 5.44, 5.33 (-.29 ± .27) | 5.81, 5.44, 5.33 (-.49 ± .25) | passes, small. With our ball no clear difference |
| T3 gap closed more after 3.9 s, ball 62 and 46 m out | .75, .79, .69; 4.42, 4.31, 3.64 (each ± .4 to 1.1) | 40: .40; 4.36 | **no clear difference**: he covers from what he sees, whatever the rating |
| T4 two side by side by the ball; men running at a loose ball | .15, .15, .14 | .13, .15, .14 (± .03); .69 at 40, .75 at 95 (± .07) | no more often, as expected, and **no less often either** |
| T5 out by, m, about a mate not seen for 1.5 s or more | 2.83 at every rating | 40: 3.12; **75 and up: 2.83** (.29 ± .05) | **passes** |
| T6 shots for, against; km | 42, 49; 13.8 at 40. 46, 49; 15.7 at 95 | 44, 46; 13.7 at 40. 95 as before | shots pass; **running fails: 15% more at 95 than at 40** |
| T7 75 at everything | | bit for bit as before (so is 95), same computing time | passes |

T5 was first measured by changing a whole side: that can't show it, because his mates then move differently too (.01 ± .14). So it was measured on the same man, moment and glimpse, 5,866 mates out of sight over 60 matches. By how long ago he saw him, 40 against 75: under half a second .00 m, up to 1.5 s .03, up to 3 s .05, longer .32 (3.27 against 2.95; rated 1, 3.85). So it changes nothing about a mate in plain sight. A man rated 1 still uses about a quarter (an estimate): the scale's "ignores it" is about keeping to the plan, and even he knows a left back plays on the left. **Checked against real men:** of one not seen for 3 s, the way to his place tells where he is 1.6 s later up to 1.4 m better than carrying on as he was; of one in plain sight, nothing. So the belief is right and only its use is rated.
T6: the running comes from the price of his place, not from the new part. Not tuned: running is looked at with step 5 and tiredness (step 8).

### Offering a short pass (practice pitch, step 4)

Written on 28 December 2026, after building on every second spell and before looking at the others. Piece 3.5, with the beliefs of 8.1 to 8.3 that turned out to be behind it. Seven Bundesliga matches (Bassek 2025); men's professionals beside ours at 75. "Free to pass to": 4 to 20 m off, an open way along the ground, nobody within 2.5 m of him (`real.offers`; the shape of an open way is an estimate, the same for both).

| id | What | Real | Merged step 4 | Expected | Limit |
|---|---|---|---|---|---|
| O1 | One of ours among 21 real men, his side on the ball: m from the ball, all, and as the nearest mate | the man he stands in for | | the same | within 1 m |
| O2 | He is free to pass to | the same man | | the same | within .04 |
| O3 | How fast he goes, km/h | the same man | | up to 10% more | within 15% |
| O4 | Our own matches: mates the man on the ball could play it to | 1.5 | 1.6 | 1.5 | 1.3 to 1.7 |
| O5 | Our own matches: he has nobody | .19 | .12 | .19 | .14 to .24 |
| O6 | Our own matches: mates within 20 m, km/h | 10.4 | 5.7 | 9.0 | 8.5 to 12 |
| O7 | Our own matches: nearest opponent to the ball, m (attackers who move make him work) | 5.7 | 10.1 | 6.5 | 7.5 or less |
| O8 | Belief: he is robbed on a run of 4 or 9 m, three matches kept aside | .034 | .097 | .04 | within .015 |
| O9 | Defending is no worse: D1, D4 (distance), D5, D6, D7 | | pass | pass | their own limits |
| O10 | Cost beside the tenth version | | 97% | 100% | 110% |

O4 and O5 were already about right by standing still in space, so they only guard against a loss; O6 and O7 show the change.

**Results (28 December 2026).** Spells and beliefs: the half kept aside, opened once, no change afterwards. Our own matches: 64 of 2 minutes on seeds from 810001, not used while building. `practice.replay FOLDER offering onball closing`.

| id | Real | Merged step 4 | Now | |
|---|---|---|---|---|
| O1 m from the ball: all; nearest | 22.8; 17.4 | 23.5; 18.4 | **22.9; 17.7** | passes |
| O2 free to pass to: all; nearest | .22; .33 | .20; .36 | **.22; .36** | passes. As the **third** nearest .20 beside .28: not asked beforehand, and out |
| O3 km/h | 9.4 | 9.2 | **10.5** | passes, 12% fast (step 4 was nearer) |
| O4 mates he could play it to | 1.5 | 1.56 | **1.42** | passes |
| O5 nobody | .19 | .13 | **.20** | passes |
| O6 mates within 20 m, km/h | 9.8 to 10.4 | 6.2 | **9.4** | passes |
| O7 nearest opponent, m | 5.7 | 9.9 | **7.0** | passes |
| O8 robbed | .034 | .097 | **.044** | passes |
| O9 defending: nearest; second; goal side; within 5 m; length | 5.5; 10.2; 6.8; .75; 33.0 | 5.7; 9.5; 6.5; .92; 30.0 | **5.5; 9.4; 6.5; .94; 30.5** | passes, .94 only just (limit .95; on the building half it is .97, over it). D2 and D3 fail as before (.60, .24), D8 too (6.2 m) |
| O10 cost, 40 minutes of play | | 96.6% | **105.8%** | passes |

**A fault these checks missed.** In this version men stood on the ball for up to 100 s, about 1,100 s in 90 minutes; found by watching, after the merge. The measures of our own matches leave out a ball that lies still, so O4 to O7 describe only the rest of the play. Mended with marking, below, where O4 to O7 are measured again. The test `GetsOnWithIt` now fails if anybody stands on it for 10 s. How often it happens was counted separately, over 90 minutes: over 4 s, real men 2.7 times, ours .9.

O1 to O3 hardly tell step 4 from now: among 21 real men a mate already stood about right. The gain is in our own matches, where they move and the ball goes forward.

### Marking (practice pitch, step 4)

Written on 28 December 2026, after building on every second attack and before looking at the others. Piece 3.2 with 8.4. The same real attacks as D1 to D8 (`practice.replay FOLDER closing`): attackers other than the man with the ball, by how far they are from the goal, and whoever of the defending side is nearest to each.

| id | What | Real | Before | Expected | Limit |
|---|---|---|---|---|---|
| M1 | How far off the nearest man is, median m: attacker 0 to 25, 25 to 50, 50 to 80 m out | 3.0; 4.9; 6.6 | 4.5; 5.9; 8.3 | 3.1; 4.6; 7.2 | within .7; .7; 1 |
| M2 | He is goal side of him | .71; .70; .76 | .62; .59; .74 | .70; .68; .75 | within .06 |
| M3 | How much of the attacker's way he goes too | .65; .72; .71 | .47; .55; .54 | .50; .61; .60 | within .15; may miss near goal |
| M4 | D8: attackers in the last 40 m, nearest man, m | 5.1 | 6.1 | 4.9 | 4.4 to 5.6 |
| M5 | Closing down is no worse: D1, D4 (distance), D5, D6, D7 | | pass | pass | their own limits |
| M6 | Nobody is given a man: with two of us near one attacker, only one stays with him (universal, which way only) | | | yes | |
| M7 | Marking rating, 40 against 90: the nearest man to attackers 25 to 50 m out | | no effect | 90 closer | the sign only; size at step 8 |
| M8 | Our own matches: men goal side, ball 20-45 m out; O4 to O7 | 5.5 | 3.9; pass | 4.0; pass | 3.8 or more; their own limits |
| M9 | Cost beside the tenth version | | 105.8% | 107% | 110% |

**Results (28 December 2026).** The half kept aside, opened once, no change afterwards.

| id | Real | Now, building; kept aside | |
|---|---|---|---|
| M1 nearest man, m | 2.7; 4.8; 6.5 | 3.0; 4.7; 7.1 / **2.9; 4.7; 6.7** | passes |
| M2 goal side of him | .69; .71; .74 | .69; .66; .75 / **.66; .65; .74** | passes, the middle one only just |
| M3 goes with him | .61; .72; .75 | .53; .63; .63 / **.53; .59; .63** | passes |
| M4 last 40 m, m | 5.0 | 4.9 / **5.0** | passes (D8, which failed before) |
| M5 D1; D4; D5; D6; D7 | 5.5; 10.2; 6.8; .75; 33.0 | 5.5; 9.6; 6.37; .93; 30.8 / **5.5; 9.8; 6.5; .88; 30.6** | passes. D5 is .03 under its limit on the building half |
| M6 one man each | second nearest 9.8 m; two within 4 m of an attacker .06; nobody within 6 m .33 (up to 50 m out) | **10.0 m; .06; .33** | passes, all attacks |
| M7 marking 40, 65, 90 | | **5.1, 4.8, 4.6 m** | passes |
| M8 our own matches, 128 of 2 minutes, with nobody left standing on the ball | 5.5 | men goal side **3.5**. O4 mates he could play it to **1.28**, O5 nobody **.24**, O6 **9.8 km/h**, O7 nearest opponent **6.5 m** | **fails**, by .3; O4 fails by .02; O5 to O7 pass. Batches of 64 swing by .3 |
| M9 cost, 40 minutes of play | | **95.7%** | passes |

D2 (.62, real .78) and D3 (.24, real .36) still fail: they are about the man with the ball, whom marking leaves out.

### The back line and staying back (practice pitch, step 4)

Written on 28 December 2026, after looking at every second attack and at own matches from other seeds, before looking at the others. Pieces 3.4 and 3.7. The brain has not been changed for them: these ask whether what is there already does the job. `practice.replay FOLDER line`. Ours all 75, 4-3-3. "Before" is what the building half gave.

| id | What | Real | Before | Limit |
|---|---|---|---|---|
| L1 | Our second to last man, m from our goal, ball 20-35, 35-50, 50-70 m out | 20.2; 29.4; 38.9 | 20.1; 28.2; 37.5 | within 2 |
| L2 | The line drops as the ball comes and steps up as it goes away, m in 1 s | -3.1; 1.2 | -2.9; .6 | same signs, within .8 |
| L3 | Our last man over 3 m behind the next, playing everyone onside, share | .12 | .27 | .20 or less; expected to fail |
| L4 | With the ball 60-75, 75-90 m from our goal: men who stay with their two highest | 3.7; 3.8 | 3.8; 4.2 | within .8 |
| L5 | After winning it 15-45 m from our goal: where the middle of our side is 0 to 5 s on, m | 37 to 42 | 36 to 40 | within 3 each time |
| L6 | Losing it there: men behind the ball | 6 | 2 to 3 | 5 or more; expected to fail |

**Results (28 December 2026).** L1 to L3 on the half kept aside, opened once; L4 to L6 on 64 own matches of 2 minutes on new seeds, beside all seven real ones.

| id | Real | Ours | |
|---|---|---|---|
| L1 second to last man, m | 19.2; 28.4; 39.3 | 19.7; 27.6; 37.7 | passes |
| L2 drops; steps up, m in 1 s | -3.2; 1.0 | -2.9; .3 | passes, stepping up only just |
| L3 last man hanging back | .16 | .26 | **fails** |
| L4 men staying back | 3.7; 3.8 | 3.8; 4.2 | passes |
| L5 our middle 0, 1, 2, 3, 5 s after winning it, m | 37.0; 36.4; 37.2; 38.5; 41.9 | 36.3; 34.2; 33.9; 35.7; 39.7 | **fails** by .3 at 2 s, passes at the others |
| L6 men behind the ball when it is lost | 6.0 | 2.7 | **fails** |

**Where L6 comes from.** The men are about where real ones are; the ball isn't. 3 s after winning it a real side has it 6 m further up (30.4 to 36.7), ours .7 m further back (26.9 to 26.2), while everybody else goes forward as they should. So it is lost with the side in front of it.

### Going forward after winning it deep (practice pitch, a narrow piece of step 5: 8.2, 2.3)

Written on 28 December 2026, before the final run. The belief under test: a man who turns with the ball takes the opponents near him along a part of the way (`COMES_ALONG`). It was found and tried on the seven matches below, so F2 to F5 are run once more on **new seeds**; F1 is on the three matches kept out of the fit. Source: the seven Bundesliga matches; every outfielder 75, as in the checks above. The nine reserved matches stay shut: step 4 and 5 are not finished.

| id | What | Real | Before | Asked |
|---|---|---|---|---|
| F1 | Belief: men within 6 m of one who runs back with it, how far out he is about where they are 1 s on, m | 0 | 1.60 | 1.40 or less, and no worse when he runs forward or across |
| F2 | 286 real moments of winning it 15 to 45 m from our goal, played on by ours: the ball 3 s and 7 s later, m further up | 7.2; 17.5 | -.5; 1.3 | forward, not back: over 0 and over 5. Not expected to reach the real numbers |
| F3 | Own matches: men behind the ball when it is lost there (L6) | 6.0 | 2.6 | 3.2 or more; L6 itself (5) expected to fail |
| F4 | Own matches: share of the time on the ball spent in our own third | .29 | .58 (an earlier set of matches; .53 on the seeds of the results) | .48 or less |
| F5 | Own matches: s on the ball; mates he could play it to; nobody; mates' km/h; nearest opponent, m; men goal side | 1.6; 1.5; .19; 9.8; 5.7; 5.5 | 2.2; 1.3; .22; 9.4; 6.5; 3.4 | O4 to O7's own limits, O4 as it was within .1; goal side not under 3.1 |
| F6 | Against real attackers, and among real men (D1, D4 to D8, M1 to M3, L1, L2, O1 to O3); in a real passer's shoes (C3) | | | within .1 of a metre, .03 of a share, 5% of a speed of what they were |
| F7 | Nobody stands on the ball (`GetsOnWithIt`), the other tests | | pass | pass |
| F8 | Cost beside the tenth version, 40 minutes of play | | 95.7% | 110% or less |

**Results (29 December 2026),** after a fault found in review was mended: in the picture of this very moment, a man running straight on counted as having turned. "Before" is the version before (`94a821e`), on the same seeds.

| id | Real | Before | Now | |
|---|---|---|---|---|
| F1 out about men within 6 m, m: runs back; across; forward | 0 | 1.60; 1.63; 1.11 | **1.34; 1.31; .97** | passes |
| F2 ball 3 s; 7 s after winning it, m further up, three sets of seeds | 7.2; 17.5 | -.4; 1.9 | **1.4; 7.8** | passes, far short of real |
| F3 men behind the ball when it is lost deep, 64 matches | 6.0 | 2.98 ± .25 | **3.11 ± .23** | **fails** (3.2 asked): no gain that can be told from chance. 32 matches had said 3.4 |
| F4 time in our own third, 24 matches | .28 | .53 | **.44** | passes |
| F5 s on it; free mates; nobody; mates km/h; nearest, m; goal side, 64 matches | 1.6; 1.5; .19; 9.8; 5.7; 5.5 | 2.1; 1.28; .24; 9.9; 6.5; 3.3 | **1.8; 1.36; .24; 10.7; 5.9; 3.1** | passes |
| F6 against real attackers: nearest; men goal side; length; attackers' nearest | 5.5; 6.8; 33.0; 5.0 | 5.49; 6.50; 30.58; 4.97 | 5.49; 6.47; 30.46; 5.04 | length misses by .02 (.12 out, .1 asked); the rest pass |
| F6 mates' distance; free to pass to; real passer's first pick / first three | 22.8; .22 | 22.9; .22; .353 / .721 | 22.9; .22; .353 / .721 | passes |
| F7 46 practice tests | | | all pass | passes, see below |
| F8 cost | | | **103%** of the tenth version | passes |

One older test had to ask its question better. `test_one_goes_and_the_other_covers` took how near each defender ever came in 3 s, so a man who now runs on at them counted against the defenders (.29 of 160, limit .25). Their own judgement is unchanged. It now looks at the moment the first of them is nearest to him: the other is within 3 m in .16 of 160 (.07 before), and 6 m further off on average. The limit is the same.

`test_one_goes_to_a_free_attacker_and_the_others_leave_him` ran 12 times, too few: its average swings by .38 m from set to set, and the version before missed the limit in .27 of such sets. Over 1,600 runs both are the same (3.97 ± .03 m). It now runs 400 times. The limit is the same.

Worse than before: men run 15.3 km in 90 minutes of play (13.7 before, real 13.4); runs with the ball over 10 m are 43 a side an hour (31 before, real 29); the nearest defender is goal side .53 of the time (.60 before, real .81).
**Missed until now, for nothing checked it:** offsides, a side in 90 minutes: step 4 as merged 1.4, short options 5 (48 matches of 2 minutes each), marking 8.4, now 9.8 (144 each, so this change adds little or nothing); real 1.7. See "Knowing the rules" in `PLAYER_INTELLIGENCE_ORDER.md`.

### Getting back together after losing it (practice pitch, step 5, first task: 2.7 with 2.2)

Written on 29 December 2026, before the final run. The count that came first is in `PLAYER_INTELLIGENCE_ORDER.md`, "Getting back together after losing it". It led to a fault in the **pitch**, not in a belief: when a man turned with the ball, `World::dribble` had him knock it as hard as if he were already running that way, so it rolled off while he was still turning. Software behaviour, no rating under test; every outfielder 75, 4-3-3 both. The fault and its mend were found on seeds 1700001+, so G2 to G6 run on **new seeds** (2100001+, 64 matches of 2 minutes, before and after on the same ones). The kept test of G2 is shorter: 48 matches of 1 minute, seeds 2090001+.

Sources: the seven Bundesliga matches for G3 and G4. For G2 only match statistics of single players (Opta figures in the press: 2.3 to 3.2 unsuccessful touches in 90 minutes for a midfielder and a striker), so some 10 to 30 a side; "gets away" here is over 2.5 m from him, which isn't the same count. **Provisional.**

| id | Kind | What | Real | Asked |
|---|---|---|---|---|
| G1 | software | He can't send the ball off faster than he can follow: turning a quarter or more, share of knocks that end over 2.5 m from him within .9 s | | under .1 (.35 to .43 before) |
| G2 | benchmark, provisional | The ball gets away from the man on it, a side in 90 minutes | 10 to 30 | 10 to 40 (114 before) |
| G3 | benchmark | **Caught short:** ball lost with 3 or fewer of ours behind it, of 100 moments on the ball 15 to 45 m from our goal, within 2 s | 2.8 (written as 3.0, added up by hand from a rounded table) | 2 to 4 |
| G4 | benchmark | F3, men behind the ball when it is lost deep | 6.0 | told, not asked: it counts the losses real sides have when pinned back with everybody behind the ball, and ours are seldom pinned back |
| G5 | software | Attacking as good as it was: ball 3 s after winning it deep; shots; offsides; running | | not less far up; shots not down by more than chance; offsides within 1.7 to 5; running not up 5% |
| G6 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Correction to Q4, 29 December 2026.** Offsides were counted again after `test_seldom_offside` (48 matches, at most 7 flags) gave 7 on one machine and 8 and 15 on two others with the same code: another processor rounds differently, so it plays other matches. Over 384 matches of 2 minutes each (seeds 1050001+, 1060001+, 1070001+): **3.8 a side in 90 minutes before the mend of `World::dribble`, 3.2 with it**. So #96's 3.3 was a little lucky, the mend adds none, and Q4's 3.4 lies right on the average: 7 flags is what 48 matches give on average, and the test passes or fails by chance.

**The kept test, revised** (user's yes, 29 December, if it is shown to catch the original fault). It is a guard against the fault coming back (software behaviour), not proof that Q4 is met; Q4 stays as measured, 1.7 real and .8 to 3.4 asked. Written before running: 96 matches of 2 minutes instead of 48, at most 27 flags. Today's rate gives about 15 of them (3.5 a side), the fault about 47 (11.1). Asked, over 384 matches each on new seeds (1100001+), the broken side being the brain of `452dc2c` on today's pitch: drawing 96 of them at random over and over, it is wrong about today's players in at most 1 of 100 draws, and misses the fault in at most 1 of 100; and flags don't bunch in a way that would spoil that (variance over mean of flags a match under 1.3).

Result, 384 matches each: today 54 flags (3.2 a side in 90 minutes), the fault 218 (12.8). Variance over mean .97 and .98. In 200,000 draws of 96 matches: today over 27 in .0003 of them, the fault at 27 or fewer in .00002. **Passes.** The old test (48 matches, at most 7) was wrong about today's players in .36 of draws. A fault half as bad, 8 a side, is caught about 9 times in 10.

**Results, 29 December 2026.** Before is `ddcaa06`. Same seeds for both.

| id | Real | Before | Now | |
|---|---|---|---|---|
| G1 gets away after turning 90 to 135 degrees; more | | .44; .43 | **.04; .08** | passes |
| G2 gets away, a side in 90 minutes | 10 to 30 | 111 | **29** | passes, provisional |
| G3 caught short, of 100 moments | 2.8 | 4.7 | **2.5** | passes |
| G4 men behind it when lost deep; balls lost deep in 128 minutes | 6.0 | 2.9 ± .2; 117 | 3.2 ± .2; 82 | **F3 still fails** (told, not asked) |
| G5 won deep, from 286 real moments, m up after 3 s; 7 s (two sets) | 7.2; 17.5 | .3; 8.0 | .7; 8.5 | no worse |
| G5 shots a side in 90 minutes; offsides; km | ; 1.7; 13.4 | 39; 2.1; 15.3 | 41; 1.8; 14.5 | passes |
| G6 50 practice tests; cost | | | all pass; 99.9% of `4859ec6` | passes |

The new test first ran 24 matches: it came out at 23, 15, 13 and 17 on four sets, limit 21. That is chance, so it now runs 48 with the limit at the same rate (42).

### The first seconds after the ball changes sides (practice pitch, step 5, second task: 2.7 and 2.8)

Written on 29 December 2026, before the brain was changed. The count that came first is in `PLAYER_INTELLIGENCE_ORDER.md`, "The first seconds after the ball changes sides". The belief looked at: a man takes the ball for theirs for good the moment it changes sides. Real sides that have just won it still have it 6 s later .63 of the time, .79 when they have had it 12 s (14 halves). So his place counts for both, by that chance: the one for having it and the one for not. The share comes from how long sides keep the ball, not from where men stand. Every outfielder 75, 4-3-3 both; "before" is the merge of #101.

| id | Kind | What | Real | Before | Asked |
|---|---|---|---|---|---|
| H1 | benchmark | From 286 real wins 15 to 45 m from their goal: how far up the back four have gone after 2 s; 3 s, while still ours | .6; 1.4 | 2.2; 4.2 | 3 s: .4 to 2.8 |
| H2 | benchmark | Ball held where it is: share of the way to its place the side makes up in 3 s, in the first 3 s after winning it; losing it | .22; .24 | .46; .47 | .15 to .35 both |
| H3 | benchmark | The same later on, with it; without it | .41 to .45; .45 to .47 | .57 to .59; .57 to .58 | no further from real |
| H4 | benchmark | F3, men behind the ball when it is lost deep | 6.0 | 3.2 | told |
| H5 | software | After losing it: from 217 real losses 15 to 45 m from our goal, after 4 s: still theirs; men behind the ball; ball from our goal, m | .57; 5.4; 26.7 | .39; 3.4; 24.5 | no worse than chance allows |
| H6 | software | Attacking as good as it was: G5's rows | | | as G5 |
| H7 | software | All practice tests; the cost | | | pass; 110% of the tenth version or less |

**Results, 29 December 2026.** Two halves of the belief, tried apart: W after winning it, L after losing it (W was only run together with L).

| id | Real | Before | W and L | L alone | |
|---|---|---|---|---|---|
| H1 back four up, 2 s; 3 s | .6; 1.4 | 2.2; 4.2 | 1.4; 2.9 | | just misses |
| H2 way back made up in 3 s after a loss, the ball free to move (another count than .24, which needs it to stay within 6 m; 128 matches) | .20 | .30 | | .22 | L passes; W not measured |
| H4 men behind it when lost deep | 6.0 | 3.0 | 3.2 | 3.0 | no change |
| H5 from 217 real losses, after 4 s: still theirs; men behind; ball | .57; 5.4; 26.7 | .41; 3.3; 24.2 | .40; 3.2; 24.1 | .41; 3.3; 24.7 | no change |
| H6 ball up 7 s after winning it deep, m | 17.5 | 8.6 ± .8 | **5.6 ± .8** | 11.4 ± .8 | **W fails** |
| H6 shots; offsides, a side in 90 minutes, 128 new matches (2400001+, 2500001+) | ; 1.7 | 39 ± 3; 3.3 | | **48 ± 3; 6.0** | **L fails**: offsides over the 5 allowed, and both sides get in more easily |

Running, a side in 90 minutes: 14.9 km before, 13.3 with W and L, 15.1 with L alone (real 13.4). Neither is in the brain. H3 and H7 weren't run: H6 had already decided. No rule for chance was written down for H3 and H5 beforehand; H5 was read as two standard errors. Write one first when they are used again.

### Moving the ball up through midfield (practice pitch, step 5, third task: 2.4)

Written on 29 December 2026, after trying versions on other seeds (1700001+, sets 10 and 11) and before the run that counts (seeds 2600001+, sets 30 to 33). Two beliefs changed, both about what is true of real football, neither fitted to these rows:

- **Who still counts as in the way far from goal.** He counted everybody who could still get back in time, so beating men brought next to nothing. In 6,184 real moments over 35 m from goal, counting only men with 1.5 s or more to spare tells best whether the box is reached within 30 s.
- **A ball just won may go back** (W above, the numbers unchanged).

Every outfielder 75, 4-3-3 both, before and now on the same seeds. "Chance" is two standard errors of the difference between before and now.

| id | Kind | What | Real | Asked |
|---|---|---|---|---|
| J1 | benchmark | What having it is worth to him once a ball has come off, 15 to 30 m up against sideways (872 real passes) | 2.0 times | 1.4 times or more |
| J2 | benchmark | From 286 real wins 15 to 45 m from their goal: ball up after 7 s while still ours, m | 17.5 | 12 to 23 |
| J3 | benchmark | The first ball he plays from there: over 5 m up; over 5 m back | .56; .15 | .35 to .75; .25 or less |
| J4 | benchmark | H1, H2: back four up in 3 s, m; way to its place made up in the first 3 s after winning it | 1.4; .22 | .4 to 2.8; .15 to .35 |
| J5 | software | Whole matches: shots; offsides; goals, a side in 90 minutes | ; 1.7; | shots no fewer than chance allows; offsides 5 or fewer; goals no more than chance allows (they doubled in the version left out of #95) |
| J6 | software | Whole matches, defending: men goal side; men behind it when lost deep; won back or stopped within 3 s of losing it deep | 5.5; 6.0; | none worse than chance allows |
| J7 | software | Running, km in 90 minutes | 13.4 | no more than a tenth over before (17.4 in the version left out of #95) |
| J8 | software | Picks the real passer's mate; all practice tests; the cost | | as often as before; pass; 110% of the tenth version or less |

**Results, 29 December 2026** (128 matches, 2600001 to 2600128, before and now on the same ones).

| id | Real | Before | Now | |
|---|---|---|---|---|
| J1 a ball 15 to 30 m up against sideways, once the mate has it | 2.0 times | 1.1 | 1.5 | passes |
| J2 ball up 7 s after winning it deep, m (sets 30 and 31; 32 and 33) | 17.5 | 7.8; 9.1 (± 1.1) | 17.8; 18.9 (± 1.1) | passes |
| J3 first ball over 5 m up; over 5 m back (corrected the same day: the count had followed the wrong man of ours, and first gave .26; .31 and .37; .16) | .56; .15 | .31; .25 | .45; .14 | passes |
| J4 back four up in 3 s, m; way to its place made up in 3 s | 1.4; .22 | 4.2; .46 | **3.6; .36** | **misses both** (2.8; .35) |
| J5 shots; offsides; goals | ; 1.7; | 38.0; 3.7; 9.8 | 40.1; 3.7; 11.4 | passes: shots +2.1 (chance 7.1), goals +1.6 (chance 3.8) |
| J6 men goal side | 5.5 | 3.07 | **3.42** (chance .19) | better |
| J6 men behind it when lost deep; then 2 s on | 6.0; | 3.59; 2.01 | 3.95 (chance .44); **2.74** (chance .48) | no worse; better |
| J6 theirs no longer 3 s after losing it deep | | .21 | .31 (chance .10) | no worse |
| J7 running, km | 13.4 | 14.6 | 15.6, 7% more | passes |
| J8 picks the real passer's mate first; in his first three (2,737 passes) | | .360; .726 | .344; .721 | as often, within chance (.026; .024) |
| J8 cost | | 99.9% of `4859ec6` | 107.9% | passes |
| J8 practice tests | | all pass | all pass, one with its limit raised, below | passes |

**The test whose limit was raised, from 6 to 8 cm (the user's yes, 29 December):** `test_only_what_was_changed_changes_at_that_moment`. A tenth of a second after one man is given the ball by hand, nobody else may be over 6 cm from where he would have been; one man was 6.15 cm off. It plays one match. Over 160 matches the brain before breaks the same limit in .069 of them and this one in .050, at most 6.9 cm in both: a man who changes his mind and pushes off the other way gets that far. The fault it guards against, others losing their speed when something is changed, would put the worst man 24 cm off at least (61 usually). A limit of 8 cm catches that in all 160 and none of them failed for a change of mind. (One match in 160 is 34 cm off for another reason: the man set down by hand landed on top of him, and they were pushed apart.)

**Told, not asked.** Put in the place of real men on the ball (1,122 spells), the balls ours play from their own third now go 3.4 m forward (before .3, real 3.0). In the middle third they go 5.8 m (before .3, real 1.7): there he now goes forward too much. (The 1.0 s on the ball, real 1.7, first given here came from the way this test starts him, not from him: he keeps it 1.5 s in whole matches.)

### Going to meet a pass (practice pitch, found while looking into patience in midfield: 7.1, 8.5)

Written on 29 December 2026, after trying two versions on other seeds (2700001+, 2710001+, 2720001+) and before the run that counts (seeds 2800001+). One thing changed: which spot he runs to when nobody has the ball. He ran to the first spot he could *just* reach, so any small delay made him miss and the ball rolled 1 to 2 m past him. Now he runs to where he is surest to have it: there in good time, and before any of them. He judges both from his own picture, with the doubt he already had. No new number.

"To spare" is worked out the same way for 3,181 real passes along the ground and ours: from the ball's speed and direction just after the kick, how long before the ball the best placed mate could be somewhere on its line. Every outfielder 75, 4-3-3 both, before and now on the same seeds. "Chance" is two standard errors of the difference.

| id | Kind | What | Real | Asked |
|---|---|---|---|---|
| K1 | benchmark | Passes along the ground to a mate with less than .4 s to spare: come off | .83 | at least .05 more than before. The rest of the way to real is not expected from this alone |
| K2 | benchmark | How long after he could first have been on its line he takes the ball, median, s | .35 | .15 to .50 |
| K3 | benchmark | All passes along the ground: come off | .91 | no fewer than before |
| K4 | software | Whole matches: shots; offsides; men goal side; km | ; 1.7; 5.5; 13.4 | shots, offsides and goal side no worse than chance allows; km no more than 3% over before |
| K5 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Results, 29 December 2026** (before and now on the same matches: K1 and K3 on 2800001 to 2800160, K2 on 2800001 to 2800060, K4 on 2800201 to 2800328).

| id | Real | Before | Now | |
|---|---|---|---|---|
| K1 with less than .4 s to spare, come off | .83 | .623 (586) | **.677** (603) | the .05 asked for is there (+.054), but on these matches alone it is within chance (.055), so not proven by them. Together with the matches used for trying out: .584 to .655, chance .045 |
| K2 takes it after he first could, median, s | .35 | .07 | **.25** | passes |
| K3 all passes along the ground come off | .91 | .831 (2,808) | .834 (2,708) | passes: no fewer, but no more either (chance .020) |
| K4 shots; offsides; men goal side; km | ; 1.7; 5.5; 13.4 | 43.9; 2.5; 3.48; 15.7 | 48.5; 2.2; 3.47; 16.1 | passes; km 2.5% more |
| K5 practice tests; cost | | pass; 107.9% | all 51 pass; 103.5% | passes. That count leaves out the legs, where the new sums are: the whole pitch takes the same time as before (1.62 to 1.65 s for a minute of play, both) |

Played from the same 194 real midfield moments with the same first pass, 10 passes that nobody of ours got now come off and 3 that came off don't. **It mends what can be seen, a man letting an easy ball roll past him. It is not why most passes fail, and it does not make him more patient.**

### Winning it back high up (practice pitch, step 5: 2.7)

Written on 29 December 2026, after trying versions on other seeds (2900001 to 2900999, sets 40 and 41) and before the run that counts (seeds 3000001+, sets 42 and 43). Two beliefs changed, both about what is true of real football, neither fitted to these rows:

- **A ball lost with mates close by is often won straight back.** He knew that a lost ball costs less with mates behind it, not that it costs less with mates beside it, so being near the ball looked useless to them. In 1,627 real losses the ball was ours again within 5 s in .27 with nobody close and .59 with several: each man who can be there within 2.5 s takes .15 off the chance that it stays lost. Fitted to four matches it tells better on the three kept aside than what is usual (.640 beside .680), and the other way round. A ball won back so is worth .4 (± .05) of having it where it was lost: it comes back about 15 m further down and is soon lost again (918 real ones; .34 in the first four matches, .51 in the last three).
- **Where his place is with the ball.** `.46` m up for each metre of the ball's, `33.5` m on, was the average over every moment, men still running up included. While the ball hardly moves (under 5 m in 3 s; 20,622 real moments) real sides stand at `.57` and `28.8` (`.56`, `29.1` in the first four matches, `.58`, `28.5` in the last three). The place without the ball was mended for the same reason before (`real.settles`; the time a side has had the ball starts again after every stoppage. The place without the ball was taken before that was so: it would come out at `.57` and `9.7` instead of `.6` and `8`, 1.1 m apart at most between 20 and 85 m up, and is left as it is).

Every outfielder 75, 4-3-3 both, before and now on the same seeds. "Chance" is two standard errors of the difference.

| id | Kind | What | Real | Asked |
|---|---|---|---|---|
| L1 | benchmark | Ball in the other half (over 60 m up) and ours: mates within 15 m of it | 2.14 | .25 more than before, or more |
| L2 | benchmark | The same, once it has been up there 6 s: back four behind the ball, m | 12.8 | 4 m nearer than before, or more |
| L3 | benchmark | Lost up there after 3 s of having it, not to their keeper: ours again within 5 s | .44 | no fewer than chance allows. Not expected to be solved: on this pitch whoever wins a ball has it under control at once |
| L4 | benchmark | From 40 to 65 m up, in whole matches: first ball over 5 m up; high; still ours after 6 s | .43; .11; .73 | each nearer to real than before |
| L5 | benchmark | J2: ball up 7 s after winning it deep, m | 17.5 | 12 to 23, as J2 |
| L6 | software | How long a man has it in the middle third, mean, s; over 5 s | 1.64; .034 | told: in the try-outs he got slower, 2.0 to 2.6 and .06 to .13 |
| L7 | software | Whole matches: shots; goals; offsides; men goal side; men behind it when lost deep; km | ; ; 1.7; 5.5; 6.0; 13.4 | none worse than chance allows; km no more than 3% over |
| L8 | software | Picks the real passer's mate; all practice tests; the cost | | as often as before; pass; 110% of the tenth version or less |

**First run, 29 December 2026: L8 failed, the version changed, the checks did not.** The mate the real passer chose was in his first three .616 of the time (before .721). Thinking every pass through, he had him there .767 (before .718), so the belief was right and the glance that picks what to think through was wrong: counting on winning the ball back made hopeful long balls look good and pushed better passes out. At a glance he no longer counts on it. The run that counts was then done again, on other seeds (3100001+, sets 44 and 45).

**Results, 29 December 2026** (128 matches, 3100001 to 3100128, before and now on the same ones).

| id | Real | Before | Now | |
|---|---|---|---|---|
| L1 mates within 15 m, ball in the other half | 2.14 | 1.05 | **1.51** | passes |
| L2 back four behind the ball once it has been up 6 s, m (middle three; front three) | 12.8 | 28.0 (11.8 behind; 2.0 ahead) | **21.2** (5.8 behind; 6.3 ahead) | passes |
| L3 lost up there, not to their keeper: ours again within 5 s | .44 | .220 (450) | .209 (287) | no fewer within chance (.062), and no more: **not solved**, as expected |
| L4 first ball over 5 m up; high; still ours after 6 s | .43; .11; .73 | .79; .39; .59 | **.59; .20; .72** | passes |
| L5 ball up 7 s after winning it deep, m | 17.5 | 19.8 | 12.2 (11.4 and 12.9) | passes, only just: it fell by 7.6 m. His first ball there goes over 5 m up .35 of the time (before .48, real .56) |
| L6 has it in the middle third, mean s; over 5 s (36 matches) | 1.64; .034 | 2.07; .073 | 2.37; .093 | told: slower, further from real |
| L7 shots; goals; offsides | ; ; 1.7 | 39.9; 9.5; 2.4 | 43.6; 10.8; 2.3 | none worse than chance allows |
| L7 men goal side; men behind it when lost deep; km | 5.5; 6.0; 13.4 | 3.34; 4.30; 16.2 | **3.96**; 4.11 (chance .43); 15.4 | better; no worse; 5% less |
| L8 picks the real passer's mate first; in his first three (2,737 passes) | | .344; .721 | **.417; .765** | more often (chance .026; .024) |
| L8 practice tests; cost | | pass; 103.5% | all 51 pass; 102.0%, and 108.9% in a count of the first version | passes. Two counts of nearly the same code 7 points apart: that count is rougher than the room left |

**Told, not asked.** Balls lost up there after 3 s of having it: 181 a match before, 139 now, real 133. Of ours .42 end with their keeper (before .30, real .10): saved shots and crosses he catches. In L3 they are left out, on both sides.

**Changed again the same day, asked by the user: why the ball goes up less after winning it deep (L5).** The version above overvalued near support. A moment's worth adds up all the balls that could be played; with the gain of winning it back counted for each of them, even balls sure to be lost made any spot with mates about look good. In the shoes of real passers 15 to 45 m from their own goal he put a sideways ball at 6.9 (before 3.4; it brought .7) and one 15 to 30 m up at 5.7 (before 3.0; it brought 1.5), in thousandths of a goal. Now only the ball he has counts as one to win back. What he thinks each ball is worth, against what came of 1,875 real ones: the slope, which should be 1, is .51, .48 and .65 (from 15 to 45, 40 to 65 and 60 to 85 m up); .35, .26 and .52 with the fault; .46, .49 and .62 before 2.7. Rank correlation .112, .096, .157; with the fault .104, .071, .144; before .104, .100, .153. So better than before from 15 to 45 and from 60 to 85 m up, the same from 40 to 65.

The checks L1 to L8 stay as written, for a third run on other seeds (3300001+, sets 46 and 47). Expected from trying out: L5 back up to about 20 m, L1 and L2 smaller gains, and **L4 may fail**: his patience in midfield came mostly from the fault.

**Results of the third run, 29 December 2026** (128 matches, 3300001 to 3300128; L7's goals and running on 128 more, 3400001 to 3400128). This is the version on the branch. The table above is of the one before it.

| id | Real | Before | Now | |
|---|---|---|---|---|
| L1 | 2.14 | 1.03 | **1.29** | passes, only just (.26 more) |
| L2 | 12.8 | 27.6 (12.3 behind; 1.6 ahead) | **23.6** (8.0 behind; 4.6 ahead) | about 4 m nearer: on the limit |
| L3 | .44 | .190 (480) | **.281** (378) | more often than before (difference .091, one standard error .029). Not solved |
| L4 | .43; .11; .73 | .79; .41; .55 | .75; .34; .62 | each nearer, as asked, but no single one by more than chance: most of what the version above showed came from its fault |
| L5 | 17.5 | 20.9 | **20.5** (20.7 and 20.4) | passes: as far as before |
| L7 goals; saved and wide; offsides | ; ; 1.7 | 7.7; 33.4; 1.8 | 12.3; 36.9; 1.9 | **fails on goals**: 4.6 more a side in these 128 matches, 1.9 more in the other 128 (7.7 and 9.7), 3.3 over all 256 (one standard error 1.2) |
| L7 men goal side; men behind it when lost deep; km | 5.5; 6.0; 13.4 | 3.45; 4.61; 16.2 | 3.51; 4.68; 17.1 | **fails on km**: 5.4% more here, 3.6% in the other 128 (16.25 and 16.83), 4.5% over all 256 (one standard error .7%) |
| L6 has it in the middle third, mean s; over 5 s (36 matches) | 1.64; .034 | 2.07; .073 | 2.21; .096 | told: a little slower, further from real |
| L8 picks the real passer's mate first; in his first three | | .344; .721 | .377; .750 | more often (chance .026; .024) |
| L8 practice tests; cost | | pass; 103.5% | all 51 pass; 112.3%, then **107.1%** | passes. After the first count undoing a pictured move was made cheaper, which changes no movement (12 matches exactly the same). In the second count the brain before this work took 106.2%, so most of the difference between the counts is the count itself |

**The two that fail.** The running comes from the new place alone: with only that 17.2 km, with only the belief about winning it back 16.1 (before 16.2). The ball travels no further up and down than before (279 m a minute, before 293, real 276). It is likely that they all run to that place the moment the ball changes sides, where real men wait to see whether it lasts (found with the first seconds after the ball changes sides, not mended yet). The place itself is what real sides do, so it stays. On the first 128 matches each belief alone gave 1.9 and 1.8 more goals, neither beyond chance. Neither limit is changed.

### Why a lost ball isn't won back more often (practice pitch, step 5: 2.7)

Told, not asked. Balls lost in the other half after 3 s of having it, not to their keeper, nor within 3 m of him; ours again within 5 s. "Clearly has it": one of them alone within reach of it, the same rule for real and ours. 886 real losses; ours 80 matches, 3200001 to 3200080, the same ones for all four.

| | Lost | One of them clearly has it within .4 s | nobody for 1.6 s or more | Ours again within 2 s; 5 s |
|---|---|---|---|---|
| Real | 886 | .30 | .56 | .21; .44 |
| Pitch as it is, brain before | 293 | .86 | .10 | .04; .20 |
| Pitch as it is, brain now | 270 | .86 | .09 | .05; .24 |
| Copy where fewer cut-out balls stick, brain before | 258 | .67 | .19 | .12; .24 |
| The same copy, brain now | 222 | .74 | .14 | .16; **.30** |

When one of them clearly has it, real sides win it back .34 of the time, ours .20 before and .23 now; when nobody does, .52, and .32 and .43 (28 and 23 balls only). One standard error of our 5 s numbers is about .03, so one row beside the next can be chance; the first against the last is not (.10, one standard error .04). The copy lets an outfielder keep a cut-out ball .4 times as often as now. That number is made up to test the cause, is not on the branch, and still leaves far fewer loose balls than real.

### A ball above the knee meets a body (practice pitch)

Asked by the user on 29 December 2026: why a cut-out ball is under control at once so often. **Fixed before the run that counts** (seeds 3500001+; tried out on others). Along the ground the pitch and the detailed engine agree, so nothing changes there. Out of the air they don't: on our pitch a man could take a head-high ball from .9 m away and keep it, in the detailed engine it bounces off him. Now it meets thigh, chest or head, with the detailed engine's own numbers: restitution .55, friction .2, the masses in `native/ball/contact.cpp`, the errors in `ball.strikes.touch_spread`. No share of balls is set anywhere.

| id | Kind | What | Beside it | Asked |
|---|---|---|---|---|
| N1 | software | Balls that leave a man faster than they came, above the knee | | none |
| N2 | software | Closing at 10 to 14 m/s, rating 75: speed off chest or thigh; off the head, m/s | detailed engine 2.4 to 4.4; 5.0 | 1.2 to 5.5; 4.0 to 6.5: half to twice for the chest, whose timing the detailed engine hasn't finished |
| N3 | software | Speed off chest or thigh at first touch 40, 75 and 95 | | falls in that order |
| N4 | benchmark | High passes from real moments that come off, within 7 s | real .65; he expects .61 | .55 to .75 (210 passes: two standard errors are .07, and .03 for reading real ones) |
| N5 | software | Ground passes from real moments that come off | | within .02 of before |
| N6 | benchmark | Lost in the other half: the first of them to touch it has it at once | real .29 | told. **Hardly any change expected**: few of our lost balls are met high up |
| N7 | software | 128 whole matches, both on the same seeds: goals; offsides; won back in the other half; km | | none worse than chance allows (two standard errors); km no more than 3% over |
| N8 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Results, 29 December 2026** (matches 3500001 to 3500128; N2 and N3 on 24 matches a rating):

| id | Before | Now | |
|---|---|---|---|
| N1 | | 0 of 192 | passes |
| N2 | | chest or thigh 1.7 (3 balls only); head 5.5 (9) | passes, on few balls |
| N3 | | 1.68; 1.37; .91 (15, 26 and 18 balls) | passes; one step is within chance, 40 against 95 only just not |
| N4 | .71 | .62 | passes |
| N5 | .90 | .90 | passes |
| N6 | .85 (140) | .80 (157) | told: no more than chance, as expected |
| N7 goals; offsides | 8.6; 3.9 | 11.3; 2.1 | passes: +2.6 with a standard error of 1.7. On 128 more matches (3600001+) 7.9 and 9.0; over all 256 +1.9 with a standard error of 1.1, so probably a little more, not proven |
| N7 won back in the other half; km | .190 (589); 16.9 | .220 (639); 16.8 | passes |
| N8 practice tests; cost | all 51 pass; 114.3% | all 52 pass; 115.2%, then 118.1% | tests pass, **the cost fails**. It failed before this mend too: the brain merged in #112 takes 114.3% in the same count (107.1% when it was merged, so that count was on the lucky side). The mend adds no work of the mind: counted in instructions, a thought costs the same with and without it (3.12 million both on seed 21, 3.07 on 22) |

A test guards it: `MeetsAHighBall`. The old pitch fails it (17 of 17 kept at head height), this one keeps 0 of 8.

### Computing cost cut with play unchanged

Software, no rating (29 December 2026). Expected: 110% of the tenth version (`4859ec6`) or less, and every frame and event the same as before, bit for bit.

| | Before (`76d98be`) | Now | Verdict |
|---|---|---|---|
| Cost, 40 minutes of play | 111.1% | **99.5%** | passes |
| Matches of 60 s with every frame, event and count of thoughts the same (seeds 3700001 to 3700064, two kinds of side) | | 64 of 64 | passes |
| Practice tests | | all 52 pass | passes |

- **What went:** a player no longer works out how to explain himself in a run nobody can look into (`explains`; the page and the viewer still do); what losing the ball in each place costs is remembered while only opponents move in his head; so is how far each place is from both goals; and undoing a pictured move copies less.
- **The count itself was mended.** `compare.py --cost` timed one brain for some 15 s, then the other, on a machine whose speed drifts by up to a quarter. Now they take turns match by match. The same brain against itself: 100.5%. The older counts of 107% to 118% carried that drift; the limit has not moved.
- `test_a_moment_is_put_back_exactly` now also checks that what is remembered is never out of date. A version that forgets to forget fails it.

### Playing a ball first time (practice pitch, 8.2)

Asked by the user on 29 December 2026. **Fixed before the run that counts** (seeds 3820001+; tried out on others). Until now a man on the practice pitch brought every ball under control first. Now, while it is on its way, he pictures the moment it reaches him: what he could do with it there and then, less cleanly the faster it comes and the worse his touch, beside having it under control .45 s later (.25 for the touch, .2 for the leg to go back, the pitch's own times). It takes the same doubt to change his mind as anything else does. No share is set anywhere, nor any distance at which he should do it.

**The strike:** the pitch's own pass, cross or shot, plus what his foot doesn't take off a ball coming at him: the same share, .05 + .35 × (1 − first touch), and direction that a first touch leaves on it. So a ball crossing him turns his pass, one straight at him only changes how hard it goes. He can't do it with a ball above the knee (volleys and headers: step 7), that he made up his mind about less than .2 s before, that somebody has touched since, that is to go more than 1.3 rad from where he faces, or while he still runs the other way at over .64 m/s.

**What real players do** (14 real halves, 7,057 times a man met the ball; position data, read as: gone at over 6 m/s within .4 s, so a poor touch or a block counts too; our old pitch, where nobody could choose it, reads .18 the same way): .31 are played first time, .21 of those from a mate, .51 of those from the other side. For a low ball by how near the nearest opponent is, under 1.5, 1.5 to 3, 3 to 5, 5 to 8 and over 8 m: **.43, .48, .32, .17, .04**; which third of the pitch it is makes no difference (.24, .23, .25). They reach a mate .54 of the time. 60 Bundesliga matches: about .28 of ball actions are without control ([Link and Hoernig 2017](https://doi.org/10.1371/journal.pone.0179953)). A side-foot pass over 20 m with the ball on the move is .18 m less accurate on average than with a still one, 1.00 beside .82 ([Carlsson et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5844211/), 23 Swedish first league women; the speed of the ball isn't given).

| id | Kind | What | Beside it | Asked |
|---|---|---|---|---|
| S1 | software | How far a first-time pass leaves from where he aimed, at first touch 40, 75 and 95, balls at 8 m/s or more | under control .017 rad at passing 75 | falls in that order, and more than under control at 40 and 75 |
| S2 | benchmark | The same at first touch 75 for slow balls (under 4 m/s), what the moving ball adds | Carlsson: .036 rad (.063 beside .051) | .018 to .072: half to twice, for the speed isn't given |
| S3 | benchmark | Share he plays first time, by choice, by the five distances | real falls from .45 to .04 | with a man within 3 m at least twice as often as with nobody within 5 m. The level is told, not asked: the real numbers hold blocks and poor touches |
| S4 | benchmark | The same from a mate and from the other side | .21; .51 | more often from the other side |
| S5 | benchmark | First-time passes that reach a mate | real .54, low balls, clearances and all | told |
| S6 | software | What he expects of them less what comes of them, beside the same for passes he had under control | | no more than .10 further out |
| S7 | benchmark | The first to touch a ball cut out in the other half has it at once (N6) | real .29; ours .80 | told: lower than before expected |
| S8 | software | 128 whole matches, both on the same seeds: goals; offsides; won back in the other half; km | | none worse than chance allows (two standard errors); km no more than 3% over |
| S9 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Results, 29 December 2026.** The run that counts is 128 matches, 3820001 to 3820128. Because S3 came out just short, every other match played with this same version is told too: 3840001 to 3840064 and 3860001 to 3860128, 320 in all, each beside the version before on the same seed. S1 with first touch 40 and 95: 40 matches each (3830001+).

| id | The run that counts | All 320 matches | Verdict |
|---|---|---|---|
| S1 | .133; .060; .045 rad (24, 167 and 49 balls); under control .033 | | passes |
| S2 | nothing that can be seen (31 slow balls) | .021 rad (84 slow balls) | **not shown**: read from the moving ball, a pass he had under control is .033 off as well, twice what the pitch gives it, and that hides the effect. With so few balls .021 proves little either. The pitch's own sum gives .02 to .04 |
| S3 | under 1.5 m .096, then .155, .128, .106, over 8 m .038. Within 3 m .131, beyond 5 m .072: **1.8 times** | .123, .147, .134, .098, .045. .137 and .072: 1.9 times (95% of chance: 1.6 to 2.2) | **fails**: the right way round, not twice |
| S4 | .082 from a mate, .161 from them | .089; .149 | passes |
| S5 | .71 | .69 | told (real .54, clearances and all) |
| S6 | .19 out, .16 for passes under control | .21; .165 | passes. **Both are far out**: he is too sure of his passes in our own matches, most with a man on him (see below) |
| S7 | .77 to .69 | .77 to .72 (690 and 693 balls); nobody clearly has it for 1.6 s .12 to .17 (real .56) | told: lower, as expected; one standard error of the change is .023 |
| S8 goals; offsides | 10.6 to 7.6; 2.6 to 2.6 | 10.6 to 10.0; 2.6 to 1.8 | passes: none beyond chance the wrong way. The first 128 alone showed 3.0 goals fewer, and that was mostly chance |
| S8, told as well: shots | 55.2 to 55.7 | 55.0 to 55.6 | not asked for beforehand; the same within chance (standard error 2.2) |
| S8 won back in the other half; km | .31 to .25; 16.9 to 16.7 | .29 to .27; 16.8 to 16.7 | passes, within chance |
| S9 | all 53 tests pass; 99.8% | | passes |

Read the way the real numbers are read, he now plays .20 first time, .16 before (real .31); for a low ball by distance .32, .25, .22, .18, .09 (real .43, .48, .32, .17, .04).

**The same pass, only the marker moved** (tried out, 96 times each): an 18 m pass along the ground to a man facing it. With one of theirs 1 m behind him he plays it first time 67 times, 2 m 26 times, at 3, 5 and 15 m never. `PlaysItAsItComes` guards 1 m against 15 m.

**Changed after the count:** a ball struck first time now starts to roll at 5/7 of the speed it really leaves with, as every other pass does; before, what his touch left on it was forgotten there. On the first 64 matches again: first time within 3 m .141 (.125), beyond 5 m .071 (.071), goals 9.1 (8.4), offsides 2.5 (1.8), 16.6 km (16.7). The same within chance, so the count above stands.

**Tried and dropped:** one more look just before he commits (on the same 128 matches 1.9 times with it, 2.3 without: chance); counting a man right in front of him as in the way of a pass (no change); picturing the ball under control 1.1 s later, when half of real men have played it, not .45 (then men left alone play it first time as often as men who are marked); thinking a whole second choice through for that later moment (112% cost, no better).

### A body in the ball's way (practice pitch, 8.1, 8.2)

Asked by the user on 29 December 2026: why is he too sure of a pass with a man on him? **Written before the run that counts** (seeds 3950001+; tried out on others). A first count, 3930001 to 3930128, showed a hole: he now chipped a third more balls, and 11% of them hit the man in front, 4% before, for he took a high ball to clear anybody. The same question now holds for high balls over their first 4 m, and those matches became trials. No rating under test; every outfielder 75. "Before" is `72413b2`.

**What real passes do.** So far they were read from positions alone, and that leaves out every pass stopped within 6 m. The event data of the same seven matches has them all: 2,432 low passes from open play that could be found in the positions (some 3,000 of 5,226 passes could be, high ones too; the clocks differ by up to 2 s and were lined up by where the ball was). By how near the nearest opponent was at the kick:

| | under 1.5 m | 1.5 to 3 | 3 to 5 | 5 to 8 | over 8 |
|---|---|---|---|---|---|
| Really came off (163, 585, 571, 491, 622) | .70 | .86 | .90 | .96 | .99 |
| Those he would think of (104, 415, 415, 389, 506): came off | .64 | .85 | .90 | .96 | .99 |
| He expected, before | .80 | .88 | .90 | .95 | .96 |

So real passes fail under pressure too, and he knew it, but for the nearest men. With somebody within .8 m of the ball's way and 2 m of the ball, .42 of 31 came off and he expected .76; on our own pitch .45 of 87 and .91.

**The wrong belief:** he only reckoned with men who could *get to* a ball, and with each of those for .30 at most, for it has to be read. A man who already stands where it is going has nothing to read: it hits him. **Mended:** he also asks whether somebody will be standing within .3 m of its way when it comes by, as far as he can tell. That is sure for a man at arm's length and hardly anything for one far off. It uses the doubt he already has about where men are. The pitch itself is as it was.

| id | Kind | What | Beside it | Asked |
|---|---|---|---|---|
| V1 | benchmark | The same real passes: what he expects less what came of them, by the five distances. Seen before this was written | .16, .03, .00, -.01, -.03 | told |
| V2 | software | 128 of our own matches: ground passes lost within .3 s of the kick with a man within 2 m, a match | before, same seeds | fewer, by more than two standard errors |
| V2b | software | High passes that hit one of theirs within .35 s of the kick, share of them | before .04; first count .11 | no higher than before, by more than chance (two standard errors) |
| V3 | benchmark | The same: how much too sure he is of a ground pass with a man within 1.5 m | before, same seeds; first count .30 to .26, too little to prove | less, by more than two standard errors. What is left is told |
| V4 | benchmark | The mate the real passer chose is his first pick; in his first three (C3) | before | no more than .02 lower |
| V5 | benchmark | Playing it first time (S3): with a man within 3 m beside nobody within 5 m | before; real about 5 times as often | told; 2 was asked |
| V6 | software | Goals; offsides; km; won back in the other half; a ball run with instead of passed | before, same seeds | none worse than chance allows (two standard errors); km no more than 3% over |
| V7 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Results, 29 December 2026** (3950001 to 3950128, both versions on the same seeds):

| id | Before | Now | Verdict |
|---|---|---|---|
| V1 | .16, .03, .00, -.01, -.03 | .07, -.02, -.01, -.02, -.03 | told |
| V2 | .54 a match | .22; change -.32, standard error .08 | passes |
| V2b | .058 of 417 | .065 of 540; standard error of the change .016 | passes |
| V3 | .273 | .232; standard error of the change .034 | **fails**: the right way, too small to prove. In the first count .295 to .255 |
| V4 | .383; .752 | .381; .729 | **fails** by a little on his first three (.023, asked .020). These real passes are the ones read from positions, so none that a man in front stopped is among them |
| V5 | 2.4 times (95% of chance: 1.9 to 3.0); .152 with a man within 3 m | 1.6 times (1.2 to 2.1); .119 | told: **worse**. He now sees what can go wrong with a pass past the man on him, and nothing yet makes bringing it down there look as risky as it is |
| V6 goals; offsides; km | 7.2; 1.8; 16.7 | 8.8 (standard error 1.3); 2.1 (.8); 16.6 (.2) | passes |
| V6 won back; run with it | .27; 9.1 m and 2.3 s a time, tackled .036 of them | .24 (.04); 9.4 m and 2.5 s, .048 (.16 a match on .19) | passes, within chance |
| V7 | | all 54 tests pass; 97.6% | passes |

Told as well: of all ground passes .82 come off, .78 before (real .91). High balls are .17 of his passes, .12 before; with a man within 1.5 m .21, before .12, over 8 m .12 and .10. Real passes: .42 and .14. So he goes the real way there, not far enough.

**What is left of it (V3).** Of his own passes with a man within 1.5 m, .05 now go to that man, .16 are lost near the mate, and .05 run out. With the nearest man 3 to 5 m off .13 are lost near the mate as well, with nobody within 5 m .05. So the rest is not about the man on him: it is who gets to a pass at its other end. That is the next thing to look at.

`SeesABodyInTheWay` guards it; the version before fails it (it expected 1.00 of a pass straight at a man).

**Cost:** asked of everybody it came to 111.4%. Further than 10 m off nobody can say where a man will be well enough for it to matter, so there he doesn't ask.

**Watched:** eight passes with a man within 1.5 m. They go away from him, or over him. One hit a mate who stood in front: he doesn't see his own men in the way yet.

### Watching the ball that is coming to you (practice pitch, 6, 8.3)

Asked by the user on 29 December 2026: why do opponents beat his mate to so many passes? **Written before the run that counts** (seeds 3980001+; found and tried out on 3970001+, 3971001+ and 3972001+). No rating under test; every outfielder 75. "Before" is `1252951`.

**What the comparison says.** 2,003 real ground passes of the same seven matches, stopped ones too, beside ours, put through the same sums:

- **The passer** aims about as real ones do.
- **The receiver:** where no opponent was near enough to be first, .973 of the real passes came off and .887 of ours. With everybody seeing perfectly ours came off as often as real ones do on the same legs and the same way of choosing where to run. So it is what he knows about the ball, not his body.
- **The opponent** who can be first loses the ball for the side .6 to .8 of the time, in real matches .25 to .39.

**Corrected the same evening.** Those real figures took the kick from the event clock, and in some of the real passes the passer still had the ball then, so the ball looked slow and an opponent looked in time. With the kick taken, for real and ours alike, as the last look with the ball at the passer's feet (1,787 real passes, 869 of ours after the mend): an opponent could be first at .044 of real passes and .083 of ours, and then .41 and .67 are lost; no opponent near enough, .98 and .92 come off. So the receiver's gap stands, the opponent's is smaller than it looked, and our passers play **twice as many** balls an opponent can reach.

**The wrong belief:** how much the ball mattered to a man's eyes went by how far off it was *now*. So with a pass on its way to him from 20 m he looked at men instead, and had his eyes on the ball a third of the time. (Corrected on 30 December: these two studies count a look differently, see "Looking round before the pass".) Real players look away for about .44 s about .44 times a second as they wait for the ball (Jordet 2020, 10.3389/fpsyg.2020.553813; Aksum 2021, 10.1371/journal.pone.0244118), so about a fifth of the time, and people who watch a ball longer catch more (10.1371/journal.pone.0119445). **Mended:** a free ball that he reckons he will meet before his mates matters to him as much as one at his feet. No new number.

| id | Kind | What | Beside it | Asked |
|---|---|---|---|---|
| W1 | benchmark | Share of the time a ground pass is on its way, from .3 s after the kick, that the mate who gets it has his eyes within 10 degrees of it; within 41 | trials .37 and .64, now .63 and .82; real about .8 (over 41 degrees is away) | within 41: .7 to .9 |
| W2 | benchmark | Over his last 10 s before he gets it: looks away a second | real .44, before .33 | told; he must still look round: at least .25 |
| W3 | benchmark | Ground passes no opponent could be first to: share that come off | before, same seeds; real .973 | more, by over two standard errors |
| W4 | benchmark | All ground passes: share that come off | before; real .91 | told |
| W5 | benchmark | In a real passer's shoes (C3): first pick; first three | before | no more than .02 lower |
| W6 | software | Goals; offsides; km; won back | before, same seeds | none worse than chance allows (two standard errors); km no more than 3% over |
| W7 | benchmark | Playing it first time (S3), and how sure he is with a man within 1.5 m (V3) | before | told |
| W8 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Counted twice.** The review of #120 found a mistake in the first version: a ball he could not reach at all counted as one he was going to meet. Mended, and counted again on the same matches; and because the gain on W3 shrank, W3 and W6 also on 256 fresh ones (3985001 to 3985256), both versions. The table below is the **first** version, the one after it the version that is kept.

**First version, 29 December 2026** (3980001 to 3980128, both versions on the same seeds; W1 and W2 on the first 32):

| id | Before | Now | Verdict |
|---|---|---|---|
| W1 | within 10 degrees .41; within 41 .67 | .65; .82 | passes |
| W2 | .36 looks away a second, .51 s each | .27, .53 s each | passes the lower limit, but it moves **away** from the real .44 |
| W3 | .887 of 1,813 | .907 of 1,856; change +.019, standard error .0105 | **fails** by a hair: 1.8 standard errors, 2 asked. Two trials before went the same way (.887 to .908 on their seeds) but don't count |
| W4 | .820 | .840; standard error .013 | told |
| W5 | .381; .729 | the same | passes, but says little: he is given everyone's place there |
| W6 goals; offsides; km | 9.1; 1.6; 16.6 | 8.6 (standard error 1.7); 1.1 (.7); 17.0 (.2) | passes: km 2.7% over, 3 allowed. That rise is more than chance |
| W6 won back | .23 | .29 (.03) | passes |
| W7 first time with a man within 3 m | .128; 2.2 times as often as in the open | .091 (.015); 1.6 times | told: **worse**, and more than chance |
| W7 too sure within 1.5 m | .286 | .224; standard error of the change .033 | told: better, not proven |
| W8 | | 55 tests pass; 102.4% | passes |

**The version that is kept:**

| id | Before | Now | Verdict |
|---|---|---|---|
| W1 | within 10 degrees .41; within 41 .67 | .67; .85 | passes |
| W2 | .36 looks away a second | .29 | passes the lower limit; further from the real .44 |
| W3 | .887 on the first 128; .893 on the 256 fresh | .897 (+.009, standard error .010); .907 (+.013, standard error .007) | **fails** where it was to be counted. On all 384 together +.012, 2.2 standard errors: a small gain, most likely real |
| W4 | .825 on the 256 fresh | .844; standard error .008 | told |
| W6 goals; offsides; km | 9.1; 1.6; 16.6 on the first 128. 9.6; 2.2; 16.9 on the fresh | 7.6 (1.5); 1.1 (.6); 17.1 (.2). 10.3 (1.2); 1.7 (.6); 16.8 (.1) | km 3.4% over on the first, 3 allowed: **fails**; .7% **under** on twice as many fresh ones, so he doesn't run more |
| W6 won back | .23 | .23 | passes |
| W7 first time within 3 m; too sure within 1.5 m | .128; .286 | .103; .256 | told, both within chance |

**What the looking costs.** When the ball reaches him he is 2.3 m out about mates within 25 m, 2.0 before, and 2.1 about opponents within 10 m, 1.8 before (96 matches, standard errors .04 and .1). So it is a real trade. He doesn't pay for it afterwards: he loses the ball within 2 s in .011 of cases (.015 before), and his next ground pass comes off .815 (.809). All of the drop in looking round is while the ball is on its way to him: .55 a second before, .34 now, real about .44 over the last 10 s. **Before** the kick it is .27, before and now: that is where real men look round more, and this mend has nothing to do with it.

**The drop in first-time play** (first version) isn't because he no longer sees the man on him: as the ball arrives he is .92 m out about an opponent within 3 m, .99 before (halfway value, 93 and 73 cases). Why he does it less isn't found. It belongs with what he thinks a touch under pressure risks, which stays open.

**What is left at the receiver's end:** .903 over 384 matches beside the real .973. With everybody seeing perfectly nearly all of that goes, so it is mostly knowing where ball and men are. On trial seeds, with the first version, seeing the ball perfectly on top of it gave .918, and men too .951. Two smaller things, seen in single moments and not counted: he thinks he turns and runs back quicker than he does (up to .35 s), and after just missing a ball he sometimes gives it up.

`test_he_watches_a_ball_that_is_coming_to_him` guards against the old fault only, at 10 degrees (the version before gives .48, over .58 asked); W1 itself is counted, not tested.

**Watched:** twelve ground passes before and now. His eyes go to the ball and he runs to its way; he still glances round. Three of twelve went to an opponent, each time a man who got to a long ball first.

### Balls an opponent can reach (practice pitch, 7.3, 8.1, first touch)

Asked by the user on 29 December 2026: why do opponents turn reachable passes into possession so often? Keep expecting, deciding, contact and first touch apart. Looked into only, **nothing changed**, so there are no checks with a limit. Real: 1,787 ground passes of the seven matches, the kick taken as the last look with the ball at the passer's feet. Ours: 869 (64 matches), read the same way, 5 looks a second. "Can be first": by his own sums (`soon`) he is on the ball's way in time, and before any mate.

| Step | Real | Ours | Read as |
|---|---|---|---|
| Passes where an opponent can be first | .044 (78) | .083 (72) | **twice as many are played** |
| He gets within 1.5 m of the ball before a mate | .47 | .58 | the same within chance (standard error .06 each): expecting and deciding to go are about right |
| Then the ball is lost | .81 (36) | .95 (42) | ours lose more |
| Then his side has it 1 s later | .67 | .93 | first read as a touch that is too clean (standard errors .08, .04). **Not borne out** by 430 real balls cut out: see [below](#the-first-touch-beside-3427-real-ones-practice-pitch-82) |
| He doesn't get there; lost all the same | .05 (41) | .27 (30) | the receiver's end |
| All of them: lost | .41 | .67 | |

**Expecting isn't too good.** Opponents read a pass from how the passer shapes. Real players hardly can .4 s before the kick (55 to 64% right between two sides, 80 to 90% at contact; 10.3390/sports6030073). Ours know it before the kick in .40 of passes, over .4 s before in .16. But passes given away long before are lost no more often than those settled on .2 s before (.15 and .13 of 108 and 538), so that isn't it.

**First touch.** On the practice pitch every first touch of a ground ball, 1,691 of them, came with the ball .84 to .9 m from the man's middle: he has it the moment it is within a leg's reach. With a first touch of 75 a ball coming at him slower than about 53 km/h never just comes off him. Opponents kept .79 of the balls they cut out and played .21 first time. This was first taken for a fault that hands opponents the ball; the next part tests that and finds it isn't.

**Why twice as many are played.** In a real passer's shoes, seeing everybody, he judges these very balls right: he expects .58, .62 came off. In our own matches he expects .83 and .41 come off. Put at the same spots with everybody where they truly are he would expect .71. So about a quarter of the gap is not seeing the men right, and the rest comes after the kick: a kick that strays, and the mate's own misses.

### The first touch beside 3,427 real ones (practice pitch, 8.2)

Asked by the user on 29 December 2026: make the first touch at full stretch more real if the detailed engine, research and physical tests support a small change; if not, write it down and look at the risk of taking a touch under pressure. Looked into only, **nothing changed**, so there are no checks with a limit.

**How it was read.** Every first touch of a ball on the ground coming at over 5 m/s, in all seven real matches at 25 looks a second (the raw positions, not the 5 a second used elsewhere), and 124 of our own matches read the same way at 24 (3996001 to 3996064, 3997001 to 3997060). A touch is a change of the ball's velocity, speed and direction taken together as the length of the difference, of over 3 m/s from .16 s before to .16 s after, with a man within 2.2 m; a ball at 5 m/s that only turns does so from 35 degrees on. "Stays on it": the ball's speed beside his, .16 s later, middle value. "Kept": it doesn't leave at over 8 m/s. Real speeds are smoothed, and a real man often pushes the ball where he wants it, so what stays on it isn't all error. ± is one standard error.

| | Real | Ours |
|---|---|---|
| Ball from his middle at the touch, 10th, 50th and 90th in 100 | .22, .54, .78 m | .84, .90, 1.04 m |
| Free, ball would pass under .4 m from him: stays on it, m/s; theirs 1 s on | 1.9; .02 | 1.1; .02 |
| .4 to .7 m | 1.6; .03 | 1.2; .03 |
| **.7 to 1.1 m, at a stretch** | **1.5 ±.1; .05 ±.02** (138) | 1.2; .01 (95) |
| Free, standing; coming to it; across; running away from it | 1.6; 1.8; 1.9; 1.8 | 1.2; 2.0; 1.5; .8 |
| Free, closing at 3 to 6, 6 to 9, 9 to 12, over 12 m/s | 1.7; 1.7; 1.7; 1.9 | .7; 1.1; 1.6; 2.4 |
| **Opponent within 1.5 m; 1.5 to 3 m; over 5 m: stays on it** | **3.3 ±.3; 2.5 ±.2; 1.7** | 1.5; 1.2; 1.1 |
| Kept with an opponent within 3 m: theirs 1 s on | .18 ±.02 (258) | .13 ±.02 (225) |
| The same, 3 to 5 m | .09 ±.02 | .04 ±.01 |
| **Cut out: his side has it 1 s on; the other side** | **.60 ±.02; .10** (430) | **.65 ±.03; .10** (297) |
| Leaves at over 8 m/s with an opponent within 3 m; 3 to 5 m; over 5 m | .52; .37; .11 | .20; .15; .06 |

**A stretch costs real men almost nothing.** Nor does the way they run, and the speed of the ball hardly does. Of real balls that would have gone by .8 to .9 m from a man's middle .88 are touched, 1 to 1.2 m .71, 1.2 to 1.5 m .46 (.96 and more under .8 m). So a leg's reach of .9 m isn't too long either.

**The detailed engine says the same about speed, rating and body direction. Full stretch it doesn't test.** Run with `ball/strikes.py` (`touch_spread`, composure 75) on the body of `native/physics/receiving.cpp`, a ball along the ground .15 m aside of a standing man; the scripts were for this once and aren't kept, so take it as provisional. The share of a ball's speed that stays on it, middle value of 40 tries at 6 and 11 m/s: first touch 40, .21; 75, .08 to .09; 95, .04. The practice pitch: .17, .09, .05. Turning the man by 45, 90, 135 or 180 degrees leaves it at .07 to .10. It has no cushion at full stretch to copy: a man there receives only a ball that comes onto his body, up to about .3 m aside. So what a stretch costs rests on the 138 real touches alone. A touch made worse by stretch or by body direction would have been made up.

**So the earlier reading was wrong.** It rested on 36 real and 42 of our own balls (.67 and .93). With 430 and 297 the gap is gone.

**A man close by is what costs,** and the detailed engine has a term for it that the practice pitch leaves out: up to a quarter more spread at composure 75. Tried on a copy: with an opponent within 3 m the ball is theirs within 1 s as often as before (.14 of 203 beside .13 of 187, the same 40 matches). Twice the spread, a made-up size, changes that no more (.14 of 196). Left out: it would add code whose effect nobody could check.

**Told:** our men take the ball .36 m earlier than real ones, who let it come unless they are hurried. With nobody near it costs nothing.

**The risk of a touch under pressure.** About right from 1.5 m on. Under 1.5 m he may be a little too sure (.06, two standard errors), which these numbers can't settle; it stays open and nothing is taught:

| Opponent, m | He expects to have it still .45 s on | He has (64 matches) |
|---|---|---|
| under 1.5 | .91 | .85 ±.03 |
| 1.5 to 3 | .94 | .95 ±.02 |
| 3 to 5 | .96 | 1.00 |
| over 5 | .99 | 1.00 |

Afterwards he is too sure of his pass, but as much so when he plays it first time (within 1.5 m: expects .94 and .69 come off under control, .89 and .55 first time, 22 balls). So that doesn't tip him towards the touch. Making him fear it more than it costs would be a false belief put in to reach a share. **Playing it first time under pressure stays open**, and neither the touch nor its risk is the cause.

**Found on the way: our men don't arrive with the ball.** At the moment of the touch, of opponents within 5 m .65 of real ones close at over 3 m/s, ours .34 (1,120 and 705 cases); within 3 m they come at 3.2 ±.1 and 2.0 ±.2 m/s on average. That isn't why ours seldom play it first time: they do so .22 of the time when a man within 3 m comes that fast and .20 when he hardly moves. Not looked into yet (8.4, 3.1).

### Arriving with the ball (practice pitch, 8.4 with 3.1)

Asked by the user on 29 December 2026: do defenders underestimate the danger, react too late, or misjudge where the receiver will meet the ball? They must weigh pressing, covering and holding, never be made to close down. Written on 29 December 2026 after the trials below and **before the counting run**. Before is `06b69c8`.

**What was seen first.** 3,774 real passes along the ground at 25 looks a second (seven matches) beside our own. Followed: the man nearest to where the ball will be met, from the kick to the touch.

| | Real | Ours |
|---|---|---|
| Comes at the spot, m/s, at the kick, half way, at the touch (10 to 15 m off it) | 1.2, 2.3, 2.3 | .6, 1.1, 1.1 |
| Over 3 m/s at the touch | .38 ±.01 | .17 ±.01 |

- **Late?** No. Both begin to speed up in the first quarter of the flight.
- **Wrong about where or who?** No. A third of the way through, he has the right receiver in .82 to .89 of cases and the spot .8 to 1.5 m out.
- **The options.** With the ball loose he weighed: carry on, stand, go to his place, 16 steps round him (5 m at a jog, 15 m at a run), and get the ball himself. Closing the man down was only ever weighed once that man had it. So he never compared it. That is what is mended: the same two options, right at him or 2 m goal side of him, at the spot and moment he expects.
- **Tried and dropped:** picturing himself at the moment the ball arrives rather than .9 s on (no change). Giving the options to everybody: then two or more came in .29 of passes (real .13). So a man weighs it if he expects to be there no later than any mate, by the picture he has.
- One of ours in the place of the real man, the other 21 real, 582 passes in the first 14 s of an attack: over 3 m/s at the touch .20 before, .29 with it, real .34. The next nearest: .27, .31, real .30.

**Checks.** New passes: those played later than 14 s into an attack in the same real matches (358, not looked at before). New matches: seeds 4001001 on. All ours 75. Real: this project's seven matches.

| id | What | Real | Asked |
|---|---|---|---|
| X1 | One of ours in the place of the nearest man, new passes: over 3 m/s towards the spot at the touch | counted with it | more than before by over two standard errors of the pairs, and within .08 of real |
| X2 | The same, the next nearest man | counted with it | within .08 of real |
| X3 | He judges, and isn't made to: he comes at under 3 m/s | | in more than half of X1's passes |
| X4 | X1's passes: he comes more often when the real man came than when he didn't | | yes, by over .10 |
| X5 | Own matches (128): the nearest man at the kick over 3 m/s at the touch | .38 | more than before by over two standard errors. How near to .38 is told, not asked |
| X6 | Own matches: two or more from within 10 m of the spot at over 3 m/s | .13 | no more than .18. **The trial gave .23 (before .16), so expected to fail** |
| X7 | Real attacks, all eleven ours, the half kept aside (D1 to D8): men goal side; second man | | no worse than before by over .2 men, .5 m |
| X8 | Own matches (120, `practice.compare --all`): goals, shots, behind the defence, offside, passes that come off, running | | told; none further from real by more than chance between batches |
| X9 | Cost (`--cost --all`) beside `4859ec6` | | 110% at most |

**Counted twice.** After the first count the new software test showed a mistake in the code: a man who could be first to the ball somewhere took his mates for 1.2 s later than they were, for this too, so two could each think they were nearest (17 of 48 runs, 1 or 2 after the mend). The limits stayed. X1 to X4 were counted again on the same 358 passes, so for the mended code those are no longer unseen; X5 and X6 on new seeds (4101001 on).

| id | First count | **Mended code** | |
|---|---|---|---|
| X1 | .21 to .31, real .35 | **.21 to .30 (+.089 ±.021), real .35 (.045 ±.031 short)** | passes |
| X2 | .21 to .27, real .23 | **.26 (.025 ±.032 over)** | passes |
| X3 | .69 | **.70** | passes |
| X4 | .42 and .26 | **.44 and .23** (before .28 and .18) | passes |
| X5 | .178 to .243 | **.166 to .232, ±.011**; within 5 m at the touch .33 to .39, real .69 | passes; real .38 still far off |
| X6 | .159 to .207 | **.166 to .184 ±.009** | **fails**, by a hair |
| X7 | 6.50 to 6.46 men; 9.63 to 9.37 m | **6.49; 9.51** (real 6.82; 10.20) | passes |
| X8 | | goals 9.2 to 12.2, beaten 33 to 41 over 120 matches of 2 minutes; distance from real .348 to .344 | see below |
| X9 | | **106.4%** (before 102.7%) | passes |

**X8, the goals.** Going in fast can get a man beaten, so goals, shots and beaten were counted again on 300 new pairs of matches (4201001 on): goals a match .49 to .44 (-.05 ±.06), shots 2.41 both, beaten 1.41 to 1.33 (±.10), tackles won .86 to 1.05 (+.18 ±.09), offside .13 to .10, running the same. So the rise was chance.

**Why own matches gain less than one man among real ones** isn't known. Whoever stands nearest at the kick is often going the other way, and others are sooner there. Left open. X6 waits for step 6 (user, 30 December 2026); its limit stays.

### Looking round before the pass (practice pitch, 6)

Looked into on 30 December 2026, at the user's request: do our men undervalue information, overvalue watching the ball, or misunderstand what they need to know? Code `0831b20`. No brain change was made, so there are no limits to pass; everything here is told.

**The gap was mostly in our counting.** We set our looks of over 41 degrees from the ball beside Jordet's .44 a second. The 41 comes from Aksum 2021, whose glasses lost the ball there. Jordet 2020 counted by eye every turn of the face away from the ball and gives no angle. The same looks of ours, counted at other angles (1,081 balls, seeds 5011001 to 5011090, 2 minutes each, with a script for this once; `python3 -m practice.experiments seeing`, 96 matches of 1 minute, gives .43, .36 and .30 for 20, 30 and 41 on 602 balls):

| Away from the ball by more than | 15 degrees | 20 | 25 | 30 | 41 | 60 |
|---|---|---|---|---|---|---|
| Looks away a second (±.01) | .48 | .43 | .40 | .36 | .30 | .21 |

- Jordet: .44, spread between balls .30; ours at 20 degrees .43, spread .30. The angle at which a person watching film sees a face as turned away isn't known, so .36 to .43 is as close as this can be put. "Fewer than real players" is not shown.
- Aksum, at 41 degrees: 869 looks in 60 recorded minutes of four midfielders, .24 a second, more if the time the ball was dead is taken off, which isn't given. Ours in midfield .31. Each lasts .40 s, ours .51.
- By how near an opponent is, at 20 degrees: 0 to 1 m .41, 1 to 2 .44, 2 to 4 .49, 4 to 8 .45, over 8 .37. Real: fewest at 0 to 1 m, rising to about 4 m. Same shape, but the first is within chance.
- By place: centre backs .51, midfield .44, full backs .39, wingers .35, **striker .49, where real forwards look round least**. Not solved, known since the eighth version.

W2 and the .27 "before the kick" in the parts below used the same comparison. Their before and after stand, being counted alike. How far they are from .44 does not.

**Do they undervalue information?** One side gave the ball another weight, the other side the present one (4); 160 matches of 2 minutes each, the same seeds. The side in that seat has it .53 of the time and plays 1.5 more passes even when both are alike, so read against the third row.

| Weight of the ball | Looks a second (41 degrees) | Has the ball (±.01) | Passes more than the other side (±.4) | Passes that come off, both sides | Their passes it wins, more than the other side (±.12) | Shots more (±.13) |
|---|---|---|---|---|---|---|
| 1 | .55 | .52 | 1.7 | .710; .707 | **-.38** | -.04 |
| 2 | .45 | .52 | 1.3 | .713; .704 | -.01 | .20 |
| 4, now | .30 | .53 | 1.5 | .722; .708 | .14 | .30 |
| 8 | .18 | .53 | .7 | .723; .722 | .08 | .26 |

Goals and tackles show no order. Looking round half as often again or nearly twice as often gains nothing that can be seen, and at nearly twice as often the side wins fewer of their passes (.38 fewer than the other side, where a side with the present weight wins .14 more in that seat: .52 between them, ±.17, three standard errors), so taking the eyes off the ball has its price. An advantage under about .03 of possession would be missed. It teaches him little more: mates 2.4 to 2.0 m out as he gets it. Seeing everybody perfectly is another matter: next pass comes off .77 (.71), and he plays it after .7 s instead of 1.9.

**Do they misunderstand what they need to know?** No sign of it. Who counts for him .9 s before the pass is ranked much as it is once he has the ball (.71, half way .84; 165 balls). He is no less ready for the ball than he should be: the chance he gives of being next is .18 on average, .10 are. The four men his choice will hang on he knows twice as well as the rest (1.5 and 2.9 m out).

**Does he know how stale his picture is?** In seven real matches, how far men end up from where they were heading is what he thinks, within 17% after 2 and 3 s; after 1 s he fears a little too much for men far from the ball. On our pitch they stray a third or more further, because our matches are run faster (known, open).

**Do they overvalue the ball? A little.** How far a ball at somebody's feet is from where it was heading, m:

| Not seen for | .4 s | .6 | .8 | 1 | 1.4 | 2 |
|---|---|---|---|---|---|---|
| He fears | 1.35 | 2.5 | 3.8 | 5.3 | 8.8 | 15.1 |
| Seven real matches | 1.16 | 2.1 | 3.1 | 4.2 | 6.5 | 9.8 |
| Our pitch | .96 | 1.7 | 2.4 | 3.3 | 5.1 | 7.9 |

`KICK` in `practice/mind/sight.cpp` is 14; 11 fits the real balls. Tried on a copy: .30 to .31 looks a second, within chance. Too small to be the cause and nothing to gain that can be counted, so it was left and is written down here.

### Risky passes (practice pitch, 8.1, 6)

Looked into on 30 December 2026, at the user's request: do our men misjudge opponents' reach, make too little of what they don't know, overvalue the reward, or lack better passes? Code `9f004c3`. No brain change was made, so there are no limits to pass; everything here is told. "Risky" means that by the brain's own running sums an opponent can be on the way of a ground pass before the first mate. "Worth" is in thousandths of a goal, by the brain's own sums. Counted with scripts for this once, on own matches of 2 minutes and the seven real ones.

**Where the risky ones come from** (counted in the same way from the ball as struck; real: the seven matches; ours: 180 practice matches for each column, seeds 7003001 to 7003080 and 7004001 to 7004100):

| Ground passes | Real | Ours | Ours, everybody seen perfectly |
|---|---|---|---|
| Counted | 1,787 | 2,452 | 3,421 |
| Risky | .044 ±.005 | .081 ±.006 | **.048** ±.004 |
| Risky ones that come off | .59 ±.06 | .38 ±.03 | .42 ±.04 |
| The others that come off | .966 | .892 | .949 |
| All that come off | .950 | .851 | .923 |

- So nearly all of the extra risk goes when nobody is seen wrong. In the last column all 22 see perfectly; asked in the very moments of our own matches, with only the passer seeing all, he picks a risky one .047 to .049 of the time. The choosing itself, with the same reach, reward and mates, takes about as many risks as real men. In real passers' places, seeing all, the brain picks a risky ball .067 ±.008 of the time: a little more than they did.
- The extra risky balls make up about a third of what our passes lose beyond real ones (.032 of .099). **Two thirds are lost on passes that looked safe.**

**Reach.** Of the likeliest opponents with so much time to spare, this share really cut the ball out:

| To spare | 0 to .2 s | .2 to .5 | .5 to 1 | over 1 s |
|---|---|---|---|---|
| Real | .17 | .28 | .33 | .31 |
| Ours (34, 23, 18, 10) | .44 | .39 | .44 | .30 |

The brain's highest is .30, which fits real matches. On our pitch opponents cut out more, as found on 29 December. Teaching him that would go against the real evidence.

**What he doesn't know.** 1,563 choices, kick-offs left out (seeds 7002001 to 7002090). Half of the opponents are within 1.30 m of where he thinks (he expects 1.27), of the mates 1.27 (1.33). Opponents he hasn't seen well for a while are further out than he expects (2.66 m, 2.15), and far misses come more often than he allows for.

- All the passes he weighs are worth a little **less** to him than they are (by .45). The one he picks is worth 1.3 **more** to him than it is (±.1): the pass that his mistakes flatter most is the one that looks best.
- Being less sure of the opponents near the spot doesn't go with that. For a pass that looks good to him, doubt about them doesn't make it truly worth less than he thinks. So counting his doubt more would not pick out the bad ones.

**Better passes.** Mates he can reach safely: 3.9 (real 3.1); of them forward 2.2 (1.6). No safe one forward: .22 of the time (.29). When he plays a risky one: 2.6 safe ones, 1.2 forward, none forward .47.

**What kind of choice it was.** 3,189 ground passes, 291 of them (9.1 in 100) risky at the moment he decided. "Clearly better" is by more than 2 thousandths, seen perfectly:

| In 100 ground passes | Ours | Everybody seen perfectly (927) |
|---|---|---|
| He knew, and it was still the best or nearly: a calculated risk | 1.7 | 5.3 |
| He knew, but something clearly better was on | 3.3 | 1.9 |
| He didn't know an opponent could get there | 4.0 | .4 |

Only .05 to .10 of the risky ones were not his own favourite as he saw it. Of the passes that were risky as he struck them, about a third were not when he decided: men had moved on.

**Not settled:** why our opponents get so much from a ball they can reach; why safe-looking passes are lost (of those lost with over .6 s to spare .46 go out of play, with .3 to .6 s .25); whether real passers see better or have mates who move in time.

### Safe passes (practice pitch, 6, 8.1)

Looked into on 30 December 2026, at the user's request: why do passes that look safe fail more often here than in real football? "Safe" means that by the brain's own running sums no opponent can be on the ball's way before the first mate; here also that a mate can be on it in time.

Three faults were found that are no human mistakes:

1. **His aim jumped.** A man going for a loose ball weighs spots on its way up to 1.4 m apart, and picked the surest afresh 120 times a second. So his aim jumped back and forth between two of them, and his legs spent their strength on turning. Mended by taking the spot between them where he is surest.
2. **After a goal nobody knew where anybody was.** The pitch puts all 22 back at once, but what they believed was left as it was, with the ball still in the net. Mended by letting them have a look round, as they already do at the start.
3. **He backed off with the ball.** (Found by watching play after the first two were mended and counted.) Every spot further on gave him a little more time in hand, so a man already on the way of a slow ball kept retreating before it, for up to 6 s. The sum left out that the ball hasn't gone past yet: once he stands there he can't be late. Mended by dividing by the chance of that. No new number.

**Checks, fixed before counting.** Before is `c3402ed`. The first two mends were counted on seeds 7100001 to 7100320. Y4 and Y5 were added with the third, and then everything was counted again on fresh ones, 7500001 to 7500320, both versions on the same seeds, two minutes each. That second count decides.

| | Kind | What | Expected | Limit |
|---|---|---|---|---|
| Y1 | software | Standing 16 to 24 m off, a pass going by 2 to 4 m beside him, everything seen: his speed .6 s after he sets off. Flat out in a straight line his legs give 3.5 m/s. Before, on 120 trial runs, 2.46 | more | at least 2.7 on fresh seeds |
| Y2 | benchmark | Safe ground passes that come off | real .977 | no fewer than before beyond chance; more is hoped for, but replaying 956 passes promised only +.003 ±.006 |
| Y3 | benchmark | All ground passes: share risky; come off | real .044; .950 | told |
| Y4 | software | A pass of 6 to 12 m going by 1 or 2 m beside a mate who stands or runs the same way, nobody else near, everything seen: s from when it is first within 2.5 m of him until he has it. Before, on 108 trial runs, 1.75 (now 1.16) | less | at most 1.4 on fresh seeds |
| Y5 | benchmark | Safe ground passes where a mate gets within 3 m and the ball is still not within 1.2 m of anybody .8 s later | real .047; .126 on 80 trial matches with the first two mends | fewer than before |
| Z1 | software | The first time each man thinks after a goal: how far out he has the ball and the other 21 | 0 | all within 3 m |
| Z2 | benchmark | The first kick after a goal reaches a mate | .9 or more (estimate: nobody may come within 9.15 m) | at least .9 |
| Z3 | software | Goals; shots; offsides; km; won back | before | none worse than chance allows (two standard errors); km no more than 3% over |
| Z4 | software | All practice tests; the cost | | pass; 110% of `4859ec6` or less |

**Results, 30 December 2026** (second count, seeds 7500001 to 7500320; ± is two standard errors).

| | Real | Before | Now | |
|---|---|---|---|---|
| Y1 speed .6 s after he sets off, m/s (seeds 11 to 18; again on 7500001 to 7500008) | | 2.41; 2.46 | 2.85; 2.85 | passes |
| Y2 safe ground passes come off | .977 | .916 (3,813) | .918 (3,837) | passes: no fewer. **But no more either**: +.002 ±.014. With over .3 s to spare .931 to .940, ±.012 |
| Y3 risky share; all come off | .044; .950 | .074; .857 | .076; .862 | told |
| Y4 s until he has a slow ball | | 1.78 | 1.15 | passes |
| Y5 a mate gets near and nobody takes it for .8 s | .047 | .133 | .123 | fewer, but within chance (±.016): **not proven** |
| Z1 how far out he has ball and men after a goal, worst, m | | 60 | under 3 | passes |
| Z2 first kick after a goal reaches a mate | | .928 (129 of 139) | 1.000 (135 of 135) | passes; over 4 s before anybody had it 53 times, now 2. The limit of .9 was too easy: the old version meets it as well |
| Z3 a match of 2 minutes: goals; shots; offsides; km for a player over 90 minutes | | .46; 2.6; .13; 17.0 | .44; 2.5; .11; 17.0 | passes. Won back, counted as the ball changing sides: 7.65 before, 8.14 now, .49 ±.32 more often, not worse: probably because more is played: the ball no longer lies still after goals |
| Z4 practice tests; cost | | 56 pass; 106.4% | all 59 pass; 102.6% | passes |

The first count (two mends, seeds 7100001 to 7100320) said the same: safe passes .917 to .920 ±.012, running +1.3%.

**Where safe passes are lost.** 1,452 safe passes from 120 matches (7006001 to 7006120), each replayed from the kick with one thing changed; only the second line on perception changes two at once. ± is one standard error, about .006.

| Kind of error | What was changed | Come off | |
|---|---|---|---|
| | as it was | .913 | real .977 |
| Execution | struck exactly as he meant | -.001 | nothing |
| Receiving | a clean first touch every time | .000 | nothing |
| Anticipation | the best placed mate always goes | +.008 | small |
| Anticipation | aim that doesn't jump, and no backing off (both sides) | +.006 | small; mended |
| Perception | his side sees the ball right | +.028 | the biggest. Ours to keep: people misjudge a ball |
| Perception | all 22 see everything right, with the mends | +.038 | .951 come off |
| Pitch | after a goal nobody knew where anybody was | kick-offs were .036 of these passes and .12 of the losses | mended |
| Pitch | what is left with everything right | .951, real .977 | open: mostly opponents who cut out more than real ones do |

**Looked at and left alone:**

- **A guess taken for certain.** From the kicker's body a man guesses where the ball will go. The guess can be well out, but he is as sure of it as of a ball he saw, so now and then he looks away and goes the wrong way for half a second. Making him doubt it changed nothing on the same 1,452 passes (-.001 ±.005), so it was left out.
- **The keeper's passes from his hands** are lost most (.21) and don't gain when everything is seen right. Not explained; 68 passes only.
- **Running backwards** takes .2 to .5 s longer than he believes. That is the legs of the pitch, and waits for the body.

### Attacks through midfield (practice pitch, step 5: 2.3, 2.4; 3.1, 8.4)

Asked for on 30 December 2026: why do our sides let attacks run through midfield? From the same 942 real moments with the ball 40 to 65 m up, ours get it under control in the other box within 25 s .39 of the time, real sides .09.

**Two wrong beliefs were found, one on each side of the ball:**

1. **A man in front hardly mattered to him far from goal.** Near goal he knew that somebody in front of the man with the ball gives everybody else time to get back. Out there he left it out. In real matches (6,401 moments over 35 m from goal), with 5 or 6 men back in good time, the box is reached within 30 s .18 of the time with nobody in front, .06 with somebody there. Counting the time gained there too tells it better on matches it wasn't fitted to, both ways round (.2929 to .2903; .3230 to .3210; smaller is better), with the numbers he already had. Only the usual count of men goes from 7 to 9, so that an ordinary moment is worth the same as before.
2. **He thought he gets away much faster than he does.** In the first .9 s from standing his legs take him 2.3 m; he reckoned with 3.5 to 4.4. Running towards the ball at 2 m/s and wanting to go back, .4 m; he reckoned with 3.5. So there always seemed to be time left to drop back. The mend tried adds up what his own legs do. No new number. (Tried and left out, see the results.)

**Checks, fixed before counting.** Before is `c03eb66`. Whole matches: seeds 7700001 to 7700320, both versions, two minutes each. Real moments: seeds from 5000.

| | Kind | What | Expected | Limit |
|---|---|---|---|---|
| AA1 | software | How much further he thinks he gets in .9 s than he does, m, mean. Before 1.02 | 0 | under .5 |
| AA2 | software | 45 m up: worth of having it with a man in front, as a share of the same with him behind. Before .64 | real chance of the box .063 to .18 | under .55 |
| AA3 | benchmark | From the 942 real moments, 6 s on while still theirs: the ball, m up; men goal side | 56; 7.5 | 65 or less; 5 or more (before 71; 4.3) |
| AA4 | benchmark | From there: under control in the box within 25 s | .09 | fewer than before beyond chance |
| AA5 | benchmark | The same: still theirs after 6 s | .73 | no fewer than before beyond chance |
| AA6 | benchmark | Not timid: J2, the ball up 7 s after winning it deep | 17.5 | 12 to 23, as J2 |
| AA7 | benchmark | Picks the real passer's mate first (J8) | | as often as before within chance |
| AA8 | software | Whole matches: goals; shots; offsides; won back; safe passes that come off; km | before | told, except: offsides 5 a side in 90 minutes or fewer, safe passes no fewer beyond chance, km no more than 3% over. Fewer goals and shots are expected: real 1 to 1.5 goals |
| AA9 | software | All practice tests; the cost | | pass; 110% of `4859ec6` or less |

**Results (30 December 2026).** Both mends together were counted first (seeds 7700001 to 7700320), then the first one alone on the same seeds. **Only the first is kept.** The second is true, but how much running costs a man was fitted while he had the wrong belief: with it he runs 1.5 km more than with the first alone, and it stops no more attacks. It needs that fitted again, so it is a step of its own.

| | Real | Before | First mend (kept) | Both | |
|---|---|---|---|---|---|
| AA1 | 0 | 1.02 | not mended | .24 | belongs to the second |
| AA2 | | .64 | .50 | .50 | passes |
| AA3 ball, m up; goal side | 56.0; 7.5 | 70.0; 4.4 | 58.7; 6.2 | 59.8; 6.1 | passes |
| AA4 | .09 | .39 | .33 ±.02 | .29 | passes, still far from real |
| AA5 | .73 | .61 | .65 | .62 | passes |
| AA6 | 17.5 | 18.0 | **9.8** | 8.0 | **fails** (limit 12) |
| AA7 first; first three | | .377; .737 | .369; .734 | | passes |
| AA8 goals; shots, a side in 2 minutes | | .40; 2.42 | .42 ±.05; 2.13 ±.10 | .34; 1.98 | told |
| AA8 offsides; safe passes; km | 1.7 a side in 90; .977; 13.4 | .10; .925; 17.1 | .09; .933; 15.7 | .10; .925; 17.2 | passes |
| AA8 all passes that come off; those an opponent can be first to | .95; .044 | .860; .086 | .885; .064 | .872; .072 | told |
| AA8 ball a mate could have had, not taken | | .116 | .137 ±.007 | .140 | told, a little worse |
| AA9 tests; cost | | | 60 pass, one after its setting changed (below); 103.1% | | passes |

- **AA6 is a real miss, and the limit stays.** It starts from 286 real moments. In 64 of our own matches (seeds 7800101 to 7800164) it shows far less: while still theirs 7 s after winning it 10 to 45 m up, the ball is 14.2 ±1.4 m further (before 19.6 ±1.5, real 17.0 ±1.5), and the keeper has had it in .11 (.09; real .14).
- **It is not because the belief is wrong there.** With the men back in good time held the same, somebody in front lowers the real chance of reaching the box by about two thirds in the first 8 s after winning it (log -1.07 ±.36) and by nearly half later on (-.61 ±.27; 8,127 moments, 584 half-minutes drawn again). Letting him count it only for running with the ball, not for passes, gave 11.5 m: left out.
- **How sure:** counted in whole half-minutes, not single moments, the new sum tells it better by .0016 ±.0012 overall and .0041 ±.0023 just after winning it, and no better in settled play. So that a man in front matters is sure; that this exact size is best is not.
- **The gain comes from the side with the ball.** With the belief on one side only, all of it shows when the attackers have it. Our defenders hold nobody up any better, so AA4 stays far off.
- **One practice test changed its setting, and its limit got stricter** (`test_somebody_about_to_take_it_off_him_is_on_his_mind`): it is about a man on the ball, but from 2.2 m behind him the opponent had already taken it before he looked, before this change as well, and it passed by luck (1.88 to 1.72). There he now starts 3.4 m off, and the test checks first that the man still has the ball. **Does it still do its job?** (Asked by the user, 30 December.) Moved like that alone it did not: the brain was broken in four ways and it passed all four, where the old one had caught three, thanks to the spot where the ball was already lost. So it now asks how much more he counts from close by, 1.35: as built 1.53, 1.57 and 2.54 in its three directions. With whoever could take the ball off him left out 1.15, with that turned round .60, with nearness left out .70, with both left out .31. It now catches all four; the old one missed the first.

### A runner and the man in front of him (practice pitch, 3.1, 7.2, 8.4)

Looked into on 30 December 2026 with the brain of #127. **A search for causes, not a test of a mend: no limits were fixed beforehand, and nothing in the brain changed.** A meeting: a man runs with the ball at over 3 m/s towards goal, 10 to 85 m from it, and an opponent is in front of him within 2.5 m. Real: seven matches, 240 meetings. Ours: 128 matches of 2 minutes (258 meetings) for the first row, 64 for the others, seeds from 7630001. "Box": from the 942 real midfield moments of AA4, within 25 s, seeds from 5000. Chance: about ±.05 on the shares of the 64, ±.015 on the box.

| | Past him after 1.2 s | Ball lost in 1.2 s; 2.4 s | Runner's next second, m | Tackles won; missed, both sides in 2 minutes | Box |
|---|---|---|---|---|---|
| **Real** | .23 | .17; .30 | 3.4 | .6; .3 | .09 |
| **Ours** | .60 | .05; .13 | 4.5 | 1.0; 1.2 | .33 |
| Sees everything exactly | .65 | .01; .13 | 3.8 | .6; 1.2 | |
| Tackling 99 for everybody | .62 | .08; .17 | 4.6 | 1.2; 1.1 | |
| Knows his own legs | .57 | .07; .14 | 4.1 | 1.1; 1.5 | .29 |
| Trial: made to go back with him | .38 | .04; .13 | 4.5 | 1.0; 1.2 | .34 |
| Trial: made to go in within 1.8 m of the ball | .66 | .14; .20 | 3.8 | 1.9; 4.0 | .30 |
| Trial: both | .55 | .18; .26 | 4.2 | 1.7; 3.8 | .29 |
| Belief: the ball comes to him | .58 | .04; .15 | 4.5 | 1.2; 1.9 | |
| The same, and his legs, and no price for his place if he wins it | .52 | .06; .16 | 4.3 | 1.2; 2.4 | |
| The ball comes to him, and going in costs no place | .69 | .13; .23 | 4.1 | 2.1; 4.7 | .31 |
| The same, and his legs | .60 | .13; .27 | 3.4 | 2.1; 4.9 | .28 |

- With the ball within 1.6 m of him he gives a tackle .03 to .08; counting that it comes to him, .12 to .18. Made to go in he takes it in .14 of the meetings, so the second is about right.
- The runner expects to keep it .94 of the time as he goes on, and on our pitch he does (.96 over 1.2 s). His belief is right for this pitch; real men keep it .83.
- Real tackles are the 26 won and 13 missed in 90 minutes used before; meetings are counted from positions, so "lost" there also holds bad touches.

### What he believes about his own legs (practice pitch, 7.2, 8.3, 8.4)

Asked for by the user on 30 December 2026. **The wrong belief:** when he pictures where a run takes him in .9 and 1.6 s, he gets away far too fast (on average over play 3.9 m in .9 s, does 2.9). **The mend:** he adds up what his own legs do: first stop going the other way, then gain speed, the less the faster he goes. No new number. **The price of running** was set with the old belief, so it is set again in the same way as C7: one of ours among 21 real men and the real ball should run about as fast as the man he stands in for. In defence .00047 matches (1,203 runs of 8 s: real 10.9 km/h; .0003 gives 12.8, .0004 11.8, .0005 10.6), in attack a little less (4,411 moments: at .00047 9.1, real 9.5). Set to .00045, was .0003.

**Checks, fixed before counting.** Before is `ae235e4`. Whole matches: seeds 7900001 to 7900320, both versions. Real moments: seeds from 6000.

| | Kind | What | Limit |
|---|---|---|---|
| BB1 | software | How much further he thinks he gets in .9 s than he does, m, mean, excluding only actual kick-off resets within the sampled displacement | under .5 (before 1.02); >300 samples |
| BB2 | benchmark | One of ours among 21 real men, km/h, in defence; in attack | each within 5% of real |
| BB3 | benchmark | A runner and the man in front (above): past him after 1.2 s, 128 matches from 7950001 | no more often than before beyond chance; real .23 |
| BB4 | benchmark | The 942 real midfield moments: in the box within 25 s | no more than before beyond chance; real .09 |
| BB5 | benchmark | J2: the ball up 7 s after winning it deep, m | no less than before beyond chance (AA6 stays open: 12 to 23) |
| BB6 | benchmark | Real attackers and ball: the nearest man's distance (`practice.replay FOLDER closing`) | no more than .3 m further than before |
| BB7 | software | Whole matches: km; offsides; safe passes that come off; the rest told | no more km than before; 5 a side in 90 minutes or fewer; no fewer beyond chance |
| BB8 | software | All practice tests; cost | pass; 110% of `4859ec6` or less |

**Results, 30 December 2026.**

| | Before | Now | |
|---|---|---|---|
| BB1 | 1.02 m | under .5 (.24 before the price was set again) | passes |
| BB2 | 12.1 in defence (real 10.9); 10.4 in attack (real 9.5) | 11.2; 9.5. Kept aside, attack: 9.2 (real 9.4) | passes. The price was set on the same defending moments, so that half shows only that the fit worked |
| BB3 | .68 | .64 (247 meetings) | passes, no sure gain. He goes back at 1.2 m/s, was 1.0 |
| BB4 | .323 | .317 | passes, no gain |
| BB5 | 10.0 m | 11.2 | passes; AA6 still missed (12) |
| BB6 | 5.11 m; kept aside 5.10 | 5.53; 5.40 (real 5.43; 5.47) | **missed as written** (.42 further, limit .3), and nearer to real |
| BB7 | 15.6 km; offsides 3.7 in 90 minutes both sides together; safe passes .930 | 14.4 ±.1 (real 13.4); 2.0; .938 | passes |
| BB8 | | 61 tests pass; 99.6% | passes |

Told, 320 matches of 2 minutes, a match: goals .36 to .32 (±.05), shots 2.03 to 2.02 (±.10), all passes that come off .880 to .892 (±.007), risky share .069 to .061, the ball changes sides 7.1 to 6.7 times, passes in 90 minutes 628 to 593. Our men stand 37 m long, was 34.5, with the ball; among real attackers our defence is 32.2 m long, was 30.8 (real 32.6).

**Worse:** the first pass after a goal reaches a mate in 93 of 98, was 111 of 111. All five are the same: his mate walks up to the ball to run past it, and the short pass comes off him from 2 m. That is knowing how to stand at a kick-off (step 7). And over 64 matches slow balls that run out of play untouched after more than 4 s went from 11 to 24, while all balls out fell over the 320; not looked into.


### Attacking transitions (practice pitch, 2.8)

30 December 2026, diagnostic checkpoint at `a1030ea` (#130, runtime identical to #129). Written expectations before examining the new runs: an open forward path and a useful forward outlet should raise the value of advancing; a defender in the way and loss without protection should make a safe option more attractive. A recovering opponent should reduce the time available without a prescribed counter mode. Review the existing 2.8 ranges, but do not fit to them. Condition on field position, available support and opposition; compare identical starts; keep losses in the sample.

**Fresh baseline:** `real.phases`, 64 balanced 120 s matches, 4-3-3, outfield ratings 75, seeds 8300001–8300064; the seven German first/second-division matches (14 halves). Original Bassek position XMLs from the PySport mirror described in the width audit, all seven mirror SHA-256 hashes and byte counts matched. The seven SkillCorner learning matches were also converted and used only for observed near-ball context. Reserved/spare untouched. The standard `real._run` moving-ball/live proxy excludes stationary practice frames (including restarts) and the first 15 s. Its possession label is last touch, not continuous controlled possession; the real provider labels possession. `real.phases` furthermore selects starts followed by 10 s of uninterrupted live play and spells of at least one second, so its 5 s retention value is conditional on that selection.

| Existing 2.8 check | Real (cases) | Current (cases) | Prior real match range |
|---|---:|---:|---:|
| Few (≤5) opponents goal side at win | .124 (852) | .094 (159) | .08–.17 |
| Few: reach last 35 m within 10 s | .368 (106) | .600 (15) | .25–.53 |
| Many: reach last 35 m within 10 s | .209 (746) | .215 (144) | .18–.24 |
| Still has it at 5 s | .547 (852) | .824 (159) | .50–.62 |
| Progress at 5 s if still has it, m | 9.10 (852 starts) | 10.48 (159 starts) | 4.98–12.25 |

The few-defender sample is small. In particular neither the former excess of few-defender wins nor the former lack of breaks against many is clear in this fresh baseline. The high selected retention needs care: excluding interruptions can favour simulation spells with fewer turnovers. As a companion count, use all changes of side after ≥3 s of opponent live possession, in strict 11v11, x<70, with 7 s of recording remaining; stop the progress measurement at the first loss or non-live frame, whichever occurs first. The same current moving-ball/live proxy applies. These are *not* unconditional real control-loss rates or the old J2 protocol. Include 1,034 real and 269 simulated wins.

| From that change | Real n | Current n | Real ball progress 3 s / 7 s, m | Current | Real / current uninterrupted retention at 5 s |
|---|---:|---:|---:|---:|---:|
| Deep (x<35) | 583 | 205 | 5.59 / 12.28 | 2.35 / 7.79 | .44 / .50 |
| Middle (35≤x<70) | 451 | 64 | 4.61 / 8.50 | 5.77 / 15.94 | .39 / .69 |
| All | 1,034 | 269 | 5.16 / 10.63 | 3.17 / 9.73 | .42 / .55 |

Field location matters: only 19 simulated wins had ≤5 goal-side opponents at the switch, and 18 of them were in midfield. This is not proof of a conditional decision defect. `real.offers` (estimated ground path, not a real player's intention) at switches with an inferred carrier: safe-looking forward outlet 3 s progress 5.24 m (77), without one 2.86 (49); real 5.68 (161) and 4.14 (130). These groups are not matched on field position/pressure and exclude unknown carriers. Seven SkillCorner learn matches: 505 live wins followed by a detected outfielder carrier within 1 s at x<70; detected rival within 4 m, .483 uninterrupted retention after 5 s and 4.63 m progress (240), no detected rival within 4 m .694 and 8.55 m (265). A visible teammate >5 m ahead within 20 m occurs in 390, .613 retention against .530 without (115). No claim that unseen players are absent, or that these associations are causal; no broadcast-derived team counts.

**Same-start replays:** from `replay.matches` select actual live changes after ≥3 s of opposing live possession; require the first inferred outfield carrier within 1 s, x 15–70, full 11v11 at the start, finite ball coordinates and plausible initial speeds (≤13 m/s). Do not require survival afterwards. Use `replay.placed` to map both sides to 4-3-3 jobs, `pitch_moving` to initialise observed velocities/facing proxy, and play all 22 on the current practice pitch for 7 s (seeds 8400001+i). Take up to 20 evenly spaced starts per deep (15–35)/middle (35–70) and few/many opponent cell in existing match iteration order before looking at outcomes. Eligible 19/109/47/137 respectively; 79 replays. The real ball stays real only in the comparison trace; this is not a forced real path. Stop at first change of last-touch side, stoppage event or real non-live frame. Endpoints are the last sample before the stop, so the progress table includes failed attacks, and neither retention nor distance is an absolute tactical target. Starts initialise perception from the present scene, not actual pre-win memory.

| Same starts | n | Real ball progress 3 s / 5 s / 7 s, m | Current | Still live and same side at 7 s, real / current |
|---|---:|---:|---:|---:|
| Deep, few | 19 | 10.2 / 15.3 / 18.7 | 5.3 / 9.9 / 18.7 | 5 / 12 |
| Deep, many | 20 | 6.8 / 11.8 / 15.6 | 1.5 / 4.3 / 8.6 | 8 / 14 |
| Middle, few | 20 | 4.5 / 9.3 / 14.0 | 6.7 / 11.8 / 16.8 | 7 / 9 |
| Middle, many | 20 | 5.1 / 9.9 / 14.2 | 5.6 / 12.2 / 15.5 | 9 / 10 |

Mean paired deep 3 s difference −5.12 ±4.85 m (2 SE across 39 starts, descriptive, not independent across matches), middle +1.38 ±3.52; seven-second differences are much noisier. Back four at 3 s (or stop): paired deep +.49 ±1.26 m, middle −.35 ±.85; no evidence that they still all race up at the old 4.2 m rate. Real starts with many defenders deep remain slow, but the player may retain it rather than make a risky pass; the real outcome of the unchosen alternative is unknown. For the 20 deep/many starts with perfect sight only, progress 3/5/7 s −.35/−.05/4.59 m, retained 18/20. Sight alone does not restore the progression; this is a diagnostic, not an eyesight change. Inspected median paired top-down traces (game/frame 0/1053, 4/7725, 0/427): deep play goes sideways towards a mate rather than up the line, the middle/few counter travels +13.0 m vs +12.1 in three seconds, and middle/many can choose a sideways ball. No claim about exact human tactical intention. This sample is **not** the 286-start J2/AA6/BB5 test; its existing miss (11.2 m vs lower limit 12 at #129) stays open.

**Controlled choices, same brain:** use `lab.moment`, `Run(..., sees_all=True).go(.35).inside(holder,0)` with the man at (45,34), same mates at x42 and x61–63. Mirror all y coordinates as a second check. Three midfield opponents at x58,58,53 move 16 m behind their original positions (same back line); in the blocked scene a defender stands at (48,34). Scores are model values, not measured goal rates.

| Scene | Best forward option score | Best option not >5 m forward | Choice in both mirrors |
|---|---:|---:|---|
| Open, forward mates available | .027719 | .024609 | 18 m forward pass |
| Open, forward mates moved back to x36 | .014160 | .013752 | 9 m forward carry |
| Blocked | .007253 | .008298 | sideways/back 16 m pass |
| Blocked, closer safe outlet at (40,27) | .007482 | .009972 | short safe pass |

The open moment's model value is .02418 vs .00769 blocked. In the open scene, give the same three rivals velocities +4 m/s recovering or −4 m/s going the wrong way (existing `pitch_moving`); best forward score .02509 vs .03023, same forward pass. In the blocked scene, change only `on_win` 0→1: forward score .00633→.00836, safer option .00774→.00919; still chooses safety. With `replay.ways` for the same pass, recipient, ball and opponents, shifting own back four 44 m forward (starting x24–28) increases harm of a loss at the short/back outlet .00848→.01362, but decreases it at the forward outlet .00628→.00384 (now nearby recovering mates). Chance and good unchanged for these individual lanes. This is context-sensitive loss judgment, not an arbitrary safety/attack reward.

**Conclusion and gates:** The existing `Moment::weigh` values opponents who can get back in time, pressure/delay, available open routes and the recovery value of nearby mates; `with_it` compares consequences of a pass, carry, shot or waiting, including the loss location. `without_it` values prospective receiving/support and the cost of leaving a place, with the already fitted extra risk after a win (continuous decay, not a mandatory counter window). #95, #104–106, #112, #127 and #129 already addressed these mechanisms. The fresh comparison shows no independent false belief requiring a new 2.8 rule. Deep progression remains slow at first, while midfield can be too easy; selected retention is high. Existing long-pass/reception and midfield-defence limitations, teammates' anticipation/coordination (7.2 revisit; 7.4, 3.6 step 6), positional roles and tactics (step 7), tackle/control/heading and full bodies remain dependencies; do not infer their causal shares from aggregates. Preserve the previously validated support, recovery, defensive protection and running. Six targeted existing tests (`SeesThePointOfDefending`, `TurnsWithAManOnHim`) pass. No runtime, test thresholds, physical engine or data split changed; exact runtime #129 sandbox CI 61/61 and 99.6% cumulative cost of `4859ec6` remain applicable. No need to repeat the full budget run or deploy unchanged practice source. No merge or further Step 5 task until approval.

### Defensive line height (practice pitch, step 5: 2.6)

**Expectations before measuring.** Change only height (.1, .5, .9) in paired 4-3-3 games at level 75. In comparable midfield possession, a higher line should stand further up and leave more room behind it. Look for less room between the midfield and back line and for a difference in pressure on the carrier, but report each separately. Shots and goals in short games are noisy. There is no expected winner across all situations.

Use the same starting positions, opponent paths and ball for comparisons of a full practice defence and one practice defender among real teammates. Look for retreat when there is a runner behind an unpressured ball, and for stepping up when play moves away. A defect in a single player's judgment needs evidence from his options or his movement with real teammates. If the gap is smaller with real teammates, their movement matters too. Check whether one defender hangs back and plays the runners onside. Inspect top-down trajectories as well as counts. Allow for replay slot assignments, unseen tactical instructions and the fact that real opponents cannot react to practice players. Keep both protected SkillCorner sets closed. Reuse the 110% cumulative limit if runtime changes.

**Checkpoint and source access.** Tested `a1030ea` (`Mainn`, #130). The practice runtime is identical to #129 (`e6d66c1`). [#131](https://github.com/vitalvightz/cartoon-football-engine/pull/131) is a separate open documentation review of attacking transitions. This check uses the existing `experiments.blocks` dial range and the `real`, `replay`, `lab` and `compare` tools. The old one-off fitting scripts, previous local datasets and browser-saved setups were not in the checkout or the new workspace. Rebuilt the learning data with the converters. The private Claude artifact pages and their saved scenes were unavailable in the checkout and were not needed for these checks.

- Bassek et al. (2025) supply seven fully tracked top- and second-tier German matches. The mirror supplied the position XML, checked against the original Figshare sizes and MD5s. The data show where players went. Their tactical instructions are unknown. [Paper](https://doi.org/10.1038/s41597-025-04505-y) · [Position files](https://doi.org/10.6084/m9.figshare.28196177) · [PySport mirror](https://huggingface.co/datasets/pysport/idsse-data)
- SkillCorner open data, seven `learn` matches only. In 13,401 live midfield frames with a detected carrier, a detected outfield defender was within 3 m in 21.9%. Used the `seen` flag for both, and the same ball band and carrier estimate as for the German data. Broadcast coverage can miss defenders, so this is near-ball context only. No estimated defender positions entered this count. `reserved` and `spare` stayed closed. [SkillCorner](https://github.com/SkillCorner/opendata)
- Forcher et al. (2023) studied 153 Bundesliga games. Successful defending had slightly tighter spacing among the five players nearest the ball, with little difference across the whole team. This supports measuring local pressure separately from whole-team depth and gives no basis for expecting a deep block to win every comparison. [Publisher abstract](https://doi.org/10.1177/17479541231172695)
- Araújo and Davids (2016) explain how players can adjust to cover for a teammate. The review supports examining the response with and without real teammates, without prescribing a defence line or a timing threshold. Existing sources sufficed for the questions tested here. [Review](https://doi.org/10.3389/fpsyg.2016.01449)

**What one defender weighs.** `belongs` uses the remembered ball and its predicted movement to work out the place the manager wants. Moving height from .1 to .9 raises the desired place by 9.6 m before pitch limits. `Places` weighs leaving one's own job, letting teammates cover, and guarding opponents where they are headed. `Moment` weighs passing lanes, races to receive, offside, and whether someone can slow the carrier. `without_it` weighs several destinations, including longer retreats, against danger, position and effort. The defender predicts other players in those scenes. He does not compare his move with several teammates making a different decision together.

Controlled first thoughts, 4-3-3, level 75, seed 83101, perfect sight to isolate judgment. Defender slot 2 starts at (33, 40), the other three backs level with him, carrier at (53, 34), runner at (36, 37). Change only the runner from standing to moving goalwards at 18 km/h, or bring a midfielder from (47, 34) to (51, 34) to pressure the passer. Repeat with the sides and both axes reversed. The runner's largest imagined pass danger rose from .0081 to .0116 without pressure. At middle height the defender held against the stationary attacker and aimed about 4.5–4.8 m deeper against the runner, in both directions. At high height he held against that runner. In the initial high-line scene with the runner and no close pressure, the best retreat had a lower place cost but worse expected play value and higher running cost than holding. Holding won overall. Stepping back can move the offside line as well as cover space, so seeing danger does not by itself decide which move is best. With the ball already behind him at (21, 34) and the runner at (24, 39), he aimed back to x=18.5 from x=33 in both directions, even on high. Pressure from the nearby mate made holding less risky in this scene and did not by itself make the defender step forward. This separates a danger he can see from the decision about when it outweighs his other jobs.

The initial runner replays showed that the single defender still retreated less than his real counterpart. For a follow-up on those same clips, expect perfect sight to recover much of the missing retreat if missed positions and speeds are the main reason. This is a diagnostic probe on the same cases.

**Matched games.** 32 sets of 90 s matches, seeds 8300001–8300032, alternate which side receives the instruction. Both teams are 4-3-3 at level 75. The opponent's dials and the defending team's press dial stay balanced. Count shape and pressure at 5 Hz from 15 s on, with an outfield carrier (using `real.carrier`) 40–65 m from the defended goal and 11 players a side. Use the second-deepest outfielder for line height. The gap is the mean x of the next three deepest outfielders minus the mean of the deepest four. These are position groups, irrespective of listed role. Pressure here is a defender within 3 m of the ball. Shots and goals use the existing `lab.summary` events for the whole short match.

| Setting | Frames | Line from own goal, m | Gap to next three, m | Nearest defender, m | Within 3 m | Opponent shots / goals per 90 s |
|---|---:|---:|---:|---:|---:|---:|
| Deep (.1) | 767 | 29.7 | 13.6 | 6.4 | 15.8% | .78 / .06 |
| Middle (.5) | 670 | 34.5 | 13.6 | 5.7 | 19.1% | .69 / .09 |
| High (.9) | 861 | 38.9 | 13.8 | 5.4 | 22.0% | .84 / .16 |
| German midfield context | 12,019 | 33.3 | 10.3 | 5.8 | 25.6% | — |

High versus deep raised the line by 8.57 ±3.28 m in the 27 seeds with qualifying frames at both heights (mean paired difference ±2 standard errors). That leaves more pitch behind the line. The midfield gap changed by −.87 ±1.57 m and nearest defender distance by −.50 ±1.41 m by the same method. The higher press proximity in the pooled frames is suggestive, and the matched comparison is much less clear. Shots changed by +.06 ±.45 per 90 s and goals by +.09 ±.19 across all 32 paired seeds. The sample distinguishes line heights much better than it distinguishes match outcomes. The German row describes comparable ball locations, not teams playing under known manager settings or a target to fit. Same-seed games can move into different passages of play, so the clips below compare identical attacks.

**Same attack, one replacement or the whole defence.** Reuse `replay.attacks` and `replay.defend`. Take the start two seconds after possession changes. Require an outfield carrier at 40–65 m from the defended goal and two more seconds of 11v11 tracking. The runner group has a non-carrier within 9 m on the legal side of the second-deepest outfielder, within 20 m of the centre of the pitch across its width, moving goalwards at over 9 km/h. The nearest defender must be over 4 m from the ball and the ball moving away from goal at less than 3.6 km/h. Replace the assigned back nearest that runner. For the ball-away group the ball is moving away at over 10 km/h, and the second-deepest defender is an assigned back and is the replacement. Selected all 23 and 7 eligible clips respectively. Each uses the same ball and attackers for real, one replacement and all replacements, and the same practice seed (8400001 plus the zero-based attack index) and real initial defender velocities. Positive movement is upfield. Line is the second-deepest outfielder, and a lag is one outfielder left more than 3 m behind the next.

| Situation and result after 2 s | Real | One replacement | Whole practice defence |
|---|---:|---:|---:|
| Runner: selected defender's move, m | −6.59 | −4.17 | −3.80 |
| Runner: line move, m | −6.68 | −5.78 | −4.26 |
| Runner: last outfielder lags | 2/23 | 5/23 | 5/23 |
| Ball moving away: selected defender's move, m | +3.10 | +2.28 | +2.61 |
| Ball moving away: line move, m | +3.28 | +3.19 | +1.93 |
| Ball moving away: last outfielder lags | 0/7 | 1/7 | 4/7 |

The runner group's selected defender retreats 2.43 ±1.25 m less even with real teammates. The line as a whole retreats .89 ±.65 m less with one replacement and 2.42 ±1.16 m less with all replacements (paired differences ±2 standard errors, descriptive). Replacing all teammates also increased the step-up gap, but seven clips can only suggest a lead. Real attackers cannot respond to practice defenders. Replay assigns players to the nearest long-term 4-3-3 jobs, and actual instruction, formations and player ratings are unknown. The line statistic partly inherits real movement in the single-replacement case, so the larger line gap with every defender replaced is evidence of an interaction worth studying, not a measure of how much error belongs to coordination.

Inspected top-down paths in the middle-ranked clips by the selected defender's movement error in the full replacement (attack 766, slot 1, and attack 256, slot 4). Against the runner, the real back ended 2.0 m deeper and goal side of his opponent. The single replacement had moved 2.1 m up and ended on the wrong side. In the ball-away clip the selected back held fairly still in all three views. The clearer difference was the movements of other backs. The average upward movement in the table doesn't mean everyone should step on that cue.

**Sight probe.** The same single replacement with perfect sight retreats 4.27 m instead of 4.17 m, still 2.33 ±1.20 m short of the real defenders. Better information alone barely changes the response in these clips. The observed gap includes individual judgment even with real teammates. The controlled scenes establish that a runner, pressure and danger behind the line are represented. They do not establish that their relative value and timing are right in every context. Predicting other defenders' and runners' next decisions as play changes is a Step 6 dependency. A change to the manager's weight, or to how much leaving one's place costs, would affect good decisions too. These checks give no specific wrong calculation to remove.

**Validation and cost.** Ten existing targeted checks passed locally, covering pressure, cover, offside judgments and team positions. The long offside frequency rerun was stopped in favour of the focused offside check and the prior full sandbox run. [#129 sandbox CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52754874421) passed all 61 practice tests and the browser smoke check on identical practice code. BB8's 99.6% of the tenth version still applies against the 110% limit. No new cost measurement was needed for documentation changes.

### Attacking width and spatial intelligence (practice pitch, 2.1, 2.4, 8.3)

30 December 2026, **diagnostic only**, at `e6d66c1` (#129). Expectations for the diagnosis: an open lane should be worth more than a blocked one of the same length; the width dial changes the shared with-ball destination and the resulting place costs, so the width-0/1 comparison tests their combined effect rather than price alone; if the recovery belief causes the narrow shape, isolating it should restore a substantial part of the missing width. Separately, if leaving the generic place causes the inward runs, removing that price in a trial should reduce those runs. No absolute width pass mark, new fit or modified engine code.

**Context, samples and limits.** Reused Bassek et al.'s seven German first- and second-division matches (DOI 10.6084/m9.figshare.28196177, CC BY 4.0). Figshare access was blocked, so the identical raw position XML files were fetched from the [PySport mirror](https://huggingface.co/datasets/pysport/idsse-data), with all seven byte counts and published Figshare MD5s matched, and converted by `practice/convert.py`. Reused all seven SkillCorner `learn` matches with the existing converter, not `reserved` or `spare`. No new football research or change to the split.

For the table, reuse `real.mine`, `real.carrier` and `real.offers` at 5 Hz. Live in-play frames with 10 outfielders on each side, all positions finite (full tracking; not broadcast estimates). Practice: 24 paired 90-second 4-3-3 vs 4-3-3 matches, all outfielders 75, seeds 8100001–8100024, after 15 s, same moving-ball filter as `practice.compare.one`. Width = maximum minus minimum outfielder y; settled = same side in live possession for at least 6 s; deep x <35, middle 35–70, last/compact x ≥70, at least five opponents goal side of ball and opponent width <40 m; ball near touchline = |y-34| ≥17, central = <8. These masks may overlap. The original 46 m reference includes other moments; the strict 11v11 comparison gives 47.2 m. Frames from the same match are not independent. Frame-weighted means; use paired seed differences for uncertainty.

| Width, m | Before #112 (`7dd8a2f^1`) | After #112 (`7dd8a2f`) | Current | Current, recovery benefit removed (probe only) | Bundesliga |
|---|---:|---:|---:|---:|---:|
| All in possession | 41.0 | 40.6 | 40.9 | 41.3 | 47.2 |
| Settled | 43.7 | 42.9 | 43.9 | 43.8 | 54.3 |
| Building deep | 39.3 | 38.9 | 39.8 | 40.2 | 48.3 |
| Middle third | 41.8 | 41.3 | 42.0 | 42.0 | 48.5 |
| Last third, compact defence | 43.8 | 42.8 | 40.7 | 41.6 | 42.7 |
| Ball near touchline | 42.8 | 42.8 | 43.1 | 43.5 | 47.5 |
| Ball central | 39.4 | 39.4 | 39.5 | 39.8 | 47.3 |

Current vs real frame counts: all 8,423/93,060; settled 4,325/47,592; deep 3,922/33,108; middle 2,798/40,956; compact last third 182/7,162; near touchline 2,659/46,191; central 3,225/23,515. The compact-defence comparison is weak from the limited simulated exposure. One Bundesliga match has little 11v11 play (864 moments); no red-card shapes were pooled as 11v11. Real individual-match settled width ranges 40.2–56.7 m.

The historical #112 change in all-possession width is -0.43 ±0.78 m (mean paired-seed difference ±2 SE), with +0.28 ±0.18 nearby mates (1.8–15 m of the ball). Settled width changes -0.63 ±0.78. On current code the recovery-only probe used `STAYS_LOST=USUALLY_STAYS_LOST=.565`, `WINS_BACK=AGAIN=0` in a scratch copy of `worth.cpp`, keeping the normal loss value and all other code the same. Width +0.38 ±0.76; settled +0.00 ±0.56. Nearby mates 2.22 to 2.08, open short outlets 1.63 to 1.52, pass completion under the existing `compare.one` event convention .785 to .727 (paired -.057 ±.047). Winning it back within 5 s high up .327 to .208, too few episodes to establish a separate effect; no claim that it is unchanged. Retention 5 s after a win and switching counts likewise noisy in 24 seeds. This is diagnostic evidence against withdrawing #112, not a new tuning target.

The far touchline gap (68 minus greatest y when ball y<34; least y otherwise) is 14.9 m in settled possession, real 9.4; nearby support is 1.80 against 1.76. In compact attacks the far edge is already closer to the line than in real football (17.1 vs 18.5); do not widen every situation. SkillCorner's observed (not inferred) teammates 1.8–20 m from a visible inferred carrier, all learn matches, average separation 12.92 m (125,458 player-moments); with the ball ≥17 m from centre 12.78 m (64,869). Use this only for nearby context because off-screen positions and even detection selection are biased; never as evidence of whole width.

**One wide player among 21 real players:** reuse `replay.spells(folder, least=6, most=14)` and `replay.offer(q, 15, k, seed=8200001+i, seconds=3)`. For each spell i, sample at 3 s while an outfielder controls the ball; choose the two outermost outfielders (near/far side relative to ball), at least 12 m from the centreline; exclude the carrier and anyone receiving during the next 3 s. Take up to 12 equally spaced eligible spells per deep/middle/last × near/far cell, before looking at outcomes. These clips retain the 4-3-3 slot assignment from replay; they aren't evidence of actual role instructions. Positive movement is outward from the centreline.

| Situation (12 each) | Real lateral movement, m | Current |
|---|---:|---:|
| Deep, far side | +1.32 | -2.97 |
| Deep, near side | +1.27 | -1.98 |
| Middle, far side | -0.05 | -4.68 |
| Middle, near side | -0.87 | -3.17 |
| Last, far side | -1.75 | -2.83 |
| Last, near side | -1.29 | -2.20 |

Same real clips, far-side only (12+12), no change to the 21 men or ball. The following are **isolating probes**, not proposed settings.

| Probe | Deep, m outward | Middle, m outward |
|---|---:|---:|
| Current | -2.97 | -4.68 |
| Perfect sight | -3.33 | -4.51 |
| Without recovery benefit | -2.85 | -4.68 |
| Without place price (`leaving=0`) | +0.18 | -0.00 |
| Team place price only (`own=0`) | -2.41 | -2.11 |
| Own place price only (`own=1`) | -3.21 | -6.39 |

Inspected top-down start/end and 1 s trajectory points in the middle-ranked deep/far (spell 745, slot 4) and middle/far (1039, slot 4) examples. The real full-back moves outward or stays beside the far line; the practice replacement drifts towards the shape/centre, while the other players and ball are identical. In the latter example real +0.47 m vs practice -5.14 m. Turning off the place price nearly eliminates inward movement, **not** proof it creates a useful run: the player can also simply stay where he is. Both the shared shape and personal starting job matter. The missing role/anticipation judgment is not fixed by deleting that price.

**Controlled choices:** `lab.moment` at x=25, 52, 75 with carrier y=34, the same target x+10 and y=41 (blocked by opponents at x+2/y38 and x+7/y39) or y=27 (clear); mirror the entire scene. In six comparisons of equal length, clear lane wins, for example midfield .00624 vs .00556 expected goals. With the 4-3-3 slots in their actual order, `lab.Run(..., sees_all=True).go(.3).inside(who,0)` on a middle-third position gave, for both full-backs, higher-scored inward than outward options at width dial 0, and the opposite at width dial 1; the chosen option could still be to stay. The wide dial does not force a move. Five existing `SeesThePointOfDefending` tests passed (including the free outlet and delay); no new test threshold.

**Switches:** `replay.passes` identifies likely intended targets (position proxy, not certain player intent). For real selected 25–55 m ground passes, lateral displacement ≥25 m (257) expectation .718, real .942; other passes (239) on-path estimate .808, real .940 among those considered on, but the lateral passes are longer. Sampled 12 each per distance band 20s/30s/40s (25–50 m available bands), evenly spaced from the same eligible real passes, `replay.strike` on two seeds 8201/8202. Of 36 legal switches expected .677, practice .889, real .972; of 34 legal others expected .672, practice .794, real .941. This supports general underestimation for this selected long ground-pass sample, **not** an isolated new wrong belief specific to width. Selection excludes some lost balls and the underlying reception, anticipation and body simplifications still apply. No tuning from these counts.

**Preservation and cost:** source of the brain, practice body, test thresholds and detailed engine untouched. #129's paired cumulative cost 99.6% of `4859ec6` (BB8) and [exact-base sandbox run](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52754874421) (61/61 practice tests; WASM built, browser smoke 200 frames/899 thoughts, deployed) remain applicable; no reason to rerun the 40-minute cost test or the full physical match. A duplicate local full-suite rerun was stopped after the same original CI was verified; targeted five tests passed. No benchmark from reserves opened. Keep the role, combinations and future-movement work in their existing steps; no new limits or general place-price change.

### Reading movement around the ball (practice pitch, Step 6 opening, 7.4)

**Expectations before running.** First compare the position a player pictures .9 and 1.6 s ahead with tracking, given continued possession by the same carrier. Use both teammates and opponents and separate who is on the ball. Start with direct sight to distinguish a forecast problem from missing information. Compare the existing forecast with standing still, constant observed velocity and the existing slowing-run model alone. The football adjustments should help most for the defending side. A recent change in speed or direction is a candidate cue only if its advantage over the current forecast survives by-match comparisons in both roles. This is a diagnostic with no new pass mark. Keep protected matches closed. If the forecast does change later, the existing choice, pressure, running and cumulative 110% cost checks still apply.

**Method.** Run `python -m practice.replay GERMAN_FOLDER movement` on the Bassek tracking set already used for #132. Take up to 12 evenly spaced qualifying starts per half, viewpoint and side with possession. Require a live 11v11 scene, ball 35–70 m out, and the same inferred outfield carrier from .4 s before the start through 1.8 s after it. Start the same level-75 observer with a clear view, using the second-order backward velocity estimate from the last three tracking frames. Only those past frames initialize the replay. Future frames are used to select sustained possessions and score the forecasts. Compare non-keepers other than the observer and carrier, within 20 m of the ball. The same player can appear in both viewpoints and successive samples. There are 562 usable starts of 564 selected. One of the seven matches contributes no qualifying sample here.

| Whose movement | Ahead | Existing brain, m error | Existing slowdown alone | Keep observed velocity | Stay still | Recent acceleration probe |
|---|---:|---:|---:|---:|---:|---:|
| Observer's attacking teammate | .9 s | .681 | .669 | .614 | 2.737 | .612 |
| Observer's attacking teammate | 1.6 s | 1.700 | 1.693 | 1.579 | 4.767 | 1.637 |
| Observer's defending opponent | .9 s | .826 | .855 | .798 | 3.214 | .789 |
| Observer's defending opponent | 1.6 s | 1.936 | 2.147 | 2.053 | 5.536 | 2.086 |
| Observer's defending teammate | .9 s | .816 | .844 | .790 | 3.170 | .778 |
| Observer's defending teammate | 1.6 s | 1.920 | 2.120 | 2.028 | 5.468 | 2.059 |
| Observer's attacking opponent | .9 s | .686 | .673 | .618 | 2.797 | .615 |
| Observer's attacking opponent | 1.6 s | 1.717 | 1.708 | 1.593 | 4.864 | 1.650 |

At 1.6 s, the brain beats straight-line movement for defenders in five of six samples by match and ties to three decimal places in the sixth. Straight-line movement beats the brain for supporting attackers by .03–.26 m in all six. The recent-acceleration probe adds a short displacement to the slowed run using velocity from .4 s earlier. It modestly helps at .9 s but does not improve the 1.6 s forecasts in both roles. Do not give all players a stronger acceleration forecast, or remove the existing defensive adjustments. A smaller position error in continued possessions does not yet establish that a different guess improves a pass, a run or a marking handover.

**Research and follow-through.** The existing German data supply player paths without identifying what anyone intended. The existing R11–R13 tests cover expected pressure, the worth of the imagined scene and how defenders drop. Gredin et al. found in a video task with skilled players that knowledge of an opponent's tendencies helped most when the movement cue was unclear. The experiment involved reading an attacker with the ball. It supports comparing the strength of different cues and provides no numerical rule for reading off-ball movement. [Bassek et al.](https://doi.org/10.1038/s41597-025-04505-y) · [Gredin et al., abstract](https://doi.org/10.1080/02640414.2020.1845494)

The replay ran on all seven German files. Seven existing checks for pressure, closing a receiver and offside judgments passed. The command rejects the broadcast-learning folder. This checkpoint adds a practice replay measurement. The decision code and detailed engine are unchanged and the earlier 99.6% cumulative cost still applies. Next, test whether a run or change of direction already visible **before** a pass or a loss changes which player is expected to reach the next useful space. Measure both false predictions and successful early reads. Then use the #130 width, #131 deep transition and #132 runner/step-up cases to judge any newly validated cue. Those outcomes and the late-runner handover remain open. No protected datasets were used.

### Reading movement before a pass or turnover (practice pitch, Step 6, 7.4)

**Expectations before measuring.** Compare the existing forecast with two cues from the previous check. Continue the last observed velocity of the team currently on the ball, leaving the other forecasts intact. Compare that with a brief allowance for recent acceleration on both teams. Use the same observations for every forecast, captured before possession changes. Check retained passes, turnovers and comparable continuing possessions separately, at .9 and 1.6 s, with separate deep and midfield checks and per-match results. A better position estimate must also help the player judge who will be nearer useful space. Compare missed changes in who is nearer and false alarms against continuing play. A cue is a candidate for the brain only if it helps at both leads across the situations where it would apply, including both starting areas, without a consistent rise in missed changes or false alarms. Where the sample is sparse, leave the decision open. This observational check cannot establish an improvement in decisions or match play. Use only the German learning matches.

**Isolation check before measuring.** The short acceleration probe starts from slowed travel alone. Also add exactly the same displacement to the existing forecast, holding its football adjustments fixed. This separates the cue from the loss of those adjustments. Apply the same requirements across both leads and all situations. Use the same cases for a paired comparison.

**Method.** Run `python -m practice.replay GERMAN_FOLDER changes`. Use inferred outfield carriers from `replay.matches`. End the observation .4 s before the last frame in which the old carrier was inferred to be in control. A retained pass requires a different mate gaining control within 1.4 s of that last frame, with at least 4 m of ball travel and no possession change. A turnover requires the next carrier to be on the other side. Those labels use future tracking to score the examples. They give the observer no advance knowledge. Continuing cases require the same carrier through 1.8 s after the observation. All cases use live 11v11 and the same causal, clear-view start as the previous check, from the point of view of the team that has the ball at the start. It uses player movement cues, not the kicker's body orientation or the actual time of the kick.

Use up to 16 evenly spaced cases per half, starting side, area and event, with the ball 15–35 m or 35–70 m upfield and at least 7 m from either touchline. Compare outfielders within 20 m, leaving out the observer and current carrier. Before looking at outcomes, put three comparison points 8 m ahead of the current ball, one straight ahead and two 7 m to either side. Record the nearest eligible player and whether the side nearest the point changes. A missed change is a prediction that the same side stays nearest when the other side ends nearer. A false alarm is the reverse. This measures proximity at the forecast time. It does not identify intended runs, likely receivers or who actually won the ball.

**Results.** There were 718 usable starts out of 745 (435 held, 251 passes, 32 turnovers). Each row covers the same observations for all models. The three points per start share the same players, so the counts are descriptive rather than independent trials.

| Start | Lead | Cases | Brain position error | With recent acceleration | Nearest player right, brain → with cue | Changes missed / false alarms, brain → with cue |
|---|---:|---:|---:|---:|---:|---:|
| Held deep | .9 s | 147 | .650 m | .599 m | 94.6% → 93.9% | 7/6 → 9/7 |
| Held midfield | .9 s | 288 | .769 m | .712 m | 88.3% → 89.1% | 37/14 → 35/16 |
| Pass from deep | .9 s | 56 | .766 m | .701 m | 94.0% → 95.8% | 2/1 → 2/1 |
| Pass from midfield | .9 s | 195 | .741 m | .684 m | 89.6% → 90.6% | 21/15 → 19/13 |
| Turnover deep | .9 s | 5 | .873 m | .827 m | 80.0% → 86.7% | 0/1 → 0/1 |
| Turnover midfield | .9 s | 27 | .906 m | .840 m | 85.2% → 87.7% | 4/3 → 3/2 |
| Held deep | 1.6 s | 147 | 1.596 m | 1.547 m | 81.4% → 81.6% | 26/16 → 27/15 |
| Held midfield | 1.6 s | 288 | 1.846 m | 1.792 m | 76.5% → 77.1% | 55/42 → 52/42 |
| Pass from deep | 1.6 s | 56 | 1.840 m | 1.781 m | 83.9% → 81.5% | 4/4 → 5/6 |
| Pass from midfield | 1.6 s | 195 | 1.809 m | 1.757 m | 75.6% → 75.4% | 40/35 → 40/35 |
| Turnover deep | 1.6 s | 5 | 2.316 m | 2.275 m | 60.0% → 66.7% | 1/0 → 0/0 |
| Turnover midfield | 1.6 s | 27 | 2.165 m | 2.115 m | 70.4% → 70.4% | 7/3 → 7/3 |

Continuing the last observed speed for current attackers improves held-position error at both leads. At 1.6 s it worsens pass-position error in all six contributing matches and turnover error in all seven. Adding recent acceleration to slowed travel alone helps short leads but worsens held positions at 1.6 s in five of six matches. Adding that same displacement to the brain helps position error in every sampled match within each event group at both leads. It fails the space check. Before deep passes at 1.6 s, the side nearest the point is right on 160 of 168 probes with the brain and 157 with the cue. Requiring the measured sides to differ by at least 1 m gives 143 of 147 and 142 of 147. In the inspected deep start (first match, frame 6691 in its half, ball x28.8 m), a defender was about 2 m closer to the point than the nearest attacker in the tracking. The two forecast sides were much closer together. The current forecast picked the right side by a small margin, and the cue flipped it.

**Decision.** Keep the current forecast. Adding motion history improves position error by about 4–7 cm across the groups, but does not consistently improve who is expected to be there. Five deep turnovers are too few to establish performance there. These tests use near-ball positions from the carrier's team's view, idealised sight and proxy pass and turnover times. They do not validate the cue for a defending observer or for decisions made with incomplete vision. Carry forward the distinction between judging a path and judging who gets there, especially for the Step 5 line-height, width and deep-progression cases. The [German tracking source](https://doi.org/10.1038/s41597-025-04505-y) and the [research already recorded above](#reading-movement-around-the-ball-practice-pitch-step-6-opening-74) have the same limits as before.

Seven existing targeted tests passed. The original `movement` report matched its prior output exactly after reusing the forecast setup. The new command rejected the broadcast-learning folder. No protected data were used. Runtime was unchanged, so the previous 99.6% cumulative cost measurement still applies.

### Reading a possible run from the situation (practice pitch, Step 6, 7.4)

**Expectations before measuring.** Ask whether a player has a reason to start running before he is going quickly. Compare the existing value of a ground pass led into space with the value of a ground pass nearer his feet. Use the same carrier and compare two teammates in the same real scene, matched on current speed and position relative to the ball. A useful cue should rank the player who starts a forward run above the player who stays put more often than current forward speed alone. Check continuing possession and the lead-up to retained passes and turnovers, deep and in midfield, and look at the spread by match. Treat a strong cue for a player who stays put as a false alarm. Separately move one defender into and out of the lane in a controlled scene, with the potential runner and the ball carrier unchanged. Check what the current runner and an opposing defender make of the opportunity with clear and normal sight. The tracking shows subsequent movement, not what anyone intended to do. Do not change the prediction mechanism on the strength of a clear-view proxy or an isolated scene.

**Follow-up checks specified after the first sample.** The first check had only four speed- and position-matched runner/non-runner pairs within a scene. Keep that result. Also compare across scenes within the same match, event group and pitch area. Keep the original matching limits, add a match on ball depth, and use each control once. Compare the relative lead value already tested and the absolute value of the pass into space. The latter tests whether there is a worthwhile pass even if playing to feet is better. The first controlled snapshot used the world’s initial look round, which shares precise starting positions. To test ordinary sight, add a second controlled replay with a defender moving into or away from the lane **after** the starting look, and read the observer’s own picture after the move. Require both runs to identify the correct carrier. Compare the remembered position of the blocker as well as the perceived threat and the runner’s sense that he could receive it. This checks what cues get through the existing perception, without sharing another player's planned move.

**What the observer can see.** The picture stores players' positions, velocities, when they were seen, and uncertainty. It does not store an off-ball player's body angle, gestures or planned action. The decision code already weighs passes to feet and ahead of a runner, including interceptions, which side can get there, and offside. It can value making oneself available and flag a dangerous opposing outlet. The cue for a carrier visibly shaping to kick is a separate existing mechanism in `look.cpp`. The check below does not feed the observer anyone's chosen option or the carrier's future kick. Gredin et al.'s video experiment supports combining context and visible movement with different confidence according to the quality of each cue. It asked skilled players about an attacker with the ball, so it supplies no rate or threshold for reading off-ball intent. [Study abstract](https://doi.org/10.1080/02640414.2020.1845494)

**Tracking method.** Run `python -m practice.replay GERMAN_FOLDER intent`. Reuse the 745 German learning starts from the before-change check. Use the existing `replay.ways` value for the low ball led ahead minus that for the low ball closer to feet. Test from the current carrier's point of view with exact positions and causal velocities. This is an upper-bound information check, separate from the perception replay below. Both passes must be legal options, and the outfield candidate is 5–25 m from the ball with initial forward speed between −2 and +2 m/s. The tracked outcome is at least 4 m gained upfield in 1.6 s, compared with 2 m or less. Leave intermediate movement out. Match on forward speed (.8 m/s), total speed (1.2 m/s), distance from the ball (6 m) and relative depth (8 m). Across scenes also match the ball's depth within 8 m. Take the closest pairs by the sum of differences as fractions of those limits, without reusing a runner or control within the group. Some starts are close together in time. Comparisons within the same match are not independent replications.

| Across distinct scenes in the same match | Pairs | Lead minus feet ranks runner higher | Absolute lead value ranks runner higher | Initial forward speed ranks runner higher |
|---|---:|---:|---:|---:|
| Held deep | 5 | 60% | 40% | 80% |
| Held midfield | 18 | 56% | 61% | 56% |
| Pass from midfield | 11 | 55% | 64% | 45% |

Ties count half. No matching pairs qualified for a pass from deep or for a turnover in either area. Inside the same scene, the relative lead cue ranked the runner higher in three of four pairs, against two of four for forward speed. Using a favourable lead-versus-feet value alone would also raise false alarms. In retained-pass starts it was positive for 3 of 23 runners and 61 of 677 non-runners. This is a cue about an available pass. The tracking does not establish that it predicts a specific player's decision across situations.

**Controlled lane.** Ball carrier at (53, 34), potential runner at (57, 42), blocker at x60. Moving the blocker from y32 to y38 takes him across the line to the ground pass led ahead. With exact starting positions, the existing model's lead-pass value goes from .00980 open to −.00216 blocked (model units). The runner rates his chance of being an outlet higher in the open scene (`comes` 1.00 vs .13), and the defender sees a larger threat (.01203 vs .00662). The runner's chosen target is about 4 m ahead in both, so the change mostly shows up in the reasons he weighs. For the moving blocker check, the defender moves 6 m into or away from the lane after the initial look. Other tracks are held fixed apart from the observing player, who can move. Mirror the scene across the pitch and use eight seeds per mirror. In ordinary sight, the runner's offer score was higher for open in 9/16 usable pairs, and defender threat in 10/10. The blocked defender was typically seen about .21 s before the thought, while the open-lane blocker was last seen about 1.46 s before, with about 2.37 m of lateral error. This shows the brain can use a blocker it has seen. It does not show it always has an accurate picture of the open lane. Clear-view usable pairs were 13 for the runner and 2 for the defender after requiring the same recognised carrier in both runs. The different coverage prevents comparing clear and ordinary sight scores as if they came from the same set of cases.

**Decision.** Preserve the current prediction mechanism. The strongest supported cue is an available path for the pass and a player who can reach it. It already informs offer and threat judgments without making the runner's choice for him. The next intent check needs a cue that can distinguish using that path from waiting or drawing a marker when the path is also open. For example, compare independently observed body orientation or a teammate's visible signal with the same opportunity held fixed, then check that defensive cover improves without false handovers. The German learning tracks have positions without posture or signals. Keep #130–132 open while that dependency is untested.

Validation used the seven existing tests for defensive pressure, marking and blocked passes, plus checks of distinct-scene matching and the controlled lane. The intent command rejects the broadcast-learning folder. No protected data were used. The runtime is unchanged and its prior 99.6% cumulative cost still applies.

### Body orientation before a run (practice pitch, Step 6, 7.4)

**Expectations before running.** Turn only the prospective runner's body towards the receiving space or 180° away. Keep initial gaze, ball carrier, positions and velocities the same. Use the open lane from the intent check in deep and midfield situations, with mirrored scenes and paired seeds. The standing pass opportunity should be identical. In observer replays allow only the defender or the passer to move and hold the runner’s position, speed and facing fixed. Compare what the observer sees and chooses on his first thought and again after enough time to look. In a separate replay allow only the runner to move. Compare his first choice and progress after his decision. Use both clear and ordinary sight to separate a visible cue from the runner changing what he can see. An early difference in travel with the same choice is a body effect. It cannot show that anyone read a decision. The German tracking has no body orientation to validate the cue in matches. No signals or forecast rules are added.

**Method.** Run `python -m practice.movement_orientation`. Reuse the open lane from the previous check with the ball at x=53 m and a translated lineup with the ball at x=31 m. Mirror across the pitch and use eight matched seeds in each mirror. The starting ground pass ahead of the runner has the same value at both facings (.00980 at x=53 and .00415 at x=31 in model units). The fixture sets the runner's body angle after the ordinary starting look. It gives no agent extra information, and the gaze and initial velocities are identical. Freeze the other 21 players and the ball at the same positions in both replays. Use the observer's actual logged choices and remembered positions through .8 s. The rewind inspector rebuilds from its saved state without the external track, so the orientation test uses the live thought log. Read earlier controlled after-move results obtained with the rewind inspector as a lead, since subsequent reconstructed motion may differ from the prescribed track.

**Results.** Across 64 pairs per observer, the defender and the passer had the same recorded positions, first choice and later chosen actions, targets and paces for either facing. A movement control, starting the runner at 12.6 km/h towards the lane instead of stationary, changed the defender's picture and first option score in the same fixture. The selected defensive action still held. An observer currently reads where the other player is and how he moves. The off-ball player's body angle is not stored in the observer's picture. The moving control demonstrates that the replay can register a cue it already has.

| Runner test | First target at least 2 m ahead, toward / away | Extra forward travel when facing the lane at .2 s / .8 s |
|---|---:|---:|
| Deep, clear sight | 16/16 each | .033 m / .329 m |
| Deep, ordinary sight | 16/16 each | .033 m / .329 m |
| Midfield, clear sight | 16/16 each | .028 m / .281 m |
| Midfield, ordinary sight | 16/16 each | .028 m / .286 m |

The first action, target and pace were identical under clear sight in all 32 pairs. Ordinary sight changed one first target or pace in the deep scene, and changed the first option score in eight pairs at each depth. The runner's own facing affects his view and how quickly his legs execute a decision. His later choices can then differ as his position and speed diverge. The consistent head start belongs to execution. It gives no evidence that the passer or defender understood the runner's intention.

**Decision.** Keep the forecast and ordinary play unchanged. The tracking lacks body orientation, so this experiment cannot establish whether a visible angle genuinely predicts an off-ball run. The signalling code currently shares a call for a loose ball. A held-ball signal about a proposed run is a different cue and would need its own evidence before any implementation. The Step 5 width, transition and defensive-line questions remain open.

Eight existing tests for legs, defending, vision and deterministic play passed. Two 20-second unmodified practice matches (seeds 86201 and 86202) produced identical frames, thoughts and events with and without the fixture hook. No tracking datasets were opened. The prior 99.6% cumulative cost measurement still applies to ordinary play.

### Reading a possible pass before release (practice pitch, Step 6, 7.4)

**Expectations before measuring.** Carry forward the off-ball orientation result. This check is about the **carrier’s existing pass cue**. Use the same open receiving lane with paired scenes in which the carrier starts able to face forward or must first turn. Record when the current simulator publishes the cue, whether the carrier’s recorded body angle is already within the existing kick limit, whether a nearby attacker or defender reads it, and whether the indicated pass is released. Include a controlled loss before release as an adverse case. Repeat those comparisons with a nearby opponent applying pressure. The pressure pair can change the available pass options, so analyse it separately. It represents an interrupted preparation, not an intentional stepover. Keep perception and decision code untouched during the audit. Treat exact timing as a property of these fixtures, and require football evidence before changing how readily players believe a cue.

**Football evidence.**

- Jacqueline Dünker’s session teaches that a receiver’s posture can indicate the receiving foot or a ball into the receiver’s path. Opening up also makes the first touch and turn easier. It is a coached youth session with small-area exercises. It establishes plausible use of body shape and supplies no match prediction rates. [FIFA, Directing the ball with the first touch](https://www.fifatrainingcentre.com/en/practice/elite-sessions/in-possession/directing-the-ball-with-the-first-touch.php)
- The behind-the-press exercise asks players to time runs on the last defender’s shoulder, drop to draw opponents or offer between lines. An open body shape helps a teammate choose where and to which foot to pass. It is a staged attack-versus-defence exercise. It describes useful alternatives without identifying which one a particular player will choose. [FIFA, Finding spaces behind the press](https://www.fifatrainingcentre.com/en/practice/talent-coach-programme/create-and-finish/finding-spaces-behind-the-press.php)
- Noel Blake describes checking whether the carrier has control and has looked up before running in behind. Under pressure or with the carrier’s head down, dropping short can be useful. He also describes changing pace to unsettle a marker. This is expert coaching guidance with match examples and no comparison that isolates the head-up cue. [The FA, How to coach forward movement](https://www.thefa.com/bootroom/resources/coaching/how-to-coach-forward-movement)
- The front-three session combines scanning, body positioning, communication, pass quality and complementary runs. Drawing a defender out and dummy runs can make space for somebody else. It progresses from drills to 11v11. The exercise does not measure which observer saw a signal or how reliably the observer interpreted it. [FIFA, Movement of the front three](https://www.fifatrainingcentre.com/en/practice/elite-sessions/in-possession/movement_of_the_front-three_johnson.php)
- Gredin et al. gave skilled players information about a carrier’s tendencies and varied how much of the action the video revealed. Explicit tendencies helped most when movement information was weak. When visible movement was clearer, only reliable tendencies still influenced the judgements. Read the indexed abstract. This is evidence for weighing context and movement by reliability in a carrier direction task, without an off-ball calibration. [Gredin et al., Journal of Sports Sciences](https://doi.org/10.1080/02640414.2020.1845494)
- Wright and Jackson compared normal moves and stepovers in truncated full-video and point-light displays. In the direction task, 27 higher-skilled and 20 lower-skilled players were misled by stepovers, particularly early. A second experiment found attention biased towards the wrong side of the subsequent move. Read the full open paper. These are on-ball 1v1 clips and laboratory responses. They show that a convincing cue can be wrong, without quantifying how often a defender misreads an off-ball run. [Wright and Jackson, PLOS ONE](https://doi.org/10.1371/journal.pone.0104290)

**What the simulator represents.**

| Question | Existing information and gap |
|---|---|
| Is there an opportunity? | `worth.cpp` already scores lanes, offside, races to the receiving point, pass risk and value. This scores an option even when the runner has yet to act. |
| Can the carrier use it now? | The brain infers possession from contact, ball position and movement. Perception and option scoring account for nearby pressure and out-of-position opponents. `kick` also checks timing, facing, ball reach and movement against the intended direction. Those physical gates are separate from the cue exposed to observers. Other players' head-up state is absent from their picture. |
| Can each side see the relevant player or ball? | `look.cpp` uses each observer's gaze, attention budget, body occlusion, delayed samples and memory. The attacker and defender read their own views. The brain cannot know exactly which teammate or opponent is scanning, whether they saw a run, or another player's body angle or signal. |
| Has somebody started acting, or might it be misleading? | Seen position and velocity can change as actions begin. The only existing held-ball preparation hint is the carrier pass cue. `World::remember` copies the selected ground-pass target and choice time into the delayed sample. `look` gates it on the ability to read the ball and adds noise to the direction. Its source is still the chosen pass, even before the carrier meets the physical release gates. The loose-ball call does not communicate a run. |

**Historical audit.** Run `python -m practice.pass_cue_audit` at [the earlier checkpoint](https://github.com/vitalvightz/cartoon-football-engine/tree/79e809b1fb4a9000a604cbf8a862dae8fbcdf4a6). Reuse the open-lane setup with the off-ball runner untouched. Vary the **carrier**'s starting body angle by 180°, with a nearby defender at (54.5, 35.5) in the pressure group. In interrupted pairs give possession to that opponent at .18 s using the existing fixture control. Run 8 matched seeds in each mirror, with ordinary perception. Observe the first exposed cue of the original carrier’s control spell and whether two nearby observers use its timestamp to set their ball forecast. Compare the angle at the exact cue sample with the simulator’s existing 1.3-radian kick gate. In the table, “same receiver” compares the first chosen receiver with the receiver of the subsequent ground kick in that spell.

| Carrier starts | Nearby presser | First cue outside kick angle | Same receiver released in uninterrupted trials | Readers before release, runner / defender | Readers in interrupted trials with no original release, runner / defender |
|---|---|---:|---:|---:|---:|
| Facing upfield | No | 8/16 | 16/16 | 0/0 | 8/16 |
| Facing downfield | No | 16/16 | 16/16 | 0/0 | 8/16 |
| Facing upfield | Yes | 0/16 | 16/16 | 0/0 | 8/16 |
| Facing downfield | Yes | 16/16 | 16/16 | 0/0 | 8/16 |

A cue was emitted in every run, and the median delay from its first snapshot to release was .192 s in each uninterrupted group. The recorded cue therefore preceded a legal body angle in some fixtures without producing any early reads before genuine release in these runs. The interrupted trials confirm observers can consume that cue when the original pass will not occur. When they did, group median imagined ball speeds were 42.6–44.3 km/h while group median physical speeds were 0–2.8 km/h. The forced intervention is an adverse control with delayed sight, so it does not estimate real errors or demonstrate a deliberate feint. Nearby pressure changes the available options as well as the scene, and the table is not a causal estimate of pressure.

**Decision and next evidence.** Keep the predictor unchanged. This audit establishes a source problem with a cue built from the plan. It does not establish a replacement that still helps when real preparation is visible. Build the next Step 6 check around observable preparation and recovery after ambiguity. For an initial match-video sample, label a receiver’s visible posture and ball access, the carrier’s control, pressure and visible preparation, and the subsequent action on separate frames. Include holds, dummies, late changes and cases hidden from the observer. Compare the same lane in each category and measure early correct reads, missed opportunities and false commitments. Until that evidence exists, do not infer intention from a body angle, and do not replace the private target with a numerical weight on a single pose. When an observable cue is supported, revisit width in the #130 clips, the deep buildup and retention cases in #131, and the runner and step-up cases in #132. Their existing limits are open and were not retuned here.

Eight focused practice tests for pressure, arriving with the ball, blocked passes and determinism passed. Before and after the audit hooks, two ordinary practice matches had identical frames, thoughts and events. No tracking datasets were accessed and no runtime prediction, movement or signal rule changed. The previously measured 99.6% cumulative cost still applies to normal play.

### Private pass plans and observable evidence (practice pitch, Step 6, 7.4)

**Checks specified before changing the cue.** Keep the carrier, ball, observers and other players in the same replay. Set two different private targets while externally holding the carrier still. At .2 s give the carrier the same visible turn in each case. From .6 s compare following through, holding the ball, and turning the ball the other way after the same preparation. Use matched seeds, both sides of the pitch, a teammate and an opponent, and normal sight. Before any observable divergence, varying the hidden target must give identical observer predictions and decisions. Count direction reads separately from pursuit intentions and actual movement. After a genuine or contrary kick, check whether the observed ball changes the prediction. Restrict wider comparisons to the short paired regression and cost checks if the mechanism changes. The manufactured turn and subsequent ball trajectory are software fixtures, without a real-football calibration for visible preparation.

**Research and implementation.** The indexed abstract of Gredin et al. (2021) shows skilled players balance a carrier's supplied tendencies against visible motion. The published abstract of Gredin et al. (2019) adds that an asymmetric cost for guessing wrong changes which judgement players favour and weakens the effect of an explicitly provided tendency. This was a video direction task with consequences specified by the experimenter. It supplies no numerical reward or likelihood for off-ball play. Wright and Jackson (2014) found that on-ball stepovers can mislead skilled as well as less skilled players. Jackson et al. (2018) tested 48 women footballers, 24 at each skill level, with full and point-light views of upper, lower or whole-body 1v1 actions. Skilled players better distinguished genuine moves from stepovers. Across groups, the bias towards treating a move as genuine weakened after the foot contacted or passed the ball. The experiment offers evidence for revising a read as the action becomes clearer. Its forced left/right judgment does not measure when somebody starts a physical response. None of these studies calibrates an off-ball body-angle cue, a new player attribute or a wait time. [Gredin 2021](https://doi.org/10.1080/02640414.2020.1845494) · [Gredin 2019](https://doi.org/10.1016/j.psychsport.2019.101578) · [Wright and Jackson 2014](https://doi.org/10.1371/journal.pone.0104290) · [Jackson et al. 2018](https://doi.org/10.3389/fpsyg.2018.02043)

Deleted the private aim and choice time from `Past`, and the corresponding look that turned those values into a predicted moving ball. Preserve actual ball reads, memory, uncertainty, and the existing touch and surprise updates. The old audit stays reproducible at its pinned commit. The new `python -m practice.pass_intention` fixture writes a private plan to a frozen carrier. It samples the live observer's actual ball picture, chosen actions and positions. No production thinker or spectator is given that diagnostic access. A late opposite release is a controlled proxy for deceptive or abandoned preparation. The shared turn is not a recorded football stepover and does not supply leg or body-segment evidence.

**What already supports anticipation and correction.**

- Position, velocity, ball state, possession, and lane and recovery values can contribute to an observer's next action. The observer's own facing constrains where he can look and how he will move. Other players' body orientation still does not enter his picture. A carrier's actual touch or an unexpectedly large prediction error shifts the ball estimate back towards what is observed. A touch can trigger a new decision. The late opposite release tests that revision through the ordinary visual path.
- The brain can weigh a possible receive or interception without choosing it. `Moment::weigh` estimates success, value and harm. Possession choices weight harm by failure chance. Off-ball `without_it` weighs play value, cover and running costs, and `choose` keeps or abandons the current choice after comparing alternatives. The move layer executes the resulting option. This already separates an expectation, a pursuit decision and movement. The fixture measures each and supplies no reason to introduce commitment timers or extra stored hypotheses.
- Existing positional familiarity `knows` and the teamwork rating pull uncertain teammate positions towards their expected jobs. That influence grows when the observer has a worse picture. It is a prior about places, not time spent playing with a particular player or knowledge of their tendencies. The anticipation rating still changes the ball's expected travel and the resulting race. Its former effect on the leaked private aim was removed with that cue. No data here establish a need for a separate experience or familiarity attribute.

**Paired replay results.** Each row is 16 same-seed pairs per observer, each pair differing only in the private target. Table entries are trials out of 16, counting the member whose hidden plan points towards the common turn when evaluating direction and pursuit. The early interval ends when ball motion can first distinguish outcomes at .6 s. A directional read crosses a 3 km/h lateral forecast in this report. An early pursuit is a chosen `win` option before release. Early physical movement is reported separately from the choice.

| Outcome | Metric | Teammate, old → fixed | Defender, old → fixed |
|---|---|---:|---:|
| Pass with the turn | Correct early direction from any information | 16 → 0 | 16 → 0 |
| Hold after turning | Early pass false alarm | 16 → 0 | 16 → 0 |
| Late opposite pass | Early false direction towards the turn | 16 → 0 | 16 → 0 |
| Each outcome | Premature pursuit choices | 3 → 0 | 2 → 0 |
| Each outcome | Pairs where changing only the private target changed actual early movement | 16 → 0 | 15 → 0 |
| Pass with the turn | Missed direction reads by 1.2 s | 0 → 0 | 0 → 0 |
| Late opposite pass | Missed revisions to the actual direction by 1.2 s | 0 → 0 | 0 → 0 |
| Pass with the turn | Post-release pursuit towards the actual lane by 1.2 s | 16 → 16 | 2 → 0 |
| Late opposite pass | Post-release pursuit towards the actual lane by 1.2 s | 0 → 0 | 0 → 0 |

The old early success in the first row depended on information the observer could not see. With the fix, forecasts, choices and paths matched exactly across all 96 private-target pairs. All moving-ball cases read the actual direction by the end, with median delays of .242 s for the teammate and .283 s for the defender in either direction. The old version had already guessed the genuine direction at release and took .242/.283 s to read the opposite release. The fixture separates those two facts from validity. In the late opposite scene both selected observers read the ball direction without choosing to chase it. The tracked opposition and other teammates continue to constrain the value of that run. In the genuine scene two defenders chose pursuit after release only with the old cue. Whether those were valuable defensive actions requires a live contest and should not be inferred from a fixed track. The same visible turn preceded all three outcomes, and the simulation did not distinguish them before the ball moved. Legitimate missed reads from a visible and discriminating kick preparation remain unmeasured. This small replay measures decisions and movement under a specified track, without measuring interception success in a live contest.

**Validation.** Fifteen focused practice tests passed, including the new same-appearance regression, perception, blocks, onside judgement, closing down a receiver, first-time play, marking and determinism. Protected datasets stayed closed. The 40-minute paired cost check (`python -m practice.compare 4859ec6 . --cost --all`) measured **92.1%** of the tenth-version baseline, under the 110% cumulative limit. Thinking cost was 224.3 s versus 243.7 s projected per 90 minutes on this machine.

**Short match regression.** Twelve 120-second seed pairs (86501–86512) using `practice.compare.one` and the existing tracking-style measures, with no real dataset opened. Shots per match 1.67→2.00, goals .25→.17, offsides .083→.083, completed pass share 74.3%→75.0%, and running 15.51→15.17 km per player per 90 minutes of live play. Every change is smaller than two paired standard errors in this small sample. This is an early regression check, not evidence of equivalent match outcomes.

The next needed capability is a delayed observation of actual preparation with separate geometry, visibility and uncertainty, tested against genuine, held and deceptive actions in football video. The existing German data lack body angle and the sample following a cue is too small for predictive calibration. Production needs a source independent of the selected target before it can benefit from that cue. None of the Step 5 width, transition or line-height work is resolved by deleting the shortcut.

### Observable preparation before release (practice pitch, Step 6, 7.4)

**Footage and review method.** Use professional men's football for decisions about the practice brain. Screen uninterrupted possessions so ordinary passes, holding the ball and changes of direction are eligible, including when nobody receives a pass. Keep the carrier, a possible receiver and a defender in view, with enough detail to see the carrier's feet and the defender's first change of movement. Mark three things separately: the first visible preparation, the earliest point at which the visible evidence supports an action or lane, and the defender's first movement that gives up another option. Ordinary pressure, covering a lane and setting the feet can all be useful without a pass prediction. If the camera cannot establish where the player was looking, leave perception unknown. A clip can show what the player could have seen from their position, with limitations, without establishing what they saw or thought.

**Source access.** SoccerNet's public GSR 2025 training split contains uninterrupted single-camera men’s match sequences. Three 1080p sequences were screened (SNGS-062, -166 and -170), using every 25th image for screening and closer frame samples for the episodes below. Timings use the original 25 fps image numbers, with two frames equal to .08 s. The exact archive is `train.zip` at revision `ce84ee7d9acb2f9fe999ceed2b38e303ffa5efb9`. SoccerNet's full broadcasts and raw tracking videos require approved access and the NDA. Only the public training images were opened. The Above the Pitch channel could not be loaded from this environment (YouTube returned a transport-level 403). The Keepitonthedeck page describes a useful whole-pitch camera, but its match library requires membership and advertises personal coaching use. No membership footage or restricted video was obtained. This PR records references and observations only. [SoccerNet data and access](https://www.soccer-net.org/data) · [Pinned GSR train release](https://huggingface.co/datasets/SoccerNet/SN-GSR-2025/tree/ce84ee7d9acb2f9fe999ceed2b38e303ffa5efb9) · [Dataset paper](https://arxiv.org/abs/2404.11335) · [Above the Pitch](https://www.youtube.com/@above_the_pitch) · [Keepitonthedeck](https://keepitonthedeck.com/blog/tactical-camera-matches)

**Professional men's footage.** These are reviewed examples, not a random sample. The first four rows show closely related situations from one passage, which helps compare the nearby press and passing options. The last row puts the carrier under much closer pressure by the box, so it is a separate example.

| Sequence and frames | Visible preparation and what it could tell an observer | Outcome and first visible response |
|---|---|---|
| 062, 233–255 | Green 50 checks a touch, turns over the ball and carries on. The nearby teammate is available inside. By 239–243 the body turn is visible, without a clear pass swing towards that player. | Holds through the turn. The white defender closes and then sets low by 249. No clear move chasing a pass. |
| 062, 267–296 | Same carrier faces the inside teammate and sets his feet by 269. An inside pass is plausible. The defender is also close enough that continued control or shielding is possible. | The ball is visibly away by 273 and reaches the inside teammate, who returns it. Nearby defender stays in front through release. |
| 062, 357–436 | Green 50 raises his arm towards the group upfield by 365 and keeps the ball. The gesture is visible for several frames. The later change of feet and body from 403 to 413 is more relevant to the eventual pass, whose exact direction is still unclear before release. | No release in the indicated direction. Recycled towards the deeper teammate, visibly away by 415. Nearest defender advances during the hold and stays on his feet. This is a hold followed by a different action. The point alone cannot establish a cancelled pass or purposeful disguise. |
| 062, 453–479 | The deeper receiver controls and carries the ball. A clearer plant and swing are visible around 465–467. More than one teammate remains in view. The swing suggests a release more clearly than the preceding carry, with less evidence for the exact lane. | Ball separates across the front of the defender by 471. Defender reaches across the ball path at about 475, after release. |
| 170, 341–393 | White carrier delays wide at the edge of the box, with a defender square and other players in the box. The inside cut becomes distinguishable around 375–379 as the ball changes direction under control. Before that, a cross, hold or take-on is possible. | First defender steps into the duel around 373–375 and turns as the carrier cuts inside. A second defender extends a foot around 387. The first step could be ordinary closing pressure, so it cannot be scored as chasing a feinted pass. The head and feet are insufficient to identify a deliberate disguised pass or a cancelled kick. |

**Counts and limits.** Across the three clear professional releases in 062, **0/3** tracked defenders clearly moved into the eventual pass lane before release. One was visibly reaching for it shortly afterwards. In the two non-release episodes (the check in 062 and the initial wide hold/cut in 170), there was no clear commitment to a passing lane. The separate upfield gesture in 062 would yield **one false alarm out of one** if treated as a definite pass into that area. This is a counterexample to using the gesture alone, not a measured false alarm by the defender. Actual correct early reads, false alarms and missed opportunities cannot be scored from these views. A defender who holds position might have read the action correctly and chosen to keep covering. No premature pass-lane commitment was identifiable, and no confirmed dummy or cancelled kick was available for a separate count. These related clips also say little about frequency. With a second reviewer, show the same situation only up to successive pre-release frames, ask for pass, hold, or unknown and a lane if supported, then label the outcome and physical response independently. Score correct early reads and missed opportunities on clear, contestable releases, false alarms on holds and direction changes, and harmful physical commitments separately. Include cases where the observer has a poor view.

**Separate college footage pilot.** The Washington State–Utah women's NCAA broadcast helped check camera framing and annotation. Around the displayed first-half clock 09:58–09:59, the WSU receiver starts moving towards an outlet around the time the ball carrier turns under pressure, before a clear release. Both normal support and anticipation fit that movement. Around 10:05–10:06, the near-side receiver enters the broadcast frame after the ball has gone. Around 10:08–10:09, WSU 25's backswing and the Utah defender's block attempt can be seen, but the receiving lane is partly outside the shot before the ball is kicked. These examples do not enter the professional counts. [Washington State broadcast](https://archive.org/details/youtube-g6MlsZJq7K8)

**Practice-pitch implication.** The combined ChatGPT, DeepSeek and Perplexity research helps explain why a player might prepare for several plausible outcomes with their positioning, then act as better evidence arrives. The papers support context, uncertainty, changes of mind and the cost of being wrong. They provide no basis for assigning a pass from a gesture or using a fixed reaction time. The existing practice picture already has position, movement, possession and real ball observations, and the decision layer weighs a pursuit against holding cover. It can represent pressure, changing lanes and an actual change of ball direction. It cannot represent the planted foot or swing of another player when player and ball movement still look the same. The footage shows why that distinction could matter but does not establish how much the extra detail helps before release, or when changing an action pays off. Keep the predictor and runtime as in #133. Next, use a professional men's set with more matched pre-release views, including clearly visible cancelled kicks and dummies, and check whether a second reader gains useful information from the full view versus the same sequence viewed as player and ball tracks. Carry forward the width, transition and defensive-line questions. No simulation runs were needed for this footage check. Projected practice thinking cost remains the last measured 92.1% of baseline. The reserved datasets stayed locked.

### Keeping options open under uncertainty (practice pitch, Step 6, 7.4)

**Question.** Before release, does counting other useful actions as well as the best one change where a player goes? Look for better access to more than one outlet, the cost if the carrier holds, and which side actually controls the next ball. A change in direction alone is weak evidence. Keep the separate outcomes visible because their frequency and cost in this situation are unknown.

**Research.** Waymo describes several possible trajectories conditioned on road context. Javdani and colleagues describe useful assistance before the human’s goal is certain. Baker, Saxe and Tenenbaum tested goal inference from actions and constraints in animated mazes. These are three different questions about forecasting, choosing and inferring. The football work by Gredin and colleagues supports combining movement and context, with the cost of an error affecting judgement. None gives the practice pitch a probability for a particular lane. Sources consulted were the authors' summaries and published abstracts, plus the [previous football review](#private-pass-plans-and-observable-evidence-practice-pitch-step-6-74). [MultiPath++](https://waymo.com/research/multipath-efficient-information-fusion-and-trajectory-aggregation-for-behavior-prediction/) · [Shared autonomy](https://arxiv.org/abs/1706.00155) · [Inverse planning](https://doi.org/10.1016/j.cognition.2009.07.005) · [Gredin 2021](https://doi.org/10.1080/02640414.2020.1845494)

**Existing mechanism.** In `think.cpp`, `without_it` tries movements at .9 and 1.6 s. For a contested ball it can value both sides gaining possession. After a regain it also considers where the player would be if his side lost the ball again. In `worth.cpp`, `Moment::worth` keeps the best variant for each receiver, compares carries and a possible shot, discounts alternatives near a better one and combines the remaining values. A move can therefore help by cutting two threats or opening another route. Those values describe available opportunities. They do not give the probability of each private goal. The observer's estimate of receiving compares his own offer to the best pass. There is no explicit inference of a changing goal from a sequence of rejected opportunities.

The player can reposition without choosing to chase. The costs of leaving cover, running and turning enter the comparison, as do success and the harm of losing possession. This gives some consequences of an incorrect move. It does not simulate the cost of reversing that particular choice after each possible release. The ordinary decision comparison can change the action, and #133 already verified belief revision after a contrary release.

**Controlled check.** Run `python -m practice.option_cover`. Reuse #133's same turn and held ball with normal sight, player 8 offering or opposing player 9 near the carrier, one live observer at a time. Eight seeds (87101–87108) and both reflections give 16 starts per observer. At .6 s record distance changes to each original outlet and the held ball. Count early pursuit separately. Then compare the observed position and last .1 s average velocity with standing at the original spot. Start a fresh live contest from each, forcing a ground pass to outlet 8 on the side of the turn or 9 on the opposite side. Both players are real options in the lineup. Only the test harness sets the release. Count the first side to get or catch the ball within four seconds, separating unresolved balls. The opposite release is a misleading setup for the analyst. Other players cannot read the turn itself.

For a diagnostic comparison, in a temporary copy of the practice source insert `n = std::min(n, 1);` immediately after sorting `found` in `Moment::worth`. This removes lower ranked entries from the combined value while retaining pressure, ground and loss terms. Save the outputs of `prepared(seed, mirror, defender)` for the same starts. Feed those outputs to the ordinary build in place of the call to `prepared` in `main` so **all** live contests use the same full brain. This tests the contribution of alternatives during preparation only.

**Measurements.** Neither observer chose early pursuit in any start in either version. Counting the alternatives changed the .6 s position in 4/16 offers and 3/16 defensive starts. Mean distance between versions over all starts was .008 m and .023 m respectively. The ordinary defender moved .51 m nearer the first outlet and .77 m nearer the held ball on average, but .26 m farther from the opposite outlet. The offering player moved .75 m from his original spot and .29 m farther from the carrier. Distance to the holder measures proximity only.

| Attacking side first to control, out of 16 | Stationary | Prepared with only top entry | Ordinary preparation |
|---|---:|---:|---:|
| Offering player, ball to original spot | 15 | 8 | 8 |
| Offering player, opposite outlet | 15 | 16 | 16 |
| Defender, pass with turn | 15 | 15 | 15 |
| Defender, opposite outlet | 15 | 15 | 15 |

**Follow-up on the eight misses.** The receiver has moved. Forcing the pass to his new feet gave 8/16 attacking controls, seven opposition controls and one unresolved. The brain's own near ground-pass target, which allows for motion, gave 16/16. Its farther lead gave 0/16 (14 opposition, two unresolved, versus 13 and three with only the top entry). Both preparation versions had the same attacking counts for each target. These are forced alternatives. The carrier did not pick the longer lead in this test.

**Inference and limits.** The cost of testing a run with the wrong pass target can be larger than the effect of removing secondary options. The existing mechanism can influence preparation, with no demonstrated gain from replacing it here. The contests restart gaze and memory and use approximate velocity. The initial scene, mostly uncontested outlets and frozen teammates during preparation limit what can be concluded about coordinated runs or defensive cover. The held branch measures movement only. A weak outcome for one forced lead does not establish a bad choice or a general passing fault.

A useful further check is whether the live carrier chooses a reachable target when the receiver changes pace and a defender can contest both routes. Use the existing deep regain and wide support cases, then check the cost of stepping out against a runner. Those #130–132 dependencies remain unresolved. Ten targeted practice tests passed covering perception of private plans, defensive value, cover, offers and restoring imagined positions. No production cost change. The last cumulative measurement was 92.1% against the 110% limit. Reserved datasets stayed closed.

### Passing into movement (practice pitch, Step 6, 7.4)

**Question and checks.** Does the live carrier choose a useful place for the receiver? A change would need a repeated, avoidable error under pressure, with a better available choice using the same information. Check first control, the value of alternatives, the receiver's adjustment and the defender's race separately. Keep steady runs, other outlets and the cost of losing possession as controls. A high success rate alone could just mean avoiding difficult passes.

**Automated comparison.** Run `python -m practice.receiving_sample GERMAN_FOLDER LEARN_FOLDER`. Use the seven German men's first and second division matches (Bassek et al.) and the seven SkillCorner men's A-League learning matches in matches.json. Use only detected players for SkillCorner. A defender off camera can make space look free. Missing ball frames are excluded, but the converted files cannot guarantee every finite ball position was directly observed. No reserved matches.

Use the same 5 Hz carrier check for both sides and the practice pitch. Take consecutive inferred controls by different outfield teammates, 0.4–2 s apart, ball at most 1.5 m high, travelling 5–25 m straight-line distance. Require live play and the receiver's track from 0.8 s before the last carrier sample through control. These are likely completed exchanges. The intended recipient, exact kick and failed attempts cannot be recovered reliably this way.

Compare two 0.4 s windows before departure. A turn takes priority if speed is at least 1 m/s in both and direction changes by over about 45 degrees. Otherwise label a speed change of at least 1 m/s, or steady. Match by that label, pressure within 3 m of the ball, nearest opponent within 2.5 m of the receiver or farther away, open ground lane (`real.open_way`), distance 4–12 or over 12–20 m and speed below or above 2 m/s. Each simulated case gets the mean of matching real cases, allowing reuse. Distances below are receiver displacement along the initial run for speeds of at least 2 m/s. All cuts are for analysis only.

| Comparison under pressure | Sim cases | Sim metres | Real metres | Sim seeds with shorter mean |
|---|---:|---:|---:|---:|
| German, broad groups | 41 | 5.19 | 4.11 | 2/19 |
| SkillCorner, broad groups | 39 | 5.25 | 3.96 | 2/19 |
| German, also within 0.5 m/s and one frame of time to control | 34 | 4.97 | 6.42 | 15/18 |
| SkillCorner, same tighter comparison | 28 | 4.61 | 6.21 | 15/16 |
| German, also same heading group | 24 | 4.49 | 6.04 | 13/16 |
| SkillCorner, also same heading group | 17 | 4.14 | 6.07 | 9/12 |

**Measured.** 1,667 German and 1,526 SkillCorner exchanges. In 24 three-minute practice games (seeds 5001–5024, balanced 4-3-3, level 75, standard first 15 s exclusion), 208 exchanges, 206 and 195 with broad matches respectively. Matching speed and duration reverses the difference. It persists grouping runs towards the ball, across or away (within 60 degrees of either radial direction, otherwise across). Including unpressured cases with tight speed, time and heading matches gives 4.67 vs 5.84 m (67) and 4.39 vs 5.37 m (53). These comparisons share games. Time to control is itself affected by the pass. This describes how players arrive, without identifying the cause. Only 8 accelerating, 15 braking and 2 turning simulated exchanges matched the German broad groups. Steady movement dominates.

**Live decisions.** Replay German situations with the carrier under pressure, using all 22 players, causal starting velocities and `replay.placed`. Draw up to 32 complete starts per group. Restart all minds, let everyone decide for four seconds and pair ordinary vision with perfect sight for everyone on the same seed. The label describes the real receiver before restart. He may change his mind before the simulated kick. Choosing someone else can be sensible.

| Original receiver | Starts | Ground pass to him | He controlled first | Same two counts with perfect sight |
|---|---:|---:|---:|---:|
| Accelerating | 18 | 4 | 2 | 4 / 3 |
| Braking | 23 | 10 | 7 | 9 / 7 |
| Turning | 10 | 0 | 0 | 1 / 1 |
| Steady | 32 | 8 | 7 | 8 / 6 |

Of 83 ordinary starts, 36 ground passes went to another target and 25 had no ground pass as the carrier's first recorded kick or loss within the window. Of the 22 sent to the reference player, 16 reached him first, two reached another teammate, three reached opponents and one was dead. Perfect sight gave 17 reference controls across 22 attempts, with different choices and outcomes. No evidence here that improving sight alone solves it.

47 of 58 ground passes could be matched to the last recorded choice by kind, player and aim. On those 47 the target was a median 2.50 m from the player's feet around release. Median receiver position error around the first 0.15 s forecast was 0.16 m (nearest 10 Hz frame). 43 had the highest recorded value, including 17 of 18 matched passes to the reference player. Median estimated chance was 0.984. These are internal judgements on a subset. The short forecast cannot validate the whole run, a top score cannot validate the valuation, and pass chance is not a prediction of named first control alone.

**Controlled check.** `python -m practice.moving_receiver` uses 112 mirrored or paired starts in central, wide and deeper layouts, two seeds. Three had no kick or loss. In 109 ground passes, 83 named receivers, eight other teammates and eight opponents controlled first. Ten remained unresolved at 3.5 s. Only two receivers had accelerated by release. 26 accelerated in the following half second, including all eight opposition controls. This can be a response to the kick. The setups repeat geometry and are not independent matches.

In the first printed midfield example a defender won despite a 0.09 m short forecast error and the carrier rating the pass highest. Perfect sight kept the loss. In the deep example the forecast missed by 0.63 m and the ball was unresolved. Perfect sight changed the outcome to a reception. Restarting the contests from approximate release positions with four matched seeds gave attacking controls of 4/4/0 and 3/4/0 for original aim, recalculated near and farther lead respectively. These restarts reset gaze, body direction and memory. They cannot establish that a different live choice would have won. The forced replay helper now converts velocities to contiguous doubles before native code reads them. Discarded early forced results from single-precision frame differences. Verified identical deep outcomes for single, double and column-major inputs. #135's original starts already used doubles.

**Interpretation.** In `mind/worth.cpp`, the near pass already allows for movement. The other existing target adds eight metres towards goal. Passing skill affects spread. The contest estimates arrival from current movement with ordinary legs for others, checks the lane and allows a late receiver to collect a rolling ball if unopposed. `mind/think.cpp` weighs success, interceptions, pressure, losses and alternatives. `world.cpp` executes the kick with ability, composure and error. The receiver can reconsider. There is no explicit estimate of whether he keeps his run and no individual model of another player's starting ability in that race. Giving the passer private plans or exact hidden ratings would invalidate this test.

**Decision.** Leave production unchanged. Next trace the same uninterrupted races from choice through first contact, including failures. Compare where the planned kick would cross the run, where the actual ball crosses, when the receiver changes his route and who can reach it first. Start with pressured steady runs and braking. Inspect clips for ambiguous changes only. No demonstrated link yet to #130–132. Deep starts are not regains and these samples do not vary the defensive line. Nine targeted practice tests passed. Generating the 24 games took 88 s wall time, the paired audit with cached games about 24 s and the controlled check 15 s. No match runtime change. Last cumulative measurement 92.1% against the 110% ceiling.

### From choice to contact (practice pitch, Step 6, 7.4)

**Check before changing anything.** First verify that the tracked exchange was a pass to that man. Look for the shortfall before first contact, then separate distance covered from direction. A better pass would have to be available in the carrier's picture, survive plausible kick errors and justify the risk of losing it. Check other outlets, failed attempts and changes of direction. More metres alone are not success.

**Reproduce.** Run `python -m practice.pass_contact GERMAN_FOLDER LEARN_FOLDER RAW_FOLDER` with the same converted games as #136. In RAW_FOLDER use the seven corresponding Bassek et al. event and tracking files named `02_DFL-MAT-….xml` and `03_DFL-MAT-….xml` as in convert.py. Only the seven learning IDs in matches.json are loaded for SkillCorner. For this run the German event files came from the [IDSSE mirror](https://huggingface.co/datasets/pysport/idsse-data) with sizes checked against its manifest. Research and limitations are in the [index](RESEARCH_INDEX.md).

**What caused the large gap?** The 5 Hz method finds a player near the ball followed by a different teammate near it. It can mistake a loose ball for a pass. In both tight comparisons one apparent pass followed a block, one a tackle and one a loss. For example in seed 5007 around 174 s, opponent 20 kicked, player 2 blocked, then 3 collected. Player 2 never aimed at 3. Also, two German-matched and one SkillCorner-matched exchanges had another intended receiver. These comparisons use overlapping simulated cases. Do not add the counts.

| Pressure, speed, heading, movement change, distance band, room and lane matched | German | SkillCorner |
|---|---:|---:|
| Also match control time as in #136, simulated / real metres along run | 4.49 / 6.04 (24) | 4.14 / 6.07 (17) |
| Same cases up to first proximity within 1.8 m | 4.22 / 5.65 | 4.00 / 5.72 |
| Require one ground kick by that passer within 0.4 s of the proxy, aimed at that receiver | 4.92 / 5.79 (19) | 4.89 / 5.44 (13) |
| Actual path length for those linked cases | 5.44 / 6.27 | 5.70 / 5.67 |
| Linked, drop control time matching | 5.29 / 5.83 (26) | 5.27 / 6.09 (19) |

The original difference mainly built up before proximity, a proxy for contact. After linking the kick, 14/19 and 9/13 simulated runs were shorter along their initial direction. In the German comparison the remaining 0.87 m mostly reflects less ground covered. In SkillCorner they covered about the same ground but changed direction more. The carrier's mean aim projected along the initial run was 4.29 and 4.35 m respectively. Players can meet a rolling ball beyond that point. Conditioning on time to control changes the size and sample, without explaining the whole difference. Linking only the simulated side is a sensitivity check. The real side can also contain false exchanges. Neither residual identifies a single football fault.

**Live play.** Reused the #136 design, 24 three-minute games, 208 simulated and 3,193 real exchanges. Separately traced all 682 ground kicks after 15 s in those games, including failures. At actual release 83 targeted someone moving at least 2 m/s, 4–20 m away, with an opponent within 3 m of the ball. First recorded contact and control agreed for 51 named players, nine other teammates and 17 opponents. Five ended in a dead ball or restart, one was censored. Three early contacts and the censored case lack the 0.4 s check. Across the other 79 attempts the receiver moved 1.66 m along his run by that check, versus 1.64 m on 50 direct receptions. Counting only successes changes little at that early point. Later movement after an interception would answer a different question.

In those 50 receptions the ball was a mean 0.064 m off the intended line at the early sample. That tests direction only. The defender initially closest to the aim closed 0.48 m on it by contact on average. The receiver's body moved 4.35 m along the run by the last pre-contact frame against 3.48 m implied by the aim. These 10 Hz frame measurements are approximate.

Only credit a valuation when the recorded thought matches player, kind **and aim**. 40 of 79 matched, including 29 direct receptions. First-time or revised actions need special care. In those 29 the final sequence choosing that player started 0.25 s before release on average. Aim changed by 0.25 m. The last stored observation was 1.54 m from the receiver's position at thought time on average. The receiver first chose to win the ball 0.32 s after release, aiming 0.36 m beyond the kick target along the original run on average. This measures a decision, not the first physical movement. Sight delay, a short forecast and the whole pass are different things.

**What else was reachable?** For the first eight seeds, inspect saved thoughts without interrupting the match. Eleven kicks had a verified matching internal picture. Mean 0.15 s forecast error was 1.25 m for eight direct receptions, 1.92 m for two opponent controls and 1.43 m for one other teammate. Too few for calibration. The passer evaluates discrete near and farther ground targets and accounts for error and interception risk. He does not search a continuous window of directions and speeds.

For each shortlisted ground destination to that player, estimate motion from the passer's current and forecast positions only. Run the existing ball and arrival models on nine combinations around the direction and the open-lane check's 11 m/s speed, plus or minus the existing unhurried ground kick spread. Count receiver arrivals strictly before perceived opponents. Four pictures contained another such destination. None won more trials than the choice. Even the two interceptions looked reachable in all nine trials. This simple race ignores execution delay, uncertainty about missing players, other teammates and value after reception. It cannot prove optimality or justify replacing the live calculation.

**German failed attempts.** Align open-play flat pass timestamps to each half's frame clock and require a departure by the named passer within two 5 Hz frames. Only use the first 0.4 s to estimate ball velocity, with player velocities from the preceding 0.4 s. Use the same ball law and ordinary arrival estimates for up to three seconds. Leave races within one tracking frame unresolved. Exclude short paths below 2.5 m and possible immediate blocks within leg reach. These are diagnostic filters and some deflections can escape detection.

| Event screen | Completed or other non-failure | Unsuccessful |
|---|---:|---:|
| Total | 3,493 | 388 |
| No recipient label for validation | 11 | — |
| Timing or departure uncertain | 2,534 | 270 |
| Missing tracking or incomplete sides | 101 | 18 |
| Short or possible immediate block | 107 | 22 |
| Nobody reachable | 11 | 9 |
| Ambiguous | 13 | 6 |
| Retained | 716 | 63 |

Before applying it to failures, the estimate agreed with 680/716 named recipients and 151/154 in the moving, pressured distance band. Only 26 failures met that band. Mean early movement was 1.41 m on the 154 and 1.70 m on those 26 inferred runs. Failed kicks can point away from the intended player. Low coverage, timing error and different mixes of situations rule out treating these as a correction to the matched table. SkillCorner supplied no equivalent labels here. No footage was needed to settle the false simulated exchanges. Video cannot establish which other aim was available in a simulated player's picture.

**Decision.** Correct the measurement and retain the brain. Next isolate first-time and revised choices in the unlinked thoughts, then compare the predicted and actual defender arrival on intercepted passes where the receiver appeared to win. Preserve alternative value and turnover cost. No direct evidence here about width, deep regains or line settings. Eight focused practice tests passed. Recording the 24 games took 87 s wall time, plus 36 s for saved pictures in eight of the same seeds. The latter reproduced the recorded stretches and event counts. No extra match work in production. Last runtime measurement 92.1% against 110%. Reserved data stayed closed.

### Interception after release (practice pitch, Step 6, 7.4)

**Decision record.** Reuse the 24 games from the choice-to-contact check. The last ordinary thought must be strictly before the kick. A thought can bear the kick's timestamp because the simulator records the kick at the end of one tick and evaluates the next thought at that same clock value. The first-time decision is separate and is identified by the paired touch and kick events. Across 682 ground kicks the old timestamp cutoff matched 415 ordinary choices. The corrected cutoff matches 636 by receiver and aim. The other 46 were first-time passes. Of the 79 moving, pressured kicks with enough flight to inspect, 76 were ordinary and three were first-time. All 76 ordinary choices match. Fifteen receiving choices in the first eight seeds now have matching internal pictures, up from eight. The corrected attribution accounts for the supposedly missing or revised choices in this sample. Genuine revisions before the final choice still occur. The last ordinary thought cannot tell us how first-time choices were valued.

**Arrival check.** Use `python -m practice.pass_contact GERMAN_FOLDER LEARN_FOLDER RAW_FOLDER`. The first eight seeds have inspectable saved thoughts. Keep the real kick and outcomes from continuous play. Run the same offline simple arrival model four times, using the passer's picture and 11 m/s, substituting tracked positions and previous velocities at the same forecast time, moving to the release state, then using speed and direction from the first two complete post-release frames. In each estimate count a receiver only when he could reach a point on the rolling path before all opponents reach a point on it. This is a comparison of physical opportunities. It omits reaction, choice, other teammates and first-touch execution. The speed from the frames is an early-flight estimate. The live carrier uses its own estimates and interruption risk, as described above.

| Actual outcome in eight seeds | Cases | Receiver first in picture | With actual movement | At release | With measured flight |
|---|---:|---:|---:|---:|---:|
| Named receiver touched first | 15 | 14 | 13 | 13 | 15 |
| Defender touched first | 8 | 7 | 3 | 4 | 5 |

**Two original cases.** In seed 5002 at 117.425 s, the actual positions and velocities reverse the all-player order. Faster measured flight reverses it again. The named receiver chose to meet it around 0.30 s after release and the 10 Hz frames put him at least 1.88 m from the ball before the interception. Seed 5003 at 17.042 s had much older clear looks at both players (12.7 and 16.8 s) and forecast position errors of 3.23 and 3.84 m. With the actual release state and flight the race favoured a defender. The receiver made no win decision before the interception. Live choice estimates were about 0.69 and 0.62. The previous nine-point race gave nine receiver wins in each. That simplified result made the passer look more certain than his recorded judgement.

**What remains.** In the five interceptions where the final offline race still favoured the receiver, no sampled receiver got within the 0.9 m maximum foot reach before the defender's touch. Minimum sampled gaps were 1.18–1.88 m. Two made no win decision, one first did so 1.58 s after the kick, and two did so by 0.30 s. At 10 Hz this cannot rule out a brief closer approach. The trace shows differences in the decision to contest and in the ability to turn an estimated arrival into movement. It provides no direct example of the named player reaching the ball and failing to control it in these five. Flight substitutions alter the apparent winner in both directions across cases. Neither delayed sight, a single arrival-time bias, revised choices nor kick execution explains all eight.

**Development decision.** The identified fault was in the research tool's timestamp cutoff. The sample does not isolate a recurring incorrect belief that merits a brain change. The literature already indexed supports using movement and trajectory while modelling uncertainty. These comparisons say little about human motor timing, so no numeric human limit was fitted. Eight focused practice tests passed. Reused the 24 recorded seeds and regenerated saved pictures for eight. Reserved tracking stayed closed. The diagnostic adds zero work during practice matches. Last cumulative timing was 92.1% against a 110% limit.

**Next Step 6 checkpoint for approval.** Start with 3.3, sharing responsibility for a runner. Use the #132 runner and pressure replays, and compare a runner crossing two defenders with a matched hold or late change. Measure duplicate tracking, gaps and when each defender corrects his movement (9.3). Keep a successful solo track and an ambiguous run as controls. Check independent anticipation (7.4) before asking whether a teammate's signal (6.4) adds useful information. The practice pitch already has a loose-ball claim, which does not identify who should take a runner. For 3.6, the same distinction between a reachable place and a teammate acting on it matters when runs create space. Width and deep transition evidence motivate separate tests. The interception sample does not establish a common cause for those or the line-height gap.

### Sharing responsibility for a runner (practice pitch, Step 6, 3.3)

**Checks.** A useful response covers a runner who can receive, keeps the other outlet or dangerous space covered and avoids redundant movement. After a stop or reversal, check whether a defender can regain useful position. Changes should preserve marking, pressing, cover, offside and response to the line-height instruction. Counting a change of nearest player alone cannot distinguish a handover from a runner moving between two defenders who held their places.

**What the player already evaluates.** `Places` in `mind/think.cpp` forecasts positions of teammates and opponents from each defender's own picture, including observed velocity. It looks at the closest teammate to a zone or a point two metres goal side of a runner. The marginal value of moving there falls if a teammate is already expected nearby. The cost of leaving a place depends on the danger of what opens and whether anyone else can cover. `without_it` also tests pressure and interception from the imagined new position. It estimates the time to press the carrier using the player's own legs, and ordinary legs for other players. Current movement and recently observed threats feed the choices, with time to reconsider. The off-ball runner test within `Places` uses projected proximity. It has no separate estimate of a specific teammate's willingness or ability to turn and take that runner while keeping a second job covered. The missing distinction is between getting near a runner and being able to defend what he can do from there.

**Sample.** Run `python -m practice.runner_cover GERMAN_FOLDER LEARN_FOLDER`. Scan the seven German and seven A-League learning games at 5 Hz, using 1.6 s non-overlapping windows. Keep a single outfield carrier and a low ball. Select an off-ball attacker within 6–26 m of the ball, moving at least 4 m across the pitch and farther sideways than up or down it. Require two defenders initially within 10 m of the runner, with continuous tracks for the runner and both defenders. The German replays also require full teams. Sort the German starts into the existing practice formation by relative positions. All simulated defenders choose freely against the same recorded attackers and ball.

The screen retained 170 German and 157 SkillCorner sequences. Replay a seeded sample of 96 German windows from six matches once with normal vision and once with perfect sight. These are clips, not independent matches. Compare pressure within 3 m, ball depth, a second attacker within 8 m, and ball movement of at least 4 m across the window. The SkillCorner cross-check uses detected positions only, including the two initially nearest *visible* defenders. Missing players may affect both the group and the passing-lane estimate. It therefore has no full-side or offside check.

Original checkpoint (before the formation-slot correction below):

| German comparisons | Real | Practice | Practice, perfect sight |
|---|---:|---:|---:|
| Mean gap to nearer of the pair, all 96 | 4.15 m | 4.42 m | 4.34 m |
| Both goal side and within 4 m, share of frames | 0.6% | 0.5% | 0.5% |
| Closest eligible defender changed from start to finish | 2 | 1 | 2 |
| Other visible eligible ground outlets, mean count | 1.38 | 1.42 | 1.42 |
| Eligible runner with open lane and no nearby goal-side defender, all 96 | 24.4% | 31.6% | 31.1% |
| Same measure, quiet ball (37) | 14.7% | 29.4% | 28.2% |
| Same measure, ball moves (59) | 30.5% | 33.0% | 33.0% |
| Metres moved by the defensive pair, quiet ball | 8.34 | 5.64 | 6.03 |

The lane check uses `real.open_way` to test a ground pass to feet and the current offside line in complete samples. It does not measure what a carrier will choose. Less movement can be sensible when an outlet stays covered. In 92 clips with comparable SkillCorner groups, the open-lane proxy using the pair and visible players was 33.7% in practice and 24.9% in SkillCorner. The initial pair was about 0.46 m farther away on average in practice. This comparison differs in geometry and visibility. It is a directional cross-check.

**Inspect the movement.** Plotted the ball, runner and pair in two quiet-ball disagreements and in the shared switch at seed 53081. In 53075 one real defender tracked the runner goal side. The replay defender followed more slowly, with the second man keeping another position. In 53123 the real defender shadowed the runner laterally. The replay defender briefly moved with him before choosing a position nearer the carrier. The two replay forecasts sampled around one second still showed the runner farther from the ball than he had moved. This is evidence of perceptual error in those clips. The paired perfect-sight results show that inaccurate sight cannot account for the whole sample. In 53081, both pairs changed which defender was closest. The second real defender moved with the run. The second replay defender held almost still while the first dropped. These traces record positions and choices. Real player intent and communication are unknown.

**Review correction (31 Dec, #139).** The original paired replay assigned the defending first side to its with-ball shape and left the recorded opposition in its original outfield order. Use `replay.placed(..., first_with_ball=False)`, map both sides to their appropriate shapes and remap the holder and inspected runner identities. Repeat the same samples and seeds, not the controls. Counts 170/157 and the 96 pairs are unchanged. Corrected results:

| German comparisons | Real | Practice | Perfect sight |
|---|---:|---:|---:|
| Mean gap to nearer of pair, all 96 | 4.15 m | 4.41 m | 4.34 m |
| Both goal side and within 4 m | .6% | .7% | .7% |
| Closest eligible changed | 2 | 1 | 3 |
| Other eligible open outlets | 1.38 | 1.42 | 1.42 |
| Eligible open lane, no nearby goal-side defender, all | 24.4% | 30.8% | 30.2% |
| Quiet ball (37) | 14.7% | 28.2% | 27.0% |
| Ball moves (59) | 30.5% | 32.4% | 32.2% |
| Pair movement, quiet ball | 8.34 m | 5.46 m | 6.17 m |

Broadcast matched proxy 33.2% vs 24.9%. Example seeds 53075, 53048 and 53081: the replay still moves less with the runner; in 53048 both forecast positions at around 1 s are stale, and in 53081 the second replay defender still nearly holds his position. The originally reported gaps and clip labels above are historical; the corrected results take precedence, with the same conclusion. No C++ or runtime change.

**Controlled choices.** The #132 lineup now has a crossing attacker, a hold, a gradual stop or a reversal, each mirrored with two seeds. Test pressure and the presence of another outlet. In the original layout the defenders sometimes hold while the runner passes from one to the other and the lane stays screened. The across-line run changes the nearest eligible defender in 15/16 starts. The hold, stop and reversal change it in none. In a separate 16-start check, move the carrier across by 6 m to change the lane. Pair distances barely change between the pressure settings. For the crossing run the eligible open-lane share falls from 26.9% to 3.8% under pressure. For stop and reverse it falls from 38.5% and 34.6% to zero. The run and the cover pair alone cannot explain the difference.

With the second defender closer to the runner, vary only his lateral speed from −4 to 0 to +4 m/s, one seed. The first defender's initial destination is the same, but its estimated positional price differs. His later destination changes in the stationary case. In these three starts the chance of the runner finding an eligible open lane increases when both defenders move more, including a short overlap. This probe shows the defender can react to a teammate's movement. It does not establish that following harder would improve the team's position. A high, middle and low dial comparison in the initial layout yields different movement, with the runner's lane screened in all three. This establishes no explanation for the Step 5 line-height gap or the width finding.

**Decision and dependencies.** The evidence identifies quiet possessions where the practice pair follows less and leaves more space. It does not isolate a recurrent incorrect valuation of who can take a runner. The replay fixes the carrier to the recorded path without letting him exploit openings. Role assignment, short replay history and the proximity measure limit what can be concluded. For 3.6 the counterpart is whether a runner's movement frees a second attacker. For 9.3, the stops and reversals need a check of how a player revises after seeing the change. The shared-knowledge study and these traces cannot determine when a signal (6.4) is required. Positional responsibilities (Step 7) could alter which player should stay close. This checkpoint leaves 3.3 open. Replay tools and evidence only. Eight focused practice tests passed, covering marking, pressing, cover, offside and defensive replays. Recorded thoughts and ordinary replay returned the same positions by the coverage measures in the three inspected clips. The final diagnostic took 25 s wall time. Reserved matches stayed closed. Last cumulative runtime 92.1% against 110%.

### Attacking combinations (practice pitch, Step 6, 3.6)

31 December 2026, diagnostic only on the merged #138 runtime (`45ffee0`). No new calibration or production code. Before measuring: an opening should be useful for the whole side, even if the runner does not receive; a run is not automatically worthwhile when cover is lost, the route closes or the ball can progress another way. Compare completed exchange proxies, matched live choices and solo replays; never force a forward movement or an absolute combination rate. The seven full-tracking German first/second-tier matches, seven observed-only A-League learning matches and practice 4-3-3s at 75 are different populations. Keep reserves and spare closed.

**How real players coordinate (research, not rating targets).** FIFA's [combination session](https://www.fifatrainingcentre.com/en/practice/elite-sessions/in-possession/combination-play-in-the-final-third.php) teaches triangles, moving opponents and timely runs; its [Croatia match analysis](https://www.fifatrainingcentre.com/en/game/game-analysis/world-class-tactics/croatia-evolving-third-player-combinations.php) describes Modrić attracting pressure, choosing a bounce, flick or delayed touch, and Brozović/Kovačić adjusting when access closes. UEFA's [Spurs/AZ analysis](https://www.uefa.com/uefaeuropaleague/news/0297-1d4cf55dc517-eee22d2b5c4d-1000--uefa-europa-league-performance-insights-how-tottenham-hotspur-came-from-behind-to-beat-az-alkmaar-and-the-variations-used-in-the-wide-areas/) explains reacting to the defender, competing routes and balance behind an overload. Liverpool's [Kerkez interview](https://www.liverpoolfc.com/news/milos-kerkez-marseille-ucl-aims-recent-form-and-learning-andy-robertson) describes making room for the winger/striker regardless of whether he receives (official indexed transcript); the [Xavi masterclass summary](https://learning.coachesvoice.com/cv/xavi-tactics-barcelona-rijkaard-guardiola-third-man/) connects third/fourth-player movements and positional roles. These are expert examples, not frequencies or complete measures of perception. [Martens, Dick & Brefeld 2021](https://doi.org/10.3389/fspor.2021.676179), sections 4–5: 54 Bundesliga matches, 5,277 possessions with at least three passes, 31,824 passes; movement-sensitive reachable space weighted by pitch value predicted shots better than simpler space measures. Their 30-game/98-player analysis measures players' own exclusive valued space, not causal decoy effects or what a player knew. [Fernández & Bornn 2018](https://barcainnovationhub.fcbarcelona.com/investigation/wide-open-spaces-a-statistical-technique-for-measuring-space-creation-in-professional-soccer/) distinguishes occupation from space created by dragging opponents; author summary available, conference PDF unavailable. Neither implies a fixed movement reward or a grid model in our runtime.

**Already in the brain.** `without_it` imagines the current holder or loose-ball winner at .9/1.6 s, other players' movement, danger and cover. `imagine` moves the candidate runner and expects the nearest marker to follow partly; `Moment::worth` values all distinct routes, even a route to a different player, competing with leaving-position and effort costs. `choose` retains a good action and accumulates evidence to switch. Existing first-time play, pass geometry, recovery and offside are reused. The off-ball evaluation does not explicitly envisage the next held-ball recipient as a distinct possible future holder, anticipate a teammate's new tactical job or observe a private intention. In contrast, the on-ball `with_it::then` already builds the recipient's future scene and calls `Moment::worth` to evaluate his possible onward passes, carries and shots; a new on-ball lookahead system would duplicate it. `moment` mainly extrapolates players' visible motion with ordinary opponent reactions; changing the holder for a loose ball is not predicting an arbitrary relay.

**Quick exchange screen.** `python -m practice.combination_sample GERMAN_FOLDER LEARN_FOLDER` uses 5 Hz inferred control epochs, distinct outfielders, 4–25 m low balls (up to 1.5 m), 1–10 frames per transfer, uninterrupted live team possession, same inferred intermediate holder in the gap of at most 2 s. The last player's position is finite throughout. Returns A-B-A are not necessarily deliberate one-twos; distinguish those where A moves ≥2 m forward from first departure to return. Third-player proxy A-B-C requires C moves ≥2 m forward by B's first control and overall. The first/second transfer may be a loose recovery in tracking; many first-time exchanges cannot be identified, particularly if intermediate control is never sampled. Broadcast rows are only observed players within 25 m initially for the final runner, no full-side measurements. Simulation: 32 fresh 180 s matches, seeds 8500001–8500032, discard first 15 s and use the standard moving-ball/live proxy. A stricter simulated subset demands a unique ground kick by each inferred passer towards the inferred target, with matching first contact and its time within .4 s. Compare the proxy to the proxy, not the stricter simulated subset to purported real event truth.

| Source | Adjacent pairs | Returns | Forward-moving returns | Early-forward third | Mean net forward ball movement |
|---|---:|---:|---:|---:|---:|
| German | 503 | 196 | 49 | 62 | 1.43 m |
| SkillCorner observed | 407 | 147 | 37 | 40 | 1.57 m |
| Practice proxy | 56 | 9 | 5 | 15 | 8.12 m |
| Practice, both kicks linked | 47 | 6 | 3 | 14 | 8.34 m |

Return share differs (39%, 36%, 16%), but forward-moving returns are 9.7%, 9.1%, 8.9% of all selected pairs, not a clear give-and-go deficit. The linked subset is 3/47. Deep/middle/final-third counts: German 120/301/82, practice 34/19/3; in deep play 53/120 return vs 5/34, in midfield 114/301 vs 3/19. Practice moves the ball further in this selected completed sample, so the faster progress/other options and different game context cannot establish a need for more recycling. No rates per minute or claim about unsuccessful combinations. Nine simulated pairs failed the link filter; do not identify their precise cause without reviewing events.

**Live second choice.** To distinguish absence of options from the decision, restart at the inferred second departure (not reception) from the German chains, using 11v11 identities known over the start and .4 s past displacement (exclude speed >13 m/s). Map to 4-3-3, let both sides play freely; sample 32 each of the 171 eligible returns, 53 early-forward third and 213 other third, using the fixed shuffle 8512, seeds 8530000 onward. All 96 first pictures valid. A different chosen route can be sensible; there is no real preceding history (including any signals), exact body orientation, or matching individual ratings. First kick by the original holder within 3 s, not necessarily before any loss and regain. Values in model goal units, averaged only for pictures with that option.

| Real candidate | Considered | Mean gap to best option / best pass | Kicked to reference target | Any ground kick by holder |
|---|---:|---:|---:|---:|
| Return | 29/32 | -0.00145 / -0.00102 | 10/32 | 21/32 |
| Third player already moving forward | 24/32 | -0.00289 / -0.00250 | 10/32 | 22/32 |
| Other third | 30/32 | -0.00146 / -0.00131 | 14/32 | 22/32 |

The return is usually considered. A third player moving early is less often considered and has a larger estimated shortfall in this selected sample, but the scenes differ, and orientation, history, perceived cover and alternative options are not matched across groups. This motivates a future same-start counterfactual, not a new correct-choice label or a rerun of #136–138.

**Wide movements and other outlets.** Screen non-overlapping 2.4 s windows with the same outfield holder, low ball, lateral ball position ≥10 m from centre and depth 15–90 m. At the start select nearest eligible mate 2–10 m behind the holder, within 4–15 m and 10 m laterally; all his positions known. Crossing = advances ≥4 m and finishes ≥2 m in front of the same holder and ≥2 m to either side. An outside/inside crossing is a geometric proxy, not an instructed overlap/underlap, and excludes many runs that cross after the ball is played. Compare the existing 4–20 m ground-outlet proxy; apply the offside line only for complete 11v11. SkillCorner requires the runner within 20 m of the ball throughout and a detected nearby opponent. Other outlet change counts only teammates visible throughout; unknown opponents could block a lane. Results: German 2 outside / 4 inside / 85 no crossing; SkillCorner 4/3/62; practice 2/1/39. Too few crossings to infer rates or position-specific ability. In German crossings the real mover covered 13.04 m outside or 12.29 m inside; other clear outlets rose by .50 and .75 respectively, not causal evidence. In 38 selected German starts (all six crossings and 32 non-crossings), replacing only the runner in `replay.offer`: normal sight matched 0/2 outside and 1/4 inside; perfect sight the same. Forward movement 6.66 and 5.74 m vs 13.04 and 12.29 m; for non-crossing controls 2.86 vs 4.92 m. The replay's initial velocity uses the first 0.2 s difference and the brain starts afresh. With real teammates/opponents and ball fixed, other outlets are identical by construction; this test cannot assess a decoy's effect on a live defence. Selected clips correlate within matches. Do not infer a broad width mechanism from six runs.

**Review correction:** in `replay_run` also reorder the recorded opposition to its without-ball formation. Repeat only the 38 selected solo replays; crossing counts unchanged (outside 0/2, inside 1/4, normal and perfect). Normal-sight movement 6.66 m outside, 5.65 m inside, 2.76 m for no-crossing controls (instead of 6.66/5.74/2.86). Perfect-sight rows unchanged to displayed precision. Conclusions and limitations above stand. No new match or protected-data runs.

**Controlled evidence** (`python -m practice.combination_sample --controls`). Mirrored static decoy: moving a runner 8 m laterally without his marker improves his own best ground value (.00440→.01047), not the third player's (.00992). With the same runner displaced and marker following 2/4/8 m, the third player's value rises .01224/.01279/.01506 as the runner's falls .00872/.00576/.00190. Team moment .01654→.01986/.02144/.02274. Thus the existing value can reward space for a different player; these are imposed geometries, not evidence that the runner predicts the full defender reaction. Relay: shift a defender already beyond receiver B from screening B-C to outside it; B-C net ground value .01168→.02297, A-B .00637→.00779, direct A-C also improves .00064→.00386. This is not an isolated multistep effect.
In a separate live wide lineup, start a runner at 4 m/s, vary the defender's position outside/inside (8 mirrored starts each), no forced kicks. The best searched diagonal moves to both sides have negative net value because of place and movement costs; mean gains .0133–.0145 vs positional prices .0225–.0260. He generally moves towards support instead of overtaking; carrier ground kicks 8/8 vs 2/8, not cleanly a route judgment. In an isolated replay, a defender begins moving infield after .8 s rather than holding: the runner had already slowed in both, at 3 s moved 1.30/1.18 m forward; no useful test of abandoning a committed overlap. Don't tune to this setup.

**Decision.** No separately demonstrated false belief requiring a new brain rule. The current model values immediate and alternative routes, physical costs and helping others. A longer-horizon belief about the next holder's available actions, a teammate choosing to occupy the opened space, and how the role affects vacated-position cost remain unresolved. Test the same live relay with matched visible receiver readiness and alternative/direct routes, plus labelled genuine starts, stops or diversions where a run actually was worth continuing before the change. Explicitly separate useful self-reception, teammate gain and recovery cover. Use 7.4/9.3 for prediction and revision, 6.4 only with evidence for observable communication, Step 7 for positional responsibilities and full bodies for execution/turning/first-time contacts. This is relevant to far-side inward drift (#130), deep progression (#131/#138) and defensive-line synchronization (#132/3.3), but none has been shown to share one causal defect. No new movement bonus, script, shared plan, or multi-pass solver. 3.6 remains partial/unfinished. The recovered 3.3 audit `af6af10` reproduced 170/157 windows, 96 paired results and controls; twelve focused existing practice tests pass, Python compilation and diff checks pass. The long duplicate offside-suite rerun was stopped as unnecessary (CI already covered it); no changed runtime or body code. #138 Sandbox passed and physical CI had the same 8 failures, 8 errors and 7 expected failures as Mainn (697 tests, all 13 non-unit jobs passed). Last measured cumulative thinking cost remains 92.1% against 110%. Reserved data stayed closed.

### Who is onside? (practice pitch, 3.4, 8.1, 8.3)

Written on 29 December 2026, before the final run. Software behaviour and beliefs, no rating under test; every outfielder 75. Laws: Law 11 as in `match/passes.py` (`offside_positions`). Real: the seven Bundesliga matches. "Before" is `452dc2c`. The three mends were found on seeds 970001+ and 980001+, so Q3 to Q5 are run on **new seeds**, 128 matches of 2 minutes.

| id | What | Real | Before | Asked |
|---|---|---|---|---|
| Q1 | Every offside call judged again from where everybody was at the kick | | 59 of 59 right | all right |
| Q2 | Belief: a mate past the line, how far out he is about where that man is .2, 1 and 2.4 s on, m, three matches kept aside | 0 | measured with it | less at .2 and 1 s, no worse at 2.4 |
| Q3 | Share of passes to a mate truly over .2 m past the line at the kick | .003, up to .007 with those flagged | .054 (48 matches) | .015 or less |
| Q4 | Offsides, a side in 90 minutes | 1.7 | about 10 | .8 to 3.4 |
| Q5 | He still plays men near the line: share of passes to one 0 to 12 m short of it | .25 | measured with it | no more than .03 less than before |
| Q6 | F2 to F6 and the 46 practice tests | | above | F2 over 1.0 and 6.5; the rest within what F5 and F6 asked |
| Q7 | Cost beside the tenth version | | 103% | 110% or less |

**Results (29 December 2026).** Q1 and Q3 to Q5 on 128 matches of 2 minutes on new seeds, the same ones before and now. Measured again after a fault found in review was mended: he judged who was past the line when he took the kick in, up to .3 s late, not when it was struck. On 32 other matches that brings his mistakes about himself, within 3 m of the line, from .104 to .082 (Brier); about his mates it changes nothing.

| id | Real | Before | Now | |
|---|---|---|---|---|
| Q1 calls right | | 63 of 63 | 19 of 19 | passes |
| Q2 out about a mate past the line, m, .2; 1; 2.4 s on, three matches kept aside | 0 | 1.94; 1.72; 1.88 | **.08; .43; 1.27** | passes |
| Q3 passes to a mate past the line | .003 to .007 | .042 | **.012** | passes |
| Q4 offsides, a side in 90 minutes | 1.7 | 10.5 and 11.6, together 11.1 (two sets of 64) | **4.9 and 1.8, together 3.3** | passes, only just |
| Q5 passes to one 0 to 12 m short of it | .25 | .150 | .156 | passes; still too few |
| Q6 F2 ball 3 s; 7 s later, m further up | 7.2; 17.5 | 1.4; 7.8 | 1.5; 8.9 (one set) | passes |
| Q6 F3 men behind the ball when it is lost deep, 64 matches | 6.0 | 3.11 | 3.26 ± .23 (2.91 ± .24 before the last mend) | over the 3.2 asked, but no gain that can be told from chance: **stays open** |
| Q6 F4 time in our own third, 24 matches | .28 | .44 | .40 | passes |
| Q6 F5 s on it; free mates; nobody; mates km/h; nearest, m; goal side, 128 matches | 1.6; 1.5; .19; 9.8; 5.7; 5.5 | 1.8; 1.38; .23; 10.5; 5.9; 3.2 | 1.8; 1.39; .23; 10.9; 5.7; 3.3 | passes |
| Q6 F6 nearest; men goal side; length; attackers' nearest | 5.5; 6.8; 33.0; 5.0 | 5.49; 6.47; 30.46; 5.04 | 5.52; 6.44; 30.38; 5.13 | passes |
| Q6 a real passer's first pick; first three | | .353; .721 | .360; .726 | passes |
| Q6 the practice tests, 48 with the two new ones | | | all pass | passes |
| Q7 cost | | 103% | **102%** | passes |

The same mends with a plain yes or no for "was I past the line?" gave 1.2 offsides a side. The chance in its place is the version kept: a man can be wrong about it, as real ones are, and it costs some offsides. Watched as well: men past the line walk back and leave the ball to a mate; the calls left are men 1 to 2 m past it who chase one they aren't sure about. Nobody waits longer by a loose ball than before (4.9 s a match before, 5.0 now). Men run 15.4 km in 90 minutes of play (15.0 before on the same 128; real 13.4).

### Knowing the rules (planned: steps 7 and 8, and the referee)

Written on 29 December 2026, before anything is built or run. Where each belongs: "Knowing the rules" in `PLAYER_INTELLIGENCE_ORDER.md`. "Real" for K1 to K4, C1 and C2 is counted from the event files of the seven Bundesliga matches (the set in [practice/README.md](../practice/README.md#the-real-matches)), 52.7 minutes of ball in play a match; in brackets the lowest and highest single match. Ours: every outfielder and keeper 75, 4-3-3, 128 matches of 2 minutes on new seeds. "90 minutes" means ball in play. The limits test what comes out. None of these numbers may go into the code as a chance of something happening, for a player or a referee.

**Goalkeeper handling, step 7.** A back-pass here is a completed pass from open play by an outfielder to his own keeper: 344 in the seven matches.

| id | What | Real | Now | Limit |
|---|---|---|---|---|
| K1 | Back-passes, a side in 90 minutes | 42 (25 to 55) | 47 (64 matches) | 25 to 55 |
| K2 | Back-passes he picks up against the law, each pick-up judged by `keeper_illegal_handling` | 0 of 344: no indirect free kick was taken inside a penalty area | can't happen | 1% or less (0 of 344 can't rule out .9%) |
| K3 | What he plays next reaches a mate, share | .78 (.52 to .89) | measured with it | .52 to .89 |
| K4 | From the back-pass being played to his own kick, median s | 3.3 (2.8 to 3.9) | measured with it | 2.8 to 3.9 |

**Fouls and cards, step 8,** after the practice pitch has fouls.

| id | What | Real | Limit |
|---|---|---|---|
| C1 | Fouls given, a side in 90 minutes | 19.5 (14.9 to 29.1); 160 in all | 14.9 to 29.1 |
| C2 | Yellow cards for a foul, a foul given | .14 (23 of 160) | .09 to .21 (what 23 of 160 can't rule out) |
| C3 | Goals lost by a side a man short for the last 30 minutes, beside eleven against eleven | .39 away, .50 at home; 1,826 matches, five top leagues [K-a] | .2 to .7, provisional: we have no home side |
| C4 | A booked man fouls less than the same man in the same moments unbooked | no usable number: 5 of the 160 fouls were by booked men | **provisional**: direction only, until a larger source is found |

**Referee, Phase 8.** Not to be run until physical fouls are reliable evidence: before that a wrong call can't be told from a wrong foul. Each call is judged against what the engine knows happened. The studies count different things, so they are kept apart.

| id | What | Real | Limit |
|---|---|---|---|
| R1 | Fouls he gave that were fouls | .98 of 347, Norway's top league [K-b] | .93 or more, provisional |
| R2 | Offside judgements that are wrong, and which way | .175 of 4,960, Premier League: 773 not flagged, 95 flagged wrongly [K-c] | .10 to .25, more missed than wrongly flagged; provisional |
| R3 | Wrong more often with somebody in the way than with a clear view, from the same distance | direction only: 42 penalty situations [K-d] | same direction; provisional |

No check on distance: Mallo 2012 found fewest errors at 11 to 15 m, Hossner 2019 more wrong whistles at 10 to 15 m, and a controlled study of ten referees no effect on being right [K-e]. Distance is not to be built in as a chance of error.

**How far to trust them.** The seven matches have been looked at, so a finished step is also checked once on `reserved`, with its own limits written first, for whatever that data can show. Two of the seven had a red card. The studies were read as abstracts only; read K-a to K-d in full before the check that rests on them.

[K-a] 10.1007/s10479-022-04733-0. [K-b] 10.1055/a-0958-8608. [K-c] 10.1080/02640410903518184. [K-d] 10.3389/fspor.2020.595703. [K-e] 10.1080/02640414.2012.711485; 10.1080/02640414.2019.1570898; 10.1007/s12662-024-00947-5.

### Getting set for a hit (instincts, step 1)

Software behaviour, no rating. A player gets set for a collision no sooner than his own `reaction` after the rival first comes into view, and not at all if the touch comes first; a rival noticed before, even if lost from view for a moment, costs no second wait. Test: `test_getting_set_for_a_hit_takes_noticing_first`. Scenarios, expected values and [results](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-1-results-29-december-2026). The sway benchmark (Santos 2010) was dropped: read in full, its light knock on both outstretched hands has no match here.

### Flinching from a ball (instincts, step 2)

Software behaviour, no rating: the reflex depends on nothing about the player. Fixed 29 December 2026 before running. Connected bodies on, a standing player, the ball struck at his head from 10 m at 50, 80 and 110 km/h.

| Id | Check | Accept |
|---|---|---|
| I5 | From the strike until his head starts to move | .20 s, within a tick; pitchers in real play .202 s (Lyu 2025, 10.1007/s12283-025-00523-6, abstract) |
| I6 | The same with bravery 1 and 99 | identical |
| I7 | A ball 1 m wide; from behind; lofted, 2 s in the air | none; none; none until .6 s before it arrives |
| I8 | A ball he means to head, chest or jump for | leaves exactly as without the reflex |

The size, chin and face 45°, comes from photographs, so it is **provisional** and has no benchmark. Evidence and [results, all met](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-2-results-29-december-2026). Test: `tests/test_flinch.py`.

### Hands up (instincts, step 3)

Fixed 29 December 2026 before running. Connected bodies on, `GUARD_FACE` on, a standing player with reaction .28 s (the model's average, as B6), the ball struck at his head and in view from the start. "Guarding" means the middle of a palm is within a ball's radius (.11 m) of the ball's line to his head. No player rating bears on any of it, so the two benchmarks are of ordinary adults.

| Id | Kind | Check | Accept |
|---|---|---|---|
| I8 | Software | A ball he means to head, chest or jump for | leaves exactly as with the hands off |
| I9 | Benchmark, **provisional** | 70 km/h from 16.5 m: from the strike until he is guarding (Robinovitch 2005, 10.1093/gerona/60.12.1553, abstract; 530 ± 60 ms, women 18-35, guarding in a fall) | .53 s; .41-.59 |
| I10 | Software | 50 km/h from 10 m; 110 km/h from 10 m | the ball meets a hand or arm first; it meets the head |
| I12 | Software | Time of a crowd and of the scenes | no more than 10% slower |
| I14 | Benchmark, **provisional** | 76 km/h from 16.5 m: from the hands' first move until the first wrist passes collarbone height (Lipps 2013, 10.1080/02640414.2012.746726, and Eckner 2010, 10.1249/MSS.0b013e3181f1cc51, both read in full; men 143 ± 19 to 182 ± 26 ms, from the hips) | .143-.182 s; .105-.208 (one SD slower, two faster) |
| I15 | Software | 20, 35, 50 and 90 km/h, .8 s away | the hands start on the same tick; go further the faster, but no further at 90 than at 50 (first written with 67 for 50: [corrected](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-3-results-29-december-2026)) |
| I16 | Software | From 60° left and right; dropping from above | the nearer side's palm is nearest the line; the hands are at least 5 cm higher than for a level ball |
| I17 | Software | One hand on a rival | that hand stays with him, the other guards |
| I18 | Software | Switched off | identical to step 2 |
| I19 | Software | His own hand in his own head; bravery 1 and 99 | never deeper than 1 cm; identical |
| I20 | Software | 70 km/h from 25 m, in view all the way; the same ball, going wide until 12 m away | hands stay as they were; hands go up |

**Result, 29 December 2026:** all met (I9 .54 s, I14 .20 s); [figures, and what changed after the first run](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-3-results-29-december-2026). The size for each speed (I15) and the time limit (I20) are **provisional**: [why](superpowers/specs/2026-12-29-neurological-foundations-design.md#what-we-would-be-assuming). Test: `tests/test_guard.py`.

### Arms, heads and boots (instincts, step 4)

Fixed 29 December 2026 before running as tests; a first look at the drawings' scenes had shown which blows the body can make. Connected bodies and `MIND_LIMBS` on, players of reaction .28 s. "Flinch" means his head leaves the way it goes with the reflex off. No study times a footballer's flinch from an elbow, so there is **no benchmark**: the .20 s is the one step 2 measured against pitchers. No rating bears on any of it.

| Id | Kind | Check | Accept |
|---|---|---|---|
| I11 | Software | A rival .6 m away swings his forearm up at the head in .25 s, from 50° to the side and from behind | flinch; none |
| I21 | Software | The same arm in .25 s and in .12 s | he starts no sooner than .20 s after the arm does; the fast one is past before he moves |
| I22 | Software | He jumps for a ball, and he is mid-way through a planned header, as the arm comes; the same with no rival | flinch both times; with no rival the ball leaves exactly as with the reflex off |
| I23 | Software | No blow: a rival running past 1 m away at 18 km/h, two jogging side by side .8 m apart, two leaning on each other, a hand raised to the face slower than 5.4 km/h, an arm swung the other way | no flinch |
| I24 | Software | Two going up for the same header, standing and running (`header`, `header_run`) | nobody flinches; both move exactly as with the reflex off |
| I25 | Software | A man running at him at 14 km/h, in view all the way, hands on | head turned from him, and hands started, before they meet: seeing it early does not switch protection off |
| I26 | Software | A runner's boots by a man on the ground after a slide (first written as "his body cannot answer"; the user asked why, and it can: rewritten before running) | alarmed for at least .20 s; his free hand at least 5 cm nearer his face than with the reflex off and his chin at least 3 cm nearer his chest; the hand he leans on moves no more than 1 cm; no hand or head jumps more than 1 cm further in a tick than with it off |
| I27 | Software | Bravery 1 and 99; a hand on a rival | identical; stays there |
| I28 | Software | Switched off: every scene and 66 passages of play | identical to step 3 |
| I12 | Software | Time of a crowd, pairs and 22 with a ball | no more than 10% slower |

**Result (29 December 2026):** all met; numbers in the [design document](superpowers/specs/2026-12-29-neurological-foundations-design.md#step-4-results-29-december-2026). Tests: `tests/test_limbs.py`. Two set-ups were corrected, no accepted range was: from his right side the .25 s arm is in view 12 ms too briefly for a .20 s flinch, so that side uses .35 s; and I22's header first used a plan that ended before any flinch could start.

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
configurations and acceptance ranges. See the [Phase 1A report](PHASE_1A_LOCOMOTION.md)
for the current default-integrator results and separate controlled probes.

### Traction and braking follow-up

The original connected B3 fixture passes with the gait-blended swing clock
(4.612 → 4.709 m/s²). The 4.63–5.57 m/s² range is unchanged. The sample
across 24 phases and the separate pose-weighted shared-clock trial still
include slow stops. See the [Phase 1A report](PHASE_1A_LOCOMOTION.md) for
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
  [Phase 1A follow-up](PHASE_1A_LOCOMOTION.md#traction-braking-and-energy-follow-up-from-57c8b20).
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
  [Phase 1A report](PHASE_1A_LOCOMOTION.md#driving-off-from-standing).
- **Two checks that miss since the quicker braking step** (limits not changed): a walker told to
  stop (.280 m against .30) and who is behind it. Reasons in the
  [Phase 1A report](PHASE_1A_LOCOMOTION.md#bringing-the-next-braking-foot-down).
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


### Future ball-holder anticipation, Proposal 1 (practice pitch, Step 6, 7.4/8.3)

**31 December 2026, experimental approval only.** Baseline runtime `45ffee0`, identical practice C++ to merged #139 (`99c5a57`). The hypothesis is that a player could prepare for a possible next holder rather than judge only the man who currently has the ball. This has not been demonstrated in live football. [Gredin et al. (2018)](https://doi.org/10.1037/xap0000174) supports using prior context and visible cues under uncertainty; [Honda et al. (2022)](https://openaccess.thecvf.com/content/CVPR2022W/CVSports/papers/Honda_Pass_Receiver_Prediction_in_Soccer_Using_Video_and_Players_Trajectories_CVPRW_2022_paper.pdf) concerns computational identification of imminent receivers, not proof of human two-pass planning. [Gómez-Jordana et al. (2021)](https://www.nature.com/articles/s41598-021-89184-6) measures changing passing opportunities from positions/velocities in five matches; [Janssen et al. (2023)](https://pubmed.ncbi.nlm.nih.gov/37656407/) describes the need to preserve continuous perception-action coupling; [FIFA third-player combinations](https://www.fifatrainingcentre.com/en/game/game-analysis/in-possession/third-player-combinations.php) illustrates the tactical reason for anticipating an onward pass. None calibrates the proposed weight.

**Expectation recorded before testing.** A credible relay should produce some earlier useful preparation, without committing when the first pass is blocked, the carrier keeps the ball, the lane closes, an immediate route is better, or the team would be exposed. A false expectation is not itself a mistake; costly or persistent commitment is. Existing decisions, offside, recovery and support must not deteriorate; cumulative cost <=110% of tenth brain. No tuning to width or exchange frequency.

**Trial (54 insertions, 9 deletions across three files).** In `without_it`, during perceived live held-ball possession, use a .15 s `Moment::weigh` launch picture, take each distinct receiver's best positive net pass value, and compare the best with the sum of receiver values and the best competing carrier option. Rank the overall best positive receiver route first (including the observer and lofted routes); select it only if the winner is a ground pass to someone other than the observer. Multiply its relative value share by estimated completion, location certainty (in the completion estimate) and existing time trust. This is a relative confidence weight, not a measured probability. Require arrival by the existing 1.6 s horizon and weight >.12 (the existing small-scenario cutoff); then build just one future `Moment`. Reuse `Moment::move` and its marker/undo logic, interpolating the late attacking value from the current holder towards the possible successor instead of adding a reward. Early picture, other team possession/recovery, place and running costs unchanged. No access to private plans or changed scanning. No persistent prediction, scripted runs or recursion. The rejected code is retained only as an experiment patch, not active code.

**Controls.** `python -m practice.future_holder` uses the existing movement-intent lineup and replay tools. Four seeds 8600001–4, mirrored about the pitch's centre, with normal/perfect sight; 16 starts for each of four static situations (64 total), and eight prescribed-other-player 3 s paths for each of two dynamic controls. Static diagnostic measures the first thought (.3 s capture), candidate endpoint at 1.6 s, gain/price/effort, and existing ground offer value from the hypothetical next receiver. The latter is a static-others estimate, not a verified successful pass. Dynamic controls use same held ball, one free observer, either no pass or another defender moves across the first lane from .4 s. Compare exactly the same setup; corrected dynamic baseline uses the same defender starting point and move as the trial. These scenes are controlled probes, not claims about whole-match performance.

| Scenario | Baseline vs trial | Interpretation |
|---|---|---|
| Credible relay | 0/16 conditional holders; average projected dx +3.450 m, dy +.345 m both | No extra preparation; estimated next-holder ground offer .00695 both at 1.6 s |
| First lane blocked | 0/16; dx +3.191 m, dy +.669 m both | No activation, not evidence of discrimination |
| Immediate route opened | 0/16; dx +3.152 m, dy +.092 m both | Immediate option preserved in these starts, not differential proof |
| Exposed back four | 0/16; dx +1.562 m, dy -1.648 m both | No difference in protection in these starts |
| Expectation misleading (ball held) | +9.593 m, +.190 m at 3 s both | No new wrong anticipation observed, but no new anticipation demonstrated |
| First lane closes | +9.644 m, +.421 m at 3 s both | No new correction demonstrated |

All 64 trial observations logged zero accepted successor; the printed aggregate choices and projected endpoints matched baseline at displayed precision (including the eight individual clear-view credible choices). The two dynamic paths also matched at the three printed checkpoints. This does not show the hypothesis cannot work, only that this conservative mechanism did not add useful preparation in the predeclared controls. Do not equate inactive controls with proof of safety, or search for favourable clips/force activation by weakening the threshold. No width/transition/combination replay expansion justified. Reserved tracking data and detailed physical engine untouched.

**Thinking cost (short diagnostic only).** Both reference commits are reachable ancestors of `Mainn` (`4859ec6bc2e6603a592341ba6ba3c3a9d07ef0fc`, `45ffee040ab5cc93083db983fa204c851d18fa1f`); use a full-history checkout (`git fetch --unshallow origin` if shallow). `python -m practice.compare 4859ec6 45ffee0 . --cost` interleaved all three versions on the same 36×25 s starts (15 minutes simulated exposure per version). Reference 0.562 ms/thought, 2.34 thoughts/s/player, 156.4 s thinking per 90 min; refreshed unchanged brain 0.580 ms, 2.13, 146.8 s (93.8% of reference); trial 0.595 ms, 2.13, 150.3 s (96.1%). Extra aggregate cost **+2.4% relative to refreshed base** (+2.3 reference percentage points). Within 110% on this short sample, not the full gate; earlier 92.1% was a different measurement. This overhead has not earned a place in runtime without demonstrated benefit.

**Focused regression checks.** 26 existing tests passed on the trial in 37.9 s: `OneMindEach`, `ObservesPassEvidence`, `SeesThePointOfDefending`, `OffersHimself`, `CoversForAMate`, `KnowsWhoIsOnside.test_a_man_past_the_line_is_not_back_at_once`, `TriesThingsOutCleanly`, `LeavesHisPlaceWhenItCanBeSpared`, `KnowsWhenHeCanBeRobbed`, `TurnsWithAManOnHim`, `PlaysRealFootballBack`, `SeesLikeAMan`. This checks protected abilities and the no-private-plan boundary in existing fixtures, not a proof of global safety.

**Why it did not activate.** A logging-only repeat of one mirrored seed (8600001, clear sight) of each static control, without changing the decision, exposed the candidate gate. In the credible scene the first pass to B was genuinely plausible (1.320 s arrival, .999 estimated completion, .00910 net value), but a lead pass to the observer C narrowly ranked first (.00916 net, .785 completion, 1.969 s arrival, .0425 weight). C is not an additional holder and cannot receive within the horizon. Blocking B reduced its estimate to .526 completion and .00053 net; opening the direct route left C first. In the exposed-back-four scene the top pass instead went to mate 3 (1.156 s, .999 completion), but relative confidence .1094 was below the predeclared .12 gate. The initial criterion ranks all routes before the extra-holder feasibility check and further dilutes the top value across other options; it can discard a genuinely plausible second-best relay. The controlled design therefore failed to isolate successful successor activation, and cannot test correction after a genuine activation. Do not conclude that the general hypothesis is false. A future approved trial could distinguish plausible/eligible successors from competing immediate choices before ranking, with evidence for when uncertainty merits a second picture instead of simply reducing the cutoff. No such change made here.

**Decision: revert.** No production intelligence changes retained. Proposal 1 remains an unvalidated hypothesis; proposals 2 and 3 remain paused. No further benchmarks or datasets opened, no alterations to perception/physics. The offline diagnostic for this historical checkpoint is reproducible in a disposable full-history checkout of `794b6b883b83ec74a6741b03a95a2e72b4ded04e`: run `python -m practice.future_holder` for baseline, apply `docs/experiments/FUTURE_HOLDER_EXPERIMENT.patch`, rerun, then restore the three runtime files. This original patch is already superseded by later variants; do not apply it to the active final PR head. Do not merge or advance to another component without the user's approval.

#### Targeted receiver-selection correction (31 December, user approved)

**Question:** does the observer dismiss a plausible next holder simply because receiving the ball himself is slightly more valuable? The first trial did not activate and therefore did not test the intelligence hypothesis. Before this retry, expected an eligible relay to be considered even if the direct pass ranked higher; blocked or competing routes should have weaker weight. The original weight equation, .12 gate, 1.6 s horizon, whole current-holder picture, cost/cover, and other tests were explicitly held fixed. No parameter tuning.

**One correction:** within the existing `Moment::weigh` loop, rank positive ground passes arriving within 1.6 s to a teammate other than the observer as potential extra holders. The best positive pass to **every** receiver, including the observer, still enters the denominator and competes for confidence; direct options are unchanged in ordinary judgement. No additional moment or extra branch is built; log rejected candidate and weight in `Notes` for inspection only. Exact incremental diff: [selection correction patch](experiments/FUTURE_HOLDER_SELECTION_CORRECTION.patch), applied after the original [trial patch](experiments/FUTURE_HOLDER_EXPERIMENT.patch) in a disposable checkout.

Same 64 controlled starts, pair by pair (not just means):

| Situation | Eligible best alternative found | Confidence weight | Accepted extra scenario | Changed chosen aim / predicted movement |
|---|---:|---:|---:|---:|
| Credible relay to B | 16/16 | .088177 | 0/16 | 0/16 |
| First lane blocked | 16/16 | .003301 | 0/16 | 0/16 |
| Immediate route opened | 16/16 | .079612 | 0/16 | 0/16 |
| Exposed back four (mate 3) | 16/16 | .109438 | 0/16 | 0/16 |

All 64 paired aim, worth, gain, price, effort, projected endpoint and two offer estimates match exactly (max absolute difference 0 in recorded values). Both dynamic controls, eight matched trajectories each, also match at all recorded checkpoints (max absolute difference 0). No new incorrect movement observed; this is not evidence that an activated wrong expectation would be well-handled. Confidence is not calibrated probability: candidate ranking now works and separates blocked from open, but even the credible relay is below the gate. The exposed-back-four candidate has the highest confidence here, which describes plausibility of the transfer, not proof of safe preparation. Protection has not been tested under activation.

**Boundary of the result:** selection correction succeeded, but the experimental mechanism still did not activate in the 64 starts. The user was right: this does not refute future-holder anticipation, nor demonstrate whether early preparation/reconsideration would help. The remaining limitation is the combination of relative option-share × completion × time trust and a cutoff inherited from a different kind of scenario. No threshold/weight changes made, no extra replays. Preserve the unchanged brain rather than retain an unvalidated expense. `python -m practice.future_holder --json` preserves individual observations for paired comparison; apply the two patches in that order to reproduce the corrected trial in a disposable checkout of `2331be5a29a0fbc65287cb5fe39c34f2d43d0a70` (both runtime variants reverted there). No reserved data or physical engine work. Proposals 2/3 remain paused; await review.

**Fresh short cost (same three-version, 36 × 25 s paired diagnostic):** reference `4859ec6` 0.578 ms/thought, 2.34 thoughts/s/player, 160.8 s/90 min (100%); unchanged `45ffee0` 0.603 ms, 2.13, 152.4 s (94.8%); corrected trial 0.617 ms, 2.13, 155.7 s (96.8%). +2.2% thinking time relative to the refreshed baseline, +2.0 reference percentage points. Below 110% on this short sample; not a full gate.

**Regression checks:** the same 26 focused existing tests passed on the corrected trial in 37.0 s, including private pass plans, perception/scanning, support, defensive protection, offside, recovery and choice. The lack of activated scenarios means these checks do not prove safety of an active future-holder forecast. Both experimental runtime variants remain unapplied.

#### Continuous influence (31 December, one approved experiment)

**Prior expectation:** an eligible possible receiver should affect the value of movement in proportion to the same uncertainty weight, with a much smaller effect for a blocked first lane. No requirement for a new chosen run. Retain the immediate picture and all loss/cover, place, effort and change-of-mind costs. No weighting or horizon changes. The .12 gate was borrowed from `without_it`'s alternative loose-ball possession pictures (`p_without > .12`, `< .88`), whose input differs from relative option-share × completion × time trust; no independent justification exists for applying it to this confidence. `with_it::then` already blends current and anticipated worth using `trust(takes)` continuously. For the credible relay, .00910/(.05747+.00689) × .999 × trust(1.320) (.625) ≈ .088; the exact logged weight is .088177. Inputs rounded here; this is not a probability.

**Only behavioural change:** remove `if (confidence > .12f)` around the eligible successor. The same positive ground receiver/arrival constraints, full denominator including the direct option, confidence formula and late weighted `Moment::worth` blend stand. This adds no weights or models, and one additional scene remains the maximum. Recompute from each new observation. The original, selection and continuous experiments are distinct checkpoints.

**Judgement-level controls:** identical 64 starts, 18 identical candidate options in each (1,152 matched option pairs). Extended the existing offline diagnostic to record options, and inspect held-ball replay thoughts inside the existing replay's lifetime. Verified the expanded baseline's static and dynamic outputs match the previous baseline exactly. Compare (a) the change in gain and (b) the change in gain relative to the stay option, to distinguish a shift of overall scene value from a change of movement preference. Same input starts, no reserve data.

| Scenario | Active extra holder | Confidence | Mean absolute change of gain | Mean absolute change relative to stay | Selected aim changed |
|---|---:|---:|---:|---:|---:|
| Credible relay to B | 16/16 | .088177 | .000016765 | .000016014 | 0/16 |
| Blocked first lane | 16/16 | .003301 | .000001839 | .000000603 | 0/16 |
| Immediate route opened | 16/16 | .079612 | .000037092 | .000012038 | 0/16 |
| Exposed backs (mate 3) | 16/16 | .109438 | .000076280 | .000015615 | 0/16 |

Credible-vs-blocked magnitude ~9.1× for raw gain and ~26.6× for gain differences relative to staying. These are small model-value changes, not actual goals or proof of tactical improvement. Opening the more direct route reduced the chosen option's attacking gain by mean .00002866 instead of increasing it; this is a blend, not a reward. In the exposed geometry, the unperturbed highest-scored option changed 6/16 times from staying to a movement with lower existing place-price (~.0218 vs .0249 for the representative seed), but the actual chosen options and projected endpoints did not change. All matched option prices and efforts exactly unchanged. No evidence of new defensive exposure in these scenarios; cannot establish protection across real turnovers from this one fixture.

**Adverse controls:** 8 misleading and 8 abandoned prescribed 3 s trajectories. Every sampled position at 0/.8/1.6/3.0 s matched exactly; no new wrong action observed. On both sequences the actual ball is held by A. The initial mean B weight is .06464; by the first thought from 2.4 s it is .08304 with the lane kept open vs .02786 with the defender closing it (B chosen in 8/8 vs 7/8, one switched). Representative mirrored seed 8600001 with normal orientation: first thought .033 s B .06475; 1.133 s B .00438; no eligible extra holder at 1.733 s; 2.633 s B .06491 open vs .02470 closed. In the closing example, the weight later rose to .097 at 3.033 s despite the prescribed held ball; the model still sees possible routes, not the actual next pass. Samples are first thoughts at or after requested times, not identical times for every runner; 6/8 traces had a final sampled thought. This demonstrates responsive judgement under ambiguity, not perfect anticipation or proof he will never over-commit. No new trajectory or chosen movement in the tested controls.

Reproduce individual matched options, weights, and replay snapshots with `python -m practice.future_holder --details` directly on the continuous runtime. To reproduce the patch chain in a disposable checkout, use the historical `2331be5a29a0fbc65287cb5fe39c34f2d43d0a70` runtime plus the first two patches, then the [continuous patch](experiments/FUTURE_HOLDER_CONTINUOUS.patch); use the final diagnostic script from the continuous checkpoint for detailed results. No widening to real replay datasets without separate review. Proposals 2/3 and physical development remain paused.

**Short performance diagnostic:** `python -m practice.compare 4859ec6 45ffee0 . --cost`, same 36×25 s seeds, interleaved. Tenth brain: .551 ms/thought, 2.34 thoughts/s/player, 153.2 s thinking/90 min (100%). Refreshed base: .579 ms, 2.13, 146.4 s (95.5%). Continuous trial: .619 ms, 2.12, 156.1 s (101.9%). +6.6% aggregate time relative to refreshed base, +6.4 reference percentage points. Short sample under 110%; the full `--cost --all` merge gate remains necessary before acceptance. No extra long benchmark before user reviews the experimental result; no expansion to width/transition/combination replays.

**Focused regression checks:** the same 26 existing tests passed in 41.0 s on the active continuous trial (private plans, perception/scanning, support, defensive protection, offside, recovery and decision checks). No new failure observed in that targeted set. Retain the successful judgement-level hypothesis as an experimental draft only; not merged or validated in full matches. The full cumulative timing gate and any relevant CI/review remain due before merge.

#### Independent research and architecture review (31 December)

Review of the actual continuous implementation at PR #140 head `1dedb68` (local equivalent `77ec2f4`, tree `f965d12`). No new runtime change, tuning or replay/dataset expansion. The question is whether the bounded mechanism is worth retaining, not whether a study directly measures our formula.

| Original source (read) | What was directly measured | What it supports / does not establish |
|---|---|---|
| [Caso et al. 2023, full paper](https://www.ijsp-online.com/download/54/int.j.sport.psychol.2023.54.287-304.pdf) (doi:10.7352/IJSP.2023.54.287) | 72 first/U23-team players at one Dutch club, 935 receptions in 43 matches. Head exploration during the earlier of two consecutive successful teammate passes was associated with later pass adequacy (Table IV first-step R²=.06, model p=.04); the final-pass term added no significant explanatory power. Full adjusted model was not significant (p=.34). | Strongest timing match: C can obtain useful information while A has/plays the ball before B receives. Does not reveal who C expected to receive, the content of gaze or causality. Sample excludes interrupted sequences and failed receptions; not evidence of false-expectation handling. No demonstrated benefit for contact or other actions. |
| [North, Hope & Williams 2016, accepted full paper](https://repository.essex.ac.uk/21160/) (doi:10.1016/j.humov.2016.06.013) | 12 skilled (academy experience/semi-professional defenders) and 12 recreational/amateur footballers predicted the recipient of a pass using occluded third-person film / moving-dot footage. Skilled 58.3% vs less-skilled 36.1% overall. Film advantage near the action, little display difference far from it. | Position/motion patterns can support anticipation without a private plan. Near action, visible preparation/posture matters; screen resolution and third-person view are confounds. Not a real-time test of acting off the ball or future options after the recipient gains possession. |
| [Jordet et al. 2020, full paper](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2020.553813/full) | 27 EPL players at one home team, 21 matches, 9,574 possessions. Scanning varied with position, pressure, location; after adjustment for individual and pass difficulty the mean scanning effect on pass-completion log odds was .13 (95% credible interval .02–.24). Technical ability and pass context mattered much more. | Perceived information should be uncertain and context-dependent; modest influence is plausible. This is observational, not a causal or multi-pass reasoning test. No scanning-frequency target or attribute calibration. |
| [Caso, McGuckian & van der Kamp, 2025 (online 2024), abstract](https://pubmed.ncbi.nlm.nih.gov/38451112/) (doi:10.1080/24733938.2024.2325139) | 18 award-winning UCL players versus 18 matched elite teammates. No significant differences in exploration or performance and no significant regression models. | Contrary evidence to treating scan frequency as a universal performance/skill predictor. Do not equate any particular gaze or anticipation setting with skill. |

**Functional cognitive fit (inference):** early anticipation of B from A's situation is consistent with the first two studies; updating a small B-conditioned value as observations change is consistent with adaptive information gathering. These studies do not test continuous numerical blending or explicit internal simulations of a sequence. Humans may perceive opportunities directly rather than mentally calculating this model. The implementation is a plausible engineering approximation. Existing `with_it::then` already mixes current and future values with `trust`; its historical empirical fit in `guess.hpp` concerns the value of completed passes, not observers anticipating them. Thus no study calibrates our share, 1.6 s horizon or confidence.

**Code review and boundaries.** `think` infers the holder from seen ball/positions, `place_everyone` uses remembered position/velocity, observation age, uncertainty and familiar shape. The extra view runs only in live perceived held possession for outfield observers. `Moment::weigh` includes onside, race/interception, risk and pass options; `ways_to` includes velocity-based turning and travel, uses ordinary abilities. It ranks positive feasible ground passes to other players while every receiver (including self) and a competing carry/hold/shot still contributes to the denominator. The weight is bounded: the denominator includes at least the positive best; completion and trust are bounded. The extra holder scene is built once, reused through `move`/undo, with a continuous *replacement* fraction of late value (not a bonus). Existing early decision, ordinary perception, choice persistence, recovery, effort and place price remain. No private target or perfect future is read. No new central brain or persistent intent.

**Limitations to preserve, not fix in this PR.**
- Candidate ranking estimates available options, not the carrier's true choice: uses ordinary ability, motion-based turning rather than observed body preparation, not the carrier's complete `with_it` selection/robbery risk. North supports later visible cue integration (7.4), not accessing a private plan. No new body/orientation code.
- The current `mine` gate excludes loose/in-flight possession and keeper/restart scenes. Caso's earlier interval includes both control and flight, so our mechanism is only a subset. Existing loose-ball race predicts a winner but not every onward option. Later validate in-flight continuation and longer/repeated phases before extending horizon.
- Relative positive option share is not a calibrated probability. Completion already affects net values and is multiplied again; temporal blur already enters the scene as well as `trust`. This conservative design may damp confidence twice, and competing alternatives crowd the weight; no data establish whether this is right. Selection may switch abruptly between close candidates despite continuous blending; fixed initial receiver/weight across movement choices cannot model how one's move changes the first pass. Do not tune from these studies.
- `what_matters`/`watch` are unchanged: future candidates do not directly drive new visual searches, and the explanatory `m.why`/ordinary next-holder notes show the original scene (additional holder/weight separate in diagnostic Notes). Later compare causal gaze evidence, role/pressure/distance, communication and genuinely abandoned/false expectations; do not use scan count alone or perfect sight. The one-layer model cannot establish shared timing or defensive handovers (3.3/3.6), or real position changes from these controls.
- Existing controlled response (26.6× credible vs blocked change relative to staying) is a software manipulation check, close to the weight ratio, not independent evidence of human decision efficacy. 64 starts comprise four geometries with mirrored seeds/sight; all chosen endpoints unchanged, 16 adverse replay paths unchanged. No completed relay in those prescribed paths; no full-match defensive or receiving benefit shown. 26 targeted regressions passed on the active trial. Neither study nor those tests validate improvements in #130 width, #131 transition or #139 combinations; do not claim these resolved.

**Independent CI on runtime head:** Sandbox [52883606454](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52883606454) passed. Engine [52883606479](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52883606479): all 13 non-unit jobs passed; 697 unit tests, eight failures, eight errors and seven expected failures. Compared every failure/error name with Mainn baseline [job 163691768324](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52875685787/job/163691768324): identical 16 names, no new failures/errors. Unrelated physical failures remain open. No review threads at time of check.

**Full cumulative computing gate, completed:** `python -m practice.compare 4859ec6 45ffee0 . --cost --all` (96 interleaved 25 s starts per version, 40 min simulated per version; no reserved data). Exact runtime tree matched PR head `1dedb68`. `45ffee0` and merged `99c5a57` have identical practice runtime. Reference `4859ec6`: .623 ms/thought, 2.38 thoughts/s/player, 176.1 s thinking/90 min (100%). Refreshed base `45ffee0`: .636 ms, 2.13, 161.1 s (91.5%). Continuous trial: .676 ms, 2.13, 171.1 s (97.2%). +6.2% aggregate time against refreshed base, +5.7 reference percentage points; **passes the 110% gate**, 12.8 reference points below budget. Short vs full changes reflect different samples and machine timing; use full paired gate as authority, not a selected minimum. No repeat benchmark.

**Recommendation:** retain Proposal 1 as a provisional off-ball intelligence capability, subject to user approval and review of the final PR. It represents early conditional awareness using existing value/perception and uncertainty mechanisms; controls demonstrate bounded judgement change and no observed forced movement, timing and focused/CI checks pass relative to base. The scientific evidence does not establish exact algorithm validity, calibrated weights, or match effectiveness. The next validation opportunity is in later representative play where real receiving/cover decisions and visual evidence are available, not additional tuning now. No production code change in this independent review. Proposals 2/3 and detailed physics stay paused; no merge without approval.

**User decision (31 December):** approved merging [#140](https://github.com/vitalvightz/cartoon-football-engine/pull/140) (validated runtime unchanged). Retain the continuous variant as a validated controlled judgement mechanism, NOT a proven match-performance improvement. The original studies, negative gated attempts, 64 active controlled starts, adverse controls, full 97.2% cost gate and limitations above remain the evidence. No further tuning; proposals 2 and 3 remain paused pending separate approval.

### Credible defensive cover — Proposal 2 investigation (31 December, 3.3/8.4)

**Scope:** user approved an investigation, not runtime implementation. Base `81dd4bb` (merged #140). Preserve Proposal 1; Proposal 3 remains paused. Do not equate reachability, actual cover, and a teammate's intention. No practice or physical engine runtime changes, tuning, additional simulated matches or reserved data.

**Independent evidence and limits.** Reuse #139's [Freitas et al.](https://doi.org/10.1177/17479541251353215) (94 Portuguese league games, 5 s unrecovered transitions, alignment associated with progression; no runner-intent or settled-possession label), [Blaser & Seiler](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2019.00077/full) (46 elite youth players, paired passing/running task: shared expectations increased and orienting communication declined with training; not defensive handovers) and [FIFA small-group coaching](https://www.fifatrainingcentre.com/en/practice/talent-coach-programme/zonal-defending/developing-defensive-coordination-in-small-groups.php) (roles switch with pressure, communication and dangerous-space protection; coaching doctrine, not measured cognitive law). Additional relevant primary studies:

- **Human reports:** [Schei & Giske 2020](https://doi.org/10.3390/ijerph17249203) interviewed 10 elite players and coach about 12 clips from their previous match. In a cross-defence clip, players differed about man versus zonal duties; even central players could disagree despite similar physical positions. Direct self-reported expectations, one team/match, retrospective rather than live mind reading. Supports uncertainty about a teammate's task, not a measured numerical willingness.
- **Observed defensive behaviour:** [Fernandes et al. 2021](https://doi.org/10.3389/fpsyg.2021.798201) coded 15,369 events from 32 World Cup 2014 knockout games; pressure with teammates covering man/space and third-defender balance recurred around recovery. Observational patterns, not causal evidence of a particular timing estimate or handover rule. [Forcher et al. 2022](https://doi.org/10.1177/17479541221075734) reviewed 23 heterogeneous professional tracking studies: group coordination/compactness and individual pressure mattered; no universal handover metric.
- **Mathematical approximation:** [Spearman et al. 2017, sections 2 and 4](https://static.hudl.com/craft/downloads/SSAC17-Physics-Based-Modeling-of-Pass-Probabilities-in-Soccer.pdf) estimates arrival and control with velocity/acceleration and temporal uncertainty; held-out receiver accuracy 67.9%, team 80.5%. The authors explicitly note team strategy can make a physically possible interception undesirable. Evidence for the feasibility estimate, not the footballer's belief or intention. Do not import numerical coefficients or a pitch-control grid.

**Existing architecture, no isolated new fault claimed.** In `without_it`, `Places::looked_after` already projects each teammate's perceived position using `now.x/y + now.vx/vy*carries(1)`; `carries(1)=.885s` of movement, so it is not raw current distance. For out-of-possession opponent-specific points, project the runner identically then aim 2 m goal side. `near[p]` is the minimum squared projected teammate distance; ordinary formation slots (`p<SIDE`) are separate, with `GUARDS=10m`, threats use `MINDS=3m`; danger, ball depth and marking weight set `counts`. `left_open` independently takes the closer of each teammate and the observer's candidate endpoint. `costs` compares against the observer in his own slot and retains the personal place-price. `if_lost` retains turnover protection; `Moment::worth` separately values actual routes, pressure, loss and cover. `choose` can revise an existing movement. Do not replace these.

`near` does not distinguish identical projected distances with different stopping/turning times, which is an identifiable approximation. More fundamentally, the same near teammate can count for several points without knowing which he'll protect. This can be legitimate if he screens two lanes, but not if separate direct threats require mutually exclusive movements. `soon` in `guess.hpp` uses direction along/across/away, body reach, top speed and acceleration; it is a deterministic arrival estimate, not an intention or an interception guarantee. `out_by` and `likely` already describe uncertainty in an arrival race, and `place_everyone` supplies observed-vs-remembered positions and velocity. Do not treat tracking truth as what observers know.

**Read-only controlled probe.** Compile [COVER_TIME_PROBE.cpp](experiments/COVER_TIME_PROBE.cpp) from the branch root (`g++ -std=c++17 -O3 -I. docs/experiments/COVER_TIME_PROBE.cpp -o /tmp/cover-time-probe`). It calls the real `soon`, `carries` and `out_by`, not a new physics model. Inputs per row x,y,vx,vy,target x,y, positional variance; outputs projected distance, time from now to the fixed predicted point, remaining time from the 1 s projected pose (velocity decayed with the same `KEEPS`), and timing spread. Ordinary legs; no claim about a dynamic opponent's future speed or actual cover. Examples relative to target (30,34):

| Controlled case | Existing projected distance (m) | `soon` now (s) | Residual time at the forecast (s) | Interpretation |
|---|---:|---:|---:|---|
| Equal initial distance 6m; A (36,34) moving −4 m/s in x toward point | 2.46 | 1.12 | .57 | Current projection already favours A. |
| Equal distance; B (24,34), same velocity moving away | 9.54 | 2.21 | 2.44 | No reason to claim direction was entirely missing. |
| A 2m initially, x=32, moving away +5 | 6.42 | 2.03 | 2.24 | Projected distance ranks A first despite braking cost. |
| B further initially 8.5m, x=38.5, moving toward −2 | 6.73 | 1.68 | 1.48 | Specific ranking counterexample: B physically arrives sooner. |
| A at (36,34) changes from toward −4 to away +4 | 2.46→9.54 | 1.12→2.21 | .57→2.44 | After the change is seen the estimate updates; not evidence of a private intended turn. `out_by` for away case is .46s with clear position, .68s with variance 9m²; uncertainty prevents treating arrival as certain. |

**Two duties and exposure:** with ball (46,34), attackers (34,30)/(34,38) and defenders A(36,30.5), B(36,37.5), `real.open_way` says both 12.65m ground lanes closed. If A leaves to (24,34), B holding screens only the second; B moving to (36,30.5) swaps which lane is open; B instead at (44.5,34) screens both from a common point. These imposed geometries are not brain actions, and the proxy uses common ground-pass speed and reach, not actual tackles. B's `soon` to runner 1's goal-side point is ~1.86s and to runner 2's ~1.17s; feasible is not free, and two outlets needn't require two people. Prior #139 genuine practice controls also showed carrier pressure lowered open-lane rates with nearly identical pair distance (cross 26.9→3.8%, stop 38.5→0%, reverse 34.6→0%). With the other defender's speed varied −4/0/+4 the first player's initial destination stayed, but its place price changed and later movement differed. This evidence supports preserving pressure, position and revision, not a forced handover.

**Recorded geometry review, no new replays:** [cover_time_probe.py](experiments/cover_time_probe.py) selects exactly the existing #139 96 windows from `runner_cover.sequences` (seed 53033, German learning/full-tracking folder only) and calls the above probe for the two original defenders and all 10 outfielders. Use past-only .4 s velocity for the runner and defenders at the initial frame; ten windows excluded for missing past observations (86 usable, 32 quiet/54 moving). True tracked geometry is a deliberately clear-view proxy, not the observer's perceived world. The point is the existing projected runner's goal-side point; candidate times are not observed decisions or actual interceptions. Compare rank by projected distance vs `soon` at current pose, and vs residual `soon` from the same forecast pose. Run `PYTHONPATH=. python docs/experiments/cover_time_probe.py GERMAN_FOLDER /tmp/cover-time-probe`.

| 86 matched windows (subset) | Distance vs quickest from now | Distance vs quickest from 1s forecast pose | Mean residual time advantage when different |
|---|---:|---:|---:|
| Pair, all | 4/86 | 9/86 | .225s |
| Pair, quiet | 2/32 | 1/32 | .080s |
| Pair, ball moves | 2/54 | 8/54 | .243s |
| All 10, all | 6/86 | 13/86 | .216s |
| All 10, quiet | 2/32 | 3/32 | .138s |
| All 10, ball moves | 4/54 | 10/54 | .240s |

For from-now rankings no disagreement saved >.25s. Forecast residual rank differences >.25s were 3/86 pairs, 4/86 all-team. In seed 53037 pair (6,3), projected distances 6.71/8.89m but predicted residual times 2.28/1.73s; illustrative larger difference, not a correct handover label. A conservative comparison `max(projected distance, equivalent stationary distance of residual soon)` changed no nearest winner in these 86 (may still affect marginal costs; not tested live). The inverse ordinary distance uses the same reach allowance and the same two terms as `soon`: `v²/a*(sqrt(1+(a*t/v)²)-1)+.479`, not a new fit. This matters: #139's corrected quiet-pass open runner gap 14.7% real vs 28.2% practice (27.0% perfect sight); only 1/32 ranked quiet pair differently here. Step 5 retreat gap (−6.59 real vs −4.17 one replacement / −3.80 whole defence) and step-up gap may involve other factors. Time-only ranking is unlikely to explain the main recorded problem. No known ground truth of teammates' willingness.

**Recommendation for approval, not implementation.** First a narrow reversible challenger of opponent-specific `Places` coverage, not formation slots, manager dials, ball chasing, explicit marking assignment or shared intent. Maintain existing projected threat point and place-price. Use `soon` for both teammate and observer at the *same* existing candidate horizon (.9/1.6 s); pass the latter's already predicted movement velocity (from `Way`), calculate mates' projected positions/velocity from existing perception, precompute per threat and horizon. Compare like with like in seconds, convert to ordinary equivalent stationary distance to preserve existing `MINDS` scale and calculate slot `kept` on the same horizon. My preferred conservative first hypothesis is to **remove over-credit when predicted reach is worse than projected nearness, not give unlimited credit for merely being physically capable**: keep projected distance as the floor on equivalent distance. This does not assign a teammate a job, and remains sensitive to a braking/away-moving closer defender. It changed no runner ranking on the small recorded sample, so expect a limited effect rather than a solution to quiet possessions. Time alone cannot establish that a mate with another responsibility will cover. Use existing `out_by` for diagnostic uncertainty and do not invent a coverage probability or weight; if stale/conflicting observations or two simultaneous threats reveal an actual false assumption, investigate independently rather than adding a rule now. Keep full `Moment` lane/risk and existing team/formation costs intact.

**Pre-register the prospective experiment:** isolate one geometry change at a time; compare time/relative cover cost (not a forced new movement) in equal-distance/opposite-direction, farther-faster, already occupied mate, unexpected reversal with normal and clear sight, shared screen and separate dangerous outlet cases. For reversal show correction after observed turn, not advance private knowledge. For a busy mate or exposed secondary lane, no increased willingness to abandon reliable cover solely on reach; record two-lane risk, current-position cost, action delay and speed. A different nearest player is not a pass criterion. If the bounded change shows useful discrimination without adverse losses, use the same corrected 96 runner windows, report quiet/moving separately with other outlets and overlap, and repeat #132 23 retreat/7 step-up controls only if affected. Verify previous cover, delay, pressure, offside, recovery and Proposal 1's controlled judgement. Do not optimize rates against real averages. Measure cost before expansion: #140 full 97.2% leaves 12.8 reference points against 110%; precompute ordinary mate estimates at the two existing horizons per mate and threat and use existing own path, no new solver or central plan. Extra calculation not measured in runtime, so no performance claim. Stop/revert if no benefit or regression; role-specific intent/signals and longer real-match validation remain separate. Proposal 2 awaits explicit runtime approval; Proposal 3 stays paused.

### Credible defensive cover — one controlled experiment (31 December)

**Approved scope:** experiment only, not merge. Baseline #140 merged runtime `81dd4bb`. Pre-registered [expectations](experiments/COVER_EXPERIMENT_EXPECTATIONS.md); the exact challenger is [archived patch](experiments/CREDIBLE_COVER_EXPERIMENT.patch). No new parameters, scripted movement, assignments, shared intent, reserved data or physical-engine work.

**Change tested:** opponent-specific `Places::near` only uses `soon` at .9/1.6s with the same projected threat point. Both candidate paths and mates use the same time units, then the ordinary stationary-distance inverse. Ordinary guessed legs for mates, felt legs for self; zero arrival has zero equivalent distance. The candidate's own projected distance and each mate's original 1s and same-horizon projected distances are floors. Thus the mate cannot earn increased cover credit merely by having reachable ground; a mate heading away can be penalised for braking. Formation rows, own-slot penalty, `if_lost`, `Moment::worth`/pressure, ratings and perceived position/velocity/doubt are retained. The approach is deliberately conservative, not a model of intent. This changes own movement costs as well as estimates of other defenders, an important trade-off.

**Controlled evidence:** [cover_controls.py](experiments/cover_controls.py) uses the existing `replay.defend(only=A)` and `inside` on both versions. Eight conditions, four seeds (8610001–4), two mirrored sides, normal/clear sight, 128 matched starts and 2,560 first-thought options. Initial gain and effort are bit-identical; only price changes. For the two-runner cases, the first diagnostic placed A behind the receiver rather than in the actual passing lane; corrected the fixture (A at 36,30.5, matching the prior evidence) before reporting; no runtime retuning. Q moved outside the dangerous region in single-runner controls, so only R's exposure is meaningful there. Lane openness is the existing ground-route proxy; not actual tackles or commitment.

| Case (16 each) | Mean added price relative to staying, non-stay options | R lane open, of 21 samples/start (base → trial) | First selected option changes |
|---|---:|---:|---:|
| Equally distant, towards target | .000254 | 70.8% → 71.4% | 0 |
| Equally distant, away | .009790 | 100% → 100% | 0 |
| Further, approaching | .004212 | 19.0% → 19.0% | 12 |
| Closer, moving away | .009382 | 66.7% → 66.7% | 0 |
| Mate with no second dangerous outlet | .003214 | 58.3% → 57.7% | 2 |
| Mate protecting second independent outlet | .003248 | 62.8% → 56.8% | 0 |
| Unexpected reversal | .000254 initially | 42.9% → 42.9% | 0 |
| Common screen protecting both outlets | .009275 | 0% → 0% | 0 |

- Direction discrimination is real: the mean marginal price change was 38.5× as large for the equally distant away-moving mate as the approaching mate. For the earlier isolated target (30,34), closer-away (6.42m original projection) versus farther-towards (6.73m) has .9s residual times 2.22 / 1.50s and effective distances 10.81 / 6.89m; at 1.6s 2.37 / 1.37s and 11.96 / 6.73m (arithmetic from exact existing predictor). The ranking reverses for this constructed case without increasing the farther mate's credit.
- In the genuine single-observer decision test, all 2,432 non-stay options became more expensive relative to staying; 14/128 first choices changed (12 farther, 2 free), 53/128 paths changed within 4s. The measured R-lane exposure worsened in two approaching and two free starts (whole-group deltas small); the busy case improved the first lane without opening the second (0% throughout in both), and the shared screen kept both closed. The code cannot know a teammate's private task. The free-vs-busy added price is nearly identical; it did not learn the extra duty. The common screen is concerning: for the same away options ending x<=26 the mean relative price was -.01408→+.00076, compared with -.00964→-.00353 in the busy case. The common screen actually covers both lanes throughout, yet the correction erases more of the value of leaving. It overcharges safe movement; opponent-specific point costs still fail to express common-lane cover.
- Reversal starts and continuing-towards starts have identical initial notes/options; no private knowledge of the later turn. In the clear-sight matched sample first thought .083s, perceived teammate x37.67; observations remained stale through ~1.9s and changed by the 2.4s query (mean actual first available thought ~2.63s: x41.23 versus x28.26 in the uninterrupted run). The observed reversal is acted on by existing revision; no proof of faster detection or better uncertainty calibration. Do not equate ideal sight with continuous attention; normal-sight and clear-sight group exposure effects were closely matched here.
- Absolute mate cover credit cannot exceed the old projection by construction, but the observer can still assume the same mate covers separate duties or miss an already useful shared screen. This is not a validated handover mechanism.

**Matched learning replays:** [cover_replay.py](experiments/cover_replay.py) reuses the exact 96 #139 German windows and seeds (53033 selection, 53034+i); 37 quiet / 59 moving. Compare like-for-like against the unchanged #140 runtime, not the older #139 numbers. An initial JSON export failed on numpy int64 IDs; fixed export type and reran the identical sample, not a new experiment. No reserved match accessed.

| Metric | All: base → trial | Quiet ball: base → trial | Ball moves: base → trial |
|---|---:|---:|---:|
| Eligible runner, open lane and no goal-side defender | 30.79% → 30.79% | 28.23% → 27.33% | 32.39% → 32.96% |
| Runner gap (m) | 4.410 → 4.452 | 4.134 → 4.169 | 4.584 → 4.630 |
| Neither of pair guarding | 66.55% → 67.59% | 60.96% → 63.36% | 70.06% → 70.24% |
| Other free onside outlets | 1.419 → 1.428 | 1.393 → 1.384 | 1.435 → 1.456 |
| Pair movement (m) | 6.529 → 6.125 | 5.455 → 5.013 | 7.203 → 6.822 |

Runner danger improved in 4, worsened in 5, unchanged in 87 (quiet: 2/0/35, moving: 2/5/52). Overlap and strict handover-switch proxy unchanged. Real quiet-ball runner danger remains 14.71%; no tuning to that target. The aggregate benefit is zero, with slightly less movement and worse proximity; the isolated timing improvement does not explain the majority of cover gaps. No extra #132 or full match experiments justified.

**Regressions:** 31/31 existing practice tests pass (the #140 26 plus actual defending as a pair, guarding free attacker, defensive shape, carrier recognition, slow-ball recovery). Same 64 Proposal 1 controlled starts: 64/64 activated, exact same weights and choice/targets/gain/effort; price shift at most .00001876 in chosen option, unsafe starts unchanged. All 16 misleading/abandoned paths identical. No new test threshold or physics change.

**Computing:** `python -m practice.compare 4859ec6 81dd4bb . --cost --all` (96 interleaved 25s starts, 40 min simulated per version, exact patch above). Tenth reference .597ms/thought, 2.38 thoughts/s/player, 168.8s/90 min (100%); refreshed #140 .622ms, 2.13, 157.4s (93.3%); trial .635ms, 2.13, 160.8s (95.3%). +2.2% thinking time versus refreshed base; **passes the 110% full gate**. No repeated timing.

**Assessment:** the player distinguishes turning cost; the experiment is not a sufficient general improvement in defensive judgement. The correction raises costs even where a common passing-lane screen is demonstrably sufficient. It introduces no knowledge of the teammate's other responsibility; existing lane risk still distinguishes it. Mixed live and replay outcomes do not justify retaining this version in the brain. Keep the patch and controls as evidence, not runtime; no further tuning. Return to this only after separate approval and a defensible link between existing lane risk, perceived responsibility, and cover. Proposal 3 remains paused.

### Present protection versus future cover — Proposal 2 follow-up (31 December)

**Read-only, user-approved investigation.** No new runtime challenger, replays, benchmarks or changes to Proposal 3. Reused the archived 128 starts, especially the corrected busy/shared/free controls, and queried the unchanged native `Moment` on their prescribed initial geometry. The distinction is important: the ground-route proxy calls both shared lanes closed; the player's noisy pass model treats them as partly protected, not as guaranteed interceptions.

1. **The brain already distinguishes protection in place from a possible interception.** In `worth.cpp::Moment::opponent`, time spare at four samples and the arrival point gives an uncertain interception estimate using `soon`. The standing-body path uses projected position as the ball passes, including uncertainty; the stronger of these two estimates counts (`min(survival by timing, survival by body)`), not their sum. Then the reception race counts separately. Every defender is evaluated independently against every pass; `weigh` combines defenders per route, and `worth` values alternate routes. No one-to-one assignment, marking lock, or exclusive responsibility exists. A shared screen is therefore possible; it is not permission to assume a mate will leave one lane to cover another.
2. **The failed trial repriced the observer's own movement as well as future mate cover.** `imagine` already moves the observer in each .9/1.6s scene and recomputes the opposition's risk; `weigh` separately charges ordinary place/effort costs. Trial `left_open` applied residual `soon` to the observer's endpoint and movement velocity for *every opponent-specific point*. That charges the time to brake and return even when he has intentionally gone elsewhere and the lane is already screened. The outer place price is about ordinary future attacks, not a second valuation of the same immediate pass. All 2,432 non-stay options became dearer relative to staying. Stationary mates' ordinary equivalent distances are unchanged by the inverse of `soon`; the new observer-return term explains why even the stationary shared screen was overcharged.
3. **Evidence from the saved 16 starts each, identical away options (x<=26), relative to staying:** shared screen defensive gain +.003905, busy separate outlets -.000556, unchanged exactly by the trial. Effort +.007439 in both. Shared price -.014075 → +.000762; busy -.009637 → -.003531. Thus the unchanged brain already valued a safe move in the shared scene more, while the new price reversed the shared move's net worth (+.010541 → -.004296). Native snapshot `Moment::stops[B][4*R]` / `stops[B][4*Q]` (survival, lower is stronger protection) at exact static geometry: B at (44.5,34), .80189/.80189; B at (36,37.5), .99822/.68579. The shared B can impede both hypothetical routes even while 2.274s from either receiver; it is not a guarantee of stopping either. With A moved to (24,34), the shared snapshot total opponent worth falls .01303→.01202 while the two-separate case rises .02835→.02905. No new match or claim of human intent; context includes pressure, other outlets and potential offside changes. This supports the already-existing lane judgement, not an absolute marking criterion.

**Smallest next hypothesis, not implemented:** restore `left_open`, `costs`, `kept` calculation and all own-candidate path/price calls exactly to #140, keep `Moment` unchanged. Restrict any arrival correction to the existing teammate forecast in `Places::looked_after` only for opponent-specific rows. Reuse its original 1s projected position and velocity decay; compute residual `soon` with ordinary teammate legs, use the same stationary-distance inverse with geometric distance as floor. Formation rows remain untouched. This no longer penalises a player's potential return to every opponent; it only discounts a teammate's *prospective* point coverage if he would need more time than the geometry suggests. At existing 1s forecast the original isolated closer-away 6.424m versus farther-towards 6.730m becomes 10.972m versus 6.730m (existing read-only predictor, 2.238s vs 1.477s residual); both stationary shared-screen distances 13.056m remain 13.056m. No extra horizon, threshold, arbitrary bonus, forced ownership or exposure probability. This is a conservative positional belief hypothesis, not proof of actual cover availability, and the previous 86-window zero ranking changes caution still applies.

**Critical limitation and gate:** even teammate-only correction can misjudge a *moving* common screen, because a point behind a runner is not a passing lane. Do not equate `stops` with guaranteed existing protection (it combines body and timing, reception and uncertainty); do not multiply all positional duties by pass completion or introduce a binary 'already covered' flag. The current protection vs potential intercept distinction belongs in the existing `Moment` route model, which already handles it. First check stationary shared/free/busy prices equal baseline, the closer-away/farther-fast contrast survives, and test the same shared two lanes with a moving screen that continues to cover both versus one that genuinely opens a lane; observe existing `Moment` route survival, incremental mate-only price and exposure. Also the reversal, separate duties, actual formation, recovery and Proposal 1 controls. If moving shared cover still gets wrongly overcharged, stop: the point approximation is not a sufficient representation of lane cover and the next question would be how to reuse the existing route evidence, not adding another timing penalty or exclusive assignment. Only with approval and controlled success run the same 96 replays and full cumulative gate. No further work until user approves.

### Teammate-only cover timing — approved targeted experiment (31 December)

**Scope:** exactly one narrower challenger after the previous self-return penalty was rejected. See [pre-registered expectations](experiments/TEAMMATE_COVER_EXPECTATIONS.md). Baseline #140 merged runtime `81dd4bb`. The only runtime change is inside `Places::looked_after` in `practice/mind/think.cpp`: for moving mates and opponent-specific points, residual `soon` at the original 1s forecast pose, ordinary legs and decayed velocity, inverse ordinary stationary-distance scale, max with projected geometric distance. No extra horizon, threshold, new fit, exclusive assignment, or repeated per-option calculation. The zero-velocity branch is an exact stationary identity, not a confidence cutoff. Ordinary formation/own-candidate price/effort, `Moment` lane protection, pressure, uncertainty and Proposal 1 are unchanged in code. The mate's potential coverage can be discounted, never increased merely because he could run there; the existing reference-place subtraction and hold discount still affect relative option prices. No claimed intent or future arrival guarantee.

**Controls:** reused the original 128 starts (16 each, same four seeds, mirrors and sight settings) and added 64 prescribed moving-screen starts from [the same fixture](experiments/cover_controls.py): carrier, both receivers and screening mate move together at ±2.5m/s; the matched disappearing-screen variant has the mate veer sideways after .8s. The proxy confirms the mate alone blocks both stable lanes at every frame; with the turn, R opens at 1.0s and both at 1.4s. Run `PYTHONPATH=. python docs/experiments/cover_controls.py toward away farther close_away free busy reverse shared shared_moving shared_lost shared_moving_away shared_lost_away`. Reuse exact original baseline records; run new moving fixtures on both versions. All 192 first chosen options and best-worth ranks unchanged; all 3,840 matched first options have exact equal gain/effort. No required movement change.

| Original cases (16 each) | Mean absolute change in price relative to stay (non-stay) | R lane open base → trial |
|---|---:|---:|
| Equally distant towards / away | 0 / .000197 | 70.83%→71.43% / 100% unchanged |
| Further approaching / close moving away | 0 / .000473 | 19.05% / 66.67%, unchanged |
| Free / busy mate | 0 / 0 | 58.33% / 62.80%, unchanged |
| Reversal (before turn observed) | 0 | 42.86%, unchanged |
| Stationary shared screen | 0 | 0%, both lanes unchanged |

The timing correction changes at most .002519 and .004851 relative price in the away/close-away controls; the further/towards comparison retains its original price. In the clear-sight seed 8610004 close-away, the relative price of closing toward carrier (43.26,34) rises .004851 compared with stay, with unchanged gain and effort; no move forced. Some relative prices decrease because reference costs/holding factors differ, not because a mate receives more absolute cover credit. The analytic closer-away vs further-towards example still switches effective distances 6.424/6.730m to 10.972/6.730m from the existing 1s predictor; it is not a real handover label. Original free, busy and shared starts have identical first prices and paths (48/48), shared net value of leaving remains +.010541 instead of the earlier -.004296. 13/16 towards runs later diverge (two with one extra R-open sample; group +.60 percentage points). Other original paths unchanged. No general self-braking penalty.

**Moving and disappearing screen:** both directions, 64 additional starts, first option prices/gains identical to baseline, stable vs later-turn initial pictures identical. All 32 sustained-screen replays retain 0% open on both lanes, including retreating carrier; actual protection remains when the teammate is moving. Away move mean relative worth +.012579 (toward goal) / +.009983 (away) in both brain versions. With the turn, after .8s the mate alone leaves R/Q open 100%/87.5% of the remaining samples; the observer/other defenders still partly protect. Toward-goal lost-screen actual R/Q exposure 12.11%/78.91% → 16.41%/75.39% (either-lane exposure unchanged; 2 worsened, 1 improved, 13 unchanged over whole start); away-direction lost-screen actual 100%/87.5% unchanged. Whole-start both open 2.68%→3.27% in the former only. Existing route risk rises after the observed turn compared with retained-screen case (e.g. at query 2.4s toward-goal Q .01578 vs .03770 trial; away-direction R/Q .00674/.00728 retained vs .01504/.01874 lost). Not instant perfect sight; this is risk from already-existing `Moment`, not a new cover probability. No systematic overcharge of the sustained common screen observed in these controls; later matched price differences small (mean maximum per matched query <=.000192 across stable moving scenes). The controls support the limited judgement hypothesis, not a guarantee of safe handovers.

**Replays:** controls justified using the exact same 96 #139 learning windows, base records from the prior experiment at #140 (not an older version); [same script](experiments/cover_replay.py). No reserved data.

| Metric | All (96) base → trial | Quiet (37) | Moving ball (59) |
|---|---:|---:|---:|
| Eligible runner, open lane and no goal-side defender | 30.79%→31.25% | 28.23%→27.63% | 32.39%→33.52% |
| Runner gap (m) | 4.410→4.414 | 4.134→4.120 | 4.584→4.599 |
| Neither of pair guarding | 66.55%→66.67% | 60.96% unchanged | 70.06%→70.25% |
| Other free onside outlets | 1.419→1.421 | 1.393→1.399 | 1.435 unchanged |
| Pair movement (m) | 6.529→6.616 | 5.455→5.616 | 7.203→7.243 |

1 better, 4 worse, 91 unchanged in the runner danger proxy. Re-inspected only five changed windows, not a bigger benchmark. 53120 quiet closes the route two samples earlier with nearest defender unchanged; 53055 has two extra dangerous samples before the lane closes, while defender 5 changes first aim (24.68,51.25→13.24,49.24) and aims at another area; 53071 adds one sample under the combined 4m and goal-side criterion; 53122 adds two late open-lane samples with the goal-side criterion unchanged; 53126 loses the 4m guard a sample earlier and its nearest-player switch disappears. These are real changes in the proxy, not necessarily incorrect football choices; four moving-ball cases adverse and none improved, so the evidence does not establish a match-performance gain or solve defensive-line/runner coordination. No recurrent new specific belief defect shown by the selected clips, and the controlled shared-screen regression is removed; do not dismiss the adverse moving-ball signal or tune away the five examples. No further #132 or full match experiments justified.

**Regressions:** 31/31 previous defence/perception/shape/recovery tests passed. Proposal 1 64/64 activated, exact same weights, selected targets, gains, prices and efforts in all four controls; 16 misleading/abandoned paths identical. No changes to physics or test thresholds.

**CPU:** `python -m practice.compare 4859ec6 81dd4bb . --cost --all` (96 interleaved 25s starts, 40 min simulated per version). Reference .541ms/thought, 2.38 thoughts/s/player, 153.0s/90m (100%); refreshed #140 .595ms, 2.13, 150.7s (98.5%); narrower trial .605ms, 2.14, 153.6s (100.4%). +1.9% aggregate thinking time vs refreshed base, 9.6 reference points below limit. **Full 110% gate passes.** Same runtime source; only nearby member descriptive comment changed after compilation. Machine/reference times differ from the earlier gate; do not compare unrelated absolute timings.

**Assessment pending approval:** the narrowed change is a defensible controlled judgement improvement (a moving teammate is not overcredited for his proximity if he has to turn), and unlike the first trial preserves the already-existing shared-screen assessment. It has not demonstrated better match defence; the 4 adverse moving-ball replays and persistent quiet gap must stay visible. Recommend retaining only as a **provisional controlled judgement mechanism**, not marking 3.3/8.4 complete or accepting a match improvement. No tuning; no further intelligence work until user decision. Proposal 3 remains paused.

### Proposal 2 — adverse replay decision audit (31 December)

**Scope:** user requested diagnosis before a further change. No runtime change, parameter tuning, reserved data, new system, fresh match sample or repeated CPU gate. Re-examined only the five changed #139 windows (four adverse, one favourable) and captured the first actual divergent thought in separate diagnostic builds. The exact same option geometry, perceived x/y, raw gain and effort match across versions at all five first divergences; the counterfactual original price computed in the trial's same state equals the actual baseline price for every option. Individual opponent-row contributions sum to the price change within 1e-8. Actual chosen targets match the original recorded decisions. This is the first divergence, not a claim that every subsequent action has the same cause.

**Inspection integrity:** `practice/replay.py::defend(inspect=True)` passes numpy tracking buffers by raw address to native `State`, then returns without retaining them. `inside()` can read freed arrays when it reconstructs the run. The ordinary simulation and recorded frames/Thoughts run while arrays are alive. In diagnostic copies only, retained `r._tracking_buffers=(t,m,v)` before returning, and captured actual `Notes` at the specific world tick, independently of `inside()`. Rechecked the exact 192 control starts in both versions: all 192/192 recorded paths and exposure, all 960/960 inspected snapshots per version (including first prices/choices) match prior results. All five replay metrics likewise reproduce. The earlier reconstructed notes in seed 53120 did not match its actual chosen target; use actual capture below. The lifetime issue is a separate test-tool defect, not evidence that the earlier recorded match results are false. No production or inspection-tool fix committed in this review.

**Architecture:** `place_everyone` decays observed velocities, grows position doubt from velocity variance, and blends perceived position toward known team shape when sight is stale. `moment` builds whole-scene forecasts .9/1.6s ahead, forecasts nearest pressure on a new holder, coordinated shifts, dropping and recovery, and propagates blur. `Moment::opponent` distinguishes being in a lane from reaching it, considers actual alternative routes, time, uncertainty and reception; `weigh` combines pressure and multiple opponents per route. It does not read a private teammate intention, infer a negotiated handover or simulate each teammate reacting to the observer's candidate; actual possession/role context is partial. `Places` independently takes minimum per opponent point; the same mate may cover several points, with no mutually-exclusive assignment or conditional duty. Proposal 2 does not replace these existing contextual evaluations: it adds a **deterministic nonlinear correction of perceived teammate velocity** to the ordinary future point-cost calculation. It inherits position/memory decay but does not directly pass `Now::doubt`, `Seen::doubt_v`, existing lane/pressure or a teammate's other responsibility into `soon`. Thus physical reachability remains separate from likely intent, but the added correction has no explicit reliability or interaction judgement. Existing current-lane gain is equal in the captured states; the extra price term can nevertheless change a choice and the spread of option values.

**Sources, bounded:** [North, Hope & Williams 2016](https://doi.org/10.1016/j.humov.2016.06.013) found experts use both posture and relational patterns; relational information mattered more at distance in their video/point-light task. [Gredin et al. 2021](https://doi.org/10.1080/02640414.2020.1845494) manipulated reliability of prior tendencies and kinematics; skilled players weighted these differently. [Murphy et al. 2024](https://doi.org/10.1186/s41235-024-00548-8) used 25 skilled men in video 2v2 with a secondary task: integration of reliable information was affected by load in the final phase; primary interdependency interactions were not significant. These support contextual reliability and group relations as matters to investigate, not an exact parameter or proof of a defensive handover. Prior Schei & Giske player interviews and Spearman mathematical reach evidence remain relevant.

**Actual first divergent choices:** same-state raw worth = gain − price − effort, measured before existing `choose` noise and gear refinement. Positive delta favours the trial-selected option over the baseline-selected option. Spread is half the best-minus-median raw value, used by the existing stochastic judgement mechanism (`choose`). The diagnostic computed felt values with original spread and trial prices on these recorded options only; no new run or parameter modification.

| Seed / recorded outcome | Raw relative worth base → trial | Spread trial/base | Holding old spread in the arithmetic | Assessment of first divergence |
|---|---:|---:|---|---|
| 53055, +2 dangerous samples | -.001905 → +.005523 | 2.73× | still selects trial move | Genuine price-rank reversal; stronger caution about future cover, not a proven wrong football decision. |
| 53071, +1 | -.001138 → +.003986 | 1.11× | still selects trial move | Same kind of rank reversal; goal-side guard lost at final sample. |
| 53122, +2 | -.000407 → -.000392 | 1.51× | selects original move | Raw preference unchanged. Larger spread changes felt preference by only +.000011; other threat row changes relative price just .000015. Unintended secondary effect, not evidence of better cover judgement. |
| 53126, +1 | -.001105 → -.001105 | 1.54× | selects original move | Equal relative price correction to two compared choices; larger spread changes felt preference by +.000107. Same issue, not a direct change in cover preference. |
| 53120, -2 | -.001870 → -.001616 | 1.23× | selects trial move by .000017; old prices with bigger spread also selects it | Raw preference still favours baseline; mixed price/noise effect, not proof of improved handover judgement. |

- **Reasonable trade-off vs error:** all four adverse first changed choices occur .042–.075s after replay start, with principal discounted mates seen within .075s and positional/speed uncertainty around .10m/.10m/s (start look-around gives unusually fresh information). Not caused by stale perception in these particular cases. In 53055 the principal projected runner-cover distance rises 5.28→8.99m (mate 1), and another opponent row 3.99→6.48m (mate 2). The existing projected mate 1 counts for three opponent points; both affected initial direct lanes are open, the first mate is not goal-side for the runner, and the observer chooses another nearby threatened area. No evidence of a guaranteed intended handover; also no basis to call every extra dangerous frame an objectively wrong decision. In 53071 covering mate 4 is currently goal-side and 2.34m from runner but moving away; direct lane is already open; estimated future point distance 4.90→9.22m, observer 7 changes toward the threat, while mate 4's final gap 3.95→4.00m tips the 4m/goal-side proxy. Caution is defensible. An actual future pass is not struck in this prescribed-carrier replay.
- **Existing protection:** 53126 old nearest mate is presently goal-side within 1.84m of the runner and individually blocks the direct lane at the start; the lane opens at .2s in both versions. The extra forward estimate changes projected point distance 3.59→5.42m, but the two options receive the same price correction (~-.005355). It is wider choice-value spread, not a newly preferred cover action, that changes the first choice. 53122 the correction concerns another opponent, not the measured runner. The existing route evaluator still recognises current protection; Proposal 2 can indirectly disturb a reasonable choice through generic cost/noise even when the pairwise preference is essentially identical.
- The observed 31.25% vs 30.79% replay result remains real, but two of four adverse first choices do not reflect a changed raw judgement; two do, and are not demonstrably irrational given available information and other responsibilities. The one favourable result is also not a clean judgement validation. This is an identified architectural coupling, not proof that the existing noise model itself is faulty, and no new uncertainty parameter is justified. The change may additionally be too confident with stale velocity or overlapping duties in other scenes, but this sample doesn't establish that causal path. Need to distinguish testing the estimate from testing the price's effect on the existing decision mechanism.

**Recommendation revised:** keep PR #141 unmerged for review; do not approve the current candidate simply because it passed controlled tests/CPU or reject the broader question on four bad outcomes. The added deterministic future-distance correction demonstrably expands option-value spread, even for near-identical pairwise choices, and independent point coverage does not express a teammate's intent or interdependent screen. Preserve existing validated scope; wait for user to decide whether to test an isolated correction or defer. No further experiment, tuning or Proposal 3 work.

**User decision (31 December):** reject the current Proposal 2 implementation and archive it. Both exact runtime patches are preserved ([first experiment](experiments/CREDIBLE_COVER_EXPERIMENT.patch), [teammate-only experiment](experiments/TEAMMATE_COVER_EXPERIMENT.patch)), with controlled results, replays, full computing gates and causal audit above. Runtime on the evidence branch restored byte-for-byte to Mainn at `81dd4bb` (Proposal 1 remains). No further corrections, tuning, or new tests. The inspection-buffer lifetime defect remains a separate tooling finding; no change made to it here.

### Personal place price — mandatory architectural audit before Proposal 3 (31 December)

**Decision recommendation: skip this standalone proposal.** Read-only audit at Mainn `81dd4bb`. The user requires a recurring football fault directly attributable to the missing intelligence before any experiment. The width problem is recurring, but the hypothesised failure to recognise a credibly filled personal slot has not been demonstrated. No new runtime or simulation, no parameter adjustment, no reserved data.

**What already exists and why:**
- [Brain map](PLAYER_INTELLIGENCE_MAP.md) 2.1/2.2/2.4, 3.5/3.6/3.7, 4.3/4.7, 7.4 and 8.3–8.6; [team design](PLAYER_INTELLIGENCE_2_TEAM.md); [development order](PLAYER_INTELLIGENCE_ORDER.md). `belongs` computes a ball-relative reference for each player, influenced by manager width/risk/height and with/without-ball shape. This is intentionally not an average of teammates: in the tenth-version 836 real-attack replays, the 215 reaching the target went from 4.35 to 4.91 men goal side when the reference ceased following late teammates (real 5.16), then 5.08 after the fix. Real tracking supported the ball-relative approach; `GoesByTheBallWithoutIt` and `OffersHimself` retain the <2m movement of the reference when other mates start 15m higher. Note: this tests the target, not a player's eventual run.
- In `Places::left_open`, projected teammate distance already competes with the observer's candidate endpoint for every team slot. If a mate fills the observer's slot, its *team component* no longer charges him for vacating it; if he fills another open slot, the team component can reward the overall improvement. The nearest teammate can cover multiple points; no exclusive assignment. `Places::costs` explicitly separates this team cost from a residual personal reference penalty: `(1-W.own)*(left_open(candidate)-kept) + W.own*personal_distance_cost`, default 50/50. At exact mate coverage the slot's own team-row contribution is zero for both staying and leaving; the personal term remains. This is a distinction between the collective gap and the specific player's role, not failure to know a mate is there. Changing only the personal term is not needed to implement cover.
- `without_it` already considers near/far alternatives, marker displacement, routes opened for others, an uncertain possible future holder (#140), effort through `Way`, anticipated possession loss, `if_lost` (separate defensive-place cost immediately after a regain), and `held` (holding up the carrier buys time, reducing the entire place cost). Winning a loose ball discounts the price when he expects to win himself; `choose` weighs and revises options. Teamwork changes plan adherence and uses the known shape for stale teammate observations (#98), not a physical boost. This means further relief to the personal term could duplicate established team relief, weaken rest defence or disturb teamwork and decision spread.
- [Body/physical map on Mainn](MASTER_ROADMAP.md#phase-1--physical-foundations), [practice-versus-engine](PRACTICE_VS_ENGINE.md), [physical authority](PHYSICS_AUTHORITY_AUDIT.md), [Phase 1A locomotion](PHASE_1A_LOCOMOTION.md), [human players plan](HUMAN_PLAYERS_PLAN.md) and [brain design](PLAYER_INTELLIGENCE_DESIGN.md). There is no separate BODY_MAP file in the Mainn tree; these are the authoritative relevant body/brain boundary records. Practice uses validated approximate directional running/braking and `Way` already estimates endpoint and effort from felt legs; the detailed native body controls actual momentum, contact, balance and limbs, is not replaced by this brain and is paused. Full physical match authority, physical execution and player-specific roles are unfinished. The proposed price relief must not alter body execution or pretend an obtainable safe route is certain.

**Existing evidence and regression obligations (reviewed, not repeated):**
- [#130 width diagnosis](#attacking-width-and-spatial-intelligence-practice-pitch-21-24-83): 72 solo real clips; 24 far-side clips (12 deep +12 midfield), same ball/21 real players, deep +1.32m real vs -2.97m practice; midfield -.05 vs -4.68. Removing whole place price gives +.18 / -.00m; `own=0` -2.41/-2.11m; `own=1` -3.21/-6.39m. Thus personal and team costs contribute, especially midfield; this is **not** evidence that the extra personal cost is wrong specifically when somebody safely fills the role. `own=0` also doubles the team share from .5 to 1, and `own=1` doubles the personal share while removing the team share; neither isolates conditional relief or compares safe vs unsafe vacancy. Zero total price can merely let the wide player stay rather than create a useful receiving run. No current evidence labels credible replacement of the departing player's situational job or shows that conditional personal relief improves progression while preserving recovery.
- Earlier [practice results](../practice/RESULTS.md): eliminating all place cost produced a defence 55m long vs real 33; the real fault was missing recognition that delaying the carrier buys recovery time, now implemented. Relevant tests: `CoversForAMate` (neighbours fill gap after a centre-back moves up), `LeavesHisPlaceWhenItCanBeSpared` (carrier delay makes the gap cheaper), `GoesByTheBallWithoutIt`, `OffersHimself`, `SeesLikeAMan.test_a_team_man_knows_better_where_mates_out_of_sight_are`, `DefendsInTwos`, recovery/offside tests. Test names and prior pass evidence checked; no repeated run needed for exact restored runtime.
- [#98](https://github.com/vitalvightz/cartoon-football-engine/pull/98) shape memory and teamwork checks (T1–T7), including open 15% running gap; [#112](https://github.com/vitalvightz/cartoon-football-engine/pull/112) recovery/context: near support improved while current all-possession width moved only -0.43±.78m and removing recovery lowered passing, did not restore settled width. [#131](https://github.com/vitalvightz/cartoon-football-engine/pull/131) evidence incorporated in #138: deep progression slow but open routes/retention recognised; [#132](https://github.com/vitalvightz/cartoon-football-engine/pull/132) tactical line/pressure already responds to danger, still incomplete; broad reduction of place costs would affect appropriate decisions too.
- [#139](https://github.com/vitalvightz/cartoon-football-engine/pull/139) overlapping/combination investigation: the existing brain values freeing others; in staged diagonal options gain .0133–.0145 vs positional price .0225–.0260, but not proof that the personal share is wrong or that vacant slots are actually covered. [#140](https://github.com/vitalvightz/cartoon-football-engine/pull/140) validates one future-holder judgement mechanism, not match benefit; it already contributes to future opportunities without changing the costs. Proposal 2's causal audit now also establishes that modifying a price can enlarge existing choice variability despite unchanged pairwise preference. The stronger proposal that reducing personal price when covered creates useful width is not supported by these measurements.

**Gap assessment:** the generic reference has no situational positional-role intelligence (4.3/4.7 and 4.9 remain open), and no explicit trusted handover of a specific duty; both are acknowledged. The player already knows the value of teammate occupancy, alternate routes, and danger of leaving. The observed width/overlap issues are genuine but cannot be directly attributed to *missing conditional personal-price relief* rather than the generic role reference, long-pass/reception limits, teammate timing or other interdependent responsibilities. No isolated recurring wrong choice meeting the user's mandatory gate exists in the reviewed evidence.

**Smallest necessary correction today: none.** Do not remove or reweight the personal term, add slot-relief parameters, create a new central team brain or test another speculative patch. When the approved existing positional-role stages are reached, examine whether the relevant wide player's *situational reference/duty* (existing `belongs`/shape and choice mechanism) is wrong even with credible replacement, not simply how expensive leaving is. If a repeated event-level problem shows independent personal relief is necessary, reuse that one cost component rather than duplicate cover; preserve fallback shape, collective cost, effort and turnover protection. Expected football value and risk cannot currently be quantified; an arithmetically cheap change is not an engineering justification. Skip Proposal 3 as a separate task, keep the genuine role/width/transition/coordination limitations on the map, and stop for user decision.

### Decision variability and reset-aware leg judgement (31 December)

**Scope and cause (Mainn `d7ba69a`, clearance draft #142 paused):** `think.cpp::chance` previously advanced `Mind::choices` for every draw, including options, lapses, search rotation, next thought timing and imagined first-time choices. A computational candidate added before an established one shifted its draw and subsequent unrelated draws. Independent Gumbels are exchangeable across many seeds, but this spoils seeded causal comparisons. The distinct-option spread `0.5*(max - upper median)` also changes the distribution and the denominator of accumulated doubt; `with_it` additionally normalizes attention by top/low option value. These are separate effects. The detailed-match Python chooser and world's perception/execution randomness are not this code.

- In #142 replay 37, 24 common raw values are exactly unchanged; two inferior clearance values (-.015265 and -.012676 goals) enlarge the spread .00077698→.00087228 (+12.27%); preserving either old noise addresses or old spread alone restores the original pass, both together select an ordinary carry. In replay 26, reassignment alone is sufficient in same-state arithmetic. Seven worse retention replays never clear the ball, but only the examined first divergences are causally diagnosed. #141 runner-cover cases 53122 and 53126 demonstrate a separate 1.51×/1.54× spread increase even for nearly unchanged/identical pairwise raw preferences; old scale restores the former selection. Other changes were genuine cautious rank changes; no claim that all adverse outcomes are numerical artefacts.
- Human football decisions depend on time and opposition pressure ([Musculus et al. 2021](https://doi.org/10.1123/jsep.2020-0166)); strategic unpredictability and deception are reported by 15 elite players ([Ramsey et al. 2025](https://doi.org/10.1016/j.psychsport.2024.102722), interview evidence). Context-dependent choice efficiency is observed outside football ([Louie et al. 2013](https://doi.org/10.1073/pnas.1217854110)); it does not validate our best-minus-median rule. Stable random addressing is an engineering control ([Salmon et al. 2011](https://thesalmons.org/john/random123/papers/random123sc11.pdf)), not a theory that human preferences must be invariant to real alternative opportunities.

**Approved independent experiment:** one counter increment per actual look, before the thought throttle; existing mixer keyed by player, look, draw purpose and fixed semantic slot. Separate lapse, search, cadence, movement, possession and hypothetical reception draws. Preserve skill, Gumbel transform, heat, spread over distinct options, doubt and urgency. A repeated exact executable action counts once (kind/receiver/target and for movement gear), including clamped ground/led or lofted pass duplicates before shortlisting; lowest semantic slot is canonical, not highest evaluation. Near-but-distinct options are not merged. Equal felt values break ties by the addressed draw and semantic slot. No new behavioural constants or runtime API. Realistically changed beliefs and actual physical/perceptual consequences may change trajectories; this is not seeded match invariance across versions. A new generator must assign an unused slot in its purpose; a duplicate with a lower canonical semantic slot can readdress that duplicate itself, but never gains an extra independent chance or influences unrelated draws. No clearance code, body changes, reserved tracking data, or threshold tuning.

**Independent controls:** `python -m unittest practice.test_practice.DecisionVariability` directly exercises the native chooser/offer function (no production test API), 1,024 seeded decisions. Reorder and duplication incl. reverse canonical insertion: identical felt values, selection, doubt and other purpose draws; lower-ranked distinct sample expands the existing scale from .002 to .0025 but the standardized original draws remain equal. Weak/strong rating non-best selections 422/285; 472/1,024 selections differ at a new look epoch; clearly stronger option displaces current in 1,023/1,024. Distinct running gear, next-float target, loft, and receiver retained. These synthetic choices test the mechanism, not match-quality calibration. Initial and continuous judgement remain separate.

**BB1 independent test-only correction:** `World::rules` emits GOAL, performs instantaneous kick-off repositioning. Eight of #142's 522 measured .9s windows crossed goal resets (32.45s and 20.55s, maximum instantaneous frame displacement 65.67m). The original average .547230m incorrectly exceeded .5m; excluding only actual GOAL resets gives 514 samples and .193334m (Mainn 566, .174344m). Stable movements without revised choice/gear/possession averaged .071/.097m respectively; no leg code changed. Added exact interval test `start < goal <= end` (frame at the goal timestamp is already reset); unchanged >300 and <.5 thresholds. Test-only checkpoint passes both baseline and clearance runtime without touching #142. Real changes of mind, tackles/collisions and genuine movement errors still count.

**Separate uncertainty diagnosis:** even with stable draws, adding different weak candidates can move the median and change the noise/persistence denominator. An arithmetic experiment on the recorded replay 37: repeating the lowest alternative three times would increase spread from .000777 to .001024; the exact duplicate correction removes this influence, but different inferior clearances still yield .000872. Fixed old-scale calculations diagnose the cause only; they are not a proposed new temperature. Actual differences in pressure, perception, opportunity and time should have meaningful effects, whereas more grid samples should not arbitrarily change confidence. No experimentally justified replacement scale yet. Next approval should first isolate meaningful added opportunities from representational sampling density in the same recorded states (including #141); assess uncertainty in goal-value units using the existing perceived uncertainty/forecasts, not a new global constant or best/second gap. Attention's top-low normalization remains another observed coupling, not changed or causally blamed here.

**Combined validation:** full `python -m unittest practice.test_practice` ran all 65 tests (351s): 64 pass, one failure. BB1 passes with 473 valid samples, .198322m. The full offside, support, recovery, decision, movement, scanning, first-time strike, replay repeatability, and private pass-target guards ran; reserved-data lock passes. Reused `practice.future_holder --details`: all 64 initial future-holder candidates, selected future-holder identities, confidence and weight identical to #140 recorded controls (credible .088177, blocked .003301; 26.7× ratio). 58/64 initial target coordinates differ because search rotation and choice draws now differ; no claim that behaviour or match statistics remain identical. Additional prescribed hold/abandon starts: eight each; median weight .06462→.03183 abandoned, .06462→.06571 held/misleading. These are judgement checks, not match-performance improvement.

**One new sandbox test failure (J8) isolated, not altered:** `ChangedWhileItRuns.test_only_what_was_changed_changes_at_that_moment` passes Mainn, fails candidate for placement edit 2, player 17 (.143255m vs .08m). It teleports player 5 to (60,30) at 5s. On Mainn player 17 was 4.760m away from that point; on candidate 0.998m away, converging. Read-only instrumented run of the unchanged collision function records contact at 5.058333s (center separation .465902m, below its .5m contact limit). The first player-17 decision after the edit is at 5.358333s in both runs, with identical prior intent at 4.858333s; delta is real physical collision after placement, not an unrelated random-draw change or faulty leg judgement. J8's intended no-contact displacement bound remains valid. Do not loosen its threshold, suppress collisions, change the seed merely to pass, or silently waive it. Recommend a separately approved contact-free placement fixture or an explicit contact-aware condition with verified collision evidence. Existing test unchanged. No merge while it is red without review.

**Full cumulative computing gate:** `python -m practice.compare 4859ec6 d7ba69a . --cost --all`, 96 interleaved 25s starts per version (40 min simulated per version). Tenth reference .569ms/thought, 2.38 thoughts/s/player, 160.9s thinking/90min (100%); refreshed Mainn .609ms, 2.13, 154.2s (95.8%); candidate .619ms, 2.15, 157.9s (98.1%). +2.4% aggregate thinking time vs refreshed base; **passes 110%** with 11.9 reference percentage points to spare. No repeated timing or parameter optimization.

**CI:** exact Mainn [Sandbox](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52894370787) ran 63 tests, BB1 failed (.898317m; no reset trace from that CI, so do not ascribe its specific failure without evidence). Candidate [Sandbox](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52901441594) ran 65 tests, BB1 passes and J8 alone fails at the identical .143255m as locally. The [engine run](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52901441563) passes all 13 non-unit jobs including all ten detailed benchmarks, summary, smoke and physics properties. Detailed physics runtime is unchanged. Unit job ran all 697: 8 failures, 8 errors, 7 expected failures, 0 unexpected successes/skips; exact Mainn comparison classified all 16 unresolved findings as BASELINE, no NEW/CHANGED. CI remains red for known baseline findings and J8; await J8 review before any merge.

**Approved contact-free J8 fixture (31 December):** move player 5 to `(60,5)` instead of `(60,30)`; same seed, edit time, all five edit types, same comparisons and strict `<.08m` limit. Added fixture-only guards for clear source/destination (3m from players, 5m from ball at edit time). On exact Mainn and #143 candidate the new destination is 12.745m and 14.588m from the nearest player at 5s; after placement nearest distance over the measured frames is 12.668m and 14.111m, with ball at least 35.629m and 20.232m away. The placement edit now produces **zero** displacement of every other player at 5.1s in both versions; largest displacement across all edits is .042239m Mainn and .042235m candidate. All six `ChangedWhileItRuns` tests pass on each version, unchanged 8cm authority. Test-only fix; no changes to brain, physics, or measured CPU. Full final CI requested; #142 remains paused.

### Decision uncertainty: representational sampling versus real uncertainty (31 December)

**Scope:** independent read-only audit following #143 randomness isolation; #142 remains paused. `AGENTS.md`, design/map 8.1/8.6/8.7/10, order step 3 and earlier #141/#142 experiments, body/locomotion and practice-versus-engine boundary, testing and research index checked. `git log -S 'v[n/2]'` dates the scale to the original practice-pitch implementation `293e690`; the existing design calls for choices usually following value, occasional mistakes dependent on skill, and persistence. No human calibration of the best-minus-median statistic was located. The detailed-match Python chooser and body/ball physics are separate; no changes there. No reserved data opened, no production declaration or parameter changed.

**Trace:** position/velocity estimates and their uncertainty (`doubt_after`, `Now::doubt`, `is_there`, `likely`, `trust`) already influence arrival, visibility, offside, predicted passing/receiving opportunities and future-holder blending. `Moment::weigh` estimates the chance, gain and harm of actions (goals), and `worth` uses them to value moments. `without_it` also subtracts leaving-place and effort costs; `with_it` sees pressure, next state, loss and alternatives. `choose` is residual imperfect judgement, not a sensor or outcome simulator. It uses `S=.5*(max worth-upper median worth)` and independent Gumbels with scale `heat*(1.5-skill)*S`. For two preserved options with gap `d`, pre-persistence pairwise preference is logistic(`d/(heat*(1.5-skill)*S)`). It also divides positive evidence for a new intention by `S+1e-6`, separately retaining `W.sure`, time decay, and urgency. A candidate-list change can therefore alter both residual error and the strength of the same evidence, without changing either belief or its addressed random draw. Exact duplicate actions already count once in #143. New meaningfully different options should compete normally; numerical sampling density must not be mistaken for additional information or weaker judgement.

**Prior causal cases:** #141 replays 53122 and 53126 retained virtually/exactly the same raw pairwise margins, but scale grew 1.51×/1.54×. Old-scale arithmetic selected the former move. #142 replay 37 added two inferior clearances; all 24 common raw values remained exactly equal, `S=.000777→.000872` (+12.27%), same positive evidence weakened by about 11%; original versus new scale altered already existing choices in combination with the then-sequential draws. Neither all adverse replay outcomes nor football performance are explained by this mechanism.

**Scientific evidence and applicability:** [Louie, Khaw & Glimcher 2013](https://doi.org/10.1073/pnas.1217854110) found context-dependent valuations and choices in monkeys and humans; alternative value and count can matter, but economic reward normalization is not evidence that inferior discretized football samples should inflate the temperature. [Polanía, Woodford & Ruff 2019](https://doi.org/10.1038/s41593-018-0292-0) modelled preference variability, confidence and efficient coding based on experienced value distributions; their human tasks support an experienced reference as a **hypothesis**, not our numerical scales nor strict context invariance. [De Martino et al. 2013](https://doi.org/10.1038/nn.3279) studied 20 people choosing foods with known outcomes: value comparisons and confidence evolve with noisy evidence; confidence in choice is distinct from risk of its outcome. [Cisek et al. 2009](https://doi.org/10.1523/JNEUROSCI.1844-09.2009) manipulated changing evidence and decision time in human lab tasks, supporting urgency gating over pure integration in those conditions. [Musculus et al. 2021](https://doi.org/10.1123/jsep.2020-0166), controlled 360° soccer-video tasks with expert/nonexpert players, found expertise, opponent pressure and time affect quality; this supports context, not one exact noise law. Direct football evidence is limited to decision quality under constrained video situations. Distinguish perceived-state error, outcome risk, choice noise and intention persistence; no justification for equating them or applying a single universal temperature from other tasks.

**Read-only diagnostic:** snapshot of #143, six existing timing seeds 91001–91006 × 15s, no gameplay intervention. Logged already computed option values and context; copied `Moment`s before diagnostic-only worth calculations. Frame/thought/event byte hashes identical to uninstrumented runtime on all six starts. 4,229 looks (4,012 off-ball, 141 possession, 76 anticipated reception). First four starts describe reference; last two are a holdout for arithmetic, **not real football or sufficient calibration**, especially possession/reception. Holding each original value fixed, add eight different lower-valued numerical samples (worse than worst, distinct, so duplicate filter irrelevant): holdout median scale factors 1.397 movement (1,300), 1.499 possession (43), 1.439 reception (25 with nonzero scale). Median normalized evidence ratios .716/.667/.695; median pre-persistence top-two preference probability falls .034/.040/.032; 90th-percentile drops .089/.193/.090 respectively. No movement or match outcomes forced. This is a general representation fault, not specific to clearing. No extra full-match benchmarks.

| Existing choice purpose | Sample count | First-four median S (goals) | Last-two median S | Mean best-versus-next pre-persistence probability, old → using frozen first-four median on holdout |
|---|---:|---:|---:|---:|
| Movement | 4012 | .003687 | .003469 | .785→.787 (1,300) |
| Possession | 141 | .000410 | .000321 | .876→.858 (43) |
| Hypothetical reception | 76 | .003289 | .002833 | .857→.844 (25 nonzero) |

For frozen purpose-reference arithmetic, median absolute changes in top-two probability .018/.035/.009; 90th percentiles .092/.109/.122. Values from this small learning simulation are descriptors only; just three held-ball looks were strongly hurried (`hurry>=.5`), so no pressure calibration. Pooling possession and reception despite common `heat` changes mean .869→.818 and median absolute difference .077 on their holdout; distinct purposes already existing in `Draw` are materially different. These are probability calculations, not proof of actual decisions or match improvement.

**Alternatives rejected for now:** max-minus-min is more sensitive to low samples; best-minus-second makes top-two odds mathematically constant for any positive margin; regrouping by action family would add unvalidated representation choices and cannot solve #141. Direct half of existing `ORDINARY_ATTACK` (.0055) exceeds the observed median ratio to current scale by 1.52×/15.37×/1.72× for movement/possession/reception. Half of current absolute state worth ratio ~1.01×/10.95×/1.37× and half of gain+loss stakes ~2.63×/22.95×/2.90× respectively; consequences are not residual uncertainty. Multiplying by positional variance (m²) or by success/failure outcome variance (risk) would mix units/constructs without data. Do not introduce a new prediction model or repeat full forecasts simply for noise. Real context belongs in actual beliefs and values; if residual context effects need calibration, establish that separately rather than hiding them in array enumeration.

**Pressure falsifies a frozen per-purpose number as the immediate answer.** Reused the initial thought from all 40 already-defined #142 pressure controls on the unchanged #143 runtime (no clearance offered or added; no movement intervention). Eight starts per condition. Existing `hurry`, scale and pairwise probabilities (no persistence):

| Condition | Hurry | Existing median scale | First-four possession median used everywhere: pre-persistence best/next probability |
|---|---:|---:|---:|
| Central box trapped | .814 | .008853 | .746→~1.000 |
| Central box open | .002 | .000528 | .816→.872 |
| Edge trapped | .802 | .001824 | .978→~1.000 |
| Wide trapped | .802 | .001298 | .969→.99998 |
| Box with safe outlet | .801 | .007907 | .938→~1.000 |

A single possession reference of .000410 is 21.6× smaller than the central trapped spread; it would make this pair nearly deterministic at the existing skill rating. Pressure alone is inadequate too: nearly identical hurry in edge/wide/central situations but very different scale. This is evidence against blindly freezing the old median, not a claim that the old pressure scale is human-calibrated. A deliberately simple **context anchor diagnostic** (not code) used the existing continuous hurry to interpolate absolute current value and magnitude of keep/loss stakes: `anchor=(1-hurry)*abs(as_it_is)+hurry*(good[HERE]+harm[HERE])`. One dimensionless factor per previously existing purpose was estimated solely as median old S/anchor on the first four starts (possession .04313, reception .26985); no extra coefficients or target tuning. On ordinary two-start holdout mean pair probabilities .876→.849 possession and .857→.837 reception; 90th-percentile absolute changes .144 and .257. On central trap .746→.865 (rather than ~1), but central open .816→.954 and safe outlet .938→.988. A value/stakes blend therefore helps one failure but introduces or retains substantial alterations elsewhere. Pressure/stakes are not the same as epistemic uncertainty. **Do not implement this tentative blend or these numbers**; no evidence-based reason yet to choose it over alternatives. No additional formulations were tuned. Movement, perception and receiving need independent context coverage.

**Smallest necessary architectural correction, not yet approved/implemented:** replace the in-`choose` sorted sample statistic with a single *candidate-independent, context-sensitive value-scale reference in goals*, supplied to the same shared chooser. No changes to raw values, Gumbel, ability/heat, current evidence rule, `W.sure`, urgency, perception/forecast uncertainty, or exact action deduplication. Use the existing three chooser purposes (not new tactical modes) and context already estimated from the player's imperfect observations (actual pressure, situation value/forecast confidence, not number of computational targets). The simple fixed and stakes/pressure anchors above were rejected as immediate production changes. The evidence supports separating the source of the scale, **not an exact new scale equation or arbitrary constant**. Before approving a runtime experiment, use existing approved learning match/controlled states (pressure, first-time receiving, settled/loose and defensive situations; reserved data locked), identify whether one stable context reference can be derived from existing perceived quantities and measure uncertainty in goal-value units. When possible use real passer choice evidence, acknowledging the conditioned-on-passing and unknown ratings limitations; otherwise preserve validated judgement distributions rather than fitting match averages. Pre-register estimation and freeze it before testing. No new long-term memory system, separate pressure multiplier, extra forecasts or thresholds. If evidence does not justify a small reference, report that rather than choosing a scale to pass. Simple replacement of the scale input is the desired code footprint; no performance claim until measured.

**Validation before acceptance:** same physical scene with reordered/expanded numerical candidates, identical existing values and draws -> identical common-action felt noise and same evidence per raw margin; a truly better new alternative must be able to win, and a real opponent approaching, a disappearing pass or changed information may appropriately change raw beliefs. Keep weaker skill more error-prone, compare near and large margins, retain close choices then switch when evidence accumulates, verify pressure and first-time controls, #140 anticipation, #141 adverse replay arithmetic, #142 replay 37 diagnostic (do not resume clearance). Check changes to scanning/attention, support, passing, offside, recovery and protection; paired seeds, all existing regressions, full 110% cost gate before acceptance. Stop if reference destroys relevant context sensitivity; do not keep trying successive scale factors. An evidence-only counterfactual cannot prove human performance.

**Separate attention coupling to guard:** `with_it` scales the near-best targeted passes using `(worth-low)/(top-low+1e-6)` before raising to power six. In #142 replay 37 all eight existing targeted passes had identical raw values but their relative salience sum rose 1.4624→1.8416 (+25.9%) when the two inferior clearances lowered the floor (before multiplier `HANGS=3`). This is an arithmetic change in attention allocation, not yet a demonstrated adverse look or match outcome. It is not part of `choose`'s scale; preserve scanning code in the initial experiment, measure attention at same-state and in subsequent looks, and resolve a proven numerical fault independently before clearance resumes. Do not treat all real alternative-dependent attention as a fault.

### Context-reference calibration — bounded validation (31 December)

**User approved calibration/testing after the independent audit; no runtime replacement approved.** [Pre-registered protocol, disposable logging patch, scripts, frozen fit and validation logs](experiments/uncertainty-calibration/README.md). Code on `Mainn` `4d2e513` and #142 unchanged. Read the prior audit and brain/roadmap/body boundary; no reserved data or new full-match benchmarks. Reuse 16 short timing starts (15s; first 12 fit, last four validate), 16 chronologically spaced real-pass starts per each of the seven existing German full-pitch learning matches (first five fit, final two held within learning; one match only 15 eligible passes, duplicate sample removed), same 40 pressure starts (safe-outlet group held), and 32 previous first-time receiving controls (validation only, one has no target reception). Existing `replay.passes` inferred receiver from the observed ball path, `replay.placed` and causal velocities create actual first looks; equal ratings 75, not actual individual human ability. 14,084 usable recorded choices; 14,074 multi-choice, 10 zero old-spread states; 3,648 held multi-choice (3,643 positive old spread), zero invalid new anchors. Scratch instrumentation matched actual baseline frame/thought/event byte hash for seed 91007. Reconstruct old native liked/selected options with exact recorded keyed draws and existing doubt/urgency arithmetic: **0 mismatches** among 3,643 positive holdout rows. No runtime replacement or claimed full-match improvement.

**One frozen context reference, no after-test fitting:** separate the existing purposes (move, possession, hypothetical reception), not new tactical modes. Using the person's existing `Moment` context rather than generated choices, define two goal-valued ingredients `low=(1-hurry)*abs(forecast value)` and `high=hurry*(gain+loss stakes)` (movement averaged over already enabled imagined sides/horizons with existing probability weights). Fit `S=a*low+b*high` once using nonnegative coefficients minimizing mean absolute log ratio to historical S, with equal weighting per scene/group (one match start, real scene or repeated pressure context); no intercept, arbitrary floor, thresholds or extra pressure parameters. Motivation from previous one-factor context blend failure, not direct scientific calibration of residual noise. Preserve Gumbel, addressed draws, heat, skill, raw values, doubt/urgency. Frozen `(a,b)` movement (.47002955,.25137413; 9,921 fit looks), possession (.05531079,.11782136; 359), reception (.34008505,.05585956; 141). Comparator fixed purpose median from same calibration data. Coefficients measured, not tuned to held outcomes; **rejected below**.

| Held purpose | Positive S looks | Median scale new/old | Mean absolute log scale error contextual vs fixed | Raw best liked old→new | Final offline selected option changed |
|---|---:|---:|---:|---:|---:|
| Movement | 3,442 | 1.119 | .528 vs .441 | 2762→2621 | 300 |
| Possession | 120 | 1.643 | .777 vs .939 | 96→82 | 22 |
| Reception | 81 | .896 | .878 vs .677 | 71→64 | 8 |

**Invariance passes; football judgement preservation does not.** For all 3,643 positive holdout states, reverse list and add eight distinct worse computational options: unchanged contextual reference, identical common-option felt values and same evidence per raw margin. Different genuinely better options compete; weak/strong rating raw-best selection direction retained (movement 2142→2832, possession 60→95, reception 57→68 at 0→99). Movement current-choice kept despite a different liked option 569→643 of 2648, possession 8→18 of 59; the change is not merely stochastic rank. Total 330/3,643 final choices differ in same-state offline arithmetic (not changed actions in physical matches). Neither a large number of changes nor greater closeness to the old scale alone proves a regression, but there are specific failed guards:

- Held box safe outlet: improves scale mismatch versus fixed comparator, median pre-persistence best/next .938→.840. Previously observed pressure calibration cases central trapped .746→.670; open .816→.904; edge .978→.883; wide .969→.838. Real context response is possible; this proxy is not proven human uncertainty.
- Held incoming pressure, 15 starts across mirror conditions: estimated scale median rises 7.57×/7.09×, pre-persistence preference for the engine's raw best vs next .9958→.6725 and .9972→.6967; five choices change, raw best liked 14→9. In 16 unpressured receptions, old/new nearly certain best preference (no choice change). Direction under pressure could be human-like, but a sevenfold shift is uncalibrated and undermines already validated first-time judgement without evidence; don't tune until this passes. Existing `hurry` and goal stakes do not sufficiently explain residual uncertainty across purposes.
- Real passer check conditions on passing to an offered target; inferred receiver covered 65/78 fit and 25/32 held starts. No candidate-label changes. Held mean negative log likelihood 3.000→4.929 (lower better); both held learning matches worsen (3.267→4.173 and 2.754→5.626). 15/25 cases worsen, 10 improve. Median NLL actually improves .452→.254, and excluding two largest worsened cases leaves mean delta only +.0097; therefore **not a broad accuracy-collapse claim**. The two severe overconfident wrong-receiver cases are German sorted match 6 pass 225 (reference/old .100, NLL 4.278→38.272; raw target gap .002161 goals) and match 5 pass 52 (.358, 7.817→21.816; raw gap .004379 goals). A scale fitted to historical dispersion can confidently amplify existing raw value/ranking errors. Guard fails, not proof that inferred targets or old preferences are optimal. Conditional on real pass, incomplete pose and true intention, two learning match holdouts; no claim about calibrated professional-player confidence.

**Decision: reject this calibrated reference; no runtime experiment or tuning.** Even independently estimated coefficients in goal units removed enumeration dependence but failed to preserve evidence quality in pressure, receiving and actual receiver corroboration; fixed reference previously failed too. Don't learn more coefficients from the same flawed median as if it were the true cognitive target. The concrete gap is an independent measure of *valuation/prediction uncertainty* in goal units, not more option-score spread or outcome risk. Next meaningful research (only if approved): use existing tracking/replay to compare forecasted worth with observed next-state worth for the **same action and horizon** in the learning data, distinguish prediction residual from final stochastic execution, and test whether the existing forecast reliability (`trust`, positional uncertainty) can predict residual error. Treat observed realized value as model evidence, not subjective human confidence; do not re-create known intentions or fit tactical averages. Only a stable, inexpensive context scale backed by those checks should reach `choose`; whether noise/persistence should share one scale must also be checked, not assumed. No clearance work, no production edit, no full CPU gate warranted for a rejected offline hypothesis. #143 remains accepted and merged; median/attention coupling remains open. Stop for user decision.

### Forecast reliability and missing velocity uncertainty (31 December)

**Approved read-only follow-up after rejected context-reference calibration.** [Protocol, disposable probe, reproducible scripts and logs](experiments/forecast-reliability/README.md). Baseline merged #143 `4d2e513`; architecture, prior movement tests #126–129, existing `moment`, `Moment::worth`, `trust`, `Seen::doubt_after/drift`, `place_everyone`, `choose`, first-time `as_it_comes`, map 6/7/8 and physical boundary reviewed. No detailed physics, clearing, runtime or uncertainty-scale changes. Seven full-pitch German learning matches only, no reserved matches. Match 1 had no usable steady middle-third starts, so steady analysis spans six matches; passes all seven. Multiple players/horizons/views share the same tracking, not independent samples.

**Measurement:** exactly reuse `movement_replay._samples` steady held-carrier starts and 0.9/1.6s horizons; initial velocities from causal history, artificially extrapolated next row, perfect observation first thought. Record the actual native `Moment` before trying candidate movement, choosing same actual continuing holder and recorded time. Compare to observed geometry at identical timestamp using the same evaluator, `Taste`, uncertainty, time, stays/safe and holder convention. In both predictions/observations condition focal observer to the actual tracked endpoint so different intended actions cannot masquerade as forecast error. Additional conditional ball/holder endpoint test isolates geometry of other players. This is a goal-unit *model-consistency forecast error*, not actual goals or proof the value function itself is correct. Native scene re-evaluation reconstructed all reported values exactly. Reuse existing `replay.passes` filters and inferred receiver labels, 12 systematic starts/half/side; centred velocities used only for observed action label, causal velocities for what brain sees. Compare only considered native pass alternatives with same inferred receiver and loft, closest observed launch direction (not best forecast error); no private target input. For value score use successfully controlled actual receiver at predicted horizon only, explicitly report coverage. Conditional on launched pass for pass probability, do not include pre-launch survival while turning. No counterfactual outcomes invented.

| Held carrier, fresh look | 0.9 s | 1.6 s |
|---|---:|---:|
| Forecast views (paired 562 starts, 281 physical scenes with two perspectives) | 562 | 562 |
| Near other-player samples | 4,114 | 4,114 |
| Observed/model radial position RMS (m) | .931/.971 | 2.187/1.976 |
| Empirical coverage of model nominal 68% / 95% Gaussian radii | .764/.941 | .671/.897 |
| Empirical 95% radius vs model median radius (m) | 1.742/1.680 | 4.128/3.421 |
| Conditional goal-value MAE / RMS | .001540/.002449 | .001778/.002686 |
| Conditional goal-value p90 absolute error | .003877 | .003999 |
| Other-player-only goal-value MAE | .001600 | .001892 |

**Value uncertainty is not independent per candidate.** Paired errors across .9 and 1.6s observed same trajectory correlate .697 conditional on own endpoint; error of the change in worth has MAE .001362 goals (vs single forecasts .001540/.001778). Across the 281 mirrored attacking/defending forecasts at each horizon, error correlation .903; difference-of-error MAE .000528/.000667 goals, smaller than absolute error. Those observers have different viewpoints/tastes and the temporal contrast is not a counterfactual action pair; these are analogues of shared environmental error, **not calibrated Gumbel or human choice noise**. An absolute forecast error cannot be applied independently to every candidate; one real outcome cannot reveal all alternative action errors. Do not equate value-model residual with subjective player uncertainty or multiply raw choice noise by it.

**Pass forecast:** 2,740 eligible observed passes, 303 sampled, 214 represented in shortlist; 89 not represented (team completion .742). Inferred target and loft/direction conditional on observed launch; offered sample mean chance .923, team next control .953, actual inferred target control .827. Brier .0396 for team (prevalence-only .0445), .1256 for specific target (prevalence .1430); 199 ground passes, mean chance .947, team .985, target .869 and target Brier .1164 vs .1136 prevalence; air only 15. Selection and inferred intent limit this diagnostic; not calibrated human certainty. 173 completed ground matches with actual inferred receiver: mean time error -.058s, absolute median .199s, p90 .535s; predicted endpoint vs observed reception median 2.030m, p90 5.150m. 83 same-receiver control matches at the exact predicted horizon with complete geometry: conditional value MAE .001786 goals, RMS .002754, other-only MAE .001934. Raw .001774, existing `trust` blend .002164, using present value alone .003274. Blend improves 36/83, worsens 47/83 in this selected-success subset. Prior `trust` calibrated on larger held-out sample of real successful passes (docs/source) and outcome timing differs: this check is insufficient to remove it. Conditional error is not uncertainty of all failed/passed alternatives. No parameter tuning warranted.

**Normal-sight targeted diagnosis:** same pre-existing steady starts, deterministic one-in-four sample; 142 requested, 71 lack required extended stable possession/history, 28 usable in each normal/perfect replay. 27 starts matched across six learning matches, 193 near-other-player samples per horizon; final two learning matches 12 starts /82 players. Warm real track for .8s, only one model observer moves, all others and ball prescribed; causal extra frame after anchor, first forecast thought .85–.96s. Real positions at same timestamp; observer movement conditioned as above. Human gaze/response not known and open-loop others cannot react to observer, so this is a practice-brain perception diagnostic. Normal *present* position RMS observed/model .743/.768m and velocity RMS 1.392/1.494m/s; current state uncertainty broadly reasonable. Yet future .9/1.6s RMS 2.187/3.592m against predicted 1.230/2.116m. Goal-value MAE .002531/.002772 goals (perfect warm .002070/.002721). Undercoverage therefore does not arise simply from current positional variance being too small. On the same starts perfect warm positional RMS 1.127/2.429m vs predicted .979/1.980m. Normal 95% coverage only .632/.658.

**Specific architectural omission:** `Seen` already maintains position variance, velocity variance and position/velocity covariance (`doubt`, `doubt_v`, `both`); `drift`, `doubt_after` propagate them when observing. `place_everyone` passes only position doubt into `Now`. `moment` advances the position by `n.vx*carries(t)` but sets `Scene.unsure=n.doubt+strays_by(t)`. The already estimated velocity uncertainty and covariance are lost at the forecast boundary. `strays_by` is the empirically measured conditional future-movement blur, not a second velocity estimate. Covariance propagation is standard uncertainty arithmetic ([Kalman 1960](https://doi.org/10.1115/1.3662552)); sensory uncertainty matters to human learning ([Körding & Wolpert 2004](https://doi.org/10.1038/nature02169), sensorimotor experiment, not football confidence calibration). For `c=carries(t)` the missing term is `2*c*Cov(position,velocity)+c*c*Var(velocity)`; derive from existing `drift` at look time. For own-team position prior, adjust covariance by existing position-doubt shrink ratio (no new parameter; the current prior adjusts position, not velocity). Retain `strays_by`; no extra future process noise. **Exact one offline propagation diagnostic** without changing position predictions, decisions, or values:

| Matched condition | Horizon | Actual position RMS | Existing predicted RMS | Propagated predicted RMS | Nominal 68% coverage old→new | Nominal 95% coverage old→new |
|---|---:|---:|---:|---:|---:|---:|
| Normal | .9 | 2.187 | 1.230 | 2.088 | .311→.674 | .632→.948 |
| Normal | 1.6 | 3.592 | 2.116 | 3.263 | .301→.627 | .658→.927 |
| Perfect | .9 | 1.127 | .979 | 1.307 | .642→.824 | .896→.974 |
| Perfect | 1.6 | 2.429 | 1.980 | 2.399 | .565→.710 | .870→.943 |

Normal on final two learning matches 95% .671→.963 and .659→.915. Perfect .9s becomes conservative, so guard well-seen situations; its velocity variance already predicts .948m/s radial RMS vs .502 observed. No new parameter or fitted coefficient, no nonpositive diagnostic variances. Gaussian radii used as model diagnostics (`is_there` uses isotropic radial-Gaussian formula), not claim real error is Gaussian. Small, paired open-loop subset; need runtime tests before acceptance. No claim independent observation count. This identifies a genuine missing propagation **in forecast uncertainty**, not yet how to map goal-unit relative valuation error to decision Gumbel scale; the median issue remains open and #142 stays paused.

**Recommended smallest bounded runtime experiment, awaiting approval:** reuse `Seen` covariance at present-look time in `Now`, keep existing position/velocity estimates and current `doubt`/prior exactly; for teammates apply existing shrink to cross covariance, neutral own-body and missing-player covariance. Add only the algebraic velocity/cross contribution to `moment`'s existing variance; leave empirical blur, Gumbel, decision skill, urgency, median, `trust`, world and body untouched. Audit `as_it_comes` (`Now there` rebased to a future snapshot): advance covariance under the existing damped motion (`Cov_t=(Cov+c*Var_v)*fade`, `Var_v_t=Var_v*fade²`) so original velocity uncertainty is not counted twice, and keep intended receiver's known self variance zero. `robbed_here` copies `Now`, own covariance remains zero; `Moment::move` resets the intentionally moved player's scene positional uncertainty as before; `other_side` reorders variance as before. No new forecasts, process-noise bonus, modes or arbitrary constants; actual runtime cost unmeasured. Validate same warm/clear-sight cases (including 35–95 or existing skill comparisons, no real ratings inferred), PSD/nonnegative covariance including rebasing; check same position/velocity forecasts, changes in believable pass chance/relative values, held receiver and anticipation controls, pressure/opponent cover, offside, recovery and scanning, all practice regressions and full cumulative 110% gate. Revert if worse or perfect-sight variance becomes materially overconfident/conservative; no parameter tuning. Only after separately validating forecast uncertainty should we revisit **relative goal-value error** across alternative actions under shared observations; direct per-option independent absolute residual is unjustified by measured .90 correlated error. Do not prematurely replace chooser median or resume clearance.
