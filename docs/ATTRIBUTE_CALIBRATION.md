# Attribute calibration

Rating scales and their supporting scientific evidence. Use the specific attribute scale rather than the general fallback whenever one exists. [Testing rules](TESTING_STANDARD.md) govern how the scales are applied; [benchmarks](BENCHMARKS.md) hold test configurations and measurements. Numbered sources below are also referenced in the [research archive](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/README.md).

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
