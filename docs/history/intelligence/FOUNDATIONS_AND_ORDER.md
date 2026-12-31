# In what order do we build the brain?

Historical evidence migrated from [PLAYER_INTELLIGENCE_ORDER.md](../../PLAYER_INTELLIGENCE_ORDER.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PLAYER_INTELLIGENCE_ORDER.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).


**Agreed by the user on 28 December 2026.** How far we are is in the [roadmap](../../MASTER_ROADMAP.md), "In hand". Numbers are the pieces in `PLAYER_INTELLIGENCE_MAP.md`: the 12 layers and all 67 pieces stay as they are; only the order of work is new.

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
