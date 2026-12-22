# Making players human: plan

A plan only. No code has changed. Work starts after the body and ball physics are
finished, because decision work is paused until then (2026-12-21).

## The rule

**The world is exact. What a player thinks about it is not.**

- Physics uses the real ball, real bodies and real speeds. Always.
- A player chooses and moves using only his own picture: what he has seen, how well
  he read it, and what he thinks he can do.
- Ratings change the picture and the choice. They never touch the ball, and nobody is
  told "you fail this one". Mistakes happen because the picture was wrong.

## What players know today

| Situation | Today | Where |
|---|---|---|
| Ball's path | Exact future path, bounces and all | `plan_pursuit`, `plan_keeper` |
| Cutting out a pass | Goes only if he will really get there | `plan_pursuit` |
| Loose ball | One player per side chases, picked from exact arrival times | `plan_pursuit` |
| Own speed and reach | Known exactly | `earliest_reach` |
| Everyone else | Exact position and speed, even behind his back | `delivery_routes`, `contest` |
| A pass his teammate can't reach | Never considered | `contest` returns nothing |
| Changing his mind | He plans once when the ball is struck | `shadow_execution` |

Already human, and kept: late reactions, untidy first touches, kicking error, poor
vision underrating danger, a limited field of view and a fading memory. Those last two
are only used for body contact today (`sees`, `aware`).

## What real people do

| Finding | Source | Use |
|---|---|---|
| People running for a fly ball judged whether they could catch it correctly 85% of the time | Postma 2018 | How often a player should be right |
| They usually gave up only after they had started running | Postma 2018 | Go first, call it off later |
| Standing still, people judge it badly | Oudejans 1996 | A standing defender misjudges more than a moving one |
| Judging whether someone else will get there: 72% right | Damle 2026, screen task | Judging a teammate or rival is harder than judging yourself |
| At best, people can just tell a 5-7% difference in speed | De Bruyn & Orban 1988 | Smallest possible error in reading ball speed |
| People barely see a ball speeding up or slowing down until it changes by about 25% | Perception & Psychophysics 2002 | Players misread passes that die or skid on |
| Experts anticipate much better than novices (g = 1.15) | Song 2025, 100 studies | Ratings should matter a lot |
| Premier League players look around 0.44 times a second, varying widely (SD 0.30) | Jordet 2020, 9,574 possessions | How often a player updates his picture |
| More looking helps passing, but only a little | Jordet 2020 | Don't make it a superpower |
| Mental tiredness makes decisions worse (g = 0.67) | 2026 meta-analysis | Late-game errors |
| Tired players still tried as many interceptions | 2018 study | Tiredness should not simply stop them trying |

## Tried outside the game first

680 random passes near a defender, in the engine's own physics. He could really reach 90.
Each defender got a wrong idea of the pass's speed and direction and of his own pace.

| Reader | Error in ball speed / direction / own pace | Goes for | Can't reach it | Leaves one he could have had |
|---|---|---|---|---|
| Today | none | 90 | 0 | 0 |
| Sharp | 5% / 1° / 3% | 87 | 11 | 14 |
| Average | 10% / 2° / 6% | 86 | 23 | 27 |
| Poor | 20% / 4° / 12% | 91 | 39 | 38 |

Both natural mistakes appear without being scripted: going for lost causes, and standing
off balls that were there to be won. Only the 5% has a measurement behind it. The other
sizes are estimates. This is one look with no correction, so it is not a prediction of
match numbers.

## How it works

One new idea, used everywhere: **a player's picture**, holding

1. **The ball as he read it**: the real ball with an error in speed and direction. The
   existing forecast then runs from *his* ball.
2. **What he thinks he can do**: his own pace, slightly over- or underrated.
3. **Where he last saw each player**, and how long ago. He assumes they kept going.

Then he **looks again**. Each look has a smaller error because less of the flight is
left. He corrects his run, or gives up. That gives a defender who sets off, sees he won't
make it and pulls out, or one who sees it too late and is beaten.

An error stays the same until the next look. It must never jitter every tick, which would
look like a shaking robot. Errors come from their own seeded random stream, so a match can
still be replayed exactly.

## What each attribute does

| Attribute | In the player's head |
|---|---|
| **Anticipation** | How well he reads the ball at first look, and how early he starts |
| **Vision** | How often he looks around and how many options he notices |
| **Decisions** | How well he picks from the options he noticed |
| **Composure** | How much worse all of this gets with an opponent close |
| **Concentration** | Chance of missing a look, growing late in the game |
| **Positioning** | Where he stands before anything happens |
| **Marking** | How often he checks on his man |
| **Off the ball** | Which gaps he sees and when he runs |
| **Bravery, aggression** | Whether he goes when he thinks it is 50-50 |
| **Work rate, determination** | How long he keeps chasing a ball he may not get |
| **Flair** | Picks unlikelier options, and is harder for others to read |
| **Teamwork, leadership** | Shouts: tells a teammate about someone he hasn't seen |
| **Keeper positioning, reflexes** | The same picture, for shots and crosses |

A 90-rated player is sharper, never perfect. A 50-rated one is wrong more often, not silly.

## Steps

Each step is built, checked and shown to you before the next.

| Step | What | You would see |
|---|---|---|
| 1 | Misread the ball and own pace when chasing or cutting out a pass | Defenders lunging for passes they can't get, or letting one go |
| 2 | Look again and correct | Setting off, then pulling out |
| 3 | No eyes in the back of the head | Being caught by a runner behind him |
| 4 | Choose passes from the picture | Passes to a man who can't reach them, or into someone unseen |
| 5 | Keepers use their own picture | Coming for a cross and not getting there |
| 6 | Personality and lapses | Brave ones dive in, tired ones switch off |

Steps 1 and 2 come first because they fix the biggest cheat with the least code: the
existing planner is handed his ball instead of the real one.

## How we'll know it's right

- **Same ball:** the same kick and contact give the same flight whatever the ratings.
- **No cheating:** change something a player hasn't seen, and his choice must not change.
- **Human level:** a typical player judges close calls right about 85% of the time.
- **Ratings matter:** better anticipation means fewer wrong calls, but never none.
- **Smooth:** no twitching when he changes his mind, checked in slow motion.
- **Speed:** measured at each step, since looking again means planning again.

## Traps

- **Counting twice.** Anticipation already delays reactions, and vision and kicking error
  already shade pass choices. The new picture must replace those shortcuts where they
  overlap, not sit on top.
- **Clumsy, not human.** If errors are too big, players look stupid. Match the 85%, then stop.
- **Losing the physics.** If a mistake ever needs the ball or body changed, the design is wrong.
- **The normal league.** It still decides goals by chance, so none of this shows there until
  matches run on physics.

## Sources

- Postma et al. 2018, *The affordance of catchability in running to intercept fly balls*
- Oudejans et al. 1996, *Perception of catchableness of fly balls*
- Damle et al. 2026, *Perceiving the affordance of interceptability for multiple others*
- De Bruyn & Orban 1988, *Human velocity and direction discrimination*
- *Perception of acceleration with short presentation times*, Perception & Psychophysics 2002, doi 10.3758/BF03194764
- Song et al. 2025, *The role of action anticipation in specific sport performance*
- Jordet et al. 2020, *Scanning, contextual factors, and association with performance in English Premier League footballers*
- *Effects of mental fatigue on sport-related reaction-time, technical, and decision-making performance*, BMC Psychology 2026
- *Effects of fatigue on interception decisions in soccer*, 2018, doi 10.1080/1612197X.2018.1478869

Read from abstracts and search extracts, not full papers. Check the exact figures before setting numbers in code.
