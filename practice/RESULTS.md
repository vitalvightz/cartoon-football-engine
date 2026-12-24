# Layer 2 on the practice pitch: results

24 December 2026, second version. Two sides of eleven, 4-3-3, everyone rated 75, unless a row says otherwise. Simple bodies, so this is **evidence
about thinking, not proof about the finished game**. ± is twice the standard error. Shots, goals and km are scaled to 90 minutes with the ball always in play.

## The short version

**This version is not better than the first one overall.** Several real faults are fixed and players move more like real ones, but the side without the
ball protects its goal worse, so there are too many shots and goals. One overall score of the distance from real football (lower is closer), on four
sets of seeds neither version was set by, 32 runs of two minutes each:

| Seeds from | First version | This version |
|---|---|---|
| 30001 | .256 | .391 |
| 40001 | .259 | .363 |
| 50001 | .306 | .333 |
| 60001 | .293 | .332 |

The score is a plain average over 22 measures, chosen by hand. It is a guide only: a game that has stalled can score well.

It is kept because its parts are measured, not guessed, and because it shows where the fault is. The first version is commit `0b16ddd`.

## Beside real football

Real: seven German first and second division matches (`real.py`). Fresh seeds, 48 runs.

| | Real | First version | This version |
|---|---|---|---|
| **Closer now** | | | |
| Wide / long without the ball, m | 36.8 / 32.7 | 42.0 / 41.6 | 34.4 / 33.0 |
| Long with the ball, m | 35.6 | 41.1 | 35.3 |
| Keeps going his way for 2.4 s at 18 to 25 km/h, m | 10.8 | 6.9 | 10.0 |
| Changes of side an hour | 268 | 349 | 243 |
| Tackles won (real: 26 tried) / men beaten (real: 13) | | 84 / 108 | 33 / 53 |
| **Further away now** | | | |
| Wide with the ball, m | 46.0 | 47.6 | 41.8 |
| Defenders goal side of a man running with it | 4.8 | 4.0 | 2.7 |
| Km over 20 km/h | 1.45 | 1.3 | 2.9 |
| Carries over 25 m, an hour | 4.9 | 4.6 | 16.1 |
| Passes a side | 680 | 683 | 494 |
| Passes that come off | .78 | .80 | .72 |
| Shots / goals a side | 20 / 2.1 | 27 / 9.4 | 52 / 16 |

**The shape rows are not proof.** The places players are told to aim for were set from these same seven matches, so matching them only shows that players
go where they are told. With the ball the places were also made a little wider than real lines are, to bring the whole side nearer to real width.

## Why there are too many goals: defenders hold their place while the danger is behind them

When a shot is taken, only 1.1 of the ten outfield defenders are nearer their goal than the ball is. On 48 fresh runs:

| | Goal side, ball 20 to 45 m out | Goal side at a shot | Shots | Goals | Passes |
|---|---|---|---|---|---|
| Real | 5.3 ±.3 | not measured | 20 | 2.1 | 680 |
| As it is | 2.9 ±.3 | 1.1 | 54 | 10 | 495 |
| His place matters a quarter as much | 4.7 ±.4 | 3.3 | 31 | 5 | 354 |
| Running costs nothing | 3.5 ±.1 | 1.4 | 43 | 6 | 532 |

So it is mostly what they **value**, and only a little unwillingness to run. Turning that one weight down was **not** kept: it was picked after seeing
results, and it costs passes. A likely cause, not yet tested: the pull of a man's place grows with what the attack looks worth, so when danger rises the
pull rises with it and never loses.

## The experiments

What each should show was written in `experiments.py` before it ran, and has not been changed.

| Expected | Came out | |
|---|---|---|
| Slides over .2 m for each metre of the ball | .29 (real .41) | yes |
| No drift, turning or stretching in ten minutes | turned .1 then −.2 degrees, size 1.14 and 1.14, likeness .97 and .97 | yes |
| 27 to 41 m long without the ball | 32.6 ±.8 | yes |
| Higher dial, higher back line | 38.4, 40.9, 43.9 m (±2) | yes, but a smaller difference than before (23, 31, 35), and high even for a deep block |
| All-out highest and widest | 44.4 m and 44.5 m wide, level with keep-ball on width (44.1) | partly |
| Counter defends deepest | 38.5 ±2.0 against 38.7 for balanced | **no** |
| Keep-ball passes most and shortest | 546; all-out 563 | **no** |
| Fewest shots against a deep block | 50, 47, 66 (±15 to 21) from deep to high | **no** clear difference |
| About 40 m wide without the ball, 52 with | 35 and 41. Real is 37 and 46, so the expectation was too wide | **no** |
| Covering: neighbours close the gap by over 1 m | 22.3 ±.7 with him gone, 22.4 ±.6 with him there | **no** |
| Runs go away from the ball, more when a marker will follow | .16 ±.03 with that belief, .20 ±.03 without | **no**: the first version's small effect did not come back |
| Markers are pulled along | .56 ±.04 of the way | yes |
| Seeing everything helps | passes .77 ±.05 against .73 ±.05 | no clear difference |
| Losing your voice hurts | .74 against .73 | **no** |
| Tired sides cover less ground, slide less, keep shape worse | 11.6 km against 14.2; the rest the same | partly |
| A new system spoils the shape | 42 m wide against 35 | yes |
| Better players keep it more, win it back sooner, score more | 85s: 89 shots against 17; the ball .50 each; back in 11.7 s against 11.4 | partly |
| Equal sides share the ball | .49 ±.03 | yes |
| About 12 shots and 1.4 goals a side | **58 ±10 and 13.1 ±4.5** | **no** |

**On covering:** the same question was asked of the real matches, with a centre-back 6 to 10 m ahead of the men either side of him. Their gap changed by
+.7 m ±2.9. That is only eight sides, too few to say whether real defenders close it or not. The 1 m was my guess, not a finding. It stays failed and open.

## Where each part comes from

| Part | Standing |
|---|---|
| Ball in the air and on the grass; ratings, formations, tiredness | the game's own, tested beside it |
| Running, stopping, turning | set against the real scales in `TESTING_STANDARD.md`. At 65 the 10 m, 20 m, stopping and top speed are within the usual spread. **Slow side:** the first 5 m (1.11 s against 1.03 ±.05), the 505 (2.48 against 2.31 ±.15), and stopping at 50 (3.95 against 4.87 ±.70) |
| Worth of having the ball, risk of losing it, shots, pass timing, how stale a glance gets, the keeper's place, the side's places | fitted to the seven matches, so those matches can't prove them |
| Doubt that eases the longer he waits (urgency) | from research (Cisek and others 2009, doi 10.1523/jneurosci.1844-09.2009); the 3 s is an estimate |
| Every weight in `mind.hpp`; how fast the nearest man may come (7 km/h faster than now) | estimates |
| Tackles, first touches, saves | stand-ins, for this pitch only. The brain is never told the outcome |

About 20 settings were tried on seeds from 5001 while this version was made. That is why only the fresh seeds are used to judge it.

## Cost

22 players, 2.2 thoughts a second each, .28 ms a thought: **72 s of thinking for 90 minutes** on one core. The first version took about twice that.

## Faults found on the way, and what fixed them

- The keeper stood on one spot, about 3.7 m off the line from ball to goal. Now he stands where real ones do.
- A man on the ball with nobody near could wait for ever: he thought waiting was free and that nobody would come. Now waiting is worth what he could do next, less the
  time lost; others may come faster than they are coming now; and doubt eases with time. The longest spell without a touch fell from about 100 s to 15 s.
- Players aimed for the average place of real sides, which includes the time real sides are still on their way. Now it is where they settle.
- Nobody met passes: each left it to somebody else. Now the nearest knows the others can see it is his.
- Old shouts of "mine!" were still believed for the next ball. A shout is now only about the ball it was for.
- Players about to pass didn't turn to face it, stood still and got tackled. Passes finding a team-mate went from about 65% to 80% in the same test.
- Small, steady reasons to move never won. Doubt now builds up beside how much is at stake, not in goals.
