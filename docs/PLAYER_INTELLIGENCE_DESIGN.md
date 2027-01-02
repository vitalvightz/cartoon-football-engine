# Player intelligence: design for C++

**Status:** draft for review, 24 December 2026. No engine code has changed. Building waits for phase 10 of the C++ plan.

This turns `HUMAN_PLAYERS_PLAN.md` (what a player sees, remembers, predicts, judges and does) into something that can be
typed into C++ with few decisions left. It adds what that plan lacked: **team tactics**, **shared calculations** and
**test situations**. The research on perception stays in that file and is not repeated.

Numbers are labelled **measured** (football), **tested** (tried here, see "What I tried"), **borrowed** or **guess**.

**Done, from the TV camera:** defenders step out when it is worth it and hold when it isn't; the player nearest the ball
presses while the others visibly cover; players sometimes get it wrong, for a reason you can see.

> **Being replaced, layer by layer, from `PLAYER_INTELLIGENCE_MAP.md`.** Where they differ, the numbered layer files win. Already out of date
> here: `TeamPlan` (see layers 1 and 2), and "Leading or trailing changes `risk`" (managers have no rule about the score).

## The idea in short

1. **One mind, used by all 22.** Same code for a keeper, a striker and a full-back. They differ in ratings, role and what they have seen.
2. **Share the formula, never the answer.** Six small calculations do every job. Each player runs them on *his own* picture.
3. **Make cheating impossible to compile.** Deciding code never receives the real world, so it cannot leak it.
4. **Tactics change what a player wants, not what he knows.**

## The loop

```
real world ──look──> his picture ──guess──> options ──worth──> choose ──> intention ──> body and ball physics
 (exact)             (private)                          ↑
                                       team plan (known to his whole side)
```

He thinks again only when a look surprises him, he gains or loses the ball, or his plan runs out. Otherwise he carries on.

## The data

Fixed-size arrays, no pointers, nothing allocated during a match. Indexes 0-21 are players, 22 is the ball.

```cpp
struct World   { double x[23], y[23], vx[23], vy[23], gaze[22]; double ball_z, ball_vz; };  // the truth
struct Picture { double x[23], y[23], vx[23], vy[23]; int32_t seen[23]; double ball_z, ball_vz; };  // one per player: as last seen, and the tick
struct Self    { int me, team, role; double x, y, vx, vy, facing; Legs legs; Ratings mind; };  // he knows his own body exactly
struct TeamPlan{ double home[11][2]; double line, press, width, risk, patience; int8_t cover[11]; };  // one per team
struct Option  { Kind kind; int who; double x, y, when; };              // pass, carry, shoot, press, cover, hold, run
struct Mind    { Picture sees; Option doing; int32_t look_at, think_at; uint32_t choices; };
```

| Only this function | may read | and writes |
|---|---|---|
| `look` | `World` | his `Picture` |
| `think` | `Self`, `Picture`, `TeamPlan` | his `Option` |
| `act` | `Option`, `World` | the body's intention, as today |

`World` lives in a header that the thinking files do not include. A leak is then a compile error, not a bug to find later.
This is the biggest gain from writing it in C++ first.

**Chance** in the practice brain is seeded by match, player, look epoch (`choices`), and the purpose of the draw. Each candidate has a semantic slot (receiver/variant, run direction/distance, current task, etc.), not its index among the options that survived filtering. A hypothetical reception does not consume another draw from the live mind. Equivalent executable options count once, including a pass led into the same clamped destination. Reordering candidates or adding one must not reassign the other draws; changing actual beliefs can still change decisions. The Gumbel, ability scaling, median-based spread of distinct options, persistence and urgency are unchanged. The world's separate perception/execution randomness is unchanged. [Experimental evidence and limitations](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/DECISION_UNCERTAINTY.md#decision-variability-and-reset-aware-leg-judgement-31-december).

## The six shared models

| Model | Question | Used for | Replaces |
|---|---|---|---|
| `look` | What does he see now? | Everything | Direct reads of the real players |
| `carry_on` | Where is someone he last saw a moment ago? | Marking, passing, pressing | The same |
| `ball_ahead` | Where does he think the ball is going? | Chasing, keepers, receiving | `forecast_ball` in planning |
| `soon` | How soon can that player be there? | Pressing, passing lanes, marking, runs, keepers, space | `earliest_reach`, `player_arrival_time`, `lane_margin` and `_cover_time` **in planning** |
| `worth` | What is it worth, and what if it fails? | Every choice, attacking and defending | `route_value`, `shot_value`, support scoring |
| `choose` | Which one does he pick? | Every choice | The separate choosing rules |

`earliest_reach` stays in the physics, for guiding a foot onto a ball already arriving.

**1 and 2 below are the first design. What is built now, and why: `PLAYER_INTELLIGENCE_PERCEPTION.md`.**

### 1. `look`
In view if within 100° of where his **head** points (today's `FIELD_OF_VIEW`). Seen: copied into his picture, for as many
players as his vision takes in, nearest the ball first. Not seen: left
as it was. Bodies do not block sight in the first version, which needs an extra check per pair: add it only if it shows.

### 2. `carry_on`
Position + velocity × time since seen, for up to 2.3 s (today's `MEMORY`). After that he falls back on where that role would
normally be. Better **anticipation** makes the second guess better, not the first.

### 3. `ball_ahead`
As built on the old branch: it carries on as last seen, slowing by a share of the true 0.43 per second that depends on his
reading of the game. He is unsure by 0.15 m for every metre ahead (**guess**). He never foresees swerve.

### 4. `soon`, the one that saves the most
Football research uses this same quantity for passing [1], space [2] and pressure [3]. So one function can serve all three.

```
react:   he keeps moving as he is for his reaction time
turn:    speed the wrong way is braked off first; sideways speed costs half the time it takes to kill
run:     t = top/a · ( acosh( e^(a·d/top²) · cosh θ ) − θ ),   θ = atanh(speed towards it / top)
```

The last line is the exact answer to the engine's own running law, `a·(1 − (v/top)²)`, so nothing needs stepping through
240 times a second. For the player himself use his real legs; for others, an ordinary runner's until he has seen better.

**Being unsure.** Chance of being there by time T is `1 / (1 + e^(−1.81·(T − soon)/s))`, with s = 0.45 s [1] to 0.54 s [2]
(**measured**, Premier League and other tracking data). It replaces today's separate 0.25 s guesses in `route_value`.

**Known limits.** It is for running *through* a point. Pulling up at one takes longer, and it is about 0.5 s too hopeful
there, so add a stopping term, checked the same way, before it is used for marking or closing down.

### 5. `worth`
One shape for every choice, today's `route_value` with the special cases removed:

```
worth = P(works) · good  −  P(fails) · risk · harm  −  effort
```

| | Good | Harm |
|---|---|---|
| Pass, carry | Threat there (`pitch_value`) | Their threat from there, more if few of his side are behind the ball |
| Shot | A goal is 1 | As above |
| Press, tackle, intercept | The threat it ends, plus his own side's threat with the ball | The threat he opens **if beaten**, unless a mate can cover |
| Cover, hold | The threat that is no longer open | None: that is why it is the default |

"A mate can cover" is `soon` again: can he be goal-side before the attacker? So **the last man holds and the striker gambles
without a rule saying so**. A beaten striker costs almost nothing; a beaten last man costs a clear run at goal.

### 6. `choose`
Usually the best option, sometimes a lesser one, more often when the options are close (today's softmax). **Decisions** sets
how sharp he is. He sticks with what he is doing unless something beats it by more than he is unsure of, so nobody twitches.

## Team tactics

`TeamPlan` is the one thing a side shares, because they have trained it. It holds **no positions of real players**.
It is rebuilt when the manager changes something or the ball moves to a new zone, not every tick.

| Instruction | The one thing it changes | Never changes |
|---|---|---|
| Formation, line, width | `home`: where each role belongs for this ball position (`physical_shape` today) | How well anyone sees |
| Pressing | How far from `home` it is free to go | Whether he can get there |
| Directness | `risk` in `worth` | The chance a pass works |
| Tempo | `patience`: how long waiting for something better is acceptable | Decision quality |
| Leading or trailing | `risk`, late on | Legs |

Each acts once. Leaving `home` costs effort, so discipline is a price, not a wall. **Teamwork** sets how much he feels it.

### Pressing, without a script
A trigger is something visible that raises the chance of winning the ball. `worth` already picks these up:

| Trigger | Why it works by itself |
|---|---|
| Heavy touch | The ball is further from the carrier's feet, so `soon` favours the presser |
| Slow or long pass | More time in flight, so more pressers can arrive with it |
| Receiver facing his own goal | He threatens less while turning, so being beaten costs less |
| Near the touchline | He has fewer ways out, so fewer covers are needed |

**Who goes:** each judges for himself. If he sees a mate who looks sooner, pressing is worth less and covering more. So one
goes and the others cover, but two can go, or both can wait: real mistakes, visible on TV. `cover` in the plan says whose
job is next, which cuts these down for a well-drilled side.

### Losing the ball
- **Counter-pressing** needs no mode. Just after a loss the nearest players are close, so pressing scores well.
- **Bundesliga check:** with more players than the opponent within 10 m, sides won it back inside 5 s 36.2% of the time, against 30.2% with fewer [4]. A direction to match, not a target to tune to.
- **Players staying back:** coaches describe the deepest defenders staying to stop a counter; they outnumbered attackers by 1.69 ± 1.00 [5]. This should come from `harm`: with nobody behind, losing it costs more.

### Compactness: a common belief to leave out
In 153 Bundesliga matches, whole-team compactness hardly differed between successful and failed defending. Only the **five
players nearest the ball** were tighter, and the effect was small [6]. So nothing rewards a compact team. It should appear near
the ball because players there cover each other. A high press also has a price: in an 11 v 11 experiment with youth players it stretched
the team and allowed more penetrating passes [7].

## The five unbuilt steps

| Step | How it works here | You'd see |
|---|---|---|
| **Shoulder checks** | An option like any other, worth more the older his picture of whoever matters. Taken while the ball travels. Target 0.44 a second, fewer under pressure (**measured** [8]) | Heads turning before the ball comes |
| **Risk against reward** | `worth` for defenders, above | Last man holds, striker gambles |
| **Reading the kicker** | Before the kick he may use only facing, run-up and planted foot. The guess firms up in the last moments: keepers did better **not** trusting the run-up, which deception exploits [9] | Stepping in early, or sold the wrong way |
| **Passing from his own picture** | Same options as today, judged with `carry_on` and `soon` | A pass to where a mate was a second ago |
| **Keepers** | Same mind. Coming for a cross is `worth` with a large `harm` | Coming and not getting there |

## Which rating does what

One rating, one place in each model. Everything not listed stays as in `HUMAN_PLAYERS_PLAN.md`.

| Rating | Its place |
|---|---|
| Vision | How many players one look takes in, nearest to the ball first |
| Anticipation | How passes slow; where unseen players will be; reading the kicker |
| Decisions | Sharpness in `choose` |
| Concentration | How reliably he looks when he meant to, late on |
| Positioning, off the ball | How close his `home` is to the right spot |
| Teamwork | The price of leaving `home`; how much he uses what he knows of his mates' jobs |
| Composure | Technique under pressure only, in the physics |

Reaction time becomes nearly the same for everyone, so anticipation is not paid twice.

## What it should cost

**Tested** in a scratch C++ program on this machine, one core, no special tuning:

| | Time |
|---|---|
| One look at everybody | 0.05-0.07 µs |
| One `soon` | 0.06 µs |
| One decision: 40 options, each raced by all 22 | 60 µs |
| All the pictures together | 18 KB, small enough for the processor's fast memory |

If all 22 weighed 40 options four times a second, that is about 5 ms a second of football, or **about half a minute per
match** (**estimate**). The C++ plan allows 10 minutes for everything. It leaves out `worth`, which is mostly table lookups.

- **No stored answers.** `soon` is cheap enough to work out again, so nothing goes stale or leaks between players.
- **Spread out.** Players look on different ticks, so the work never bunches up.
- **Skip early.** Leave out rivals too far away *in his picture* to matter.

## What I tried

The formula against the engine's own forecast (`player_arrival_time`), for random players rated 35-95, runs of 1-30 m,
standing or up to 85% of top speed, any direction. Throwaway scripts, not in the repository.

| Running through the point | Typical error | Right about who is first* | Python time |
|---|---|---|---|
| Today's forecast | - | - | 9.7 ms |
| `soon`, engine as it is | 0.60 s | 89% | 0.01 ms |
| **`soon`, with the fault below fixed** | **0.13 s** | **98%** | 0.01 ms |
| Usual research shortcut: 0.7 s, then a flat 18 km/h [2] | 0.75 s | 88% | - |

\* Two random runs whose real times differ by more than 0.25 s. 1,454 runs with the fix, 2,894 without.

## A fault found on the way: fix it before the baselines

**A player starting from rest loses about a second over 10 m unless he runs in certain directions.**

| Direction, from straight up the pitch | 0° | 5° | 20° | 45° | 70° | 90° |
|---|---|---|---|---|---|---|
| Today | 2.41 s | 3.48 s | 3.45 s | 2.41 s | 3.45 s | 2.41 s |
| With the fix | 2.41 s | 2.41 s | 2.41 s | 2.41 s | 2.41 s | 2.41 s |

- **Cause:** `step_player_si` in `movement/stepping.py` limits how fast he speeds up but not how far he turns, so at walking pace a tiny rounding error grows a few hundred times over every tick until he wobbles.
- **Affects:** forecasts that use a player's own limits, as match players do, and movement with the usual body. The full body is right already, because the cure is there under `if live:`. So with the full body on, players are **planned** to be slower off the mark than they really are.
- **Checked on whole players too**, 60-rated over 10 m: usual body 2.15 s at 0° and 3.28 s at 20°, both 2.15 s with the fix. Full body 2.49 s either way.
- **Fix:** always do what `if live:` does. In a scratch copy all 57 tests in `tests.test_movement` still gave the same result. Nothing else was run.
- **Why now:** phase 5 of the C++ plan moves exactly this function and records 400 of its forecasts as correct.

It will change matches that use physics, so their baselines must be recorded after it, not before.

## Test situations

Each is a starting position, repeated over many seeds, and a check on **how often** something happens. They are written as
data, so Python can draw them and C++ can run them. Shares marked * are guesses: fix them, with ratings and reasons, in
the owning [benchmark evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/BENCHMARKS.md#case-specific-acceptance-criteria-and-measurements) before running.

| # | Situation | What should happen |
|---|---|---|
| 1 | Winger isolated, full-back 5 m off | Quick winger mostly attacks him; slow one mostly waits for support* |
| 2 | Same, second defender 4 m behind | Fewer take-ons than in 1 |
| 3 | Last man, striker running at him | Holds and backs off; rarely dives in* |
| 4 | Same defender, two mates behind him | Challenges more than in 3 |
| 5 | Striker pressing a centre-back, side set to press | Goes. Same scene with pressing low: goes less |
| 6 | Heavy touch in midfield | Nearest defender steps in; with a clean touch he doesn't |
| 7 | Pass played back to a full-back facing his own goal | One presses, the next covers inside |
| 8 | Ball lost with three close by, then with one | Three: counter-press. One: drop |
| 9 | Pass rolling between two mates | Usually one takes it; now and then both go or both wait |
| 10 | Striker drifts behind a centre-back who has not looked | Defender acts on where he **was** |
| 11 | As 10, but move the striker without the defender seeing | Defender's choice is **identical** |
| 12 | Free man on the far side, passer never looked | Never picked. After a look: sometimes |
| 13 | One goal up, 85th minute, against level in the 20th | Safer passes, same accuracy |
| 14 | Cross 6 m out, crowd, then no crowd | Keeper comes more often without the crowd |
| 15 | Kicker shapes one way, plays the other | Good readers are fooled later and less often, never not at all |

Two more are software checks, not football: the same seed gives the same choice, and **turning a run in
open space by any angle changes nothing**. The second would have caught the fault above.

## Building it in C++

`native/mind/`, one file per model; each includes only those above it.

| Order | File | Finished when |
|---|---|---|
| 1 | `soon` | Within 0.2 s of the C++ forecast for a typical run, including stopping |
| 2 | `look`, `carry_on` | Situation 11 passes |
| 3 | `ball_ahead`, chasing | The 19 checks in the old branch's `tests/test_chase.py`, moved over, pass |
| 4 | `worth`, `choose`, defenders | Situations 3, 4, 6, 9 |
| 5 | `plan` | Situations 5, 7, 8, 13 |
| 6 | The player on the ball | Situations 1, 2, 10, 12 |
| 7 | Reading the kicker, keepers | Situations 14, 15 |

After each, delete what it replaced, time a passage and watch it from the broadcast camera. Orders 1 and 2 need nothing from
the rest of phase 10.

**For the migration:** `plan_pursuit` and `pursue_loose_ball` (`physics/reach.py`) are replaced at order 3. Phase 7b need not
redesign or tune them; if the engine must run between phases 7 and 10, move them as plainly as possible.

## Questions for you

1. **How strictly should players obey the manager?** I suggest a price: good players sometimes break shape for a good reason. The alternative is a hard limit, which looks tidier and more robotic.
2. **Should players shout?** I suggest leaving it out at first. A shout could later add one player to a mate's picture.

## Not known

- How big `worth`'s harm and effort should be. These need tuning in play, and are the likeliest thing to take time.
- Whether 40 options is enough or too many.
- Whether `soon` is good enough near contact, where bodies block the way. It ignores them.

## Sources

Read as abstracts and extracts, not whole papers, except where already in `HUMAN_PLAYERS_PLAN.md`.

1. Spearman et al. 2017, *Physics-based modeling of pass probabilities in soccer*. https://static.hudl.com/craft/downloads/SSAC17-Physics-Based-Modeling-of-Pass-Probabilities-in-Soccer.pdf
2. Spearman 2018, *Beyond expected goals*. https://static.hudl.com/craft/downloads/SSAC2018_Beyond_Expected_Goals.pdf (the 0.7 s is from later write-ups of the model)
3. *Quantifying defensive pressure on the ball carrier in soccer based on minimum arrival time*, 2026, 306 J1 League matches (not yet peer reviewed). https://arxiv.org/abs/2606.09452 . The motion model it uses was checked against tracking data: Narizuka et al. 2023, https://doi.org/10.1038/s41598-023-27999-1
4. Bauer & Anzer 2021, counter-pressing in the Bundesliga, model trained on 97 matches and applied to six seasons. https://doi.org/10.1007/s10618-021-00763-7
5. Forcher et al. 2023, rest defence, 153 Bundesliga matches and seven coaches. https://doi.org/10.52082/jssm.2023.707
6. Forcher et al. 2023, compactness, 153 Bundesliga matches. https://doi.org/10.1177/17479541231172695
7. Low et al. 2021, high press against deep defending, 69 youth players. https://doi.org/10.1080/02640414.2021.1925424
8. Jordet et al. 2020, scanning in the Premier League. https://doi.org/10.3389/fpsyg.2020.553813
9. Dicks et al. 2010, goalkeepers and advance information, on a pitch. https://doi.org/10.1068/p6442
