# Layer 2 on the practice pitch: results

24 December 2026. Two sides of eleven, 4-3-3, everyone rated 75, running, seeing and choosing at once, unless a row says otherwise.
Simple bodies, so this is **evidence about thinking, not proof about the finished game**. What each run should show was written in
`experiments.py` before it ran. ± is twice the standard error. Shots, goals and km are scaled to 90 minutes, with the ball almost always in play.

One measure was changed after seeing results: sliding and shape leave out the first half minute, because a kick-off puts everyone in his
own half, and sliding is measured two seconds after the ball. The back line is measured with the ball in the middle of the pitch.

## What worked

| Expected | Came out |
|---|---|
| The side slides with the ball, over .2 m for each metre | **.32**, with no rule that says slide |
| About 40 m wide without the ball | **43 ±1** |
| No drift, turning or stretching over ten minutes | Turned −0.2 then −0.9 degrees (±1.3), size 1.11 then 1.09 of the plan, likeness to it .95 then .96 (1 is perfect) |
| Higher dial, higher back line | **23, 31, 35 m** from goal at .1, .5 and .9 (±2 to 3) |
| Managers look different | Counter defends deepest (23 m), all-out highest (36 m) and widest (49 m) |
| Expecting your marker to follow you changes how you run | A little: 17% ±2 of runs go away from the ball with it, 13% ±2 without. It didn't help the attack (see below) |
| Markers get pulled along | A marker within 8 m comes about half the way with a runner |
| Seeing everything helps | Passes that find a team-mate .85 against .75, half as many changes of mind |
| Tired sides cover less ground | 10.3 km against 13.2 |
| A new system spoils the shape | 48 m wide against 43 |
| Better players win it back sooner and make more chances | 85s against 65s: 7.5 s against 9.3, 62 shots against 8 |
| Equal sides share the ball | .52 ±.05, after the kick-off has worn off |

## What failed

| Expected | Came out |
|---|---|
| **A normal number of goals** | **About 6 a side (±3.5), from 28 shots (±8).** Real: about 1.4 from 12, though with the ball in play for only about an hour. In another run a quarter of shots had only the keeper in front |
| Making room for others helps the attack | No sign of it: 25 ±10 shots with it, 36 ±12 without, and no wider. A first run said the opposite (45 against 21), but fresh seeds didn't bear it out |
| **Covering for someone out of place** | **Nobody closes the gap.** 25.2 m with him gone and 25.2 with him there, over four seconds |
| 27 to 41 m long without the ball | 41 ±2: at the long end |
| Much wider with the ball, about 52 m | 46 ±1 |
| Fewest shots against a deep block | No difference at all (47, 41 and 42, ±16) |
| Keep-ball side passes most, and shortest | It doesn't stand out |
| Better players keep the ball more | .52 against .48 (±.05): no clear difference |
| Tired or unfamiliar sides slide less | They slide the same |
| Losing your voice hurts | No clear difference |

Also seen: too many tackles (about 170 won and 250 missed in 90 minutes, both sides together), few long balls (2 to 7%), and too much running
(13 km). Players turn back on themselves about 7 times a minute; half that when they see everything, so part of it is honest doubt.

## What that means

- **Shown to work:** shape, sliding, height, and steadiness over time. Players do make a few more runs away from the ball when they expect to be followed.
- **Still open:** breaking a side down (2.5), making room for others in a way that pays, covering, and making a deep block hard to beat. The open goals look like defending in small
  groups, which is layer 3: who presses, who covers, who tracks a runner. That is a guess until it is tried.
- **Not tested here:** anything with full bodies.

## Cost

22 players thinking about 2.2 times a second each, .47 ms a thought: **about two minutes of thinking for 90 minutes of football** on one core. That
is about 17 times the first sketch's estimate, because each man now imagines what others will do about it.

## Faults found on the way, and what fixed them

- Nobody met passes: each left it to somebody else. Now the nearest knows the others can see it is his.
- Old shouts of "mine!" were still believed for the next ball. A shout is now only about the ball it was for.
- Players about to pass didn't turn to face it, stood still and got tackled. Passes finding a team-mate went from about 65% to 80% in the same test.
- Small, steady reasons to move never won. Doubt now builds up beside how much is at stake, not in goals.

## How sure these numbers are

Most rows are 12 to 40 runs of 90 seconds; the ten-minute check is four runs. The weights in `mind.hpp` were set by watching and by some of these same
numbers, so they are estimates. `goals` and `runs` were run on seeds
never used before, and that overturned one result. The other rows still need the same check, with new line-ups too.
