# Steps 2 To 4

Historical evidence migrated from [PLAYER_INTELLIGENCE_ORDER.md](../../PLAYER_INTELLIGENCE_ORDER.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PLAYER_INTELLIGENCE_ORDER.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

## Step 2: approved and merged (#84)

**The balls in the air were not the fault. Judging risk was.** So the smallest part of 8.1 was brought forward, with the user's yes. Long passes were never aimed at; their share fell by itself, .50 to .20 (real .13).

| | Real | Step 1 | Step 2 before 8.1 | **Step 2 now** |
|---|---|---|---|---|
| Distance from real | | .304 | .419 | **.340** |
| Passes come off | .78 | .71 | .60 | .71 |
| Got it behind the defence | 15.9 | 10.2 | | 14.0 |
| Out of play | 45 | 64 | | 50 |
| Offside | 1.7 | .7 | | 4.8 |
| Goals | 2.1 | 7.6 | 8.2 | **13.6, worse** |
| Beaten | 13 | 28 | 48 | **49, worse** |
| Tackles won | 26 | 26 | | **38, worse** |
| Defenders goal side, ball 20-45 m out | 5.5 | 4.4 | 4.1 | **3.8, worse** |
| Ball comes on with a man in front within 5 m, km/h | 1.3 | 4.6 | | **9.2, worse** |

So he attacks more like a real player and **defends worse than after step 1**. The distance misses its limit (.33) by .01, about as much as one batch differs from the next.

**What changed in how he thinks.** Each was a fault found on real matches, then mended:

| Piece | Before | Now |
|---|---|---|
| 8.1 | Any small error of his own could lose the ball | Only if somebody is there to take it |
| 8.1 | A scene 3 s ahead was as sure as one now | The further ahead, the less sure, as measured |
| 8.1 | Where he can't tell, he feared the worst | He goes by what is usual |
| 8.1 | He saw somebody dive in at every man on the ball | Most men hold off |
| 8.1 | A defender forgot what going in costs him | Both choices carry their costs |
| 7.2 | Defenders stood still as the ball came at them | They drop off |
| 7.3 | Half a second short of a ball counted as never getting it | He asks how late the other man would be **there** |
| 7.3 | He thought he had a whole step to get a foot in | He knows about when the next touch comes |
| 8.5 | Leaving his place for a ball that was his cost him, so nobody went (.07 of ground passes) | Free if he gets it himself (.03, real .01) |
| 10.1 | Anticipation also made him react faster | Reaction is the same for all; anticipation is seeing it coming |

**Tried and dropped:** a ball that drops short counted from both sides (no better); everyone under a high ball sharing it (real matches say no); fearing each opponent's doubt separately (looked hurried .39 of the time, real .24).

**Handed to step 4 (defending: 8.4 with 3.1), by the user on 28 December.** Not a blocker for step 3:

| What | Real | Step 1 | Step 2 |
|---|---|---|---|
| Defenders goal side, ball 20-45 m out | 5.5 | 4.4 | 3.8 |
| Somebody in front of him within 5 m, ball 15-35 m out | .57 | .25 | .33, better |
| Ball comes on with a man in front, km/h | 1.3 | 4.6 | 9.2 |
| Nearest defender to the ball, m | 5.7 | 7.4 | 8.1 |
| Beaten / tackles won | 13 / 26 | 28 / 26 | 49 / 38 |
| How sure he is of a tackle, beside winning it | | .62 / .32 | .46 / .33 |
| Three nearest close in within 2 s of losing it, m | 3.3 to 4.4 | | 1.7 |

All six defending checks fail.

**Still open, by piece.**

| What | Numbers | Belongs to |
|---|---|---|
| Defending is worse | the table above; all six defending checks fail | 8.4 with 3.1 (steps 4 and 5) |
| He goes in for tackles too surely | says .46, wins .33 | 8.4 |
| His very best long balls promise too much | 1.9 times what comes of them, limit 1.5 | Looked into in step 3: he judges them right in real matches; our pitch lets fewer come off. Layer 9 |
| Ranking two passes | .14 of the difference he pictures turns up | 8.1, step 3 |
| Where mates run without the ball | 2.5 m out at 2.4 s before this step (not measured again), simple sums reach 2.1 | 7.2 |
| Reading a pass or feint early | only a first version, in the eyes | 7.4 |

## Step 3: choosing for himself

Pieces 8.1, 8.2, 8.3 and 8.6. Checks C1 to C12 in `BENCHMARKS.md` (case-specific check index). Judged first by choosing, as the user asked.

**In the shoes of a real passer** (three matches kept aside): his first pick is the mate the real man chose .40 of the time, in his first three .75. Step 2: .19 and .60. Always taking the nearest: .25 and .65. On nine matches kept unseen until the end: .40 and .75 again. High balls were his favourite in .47 of those spots, now .30 (real .11).

**What changed in how he thinks.** Each was a fault found on real matches:

| Piece | Before | Now |
|---|---|---|
| 8.2 | He could play a ball backwards while running forwards | He has a body, and knows he must get round first |
| 8.1 | Losing the ball looked four times as dear as it is | He pictures the moment after he loses it, seen by whoever wins it |
| 8.1 | He believed a picture 3 s ahead as much as what he sees now | He leans on it only as far as such pictures deserve |
| 8.2 | He weighed about thirty passes | He thinks through the eight that look best |
| 8.3 | Stand still, jog or sprint | Walk, jog, run, sprint |
| 8.3, 8.6 | Stopping and starting cost nothing, so he ran, stopped and turned | It costs what it costs a body. With no hurry he glides there |

**Among 21 real men and the real ball** he now runs 9.0 km/h (real 9.0, before 11.5) and keeps going the same way .92 of the time (real .92, before .79).

**Tried and dropped:** making him stick to his choice longer (that wasn't why he dithered); dearer running (.00015 a metre): it fitted single moments better, but nobody covered for a caught centre-back any more.

**Whole teams, for information** (120 runs each, same seeds):

| | Real | Step 2 | **Step 3** |
|---|---|---|---|
| Distance from real | | .340 | **.408, worse** |
| Goals | 2.1 | 13.6 | 6.0 |
| Shots | 20 | 42 | 28 |
| Passes come off | .78 | .71 | .81 |
| Beaten / tackles won | 13 / 26 | 49 / 38 | 29 / 15 |
| Defenders goal side, ball 20-45 m out | 5.5 | 3.8 | 4.5 |
| Nearest defender to the ball, m | 5.7 | 8.1 | **10.3, worse** |
| Seconds on the ball | 1.62 | 1.83 | **3.02, worse** |
| km for 90 minutes of play | 13.4 | 14.8 | **9.5, worse** |
| Changes of side an hour | 268 | 261 | **124, worse** |
| Got it behind the defence | 15.9 | 14.0 | **8.3, worse** |

**Why it got slower, as far as we know: nobody closes the man on the ball down.** Among real men he runs as they do; among ours he has time, so he takes it. When the nearest man was made to press, only as a test, the ball was held 2.1 s and not 2.6, goals fell from 5.4 to 2.7 a match and everybody ran a little more (10.2 to 10.7 km, real 13.4; 32 short matches). So pressing explains part of it, not all.

**The 19 small scenes:** 7 in the real range, 1 near, 11 outside (step 2: 5, 7, 7). Covering for a caught centre-back works: 1.7 m (it was about 4 after step 2; at least 1 is asked).

**Handed on:**

| What | Numbers | To |
|---|---|---|
| Nobody closes the ball down, so the game is slow | nearest man 10.3 m off, real 5.7; won back in 5 s .18, real .40 to .52 | 8.4 with 3.1, **step 4** |
| Hardly ever over halfway from the back | .04 in 10 s, real .24 to .45 (.07 before the last change) | 2.3, 3.5. Look again after step 4 |
| Balls over the top come off too seldom on our pitch | .25 to .31, real .46 | Layer 9 |
| ~~He is slow to play it when running the wrong way~~ | 1.2 s, and real men 1.2 s timed the same way: the limit was wrong (`BENCHMARKS.md` (case-specific check index)) | Settled |
| Still too many high balls first | .30 of his first picks in real spots, real .11. On our pitch he plays .09 of his passes high, real .13 | 8.2, after step 4 |
| Walks too much, jogs too little | .55 under 7 km/h, real .44 | 8.3, step 8 |
| Decisions weak; positioning and off the ball do nothing | above | 10.1, step 8 |

## Step 4: defending in twos to fours

Piece 8.4 with 3.1. Checks D1 to D13 in `BENCHMARKS.md` (case-specific check index). Judged first by defending against real attackers.

**What makes him go, cover or hold.** Nothing tells him to press. He was wrong about what happens next, and that was mended:

| Piece | Before | Now | Why |
|---|---|---|---|
| 8.4 | He judged a run by how things stand 2.4 s on | 1.6 s | By then the ball had mostly gone, so closing down never paid. This is the main cause: by itself it brought the nearest man in whole matches from 10.4 to 6.2 m |
| 7.2 | The man on the ball just carries on | With nobody in front he comes on: 3 m further in 2.4 s | 6,154 real moments, held in the three matches kept aside |
| 9.2 | Standing in front of him counted as holding him up | Only if he can still be in front .6 s later | Tells twice as well how far the ball really comes on |
| 8.4 | | Leaving his place and running both cost more | With the shorter look he ran too much: 13.7 km/h among real men, real 10.9 |
| 10.1 | Tackling hardly mattered: 90 won .41 of his, 40 won .37 | .47 and .28 originally; .41 and .36 on recheck | Post-commitment execution delay no longer makes the foot faster than its minimum travel time |

**Tackle timing is provisional execution, not an outcome bonus.** The practice pitch still checks actual reach, the carrier's body blocking the path, and whose foot reaches the ball first. The same half-normal delay is scaled by the existing tackling rating. At equal distance the mean preparation delay is 133 ms at 40, 99 ms at 75, and 85 ms at 90; the nominal ordinary player stays at .10 s. There is no measured basis for the precise .044 s floor or spread, and this does not model a player choosing to tackle too early. The full body's contact, not this proxy, must determine the tackle when the brain is integrated.

The rerun of 160 short games did not reproduce the original rating-gap pass (105 attempts at 40, 86 at 90; D13 delta .05 against .10 required). The corrected D12 pairing gives .18 predicted vs .16 won on 49/191, not evidence about all tackles. A matched close-down scene yielded no tackles at either rating. **User decision (28 December):** accept this Step 4 gap as provisional, not a validation pass. Keep the original .10 target open for Step 8 (rating calibration) and full-body tackling integration, where actual contacts and timing determine the outcome. Do not increase the attribute's influence or impose a result to satisfy the benchmark. No Step 5 work is authorised by this decision.

The shorter lookahead is shared by attacking support runs as well as defending, so it is not a pressing-only change. The attacking effect has not been isolated. Do not split it or tune it from the whole-match imbalance alone.

**The price of running takes back most of the first change in whole matches** (10.1 m again). Against real attackers it does not (5.7 m, real 5.4). So the same men defend about right against real attackers and stand off against ours. The likely reason is that ours move too little with the ball; that is not proven.

**Research, checked after the first two were found:**

| What it says | For or against |
|---|---|
| A player controls the ball 1.2 ± 1.0 s at a time, 60 Bundesliga matches ([Link & Hoernig 2017](https://doi.org/10.1371/journal.pone.0179953), read in full) | For looking 1 to 2 s ahead. It doesn't say how far ahead defenders look |
| Pressure is higher in defending that wins the ball, most of all near it and at the end ([153 Bundesliga matches, 2022](https://doi.org/10.1080/24733938.2022.2158213)) | For closing down |
| A **first defender further from the ball** conceded less by passing, and being off the line to his goal conceded more ([94 Portuguese matches, 2025](https://doi.org/10.1177/17479541251353215)) | **Against** simply getting nearer; for goal side, which still fails here |
| Pressing at once after losing it gave up more ground, but not clearly more shots ([380 Premier League matches, 2025](https://doi.org/10.1080/24748668.2025.2473799)) | A warning about pressing too eagerly |
| The five nearest being close together matters, the whole side hardly ([153 matches, 2023](https://doi.org/10.1177/17479541231172695)) | For cover near the ball |
| Distance and speed between the two decided dribbles in futsal but not in football ([2025](https://doi.org/10.17979/sportis.2025.11.2.11517), only 27 football dribbles, under-17s) | Doesn't confirm being run past. Too small to settle it; our seven matches show it |

All but the first were read as abstracts only.

**Tried and dropped:** the man who can be in front first has that as his place; the ball-man held up counted as further from goal; a man chasing from behind hurrying him less; picturing the mate who goes; a dearer sprint; judging pressure by how he moves beside the man on the ball (truer in real matches, but no better in defending, and whole teams got worse). None kept him goal side.

**Handed on:**

| What | Numbers | To |
|---|---|---|
| **Doesn't stay goal side** | nearest man .62 to .66, real .78; somebody in front .23 to .26, real .36 to .39. He chases a ball that has gone past him, where a real man drops off | 3.1 and 3.4, step 5 |
| ~~Attackers near our goal are freer~~ | nearest man 6.1 m, real 5.0; it was 5.8. **5.0 with marking, below** | 3.2 |
| ~~In our own matches nobody closes down~~ | 10.1 m, real 5.7. **7.0 m with short options, below** | Attackers without the ball: 3.5, 8.3 |
| Runs too much and in bursts | up to 15% faster than the real man; over 20 km/h .27 of the time, real .11 | Tiredness, step 8 |
| Tackles come off too seldom | 13 won, 15 beaten; real 26 and 13 | 9.2, with the game's own contact |
| The back line, staying back; the teamwork rating | the first two are checked below; the rating is not worked on yet | 3.4, 3.7, 10.1 |
| Passing a runner on | not worked on | 3.3, step 6 |

## Step 4, continued: short options for the man on the ball (3.5)

Checks O1 to O10 in `BENCHMARKS.md` (case-specific check index): all pass. **Nothing tells a mate to come short.** Mates stood still because the man on the ball turned back, and because they thought moving was useless. Each wrong belief was found by asking him about real moments:

| Piece | He believed | Real, and now | Evidence |
|---|---|---|---|
| 8.2 | He is robbed on .097 of his runs | .034; now .044. Only somebody already near him can rob him | about 11,400 runs of 4 and 9 m; three matches kept aside |
| 8.1 | Being robbed costs him three times too much, because he pictured himself running on | The robbed man is still there, 1.5 m from the ball | 251 tackles |
| 8.1 | The ball is worth the same anywhere in his own half | A third less for each 43 m further from goal | how often attacks reach the box; kept aside, log loss .496, was .507 |
| 8.2 | Waiting is worth what he could do next, on top | It is judged like any other choice | 1,619 waits |
| 8.1 | What he pictures is worth a tenth less each second | Hardly less at all | 3,572 moments, 1 to 4 s on |
| 8.3 | His marker comes along the whole way, so moving gains nothing | A third of the way at most, less from further off | 35,000 moments |
| 4.1, 8.3 | With the ball, his place depends on where his mates are, so all were late together | It depends on the ball | real men over 4 s |

**Our own matches** (64 of 2 minutes, new seeds):

| | Real | Merged step 4 | **Now** |
|---|---|---|---|
| Mates within 20 m, km/h | 9.8 | 6.2 | **9.4** |
| Nearest opponent to the ball, m | 5.7 | 9.9 | **7.0** |
| Seconds on the ball | 1.6 | 3.0 | **2.0** |
| Runs with it when nobody is within 8 m, m forward (real starts) | 3.5 | −1.9 | **.3** |
| Over halfway in 10 s from the back, left alone | .24 to .45 | .06 | **.25** |
| Changes of side an hour | 268 | 117 | **200** |
| km for 90 minutes | 13.4 | 10.1 | **13.6** |
| Defenders goal side, ball 20-45 m out | 5.5 | 4.4 | **3.9, worse** |
| Opponents behind the ball in the last third | 3.9 to 4.4 | 3.3 | **2.6, worse** |
| The seven furthest off run back in 4 s, m | −.8 to 1.1 | 2.6 | **3.4, worse** |

The game goes forward now, so attacks arrive before enough men are back. That is what the rest of this step is for. **The attacking is not to be weakened to hide unfinished defending** (user, 28 December). These numbers leave out a ball that lies still, which hid a fault: see marking, below.

**Handed on:**

| What | Numbers | To |
|---|---|---|
| Too few men back | the last three rows above | 3.7, 3.4, this step |
| Still doesn't stay goal side | against real attackers the nearest man is goal side .60, real .78; somebody in front within 5 m .24, real .36 | 3.2, 3.4, this step |
| Still doesn't run into open ground from the back | own third −.2 m, real 2.4; his passes from there go −.1 m forward, real 3.0 | 8.2 and 2.3, step 5 |
| Loses it back late | .20 won back in 5 s in their half, real .40 to .52 | 2.7, step 5 |
| Not wide with the ball | 42 m, real 46 | 2.1, step 5 |
| The third nearest mate is free less often | .20, real .28 | 3.6 |
| Mates sprint too much and jog too little | over 20 km/h .21 of the time, real .05 (before the last change of price) | Tiredness, step 8 |

## Step 4, continued: marking (3.2)

Checks M1 to M9 in `BENCHMARKS.md` (case-specific check index): all pass but M8, our own matches. **Nobody is given a man, and nothing tells him to mark.** One belief was wrong: he looked after places on the pitch, whether or not anybody was there to use them.

| Asked of seven real matches | Answer |
|---|---|
| What moves a man away from the ball, over 3 s? | The attacker nearest to him: he goes .44 of the way that man goes, and .15 of the way to where the ball puts him. The ball alone is 2.7 m out, with that man 2.2 (three matches kept aside) |
| If a mate is nearer to the attacker? | .25: one goes, the others mostly leave it |
| Closer to goal? | He also closes the gap, .2 of it in 3 s. Beyond 45 m he doesn't |
| An attacker further from goal than the ball? | Minded less, .28 to .35 |

So in his head their men now have to be looked after as places are: by whoever is nearest, the more so the more dangerous he stands, hardly at all if the ball must go back to reach him. One goes and the others leave him because the nearest man is all that counts, the same thought that already filled gaps. The **marking** rating says how much it matters to him.

| | Real | Before | **Now** (kept aside) |
|---|---|---|---|
| Nearest man to an attacker 0-25, 25-50, 50-80 m out, m | 2.7; 4.8; 6.5 | 4.5; 5.9; 8.3 | **2.9; 4.7; 6.7** |
| Two of us within 4 m of the same attacker | .06 | | **.06** |
| Attackers in the last 40 m, nearest man, m | 5.0 | 6.2 | **5.0** |
| One of ours among 21 real men, minding a man: median m; km/h | 4.2; 8.7 | 6.2; 10.3 | **5.3; 8.9** |

**A fault from short options, mended here (8.2).** Men sometimes stood on the ball while everybody waited: 30 times in 90 minutes for over 8 s, up to 100 s, about 1,100 s in all. It was merged in #90 because the measures leave out a ball that lies still; watching the play showed it. He thought keeping it was worth what such moments usually lead to, though nothing was coming: every mate was marked and nobody moved. Now that hope fades the longer he has had the ball, and standing still is judged so from the start (1,619 real waits led to a third less than he hoped). Over 4 s: .9 times in 90 minutes, real 2.7. Who he would pass to in a real passer's shoes is as before (.355 first, .724 in three; step 4 .342, .714, all counted the same way). Making him give it up as soon as nothing improves was dropped: he kept it .75 s with nobody near, real 2.1, now 1.5.

**Tried and dropped:** cheaper running or a cheaper place (he strays more and marks no better); seeing everything (no better, so not eyesight); men counting the same wherever they stand (too tight far from goal: 4.6 m, real 6.6, and fewer goal side).

**Handed on:**

| What | Numbers | To |
|---|---|---|
| **Too few men goal side in our own matches** | 3.5, real 5.5. Against real attackers 6.5, real 6.8 | 3.4, 3.7, next |
| The nearest man to the ball isn't goal side, nobody in front of it | .62, real .78; .24, real .36 | 3.4, 3.7, then 8.4 again |
| Our attackers don't shake off a marker | mates he could play it to 1.28, real 1.5; 2.1 s on the ball, real 1.6 | 3.6, 7.4. Not by marking more loosely: against real attackers it is right |

## Step 4, continued: the back line and staying back (3.4, 3.7)

Checks L1 to L6 in `BENCHMARKS.md` (case-specific check index): L1, L2 and L4 pass, L3, L5 (by .3 m at one of five times) and L6 fail. **The brain was not changed.** Both behaviours are already there without being told: the line drops 2.9 m in a second when the ball comes (real 3.2), steps up when it goes away, and as many men stay with their two highest attackers as in real sides (3.8 to 4.2, real 3.7 to 3.8).

**Why too few men are goal side in our own matches (3.5, real 5.5).** Not because defenders stand wrong:

| Asked | Real | Ours |
|---|---|---|
| Middle of the side 1.5 to 3.5 s after the ball comes within 48 m, m from goal | 39.9 | 40.0 |
| Where the ball is by then, m out | 34.2 | 30.5 |
| How far the ball gets in 3 s when an attack is 30 to 45 m out, m | 5.8 | 11.3 |
| The ball 3 s after winning it 15 to 45 m from our goal, m further up | 6.3 | **-.7** |
| Men behind the ball when it is lost there | 6.0 | **2.7** |
| Of all the time they attack 20 to 45 m out, won within 45 m of our goal | .43 | .57 |

**The man on the ball goes back with it from deep while his side goes forward, and loses it with seven men in front of it.** That is the old limitation "doesn't run into open ground from the back" (8.2, 2.3), and it is what the numbers point to; it is proven only when that is mended and more men are back. The other suspect is his long ball to a marked striker: .40 a minute, real .26, and it comes off .47 of the time, real .33 (only 40 of ours).

**Tried and dropped** (none are in the code), against real attackers, where the nearest man to the ball is goal side .64, real .79:

| Tried | What came of it |
|---|---|
| The man on the ball has to be looked after like the others | .64 |
| He can think of facing the man a pass is going to while it is on its way | .62 to .64 |
| Leaving his place costs less, or nothing if he will soon be holding him up | .63 to .65, and the side comes apart |
| No place behind his mates' line is worth guarding (they would be offside) | the hanging man goes (.09), but the line stands 2 m too high and own matches get worse (2.9 men goal side) |
| **Only to find out:** the nearest man in front made to go and face him | somebody in front .36, real .39, but still .63 goal side and 3.4 men back. So pressing isn't what is missing |

**A wrong belief found, not mended:** more than 35 m from goal he thinks beating a man hardly helps (4% for the first). Real attacks from there reach the box .16 to .28 of the time with all ten in the way and .33 to .39 with one beaten; a fifth more for each man fits best, also in the three matches kept aside (log loss .486, was .495 by distance alone). By itself it makes our matches faster still, so it belongs with the forward play from deep, not here.

His judgement of holding a man up is right: over 5,900 real moments no other setting tells better how far the ball comes on.
