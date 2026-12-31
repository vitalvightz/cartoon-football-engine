# Transitions, recovery and pressure

Historical and case-specific evidence migrated from the testing standard. Dates, pre-registered criteria, results, uncertainties and rejected variants are retained; they are not current status unless the [roadmap](../../MASTER_ROADMAP.md) says so. For numbered scientific sources and rated anchors see [attribute calibration](../../ATTRIBUTE_CALIBRATION.md#sources); for B1–B8, P1–P6 and current measurements see [benchmarks](../../BENCHMARKS.md); for permanent rules see [testing standard](../../TESTING_STANDARD.md).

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
