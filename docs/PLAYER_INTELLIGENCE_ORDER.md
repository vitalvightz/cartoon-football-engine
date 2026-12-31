# In what order do we build the brain?

**Agreed by the user on 28 December 2026.** How far we are is in the [roadmap](MASTER_ROADMAP.md), "In hand". Numbers are the pieces in `PLAYER_INTELLIGENCE_MAP.md`: the 12 layers and all 67 pieces stay as they are; only the order of work is new.

The user's conditions:
- What real people can do comes before what the game does today. Differences are written down in `PRACTICE_VS_ENGINE.md`, so the two can be brought together later.
- Seeing and memory (6.1 to 6.3) are **provisionally** good enough, never finished.
- Ratings are checked with the ability they belong to.
- Cost is added up over all steps, not only step by step: "What it costs so far", below.
- The 56 tests that already fail are kept apart: `KNOWN_TEST_FAILURES.md`.
- Every step is tested on one player, in small scenes and with whole teams. Reuse tests and code first.
- **Each step is judged first by what it is meant to build** (user, 28 December). Whole-team numbers inform the work; they don't dictate it early. What another step owns is written down there and doesn't block.
- **The order can change again** when a test shows that one piece needs another.

## The short answer

Stop finishing one layer at a time. Go from **what one player can do**, to **what he expects**, to **what he chooses**, to **two to four men**, to **the whole team**. Then positions, set pieces and personality.
Layer 2 is not thrown away. It becomes the test we run after every step, and we come back to finish it at step 5.

| Step | What | Pieces | Ratings checked with it |
|---|---|---|---|
| **1** | **Test tools and legs** | 9.1, 11.1 | Pace, acceleration, agility |
| **2** | **Expecting** | 7.1, 7.2, 7.3, 8.5 | Anticipation |
| **3** | **Choosing for himself** | 8.1, 8.2, 8.3, 8.6 | Decisions, positioning, off the ball, passing, finishing |
| **4** | **Two to four men together** | 3.1, 3.2, 3.4, 3.5, 3.7, 8.4, 9.2 | Tackling, marking, teamwork |
| **5** | **The whole team** | 1.1, 1.2, 1.6, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8 | None new |
| **6** | **Harder reading and teamwork** | 3.3, 3.6, 6.4, 7.4, 9.3 | Anticipation again, flair |
| **7** | **Positions and set pieces** | 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 5.1, 5.2, 5.3, 5.4, 5.5 | Keeping, crossing, heading |
| **8** | **What makes players different** | 1.3, 1.4, 1.5, 8.7, 10.1, 10.2, 10.3, 10.4, 10.5 | All of them |
| **9** | **The real game** | 9.4, 11.4, 12.3, 12.4 | – |

6.1 to 6.3, 11.2, 11.3, 12.1 and 12.2 are not in a step: they are good enough to build on. 6.1 to 6.3 only for now: they are looked at again at steps 2 and 3, and whenever real measurements turn up.

## Why: what the tests say

**1. Our best progress on layer 2 came from outside layer 2.** Holding a man up buys time (8.4), beaten men run back (7.2), being near a pass isn't cutting it out (7.3), late mates prove nothing (how he judges his own place). Each was a wrong belief in one head.
Each was also **found** by watching the team. So we need both: build in the head, look for faults in the team.

**2. He is wrong about balls in the air.** Real passes, struck again on our pitch from where everyone really stood:

| | Came off in real life | Come off on our pitch | He expects |
|---|---|---|---|
| In the air (210) | .65 ±.07 | .57 ±.05 | **.18** ±.03 |
| Along the ground (486) | .95 | .81 | .83 |

Our column counts balls that ran out as lost; the real one leaves them out. Left out of ours too, it is about .66 in the air and .86 on the ground. So in the air **our pitch is right and his belief is wrong**.

So he almost never plays one: 4 of 996 passes, real sides about 1 in 10. Long balls, switches of play, crosses, corners and headers all rest on this. Working on those first would be building on a wrong belief.
Just raising the one number he uses for this isn't the cure: he played 37 of 929 in the air, and .30 came off.

**3. The missing ground passes are not bad kicking.** From 272 of the same moments, passing 99 changed the share that come off by .00 ±.02, first touch 99 by .00, slower legs by -.01 ±.03. In 204 of them, about as many are met by nobody within 4 s (.10) as by an opponent (.08).
That points at going to meet the ball (7.1, 8.5). It isn't proven yet.

**4. Legs matter as much as eyes.** Everybody changed the same way, 80 runs of 2 minutes in two batches:

| | Passes come off | Beaten | Tackles won |
|---|---|---|---|
| As it is | .72, .70 | 35, 38 | 27, 36 |
| Sees everything | .81, .80 | 19, 18 | 21, 24 |
| Acceleration 50, not 75 | .72, .72 | 16, 18 | 14, 16 |
| Anticipation 40, not 75 | .69, .68 | 24, 41 | 34, 27 |
| *Real* | *.78* | *13* | *26* |

And the legs were off: acceleration also decided how hard a man stops and turns, which in real players are separate abilities. Mended in step 1. (An earlier version of this page said a 75 ran 20 m too fast, 3.11 s against 3.35. That compared two ways of starting the clock. Timed alike, a 65 was right; what was too big was the gap between ratings.) If we settled duels first and legs later, we would do duels twice.

**5. His guess of where men run is nearly as good as simple sums can make it.** 2.4 s ahead he is 2.5 m out; the best simple guess, fitted on four real matches and tried on the other three, 2.1 m. Worth doing, not worth weeks.

## What is good enough, and what isn't

A tick on the map means the design is agreed. This is about whether it **works**.

| | Pieces | Which |
|---|---|---|
| **Good enough to build on** | 7 | 6.1, 6.2, 6.3, 11.2, 11.3, 12.1, 12.2 |
| **Built, partly checked** | 25 | 1.1, 1.2, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 3.1, 3.2, 3.4, 3.5, 3.7, 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 8.5, 9.1, 10.1, 11.1 |
| **Early version, not checked by itself** | 10 | 1.6, 4.1, 6.4, 8.4, 8.6, 8.7, 9.2, 9.3, 10.3, 12.3 |
| **Designed or noted, not built** | 5 | 1.3, 1.4, 1.5, 7.4, 12.4 |
| **Not started** | 20 | 3.3, 3.6, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 5.1, 5.2, 5.3, 5.4, 5.5, 9.4, 10.2, 10.4, 10.5, 11.4 |

"Good enough to build on" is not "proven right". Nobody has measured how well real footballers know where everyone is, so how much ours take in (6.1) rests on a guess. More work can't fix that without new data.

## What needs what

- **Legs → expecting.** "Can I get there?" is only right if it fits what his legs do.
- **Expecting → choosing.** A choice is worth its gain times its chance. A wrong chance gives a wrong choice, however clever he is.
- **Choosing → small groups.** Pressing is only wise if a mate can cover, and covering only makes sense if somebody presses. So 8.4 and 3.1 must be built **together**.
- **Small groups → whole team → positions.** A position says what a man values. It needs something that already works to change.
- **It also runs backwards.** Only a real situation shows whether a belief is right. So every step is tested in small scenes **and** in whole-team play.

## Where building too early means doing it twice

| Not yet | Because |
|---|---|
| Width (2.1), switching sides (2.4), crosses, corners (5.3) | He thinks balls in the air fail |
| Tackling, line height, counter-attacks (2.6, 2.8) | Legs decide them, and the legs were off until step 1 |
| Nine positions (4) | Each would be tuned round today's faults |
| Habits, confidence, temper (10) | They hide faults: we couldn't tell a bad brain from a moody one |
| Joining the detailed body (9.4, 12.3) | Two moving targets at once |

## Ratings: with their piece, then all together

Until now all ratings waited for layer 10. Better in two parts:
1. **With its piece:** does it do one job, once, the right way, about the right size **alone**? A piece isn't finished until its rating is.
2. **At step 8:** do they still work when they are all different?

Whole-team tests keep everyone at 75, so a rating can't hide a fault in the thinking.

## Where I don't agree with the idea of foundations first

- **The mind isn't like the body.** A leg can be tested alone against a stopwatch. A judgement can't: it is right or wrong only in a situation. So "all foundations first" would give us parts nobody can check.
- **Better eyes don't fix everything.** With perfect sight, passing gets better, but the men who get back hardly change: 4.46 against 4.35 on the same real attacks, real 5.16.
- **Matching the physical side doesn't mean perfecting it.** We need legs that are right, not the detailed body.

## How we know a step is done

1. What should happen in real football is written down **before** we measure.
2. Its own small scenes pass, and its ratings do their one job.
3. Same seeds, whole teams: looked at and written down, against the step they belong to. No more than 10% slower.
4. What is left is written down by piece. After about 40 minutes stuck on one thing, we stop and talk.
5. The user says yes to the next step.

**This replaces** two older rules: "finish layer 2 before layer 3" and "ratings wait for layer 10". It keeps "build only the smallest piece another one needs".

## What it costs so far

Thinking time for 22 players over 90 minutes, on one core. **The tenth version is 100%, and every step is measured against it**, never only against the step before. Over 110% in all: stop and say what it buys. Both are timed taking turns on the same machine.

| | ms a thought | Thoughts a second each | 90 minutes | Of the tenth |
|---|---|---|---|---|
| Tenth version, the start | .353 | 2.36 | 99 s | 100% |
| Eleventh, step 1 | .332 | 2.35 | 93 s | 94%, so no dearer: timings differ by 5% or so |

| Twelfth, step 2 | .329 beside .301 for the tenth that day | 2.31, tenth 2.35 | | 107% |

| Step 3 | .402 beside .399 for the tenth that day | 2.38, tenth 2.33 | | 103% |

| Step 4 | .363 beside .309 for the tenth and .365 for step 3 that day, best of 12 | | | **121% by the clock, step 3 126% that day.** Counted in instructions, 4 s of play took 90% of the tenth's work, step 3 97% |

The conflicting clock measurements are real, not an instruction-count pass. A new paired check on the same cloud machine, same compiler flags and 96 distinct 25 s runs (40 minutes per version; order reversed every 12 runs), compared tenth `4859ec6` with step 4 `bbf58cd`:

| | ms/thought | Thoughts/s/player | Projected 90-min thinking time | Relative |
|---|---:|---:|---:|---:|
| Tenth | .519 | 2.379 | 146.6 s | 100% |
| Step 4 | .525 | 2.269 | 141.7 s | **96.6%** |

All eight paired blocks were 85.9–107.6%; the earlier short recheck (same machine, best of three) was 98.7% for step 4 and 99.8% for step 3. `python -m practice.compare 4859ec6 . --cost --all` now reproduces the long method, aggregating actual thinking time and count rather than the fastest separate samples. The 110% gate passes on this measured machine. The earlier 121% result is retained: instruction counts are not wall time, and machine/load or workload differences may explain it; the original cause is not established. No behaviour or weights were tuned for speed.

Step 3 first came to 116%: he now thinks through the eight passes that look best and not all thirty. The choice is the same 98 times in 100.

Step 2 was 18% dearer a thought until three wastes were taken out (one ball path for everybody he pictures; only points where a pass can be cut out; who gets to open ground kept until something changes). They change nothing he thinks: worth is the same to 7 decimals.

Thoughts are counted over 40 minutes of play or more, because a count from 75 seconds was 12% out.

## Still open after step 1

| What | Numbers | Looked at again |
|---|---|---|
| **Legs above a rating of 65 are not proven** | Stopping 6.5 m/s² at 90 and the turn at 90 have no study behind them; the 10 m for 90 (1.63 s) is a provisional line in the scale | Whenever a study of top players turns up, and at step 8 |
| **Fewer defenders goal side**, ball 20-45 m out | 4.6 to 4.4, real 5.5. On real attacks played back it is 5.1, as in real football, so where our side loses the ball matters too | Every step; finished at step 5 |
| **The ball comes on faster with a man in front** within 5 m | 3.6 to 4.6 km/h, real 1.3 | Step 4 (8.4, 9.2) |
| All six defending checks fail | as before step 1 | Step 5 |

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

## Going forward after winning it deep (8.2, a narrow piece of 2.3)

Approved by the user on 28 December as the next dependency; nothing else of step 5 is. Checks F1 to F8 in `BENCHMARKS.md` (case-specific check index).

**Is the ball really the cause?** We took 286 real moments of winning it 15 to 45 m from our goal and let ours play on from exactly there. 3 s later, where both still have it (144):

| Men behind the ball | |
|---|---|
| Real men, real ball | 5.2 |
| Our men, real ball | 4.7 |
| Real men, our ball | 3.1 |
| Our men, our ball | 2.5 |

So about four fifths of what is missing is where the ball is, one fifth where the men are (they go up 2 m too far). In our own whole matches it is not enough by itself: see what is left.

**What he thought.** With a man within 3 m he took turning back for as good as going on. He pictured that man 3.5 m away once he had turned; in real matches he was 2.5 m away. He believed that everybody carries on as they were going, so turning shook them off.

**Mended:** men near him come along when he goes another way than he was heading, about .5 of that way from 1 m off, .3 from 5, .1 from 14 (`COMES_ALONG`, 16,000 real moments, fitted to four matches, as good on the three kept aside). Nothing tells him to go forward. He turns back in .05 of real passers' spots now, .13 before, and picks the real passer's mate as often as before.

**Tried and left out:** the other wrong belief, that beating men far from goal is worth almost nothing (above). Real sides reach the box from 45 to 90 m out .15 of the time with all ten in the way and .40 with two to four beaten (196 moments); from 80 m he says .0062 and .0064. With it mended, the ball gets as far in 7 s from those 286 moments as real sides take it. But it changes how every man on the pitch values every moment: he picks the real passer's mate no more often, goals double (12.4 a side in 90 minutes, 6.2 without it, real 2.1), and men run 17.4 km. It belongs with attacking through midfield and the defending against it, in the rest of step 5. (Mended in another way since: "Moving the ball up through midfield".)

**What is left:** the ball goes 1.4 m up in 3 s, real 7.2. **In our own matches too few men are still behind it when it is lost deep: 3.1, 3.0 before, real 6.0** (measured for #95; the later figure, 3.3, is in "What remains of step 4"). So the ball explains the gap in the same moments as real men, but going a little further forward doesn't close it. Men goal side stay 3.1, real 5.5: attacks still come too fast through midfield. A man who runs back for a loose ball was seen to glide on for 3 s before he turned. Men run 12% more than before.

## What remains of step 4

Looked over on 29 December 2026, with the offside work in. The question for each: is it a fault in defending itself, or does it come from a layer that isn't finished? **Against real attackers and the real ball, our unfinished attacking can't be to blame. In our own matches it can.**

| What is left | Against real attackers | In our own matches | So it belongs to |
|---|---|---|---|
| **The nearest man isn't between ball and goal** (3.1, 8.4) | **.62, real .78**; somebody in front of the ball within 5 m .24, real .36; the second man .65, real .74 | .53 to .60, real .81 | **Looked into on 29 December, no one cause found: see below.** Again with step 5 |
| Too few men goal side; F3, men behind the ball when it is lost deep (3.7) | 6.4, real 6.8: nearly right | 3.3, real 5.5; F3 3.3, real 6.0 | Mostly step 5: where the ball is lost and how fast attacks come (2.2, 2.3, 2.4, 2.8). F3 stays open |
| The last man hangs back; the line steps up too little (3.4) | .27, real .16; .4 m in a second, real 1.0 | as many stay back as in real sides | Small; with 2.6, step 5 |
| The teamwork rating (10.1) | | **Checked on 29 December: see below.** At 40 he is 3.3 m out about a mate he hasn't seen for 3 s, from 75 up 2.95 | Done for step 4; the rest with 3.3, 3.6 and 7.4 (step 6) |
| Tackling: rating gap (D13), too few won (9.2) | | 13 won, real 26 | Step 8 and the detailed body, as agreed |
| Runs too much; offsides | about right among real men | 15.4 km, real 13.4; 3.3, real 1.7 | See "Knowing the rules" |

### How the nearest man gets on the wrong side: looked for, not found

Chosen by the user on 29 December 2026: count how he gets there first, change one belief only if a clear cause shows, and if none does, close it with that written down. **None did, so the brain is as it was.** 836 real attacks, ours defending against the real attackers and the real ball, and 48 to 64 of our own matches.

**What is really wrong, and what is the measure.** Move the real men smoothly by 3 m each way, and they are goal side .70 of the time, not .79. A real dribble was made to go round somebody else, so played back it goes past whoever stands a little differently. That is about half of our gap in D2 and D3. Two counts don't have that trouble, and show a real fault, the same in both halves of the matches (`practice.replay FOLDER closing` prints them now):

| | Real men | Ours, same attacks | Our own matches |
|---|---|---|---|
| Men within 5 m of the ball on the wrong side of it | .23 to .26 | **.44 to .45** | 1.05 at 15 to 30 m from our goal, real .51 |
| Two of ours within 2.5 m of each other, both within 12 m of the ball | .04 to .07 | **.25 to .27** | .22, real .07 |

**What it isn't:**

| Asked | Answer |
|---|---|
| Which way did he get there? | Every way is up, none by itself: the ball passed beyond him .15 (real .10), run past close by .06 (.03), carried past further off .06 (.02), never goal side .07 (.04), went past it himself .03 (.02) |
| Does one reason send him? Each taken away in turn: hurrying the man, holding him up, winning it, looking after their men; and leaving his place made twice as dear | Nearest goal side stays .59 to .63 |
| Is it seeing late, or the price of running? | .61 and .60 |
| Is being in the ball's way worth too little to him? | About right: .19 thousandths of a goal a metre, real .20 but very unsure (± .37) |
| Does he think two in one place is as good as two apart? | No: 45 to 90 degrees round from his mate is worth clearly more to him |
| Then does he not think of those spots? By the ball he thinks of the same two as everybody | Two more beside the man: no change (.61, side by side .28). Dropped |
| Does he not picture the mate who goes? | Pictured: no change against real attackers (.61, .27), a little less side by side in our own matches (.18, was .22). Dropped, for the second time |

**What it looks like.** Watched, and looked into their heads at 307 such moments: men side by side aren't going to the same spot. Each is making for one about 5 m from where the other will be. They are beaten already and run back the same way. In our own matches they are beaten more often because attacks come faster at fewer men: 30 to 45 m from our goal the ball comes on at 16 km/h, real 9, with 5.5 men goal side, real 7.4. That is a reading, not proven, and it doesn't explain the doubling against real attackers.

**Look at it again** with 2.2, 2.3, 2.4 and 2.8 (step 5), by the two counts above rather than D2 alone. D2 to D4 stay failed and their limits stay as they are.

### Teamwork: what it was, and what it is now

It was only a sense of duty: a man with more of it kept his place a little better and ran more. He understood his mates no better. The understanding was already there, though, and not rated: of a mate he hasn't seen for a while, he thinks of where that mate's job puts him. Seven of ten mates are out of sight for over 3 s, so it matters. **Now teamwork sets how much of that he uses.** Nothing new is given to him, nothing but his own picture changes, and players at 75 and up play exactly as before. Checks T1 to T7 in `BENCHMARKS.md` (case-specific check index).

**What it doesn't do yet:** he covers a mate's gap, and leaves a job to a mate, from what he sees, whatever his teamwork. Reading what a mate is about to do is 3.3, 3.6 and 7.4 (step 6), and a man above 75 has nothing more to gain until then.

**The pieces planned for step 4 are built, but it isn't solved.** These still fail and stay open on purpose: goal side (D2 to D4), men behind the ball when it is lost deep (F3), the tackling gap (D13).

**First two tasks of step 5, approved by the user on 29 December:** getting back together after losing it (2.7 with 2.2), and the first seconds after the ball changes sides (2.7, 2.8), below. The third, moving the ball up through midfield (2.4), approved the same day, comes after those.

## Getting back together after losing it (step 5, first task: 2.7 with 2.2)

Asked by the user on 29 December 2026: first count where the missing men are, whether they see the danger, and why each man's choice doesn't add up to a side that gets back. Then, chosen by the user the same day, what follows from it: the first seconds after losing it. Checks G1 to G6 in `BENCHMARKS.md` (case-specific check index). 14 real halves beside 64 of our own matches.

**Where are they?** Ahead of the ball already when it is lost. Only deep in our own half, 15 to 45 m out: 3.1 behind it, real 6.4 (every loss, own matches of 150 s), the side's middle 39 m from goal, real 30. Lost in midfield (45 to 70 m) it is 6.7, real 7.2; lost up front we have as many as real sides.

**Do they see it?** Yes. .83 know within .3 s and .90 within .6. .63 choose to go back within .3 s, .79 within 1 s, and then they run back at about 14 km/h, real men 6 to 10.

**Do they fear it beforehand?** Each man counts on 8.0 of us being in the way after a deep loss when 4.2 are. In truth it is 3.5 a second later and 2.7 after 3 s. Real sides that start with 4.4 stay at 4.3. He gives the winner 1.5 s to settle it (`SETTLES`) and a mate time to hold him up. That looked like the answer. **It isn't:** how dear the loss feels to him tells what came of real losses as well as anything we tried instead (log loss .340 against .340), and with the 1.5 s taken out 3.1 men are behind the ball, 2.9 with it: chance. Tried again after the mend below: no better, and he loses it more. Left as it is.

**Why it didn't add up: nobody could have seen it coming.** With few men behind him and nobody near, a real man loses the ball within 2 s in 1 or 2 of 100 moments, ours in 3 to 5. About one in three of the balls lost deep had rolled away from the man on it. **That was the pitch, not the brain.** When he turned, his foot sent the ball off as fast as he had been running the other way, and it was gone before he was round (.43 of turns over a quarter). His own idea, that turning takes time but the ball stays with him, was right. `World::dribble` now sends it only as fast as he already goes that way. One line; the brain is unchanged.

| | Real | Before | Now |
|---|---|---|---|
| Of 100 moments on the ball deep: lost within 2 s with 3 or fewer behind it | 2.8 | 4.7 | **2.5** |
| Ball gets away from the man on it, a side in 90 minutes | 10 to 30 | 111 | **29** |

**So being caught short is no longer commoner than in real football.** The average, F3, still is 3.2 and real 6.0, for another reason: real sides have 6 or more behind the ball in .16 of their deep moments, ours in .06. Pinned back like that, they win it, hook it away and lose it again, half of their deep losses within 3 s of winning it. Those losses, with everybody home, make the real average. Ours are seldom pinned back, because attacks on our pitch run through quickly instead of settling in front of a full defence. So F3 can't be mended by men staying behind the ball, and shouldn't be asked to.

**What is left, and what it waits for:**
- **After a loss the other side keeps it too easily.** With 4 to 6 men behind it in both, 3 s later it is still theirs .81 of the time, real .52; it comes 14 m nearer in 4 s, real 3; and of our 4.5 men behind it 1.5 are left, real 4.8 of 5.0. The mend didn't change this. Watched side by side, the men behind it are there in number but not in depth: ours stand in a flat row 5.0 m behind the ball, real men 7.4, the last one 9 and 12 m (55 and 161 moments). One second later the ball has gone past the row. And nobody wins it back or slows it down. Whether the row or the missing challenge comes first wasn't known yet; see the next section. This is 2.7's other half, winning it straight back, with the tackling gap (D13, step 8) as part of it.
- **Our sides seldom defend settled with everyone home** (2.3, 2.4, 2.8: attacking through midfield, and the defending against it). Goal side (D2 to D4) waits for the same.
- What he counts on after a loss is right as a price and wrong as a picture. Look again when 2.2 is built.

**Tried and left out:** no time to settle (`SETTLES` 0), before and after the mend.

## The first seconds after the ball changes sides (step 5, second task: 2.7 and 2.8)

Asked by the user on 29 December 2026: why nobody wins it back or slows it down, and why our defenders stand higher than real ones before the ball is lost. Is it one man's wrong judgement, or a side that can't yet do something together? Checks H1 to H7 in `BENCHMARKS.md` (case-specific check index). **The brain is unchanged.** Two beliefs were tried on a copy and left out.

**They get too high by running up the moment they win it.** At the loss (25 to 45 m out) our back four are 7 m higher than real ones, 31 m from goal and 23. Part of that is which balls get lost: real sides lose many while pinned back. With the ball in the same place for as long, ours are 1 to 4 m higher. From 286 real wins, everybody starting where the real man stood:

| After winning it 15 to 45 m out | Real, 2 s; 3 s | Ours, 2 s; 3 s |
|---|---|---|
| Ball has gone up, m | 4.5; 7.2 | .8; 1.0 |
| Back four have gone up, m | .6; 1.4 | 2.2; 4.2 |
| Men behind the ball (4.4 at the win) | 5.2; 5.3 | 3.7; 3.3 |

A real side sends the ball up and then follows it. Ours run up and the ball stays. That is also the flat row: lose it now and they are level with it.

**What each man thinks.** He goes up for his place alone: it is 11 m further on, and he sees nothing else to gain by it (.00002 goals, his place .002 to .005). Is the place wrong? No: real men make for the same one (share .8 at first, 1.0 from 2 s on). **The hurry is.** While the ball stays put, a real side makes up .22 of the way in 3 s just after winning it and .24 just after losing it, .41 to .47 later on; ours .46 and .47 from the first moment. A side that has just won it still has it 6 s later .63 of the time, .79 once it has had it 12 s. Real men seem to wait and see. Ours take it for certain.

**Given that doubt, on a copy** (his place for if it goes back counts too, by that chance, nothing fitted to where men stand):

| | Before | After winning it | After losing it |
|---|---|---|---|
| Back four go up in 3 s after a win, real 1.4 | 4.2 | **2.9** | |
| Way back made up in 3 s after a loss, real .20 | .30 | | **.22** |
| Ball up 7 s after winning it deep (1,144 starts each), real 17.5 | 8.6 ± .8 | **5.6 ± .8, worse** | 11.4 ± .8 |
| Won back within 5 s in their half, real .45 | .20 | | .19 |
| Shots; offsides, a side in 90 minutes (128 matches) | 39 ± 3; 3.3 | | **48 ± 3; 6.0, worse** |

(The middle column is both halves together, 48 + 48 matches: km 13.3, was 14.9, real 13.4; after a deep loss still theirs 3 s later .71, was .83, real .52. The last is the second half alone.)

**So one man's judgement is wrong, but mending it alone makes the side worse.** Our sides live off running up at once, for the ball isn't played up to men who are already there. Take the hurry away and the attack stops; and with men hurrying back less, nobody is there to win it, so shots come through. The missing piece is the side's: **moving the ball up through midfield, with men near it.** The same shows where it is lost high up:

| Lost 60 to 95 m from our goal | Real | Ours |
|---|---|---|
| Won back within 5 s | .45 | .20 |
| Our men within 10 m of it; second nearest, m | 2.2; 9.0 | 1.4; 12.8 |
| Our men level with it or ahead | 2.8 | 1.7 |

Near our own goal we win it back about as often as real sides, .44 and .48. The nearest man is as close as a real one everywhere. The second and third aren't there, because we attack with too few men around the ball. That isn't a belief about pressing.

**What waits for what.** The doubt about a ball just won came back with the next part. The doubt about one just lost still waits: by itself it let both sides in more easily. The tackling gap (D13) stays with step 8.

## Moving the ball up through midfield (step 5, third task: 2.4)

**What we saw.** From 286 real moments in which a side had just won it deep, real sides had the ball 17.5 m up after 7 s, ours 8. Real first balls go over 5 m forward .56 of the time, ours .31, though mates were free.

**What he got wrong.** In real passers' shoes he knows well how likely each ball is to come off, and what losing it costs. What it *brings* he had wrong: a ball 15 to 30 m up is worth twice as much as one sideways in real matches, and the same to him. He counted every opponent who could still get back in time as in his way, so beating men far from goal hardly mattered.

**What is true.** 6,184 real moments over 35 m from goal: men with 1.5 s or more to spare tell best whether a side gets to the box within 30 s. A man who only just gets back holds it up little. Each one fewer makes it about a tenth likelier.

**Mended, two beliefs:**

- far from goal he counts those men (`IN_GOOD_TIME`, `EACH_MAN` in `worth.cpp`). It fades out towards goal, where the worth by shots counts most: with five in the way and three of them in good time, 1.44 times at 60 m, 1.12 at 20 m;
- a ball just won may go back, so for the first seconds a man's place for that counts too, by its chance (`BACK_AGAIN`, `SURE_BY` in `think.cpp`). This is the doubt left out in the part before. Without the first mend it held the ball back; with it, it stops everybody running up at once.

Nobody is told to play forward, run or stay.

**What came of it** (checks J1 to J8 in `BENCHMARKS.md` (case-specific check index)): the ball is 18 m up after 7 s. First balls go forward .45 of the time and back .14 (real .15). More men are goal side, 3.4 (before 3.1, real 5.5), and 2 s after losing it deep 2.7 men are behind the ball (before 2.0), with no change to defending itself. Shots, goals and offsides are the same within chance.

**What the version left out of #95 did wrong.** It raised the worth for every man beaten, near goal and far, and by his old count. Goals doubled. This one counts who is really beaten, and matters less and less near goal.

**What is left:**

- The back four still go up 3.6 m in the first 3 s (before 4.2, real 1.4).
- In the middle third he now goes forward too much: his balls go 5.8 m up (real 1.7). Looked into the same day: next part.
- Running 15.6 km (before 14.6, real 13.4). Not eagerness: put among real men, ours run no more than before. The ball goes up and down more.
- Goal side (D2 to D4) and F3 stay open. Both moved the right way.

## Why he goes forward too much in midfield (step 5: 2.3, 2.5)

Asked by the user on 29 December 2026. **No one wrong belief found, so his choosing is unchanged. One fault found on the way and mended: how he goes to meet a pass.**

**What we saw.** A man 40 to 65 m up gets the ball in settled play. Real: 942 moments. Ours: carried on from those same moments, and beside it 175 such moments from our own whole matches.

| | Real | Ours, carried on | Ours, whole matches |
|---|---|---|---|
| Plays it after, s | 1.2 | .6 | **1.5** |
| First ball over 5 m up; over 5 m back | .43; .30 | .66; .12 | .85; .04 |
| In the air | .11 | .30 | .41 |
| Still theirs after 6 s | .73 | .53 | .58 |

**So he is not in a hurry; he goes forward and long too often.** (Corrected the same day.) Carried on from a real moment he gets the ball already under control and knows where everybody is, so he plays it at once: with nobody within 12 m .41 of ours had played it after .4 s, .02 of real men. In whole matches nobody of ours does. The "1.0 s (real 1.7)" of the part above came from the same kind of test. Don't read time on the ball from it.

**Why he goes forward: here it pays.** From the same real moments ours get the ball under control in their box within 25 s .38 of the time, real sides .09, and it comes back into our box .08 (real .02). So he isn't wrong about our own matches. **Our sides don't stop an attack through midfield**, which is the team's unfinished defending. Making him more careful would hide that.

**What it is not:**

- *Thinking too much of going forward.* Counting which box the ball is next brought into under control within 30 s, 811 real balls from there, lost ones too: 15 to 30 m up brought about three times as much as sideways, and he puts those same balls about level. (J1 is another count, only what having it is worth once a ball has come off, from everywhere on the pitch: real 2.0 times, his 1.5.)
- *Misjudging chances in real football.* In real passers' shoes he says .91 along the ground and .57 in the air; .94 and .53 came off.
- *His eyes.* Seeing everything, he goes forward as often (.69; as he sees, .66).
- *Mates setting off late.* They set off about as fast as real ones. Counting it changed his choices only a little (.62).

**Also open: balls in the air come off too seldom on our pitch,** .28 forward, real .54. With an opponent nearer as it drops, real mates still end up with it .39 of the time, ours .05: on our pitch the nearest man simply has it. Heading and second balls are step 7. A simple header rule did not mend it when tried in step 3, so this is only partly understood.

**Found on the way: how he meets a pass (7.1, 8.5).** Suspected since step 2. In 3,181 real passes and ours, measured the same way: when a mate has less than .4 s to spare, real ones come off .83 of the time, ours .62. He ran to the first spot he could just reach, so any delay made him miss and the ball rolled past. Real men leave themselves about .35 s. Now he runs to where he is surest to have it, in good time and before any of them, by his own picture and doubt (`chase` in `think.cpp`, no new number). Close passes come off .68; passes in all as often as before (K1 to K5 in `BENCHMARKS.md` (case-specific check index)).

## Winning it back high up (step 5: 2.7)

Asked by the user on 29 December 2026. **Two wrong beliefs found and mended. Our side stands closer to the ball and wins it back more often (.28, before .19, real .44). What is left lies mostly in how a ball is won on our pitch.** Numbers: L1 to L8 in `BENCHMARKS.md` (case-specific check index), third run.

**What we saw before any change**, in a first look that also counts balls their keeper gets (989 real losses in the other half beside 308 of ours; L3 leaves those out): ours again within 5 s .40 and .17. Mates within 10 m of the ball 2.0 and 1.2. Once the ball has been up there for 6 s a real back four stands 13 m behind it, ours 28.

**Two beliefs that were wrong:**

- *Being near the ball brings nothing.* He knew that a lost ball costs less with mates behind it, not that a ball lost with mates beside it is often won straight back: .27 of 1,627 real ones with nobody close, .59 with several. So nobody saw a reason to come up. The one with the ball didn't see either that losing it far from everybody is worse. Now each man who can be there within 2.5 s counts (`left_to_them` in `worth.cpp`). Nobody is told to press or to come close.
- *His place with the ball.* It was the average over every moment, men still running up included. Taken while the ball hardly moves, as was done for the place without it, it is 3 to 6 m further up in the other half.

**Why the first version took the ball up less** (asked by the user, 29 December, 12:51). It was the passer's judgement, not where his mates stood: with the new belief only for men without the ball he went up as before. He **overvalued near support**. A moment's worth adds up all the balls he could play from it, and each of them, even one sure to be lost, was credited with what it is worth to win it back. A ball sideways or back from deep looked twice as good as before, one 15 to 30 m up nearly so (5.7, before 3.0), and a high one no better than before (2.1 and 2.2); what came of 1,875 real ones doesn't bear that out. Now only the ball he has counts as one to win back. His judgement then fits those real balls better than with the fault, and better than before this work in two of the three parts of the pitch, the same in the third.

**What came of it, before and now:** mates within 15 m 1.0 and 1.3 (real 2.1), the back four 28 and 24 m behind the ball (12.8), 7 s after winning it deep the ball 21 and 20 m up (17.5). Given a real passer's place he picks the same mate .38 of the time (before .34).

**What the fault had made look good.** The first version seemed to mend the hurry in midfield as well (first ball forward .59, before .79). Most of that was the fault: now .75. So "why he goes forward too much in midfield" stands as it was. Mates came closer with it too (1.5).

**The price:** 5% more running, all of it from the new place, and about 3 more goals a side. The place is what real sides do. Likely they run to it too soon each time the ball changes sides, which is the doubt that is still missing (2.8). Forward balls of 15 to 30 m are still valued a little too low (J1).

**Left open on purpose, and where each belongs** (user, 29 December: note them, don't tune them away):

| Difference | Now | Real | Looked at again with |
|---|---|---|---|
| Running, km | 17.1 | 13.4 | 2.8, doubt right after the ball changes sides (step 5); then tiredness (10.3, step 8) |
| Goals, a side in 90 minutes | 11 | 1 to 1.5 | defending as a whole team (2.6, 2.7, step 5); then the keeper (4.1, step 7) |
| From midfield, first ball over 5 m up; high | .75; .34 | .43; .11 | 2.3 and 2.5 (step 5), once our sides stop attacks through midfield |

**Why it still isn't won back as often as in real matches.** In .56 of real losses up there nobody clearly has the ball for a while, and .52 of those are won back; on our pitch that is .10. An opponent who cuts a pass out nearly always has it under control at once. On a copy of the pitch where fewer cut-out balls stick, the brain before won back .24 (.20 on the pitch as it is) and the one now .30 (.24). So standing closer does pay, and pays more once balls come loose: **not a wrong belief about winning it back.** What it is instead: [the next part](#why-a-cut-out-ball-is-under-control-at-once-the-practice-pitch-not-the-brain). Also: .40 of our losses end with their keeper, saved shots and caught crosses, real .10; and the man who won it finds a mate with his next ball .74 of the time, real .51.

**Tried and left out:**

- The new place alone: men stayed 5 to 6 m short of it, for nothing told them that being there was worth it.
- Counting a ball won back as worth as much as having had it all along: it comes back some 15 m further down and is soon lost again, so .4 of that. Counting it in full, men kept the ball for 4 s.
- Counting on winning it back for every ball he could imagine, or for every pass but not for the spots on the ground: near support overvalued, 12 m up after 7 s in both.
- Making cut-out balls come loose with a made-up share: only to test the cause. How often a ball sticks should come from its speed, height and how he meets it, set beside real ones.

## Why a cut-out ball is under control at once (the practice pitch, not the brain)

Asked by the user on 29 December 2026, with one condition: no made-up share of balls that come loose. **Three causes. One is a fault in the pitch and is mended; the other two are skills not built yet.** Checks N1 to N8 in `BENCHMARKS.md` (case-specific check index). The brain is unchanged.

The other side's first touch of a ball we lose in the other half (776 real, by position data 5 times a second):

| | Real | Before | Now |
|---|---|---|---|
| Has it under control at once | .29 | .85 | .80 |
| Meets it over .5 m up; over 1.5 m | .50; .34 | .23; .10 | .25; .09 |
| Over 1.5 m up: under control at once (14 of ours) | .00 | .71 | .64 |
| On the ground all the way: under control at once | .46 | .87 | .80 |
| Ball leaves him faster than 6 m/s | .64 | .31 | .32 |

1. **Out of the air: a fault in the pitch, mended.** He could take a ball at head height from .9 m away and keep it. In the detailed engine it comes off his head, chest or thigh (0 of 144 kept at once). Now a ball above the knee has to come to him, and leaves by the detailed engine's own numbers. A chest or thigh can give with it, better with a better first touch; a head can't.
2. **Along the ground: no fault.** At 7 to 13 m/s the detailed engine too has the ball under control at once .83 to 1.0 of the time at first touch 75, .58 to .83 at 40. In .58 of the real cases the ball leaves the man at over 6 m/s straight away, faster than a poor touch gives. The likely reading is that he clears it or passes it on first time; position data can't show what he meant. Our man can't picture that: every ball he gets he first brings under control. **An option missing in his head (8.2).** A share of failed touches would have hidden it.
3. **We lose fewer balls in the air.** Real men jump and head it away (.27 of first touches over 1.9 m up). Ours can't jump or aim a header yet (step 7), and play fewer high balls that are contested.

All 64 matches of ours give only 140 and 157 such balls, so before and now differ by no more than chance. The few over 1.5 m that he still has at once drop beside him off his chest or head, where he can reach them.

**So the mend alone hardly moves the .56 "nobody clearly has it"**, as foreseen in N6. That number should come closer when 2 and 3 are built, not before.

**What the mend did change, before and now:** at his head he kept 17 of 17 high balls, now 0 of 8, at chest or thigh 12 of 12. High passes from real moments come off .71 and .62 of the time (real .65, he expects .61): he used to be better on our pitch than in his own head. Goals 8.3 and 10.1 a side over 256 matches, within chance (one standard error 1.1), but the wrong way; offsides 2.9 and 1.9. A likely reason for the goals, not checked: nobody can head a ball away from goal yet, so what comes off a body there stays there.

**Computing cost was over the limit** when this was merged (#115): 115% to 118% of the tenth version, limit 110%. It was the brain already merged, not this mend. Brought down to 99.5% afterwards with play exactly the same: `BENCHMARKS.md` (case-specific check index), "Computing cost cut with play unchanged".

**Still open:** when it comes off one of ours, the other side gets it more often than we do. Nobody yet reads where a ball will drop off a body.

## Playing a ball first time (8.2)

Approved by the user on 29 December 2026. Checks S1 to S9: `BENCHMARKS.md` (case-specific check index), "Playing a ball first time".

**The gap:** real men play about .31 of their balls away as they come, .45 of the low ones with a man within 3 m and .04 with nobody within 8. Ours had to bring every ball under control before they could think of anything else.

**What he can do now.** While a ball is on its way to him he pictures the moment it arrives: what he could do with it there and then, beside having it under control .45 s later with everybody that much nearer. He knows he will be less exact, the more so the faster it comes and the worse his first touch. He leans towards bringing it down, and it takes the usual doubt to change his mind. When he means to play it, he sets his feet for it. Nothing tells him when he should.

**What came of it:**
- With the same pass, a man 1 m behind him makes him play it first time 67 times of 96; with nobody near he never does.
- In whole matches the slope is right but too flat: 1.9 times as often with a man within 3 m as with nobody within 5. We asked for 2 (S3 fails), and real men are nearer 5.
- The better his first touch, the truer the pass, and with a rating of 40 he does it less (.07 of his balls, .10 at 75).
- Cut-out balls are under control at once a little less often: .72, before .77, real .29. Most of that gap is heading and clearing, so step 7.

**What it brought to light: he is too sure of his passes with a man on him.** In our own matches, with a man within 1.5 m he expects .92 of his ground passes to come off, and .62 do; at 1.5 to 3 m .93 and .78; with nobody within 8 m .98 and .91 (6,551 passes under control, 320 matches). The version before had it too (.94 and .66 within 1.5 m), so first-time play did not bring it in. In real passers' shoes he is about right (.91 and .94), so it is not how he judges a pass in general. It makes bringing the ball down under pressure look safer than it is, which may be why S3 is too flat; that is not proven. Not mended here: it belongs to every pass, not only to first-time ones. Looked into next, below.

**Not built:** clearing it anywhere to be rid of it, volleys, headers (step 7).

## A body in the ball's way (8.1, 8.2)

Approved by the user on 29 December 2026: why is he too sure of a pass with a man on him? Checks V1 to V7: `BENCHMARKS.md` (case-specific check index), "A body in the ball's way".

**Real passes fail under pressure too.** Counting every pass, also those stopped at once: .70 come off with a man within 1.5 m, .99 with nobody within 8. In those real spots our man was right at every distance but the nearest, where he expected .80 of passes of which .64 came off.

**The wrong belief:** he only thought of men who could get *to* the ball. One who already stands where it is going didn't bother him, so he hit it straight at men a metre away. Now he asks whether somebody will be standing there when it comes by, as far as he can tell, for low balls and for the first 4 m of high ones.

**What came of it:** passes that hit a man at once .54 to .22 a match; low passes that come off .78 to .82 (real .91). Under pressure he plays more high balls, as real men do.

**Not solved:** with a man on him he is still .23 too sure, .27 before, too small a change to prove (V3 fails). The rest is lost at the other end: an opponent beats his mate to the ball, nearly as often when the nearest man to the passer is 3 to 5 m off. He also plays it first time less under pressure than before (V5: 1.6 times, 2.4 before), and the mate a real passer chose is a little less often among his first three (.73, .75 before; V4 fails by a hair).

**Not built:** own mates in the way. **A shortcut:** *when* the ball comes by a man is worked out from where he stands now; *where* he will be by then does count his running. In 10,867 real cases that comes to the same on average (.087, exactly .084), but it is over .1 out in one of ten.

## Why opponents beat his mate to the ball (6, 8.3)

Approved by the user on 29 December 2026: keep the passer's judgement apart from the receiver's intelligence and his body, and don't chase the real share of passes. Checks W1 to W8: `BENCHMARKS.md` (case-specific check index), "Watching the ball that is coming to you".

**Three men, three answers** (2,003 real ground passes beside ours):

- **The passer** aims about as real ones do, but plays twice as many balls an opponent could be first to: .083 of them, real .044. That is the next question.
- **The receiver** is the biggest part. Where no opponent could be first, .973 of real passes came off and .887 of ours, before the mend. His legs, and how he picks where to run, are good enough: when everybody sees perfectly, passes come off as often as real ones.
- **The opponent** who can be first gets the ball .67 of the time, in real matches .41. (First written as .6 to .8 beside .25 to .39: the real kicks were timed wrong.)

**The wrong belief:** he looked at a ball for how near it was *now*. With a pass on its way from 20 m he looked at other men instead. Now a free ball that he reckons he will meet before his mates matters to him as much as one at his feet. No new number, and the same for a man who is going to cut it out.

**What came of it:** his eyes are within 41 degrees of a pass coming to him .85 of the time, before .67 (real about .8). Passes no opponent could be first to come off .903, before .891, over 384 matches: small, and W3 fails on the 128 it was to be counted on. All ground passes .84, before .82, real .91.

**What it costs:** he knows less well where the others are when the ball comes (mates 2.3 m out, 2.0 before), because he looks round less while it is on its way. That is a real trade and he doesn't lose by it: his next pass comes off as often. Before the kick he looks round .27 a second whatever we do here; real men more. Playing it first time under pressure stays open until he understands what a touch under pressure risks.

**Tried, no use alone:** knowing the ball's speed and direction exactly.

**Not solved:** he thinks he runs backwards quicker than he does; after a near miss he sometimes gives the ball up.

## Why opponents win so many balls they can reach (7.3, 8.1, first touch)

Approved by the user on 29 December 2026. Looked into, nothing changed. Numbers: `BENCHMARKS.md` (case-specific check index), "Balls an opponent can reach".

- **Expecting and deciding to go:** about right. Our opponents get within 1.5 m of such a ball before a mate does .58 of the time, real ones .47, within chance.
- **Contact and first touch:** first read as too clean (.67 of 36 real cases beside .93 of 42). **Wrong:** in 430 real and 297 of our own balls cut out his side has it 1 s later .60 and .65 of the time. See the next part.
- **The passer:** plays twice as many of these balls as real ones do. His judgement is right when he sees everybody (expects .58, .62 came off); about a quarter of what he is too sure of is men he doesn't see right.
- **Tried and dropped:** opponents reading the pass too early from the passer's body. Passes given away long before are lost no more often.

**Before the kick our players look round .27 a second, real ones about .44.** Looked into since: those two were not counted alike. See "Looking round before the pass".

## The first touch, and its risk under pressure (8.2)

Approved by the user on 29 December 2026. Looked into, **nothing changed**. Numbers: `BENCHMARKS.md` (case-specific check index), "The first touch beside 3,427 real ones".

- **Stretching and body direction** cost real men almost no control. Body direction costs none in the detailed engine either; full stretch can't be tested there. Speed and first touch already count, about as much as there. So there is nothing sound to add.
- **An opponent close by** does cost: about half as much again to twice as much speed stays on a real ball. The detailed engine's own term for it is small and changes nothing that can be counted here.
- **The risk of a touch under pressure:** he judges it about right with a man 1.5 m off or more. Closer than that he may be a little too sure (expects .91, .85 ±.03): not settled, left open.
- **Playing it first time under pressure stays open:** the cause isn't the touch, its risk, or how fast the man on him comes.

**Next lead (8.4, 3.1): our men don't arrive with the ball.** As it is touched, .65 of real opponents within 5 m come at over 3 m/s, ours .34. See the next part.

## Arriving with the ball (8.4 with 3.1)

Approved by the user on 29 December 2026: do our defenders underestimate the danger, react too late, or misjudge where the receiver will meet the ball? Numbers: `BENCHMARKS.md` (case-specific check index), X1 to X9.

- **None of the three as such.** They set off as soon as real ones, know the receiver in .82 to .89 of cases and the spot to about 1 m. But going to the receiver was only among the things a man weighs once the receiver had the ball. While it travelled he compared standing, his place, and steps round him, never that.
- **Mended:** if he expects to be there no later than any mate, he weighs being on the receiver, or 2 m goal side of him, as the ball arrives. No reward or push: running, his place and the men he looks after count as always, and in .70 of passes he still doesn't come fast.
- **Result:** among 21 real men and the real ball he comes fast in .30 of passes (before .21, real .35), and more so when the real man did. In our own matches .23 (before .17, real .38). Goals and shots the same over 300 matches.
- **Open:** two at once from within 10 m .18 of passes (before .17, real .13; X6 just fails). The user, 30 December: this waits for step 6, coordination between mates, unless a fault is found that can be checked by itself. Also open: the rest of the gap in our own matches.
- **Tried and dropped:** the option for everybody (two at once .29); picturing himself later (no change).

## Looking round before the pass (6)

Approved by the user on 30 December 2026: do our players undervalue information, overvalue watching the ball, or misunderstand what they need to know? Looked into, **brain unchanged**. Numbers: `BENCHMARKS.md` (case-specific check index), "Looking round before the pass".

- **The gap was mostly our own counting.** We counted looks of over 41 degrees from the ball; the real .44 a second is any turn of the face away. Counted from 20 degrees ours is .43, from 30 .36. With a man closer or further off it changes as with real players.
- **Undervalue information:** no sign of it. Sides that look round half as often again or nearly twice as often play no better, and at nearly twice they cut out fewer passes (480 matches beside 160 with both alike).
- **Misunderstand what to know:** no. He already looks most to the men his choice will hang on, and is not caught out by the ball coming to him.
- **Overvalue the ball:** a little. He fears it will be 16 to 28% further off after up to 1 s unwatched than it is in real matches. Putting that right moves almost nothing (.30 to .31), so it was left.
- **What would help is a better look, not more looks.** With everybody seen perfectly he plays it after .7 s, not 1.9, and .77 come off, not .71. How much one look teaches is an estimate (6.1); no evidence yet that it is wrong.
- **Open:** strikers look round more than most, real forwards least: the user, 30 December, leaves differences between positions until player roles are developed (step 7). Each look lasts .5 s, real .4.

## Risky passes (8.1, 6)

Approved by the user on 30 December 2026: do our players misjudge opponents' reach, make too little of what they don't know, overvalue the reward, or lack better passes? Looked into, **brain unchanged**. Numbers: `BENCHMARKS.md` (case-specific check index), "Risky passes".

- **The cause is mostly that he sees some men wrong.** An opponent can be first to .081 of our ground passes, .044 of real ones. When our players see everybody perfectly it is .048, with nothing else changed.
- **Reach:** what he believes fits real matches. On our pitch opponents cut out more of the balls they can reach than real ones do, so there he is too hopeful. The belief was left; the pitch's side of it stays open.
- **What he doesn't know:** he allows for it about right, a little too little for opponents not seen for a while. But he picks the pass that looks best, and that is often the one his mistakes flatter. Counting his doubt more would not pick out the bad ones.
- **Reward:** no clear sign that he overvalues it. Seeing everybody he takes about as many risks as real passers; in their own places a little more (.067 ±.008).
- **Better passes:** he has as many safe mates as real passers, or more. In about half of the risky ones no safe pass forward was on.
- **Which kind:** of 9.1 risky ones in 100, 1.7 are calculated risks, 3.3 he knew about but something clearly better was on, 4.0 he didn't know about.
- **Waits for teamwork (step 6):** mates who tell him about a man he can't see, and who show for the ball in time.
- **Next lead: safe passes.** Two thirds of what our passes lose beyond real ones is lost on balls that looked safe: .892 come off, real .966 (the open target W3, counted another way). With everybody seen perfectly .949.

## Safe passes (6, 8.1)

Approved by the user on 30 December 2026: why do passes that look safe fail more often than in real football? Keep errors of seeing, anticipating, striking, receiving and the pitch apart; don't improve his sight; document what waits for unfinished parts. Numbers: `BENCHMARKS.md` (case-specific check index), "Safe passes".

- **How it was sorted:** 1,452 safe passes, each replayed from the kick with one thing changed, and once with everything seen right and the mends together.
- **Striking and the first touch:** nothing is lost there.
- **Seeing:** the biggest part. If the receiver's side saw the ball exactly, .028 more would come off. People do misjudge a ball, so it stays.
- **Anticipating:** two faults that no human has, both in how he goes for a loose ball. His aim jumped between spots, so he set off slowly; and he kept backing off with a slow ball, because every spot further on looked a little surer. Mended, no new number.
- **The pitch:** after a goal everybody was put back, but nobody knew it, so the ball could lie untouched for seconds. Mended: they have a look round first. The first kick after a goal now always reached a mate (135 of 135).
- **What it did for the share:** almost nothing. Safe passes .916 to .918, real .977. The mends are right because the old behaviour was wrong, not because the number moved.
- **Still open (W3):** with everything seen right .951 come off. The rest is mostly opponents who get to more balls on our pitch than real ones do. That was looked into twice before. It waits for the body (legs, reach, contact) and for teamwork (step 6), so it isn't dug into again here.

## Attacks through midfield (2.3, 2.4; 3.1, 8.4)

Asked for by the user on 30 December 2026: why do our sides let attacks run through midfield? From 942 real moments in midfield ours reach the box within 25 s .39 of the time, real sides .09. Checks AA1 to AA9 are in the [benchmark evidence](BENCHMARKS.md#case-specific-acceptance-criteria-and-measurements). **One wrong belief mended, on the side with the ball. One check fails. The defending side stays open.**

- **What we saw:** ours run straight at a man in front of them (2.2 m/s towards goal with him 2 to 4 m off; real players stand off, about 0).
- **Why:** near goal he knew that a man in front gives the others time to get back. Far from goal he left it out. In real matches it cuts the chance of reaching the box by about half or more. Now he counts it there too, with the numbers he already had.
- **What it does:** 6 s on the ball is 59 m up (was 70, real 56) with 6.2 men goal side (4.4, real 7.5). The box is reached .33 of the time (was .39). More passes come off (.860 to .885, real .95), running drops from 17.1 to 15.7 km (real 13.4), shots drop by an eighth, goals stay the same.
- **What fails (AA6):** from real moments of winning it deep, the ball is up only 10 m after 7 s (was 18, real 17.5). In their own matches it is 14 m (real 17). The belief holds there too, so real players must go past that man in another way, likely with a pass or a run that ours don't see yet. That is a lead, not a finding.
- **Tried and left out:** everybody thinks he gets away much faster than his legs can (on average over play he thinks 3.9 m in .9 s and gets 2.9; from standing it is 3.5 to 4.4 and 2.3). True, but mending it alone adds 1.5 km of running, because the cost of running was fitted with the old belief. Its own step.
- **Still open, the defending side:** the man facing a runner hardly holds him up. Against the same real attackers somebody is in front within 9 m .26 of the time (real .40). When run at he thinks he will still be in front .9 s later .72 of the time, and is .36. And he wins the ball within a second .03 to .04 of the time, real .16. He weighs a tackle only against where the ball is now, not that it is coming to him. This is where most of what is left of the .33 against .09 is likely to come from; the tackling rating (D13, step 8) is not to be tuned for it.

## Why a runner gets past our defenders (3.1, 7.2, 8.4)

Asked for by the user on 30 December 2026: tell apart where they stand, what they expect, when they go in, and what the pitch lets them do. **Looked into, brain unchanged.** Numbers: `BENCHMARKS.md` (case-specific check index), "A runner and the man in front of him".

A man runs at over 3 m/s with an opponent within 2.5 m in front of him. 1.2 s later he is past him .60 of the time on our pitch, .23 in real matches. He has lost the ball .05 of the time, real .17.

- **Seeing:** not it. With perfect sight he is past just as often (.65).
- **Where he stands and what he expects:** half of it. Real men are already going back with the runner at 2.1 m/s when he is still 3 m off; ours at .9. One known reason: everybody overrates how fast he gets away, so there always seems to be time. Made to go with him (a trial, not a mend), he is passed .38 of the time. But the runner doesn't slow down, and the ball isn't won more often.
- **When he goes in:** he hardly does. Two reasons. He judges a tackle by where the ball is now, not that it is coming to him: he gives it .05, and made to go in he wins it in .14 of these meetings. And he counts the full price of leaving his place for it.
- **What the pitch lets him do:** made to go in, he wins the ball about as often as real men in these meetings. But in all his tackles he wins under half, real men two of three, and a miss leaves him standing for half a second. That is the simple stand-in for contact.
- **Tried without those two beliefs:** he goes in by himself, and the ball is lost .13 of the time (real .17). But he dives in all over the pitch: 94 won and 212 missed in 90 minutes, real 26 and 13. Not kept. With only the first belief mended nothing gets better and more tackles are missed.
- **Does it matter for attacks through midfield?** Little. From the 942 real moments the box is reached .33 now, .34 when made to go back with him, .30 when made to go in, .29 with both (each ±.02), real .09. So duels are a small part of it.

**What waits for what:** when to go in can only be judged well once a tackle comes off as often as in real football (step 8 with D13, the detailed body). Don't mend the two tackling beliefs before that. **What can be done now:** the belief about his own legs. It is wrong, it is needed to go back in time, and with it mended the box is reached .29 of the time. It needs the cost of running fitted again. Done, next section.

## What he believes about his own legs (7.2, 8.3, 8.4)

Asked for by the user on 30 December 2026. **Merged as #129 with the user's yes.** Numbers: `BENCHMARKS.md` (case-specific check index), "What he believes about his own legs".

- **What was wrong:** everybody thought he would be 3.9 m on after .9 s, and got 2.9. Most wrong from standing still and when he had to turn back. So there always seemed to be time left.
- **The mend:** he adds up what his own legs do: stop first, then gain speed, less and less. His legs are his own attributes, so a quick man and a slow man each judge their own.
- **The price of running** was set with the wrong belief, so it was set again the same way: one of ours among 21 real men should run about as fast as the man he stands in for. .0003 became .00045.
- **What it brings:** in our own matches 14.4 km a man in 90 minutes, was 15.6 (real 13.4). Goals, shots and passes hold up. Among real men he runs as they do, with the ball and without. Our defence is as long as a real one.
- **What it doesn't bring:** a runner gets past the man in front about as often (.64, was .68, real .23), and attacks from midfield reach the box as often (.32, real .09). So this belief was a small part of that.
- **Open:** a mate walks into the short pass at a kick-off (5 of 98; step 7). A few more slow balls run out of play.

## Attacking width and spatial intelligence (step 5: 2.1, 2.4, 8.3)

Asked for by the user on 30 December 2026, at `e6d66c1` (#129). **Investigation only: no brain change.** [Measurements and checks](history/testing/TEAM_SHAPE.md#attacking-width-and-spatial-intelligence-practice-pitch-21-24-83).

- The shortfall is not uniform. In matched 11v11 moments our sides are 40.9 m wide (real 47.2); after 6 s of possession 43.9 against 54.3. Deep and midfield possession are particularly narrow. Against a compact last-third block the gap is much smaller (few simulated moments).
- **#112 is not the main cause.** At the same 24 starts its merge changed width by less than 1 m and increased near support. On today's brain, removing only the recovery benefit in a scratch copy leaves settled width unchanged while pass completion worsens. Do not trade off that benefit for width.
- **Why a player comes inside:** in 72 clips with one of ours among 21 real players, wide players come inside too much, even with the same real ball and opponents. For 24 far-side clips from deep/midfield, perfect sight or removing the recovery benefit does not fix this. Removing the price of leaving his place almost removes the drift; testing its team and personal parts separately shows both contribute, the personal part particularly in midfield. The generic 4-3-3 place is what he knows, not yet the situational job of the far-side full-back/winger. Turning off this price is not a solution: it also protects team shape and recovery.
- He already understands distinct clear passing lanes, can estimate a marker following him, and weighs the cost of running. In equal-length mirrored scenes an open lane is worth more. The manager's width dial changes the price of leaving his place and the preferred direction; it does not force a run. The remaining gap is not evidence for a universal new width reward or a larger formation.
- He still has only a short look ahead, expects most teammates to carry on rather than anticipate their combinations, and knows no special job for a wide player. Ground switches are undervalued in the selected replay sample, but ordinary long ground passes are underestimated too; no isolated switch-specific correction or causal link to width is established. Later dependencies: 7.2 (revisit the existing expectation), 7.4 and 3.6 (step 6, predicting teammates, combinations, pulling others out); 4.3/4.7 and 4.9 (step 7, role and style). Recheck the same contextual width/near support/defensive protection when these are built. Do not start them under this task.

The measured mechanism is the price of leaving the generic place in the observed clips. Its correct situational replacement and the contribution of future receiving opportunities remain **provisional**. No existing threshold, formation, price, running, recovery or physics changed. Wait for user approval.

## Attacking transitions (step 5: 2.8)

Approved 30 December 2026 after #130. [New baseline and replay evidence](history/testing/TEAM_SHAPE.md#attacking-transitions-practice-pitch-28). **Findings only, brain unchanged.** The old 2.8 findings no longer describe all of the current game: in 64 fresh matches the few-defender regain share is .094 (real .124), and reaching the last third with many defenders goal side .215 (real .209). The few-defender sample is small. Five-second retention is still high in the selected uninterrupted sample.

- In controlled scenes he recognises a disorganised side and the available forward mate, sends it forward when worth it, carries when support is absent, and takes the safe outlet when a defender blocks the path. An opponent getting back reduces the value; loss cost changes with where mates can cover or recover it. The manager changes his risk judgment, not his destination.
- Same-start replays (79): slow first seconds after deep wins, especially with many defenders ahead; midfield breaks are not consistently too slow. Perfect sight in 20 deep/many starts did not resolve the gap. The old claim that all back fours rush up is not supported by this limited current replay sample. Selected real passes, the practice pitch's first touch/defending and unfinished teammate anticipation all limit interpretation.
- No demonstrated wrong belief that merits a new counter mode, bonus, timer or alteration of #112's recovery protection. Keep J2/AA6/BB5 open and revisit when the existing teammate anticipation/coordination (step 6), roles (step 7) and detailed-body evidence are ready. Do not start them here.

## Defensive line height (step 5: 2.6)

The manager's dial changes the starting point for the team's shape. A defender can still hold his place or retreat if the danger calls for it. In real attacks replayed on the practice pitch, one replacement retreated too little against runners even among real teammates and with perfect sight. Replacing everyone made the line's movement further from the real one. How far each defender should move depends partly on what he expects the other backs and the runners to do.

The [checks and replay evidence](history/testing/TEAM_SHAPE.md#defensive-line-height-practice-pitch-step-5-26) support handing that timing problem to Step 6 (3.3, 3.6, 7.4). Keep 2.6 partial. Revisit the high, middle and deep comparisons after work on shared reads and run timing. Whole-match differences between the blocks still need evidence. The pitch's simple tackle and aerial play also limit what match outcomes can establish.

## Sharing responsibility for a runner (step 6: 3.3)

[Runner coverage evidence](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#sharing-responsibility-for-a-runner-practice-pitch-step-6-33) compares 96 German starts, SkillCorner learning sequences and controls with pressure, stops and reversals. Quiet possessions expose a coverage gap. The nearest defender can change just because an attacker runs between two screened positions. The choice evidence leaves 3.3 partial pending a test that can distinguish predicted availability from a teammate actually intervening. Link to 9.3 only when the observation and subsequent movement can be timed.

## Attacking combinations (step 6: 3.6)

[Evidence](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#attacking-combinations-practice-pitch-step-6-36) from 14 learning matches, 32 practice games, 96 live second-choice restarts and 38 selected solo replays. The existing brain values freeing another player without receiving. Fewer returns in matched proxy categories do not establish that one-twos are missing (forward-moving returns 5/56 vs 49/503 German). The missing distinction is a useful future route through an intermediate receiver versus a merely reachable immediate route; a real run depends on roles, reading movement and a cost of leaving cover. Keep 3.3, 3.6, width, deep progression and defensive-line timing open. Do not add a scripted combination or repeat prior receiving tests.

## Step 6 consolidation (31 December)

**Pause (user-approved):** preserve evidence from #130–139; no further autonomous investigation, implementation, full-match runs or opening reserved data. A research-backed reversible hypothesis may now be proposed without conclusive real-world proof. Each trial still requires approval, a stated expectation and adverse controls; do not make a statistical target drive behaviour. See the roadmap for current status.

- **2.1/2.4 (#130):** broad lane and support judgment exists, width remains narrow especially in settled play. Position-price isolation reduces the far-side inward drift. Removing recovery value alone worsens passing without restoring width.
- **2.8 (#131, carried through #138):** open forward roles, opposition recovery and danger of losing it affect choices. Early deep progression remains slow (about 5.1 m less after 3 s in paired starts); midfield is a different case. Perfect sight did not fix deep/many starts.
- **2.6/3.3 (#132, #139):** manager's height changes shape, nearby players cover and can retreat; real-track defence drops too little and quiet runner lanes are open 28.2% vs 14.7% after the slot correction. Perfect vision 27.0%. Nearest-defender changes do not equal handovers.
- **7.2/7.4/9.3 (#133–138):** already extrapolates observed movement, weighs alternatives and revises action. Private pass targets removed from perception (#133). Visible body preparation and teammate signals are not implemented as meaningful cues (#134); loose-ball calls already exist (6.4). Recent acceleration reduced coordinate error, not consistently nearest-player judgment. Passing into moving players was remeasured through actual kick, first contact, control and decision time (#136–138); no recurring new defect isolated.
- **3.6/8.3 (#139):** moment value rewards freeing another player, immediate and onward choices already matter. 910 real exchange-pair proxies vs 56 in 32 practice games. Forward-moving returns 49/503 German vs 5/56 practice; the real return target considered 29/32 in second-choice restarts. Wide crossings rare in the sample; complementary timing and cover still unproved.

**Architecture distinction:** `with_it::then` already uses `moment` to picture a future holder and `Moment::worth` to weigh their possible next actions. `without_it` builds .9/1.6 s scenes for the current holder (or predicted winner of a loose ball); it values moving oneself and a partly-following marker, alternative passing routes and protection. At #139 it generally did **not** condition its own movement on a plausible, not-yet-played transfer. #140 now adds one continuously weighted possible future holder for perceived live own possession only. Do not duplicate on-ball planning or allow access to a private chosen target.

**Proposal 1 experiment and approval checkpoint (31 December):** Proposal 1 subsequently approved as an experiment only; [results](history/testing/FUTURE_HOLDER.md#future-ball-holder-anticipation-proposal-1-practice-pitch-step-6-7483) found no accepted successor in 64 starts. The user-approved [selection correction](history/testing/FUTURE_HOLDER.md#targeted-receiver-selection-correction-31-december-user-approved) identified a plausible alternative in all 64 starts but none crossed the existing .12 confidence gate; short cost rose from 94.8% to 96.8% of the tenth brain. Both gated variants reverted. [Continuous influence](history/testing/FUTURE_HOLDER.md#continuous-influence-31-december-one-approved-experiment) subsequently approved experimentally: 64/64 activations, credible judgement sensitivity 26.6× blocked relative to staying, no changed moves, 101.9% short cumulative cost. [Independent review and full gate](history/testing/FUTURE_HOLDER.md#independent-research-and-architecture-review-31-december) support retention, 97.2% of reference (91.5% base). User approved merging [#140](https://github.com/vitalvightz/cartoon-football-engine/pull/140) on 31 December as a validated judgement mechanism, not a proven match-performance improvement. Proposal 2 first experiment [results](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--one-controlled-experiment-31-december) led to reverting that trial. [User-approved teammate-only experiment](history/testing/DEFENSIVE_COVER.md#teammate-only-cover-timing--approved-targeted-experiment-31-december) preserved existing shared-screen assessment; 100.4% full gate, mixed replays. User rejected it after the causal audit; both variants archived. [Proposal 3 architectural audit](history/testing/POSITIONAL_PRICE.md#personal-place-price--mandatory-architectural-audit-before-proposal-3-31-december) recommends skipping the standalone task. No more tuning of Proposal 1.

1. **One plausible future holder (7.4/8.3) — approved as a bounded judgement mechanism.** In held-ball off-ball choices only, select a distinct plausible successor from existing `Moment::weigh` options, using success chance, relative value, preparation and travel time, not treating value as a calibrated probability. Reuse `moment`, `Moment::move`/undo and the existing uncertainty/hold scene. Blend or replace part of the late snapshot, never add a second reward on top of the same route. One extra scenario at most; no recursive search. Test matched relay with only a credible second receiving route changed, and blocked/abandoned/false-expectation controls. Then reuse #130 far-side, #131 deep starts and #139 combination clips. Watch offside, support and recovery; measure thinking cost before expansion. Research: FIFA Croatia and UEFA wide choices, Kerkez/Xavi accounts, uncertainty evidence in the testing standard. This could help counter-attacks, width, combinations and creating room, not proved to cause them.
2. **Credible cover by time, not distance (3.3/8.4) — rejected and archived.** [Original investigation](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--proposal-2-investigation-31-december-3384), [first trial](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--one-controlled-experiment-31-december), [narrower trial](history/testing/DEFENSIVE_COVER.md#teammate-only-cover-timing--approved-targeted-experiment-31-december) and [causal audit](history/testing/DEFENSIVE_COVER.md#proposal-2--adverse-replay-decision-audit-31-december) preserve the result. It corrected a narrow time ranking but did not solve shared responsibility and introduced unintended choice-spread coupling. User rejected both variants; no further corrections.
3. **Credible relief of personal place price (2.1/8.3, later 4.3/4.7) — [mandatory architectural audit](history/testing/POSITIONAL_PRICE.md#personal-place-price--mandatory-architectural-audit-before-proposal-3-31-december) recommends skipping standalone implementation.** Existing team-place relief accounts for occupied slots; a separate residual personal role cost remains. #130 identifies contribution of generic positional price to inward drift, not a recurrent failure of conditional personal relief. Wait for the approved role work if a specific missing judgement is later demonstrated; no new hypothesis or tuning now.

Treat both team/individual costs and forward alternatives as beliefs, not commands. No evidence that the five gaps share one cause. Keep the 110% cumulative limit; #140’s full paired gate was 97.2%, leaving 12.8 reference percentage points of nominal headroom, not a budget to spend unmeasured. Fix no baseline physical or legs-test issue under this paused evidence checkpoint.

## Knowing the rules

Asked by the user on 28 December 2026. The referee and the pitch **enforce** a rule. A player **understands** it when it changes what he thinks something is worth. So this is no module and no new piece of the map: each rule goes into the piece whose judgement it changes.

**What our players know now** (read in `practice/`, 28 December):

| | Pitch enforces it | Player understands it |
|---|---|---|
| Offside | Yes, when the ball is played | Yes, as well as he can see it: who is past the line, how sure he can be, and that he may not touch it if he was. But he believes it at throw-ins and goal kicks too |
| Whose restart it is | Yes | Yes |
| Keeper may not handle a mate's pass or throw-in | Yes, by not letting him, so there is never an offence | No. Nor does he picture that the ball is safe in his hands |
| Fouls, cards, advantage, walls | No: there are none on the practice pitch | No |
| Score and time left | No | No |

The main game has some of it as chances to roll: `discipline.temptation` counts a yellow card, the score and the minute. That is not the brain, and is not to be copied into it.

**Where each goes:**

| Rule | What he has to understand | Piece | Step |
|---|---|---|---|
| Offside: when to play it, when to run | How sure can I be that he is onside? | 8.1, 8.3, 3.4 | 4: done, see below |
| No offside from a throw-in, goal kick or corner | It isn't true now, so I can stand further up | 5.1, 5.2, 5.3 | 7 |
| Goalkeeper handling and back-passes | In my hands it is safe. May I pick this up: who played it, and did he mean it for me? | 4.1, with 8.1, 8.2 for the passer and 8.4 for the man closing down | 7 |
| Free kicks and walls | From here they can score, and we may stand no nearer than 9.15 m: what do our bodies cover? | 5.4 | 7 |
| Fouls and cards | What a foul costs me, what a second yellow costs us: part of the price of a tackle | 8.1, 8.4, with 10.4 | 8, after the practice pitch has fouls |
| Advantage | It isn't over until the whistle. He plays on now until a restart is shown, so mostly there already | 8.6 | 8, with fouls |
| Score and time left | What a goal, either way, is still worth | 1.5 for the manager, 8.1 for the player | 8 |

**The referee is not in this table**, for he is not a player. What he sees and decides comes in Phase 8 of the [master roadmap](MASTER_ROADMAP.md#phase-8--human-behaviour-and-match-realism), once physical fouls are reliable evidence. What a player fears a referee will see is his own guess (10.4), never the chance the referee really uses.

The checks for goalkeeper handling, cards and the referee are written down, not run: "Knowing the rules" in `BENCHMARKS.md` (case-specific check index).

**Mistakes** come from what he saw, how well he expects, concentration and judgement, which already differ from man to man. No "knows the rules" rating: professionals know them, and get it wrong because they misjudge. Whether experience needs its own effect is for 10.1, step 8.

**Offside first, because it was going wrong** (29 December). A side was caught about 11 times in 90 minutes, real 1.7: 1.4 when step 4 was merged, 5 after short options, 8 after marking. The pitch's calls were all right (141 judged again). Our sides play to men near the line three to four times as often as at step 4, and that showed three wrong beliefs that were there all along:

1. **The main one.** He pictured every mate who stood past the line as back onside by the time he kicked it. Of real men 1.5 to 3 m past it, all still are .2 s later, .84 after 1 s, .51 after 2.4. Mending this alone took it from 13.6 to 5.6 on the same matches.
2. **A man who had been past the line when it was played ran to the ball all the same** (18 of the 33 left). Now, when a mate plays it, each man judges the chance that he and each mate were past the line, and the race for the ball is worth that much less to him.
3. **The passer took where he thinks men are as certain.** Now a pass to a man close to the line is worth less, by the doubt he already carries: how long since he looked at him, and at the man who makes the line.

No rule tells anybody to stay onside, and nobody is given the real line. Now about 3.3 a side; passes to men near the line are as many as before. Checks Q1 to Q7 in `BENCHMARKS.md` (case-specific check index).

**What is left, and where it belongs.** Real averages are for comparing, not targets, and parts of the game that aren't built yet push both of these numbers. So neither is tuned here (user, 29 December):

| | Now, real | What is known | Look at it again with |
|---|---|---|---|
| Offsides, a side in 90 minutes | 3.3, 1.7 | The calls left are mostly men 1 to 2 m past the line. Nobody has worked on how a runner times his run, or on a whole line stepping up | 3.6 and 8.3 (step 6), 2.6 (step 5). Offside at throw-ins and goal kicks: 5.1 to 5.3 (step 7) |
| Running, km in 90 minutes | 15.4, 13.4 | It grew as the game got faster: 13.7 after marking, 15.0 after forward play, 15.4 now (some of that is chance). Among 21 real men one of ours ran about as they do (8.9 km/h, real 8.7, measured after marking), which points at our whole matches rather than at his own choice; not proven | The game's tempo: 2.2, 2.4, 2.8 (step 5). What tiredness costs him: 10.3 (step 8) |

Small faults in the pitch itself, for step 7: it lets every restart off offside, the kick after an offside and the keeper's throw too, where the law lets off only goal kicks, throw-ins and corners. Opponents aren't kept 9.15 m away. There are no free kicks for fouls yet.

## Research behind it

- **Check a simulation of many deciding agents at several levels at once**, not only the total: Grimm and others 2005, 10.1126/science.1116681 (abstract read).
- **Test skills in situations like the real one:** Pinder and others 2011, 10.1123/jsep.33.1.146 (abstract read).
- **Skilled players use different clues near and far from the ball**, so reading play can't be checked by one test: Roca and others 2013, 10.1123/jsep.35.2.144 (abstract read).

They support the way of working. The order itself rests on our own tests and judgement.

## How sure is this

The passes were **chosen** by real players, so they are easier than average: read across a row, not as pass completion in matches. Everyone was placed as he stood and the pass struck at once. Running directions are real; which way each man faced is a guess.
Goals and offsides swing too much between batches to use. Status letters are a judgement from the code, tests and results, not a score. Play it back with `python3 -m practice.replay`; the first scripts are on branch `claude/replay-tools`.
