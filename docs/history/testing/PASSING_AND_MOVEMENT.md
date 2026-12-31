# Passing, scanning and movement judgement

Historical and case-specific evidence migrated from the testing standard. Dates, pre-registered criteria, results, uncertainties and rejected variants are retained; they are not current status unless the [roadmap](../../MASTER_ROADMAP.md) says so. For numbered scientific sources and rated anchors see [attribute calibration](../../ATTRIBUTE_CALIBRATION.md#sources); for B1–B8, P1–P6 and current measurements see [benchmarks](../../BENCHMARKS.md); for permanent rules see [testing standard](../../TESTING_STANDARD.md).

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
