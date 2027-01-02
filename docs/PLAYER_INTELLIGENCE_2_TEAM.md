# Layer 2: the whole team

**Status:** the way of thinking was approved by the user on 24 December 2026, with refinements that are now in here. Two things stay open on purpose:
**attacking** (2.5) and **the team moving together under real play** (2.2). No change to the game's engine. Part of `PLAYER_INTELLIGENCE_MAP.md`.

**Three different kinds of "done":**

| | Design approved | Shown on the practice pitch (tenth version, 28 December 2026) | Proved with full bodies |
|---|---|---|---|
| 2.1 Shape | yes | **partly:** without the ball within 2 to 3 m of real; with it 41 m wide, real 46 | no |
| 2.2 Moving together | **open** | **partly:** slides, stays steady for ten minutes, neighbours cover a gap by themselves, men get back (5.1 goal side once 6 s have gone, real 5.5); **4.6 over all**, because the ball is lost too near home; they run back too eagerly | no |
| 2.3 Starting an attack | yes | **partly:** three of four checks in or within the noise of the real range; gets over halfway too seldom (.13, real .24 to .45) | no |
| 2.4 Moving it up | yes | **partly:** from deep the ball gets up as far as with real sides; in midfield he goes forward too soon and loses it too often, and rarely switches sides (29 December, step 5's third task) | no |
| 2.5 Breaking them down | **open** | **partly:** into the box as often as real sides, but against 2 defenders where they have 4; a deep block is no harder to beat; making room for others shows no benefit | no |
| 2.6 High, middle, deep | yes | **partly:** the dial moves the line, with weaker effects on play. See the [2.6 evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/TEAM_SHAPE.md#defensive-line-height-practice-pitch-step-5-26) | no |
| 2.7 Just lost it | yes | **partly:** wins it back in 5 s as often as real sides; where everyone runs is wrong. Better players (85 against 65) win it back in 10.2 s against 12.1, not a sure difference. Styles not compared | no |
| 2.8 Just won it | yes | **partly:** controlled choices respond to open routes and support. Deep regains still advance slowly in the first seconds. [Evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/TEAM_SHAPE.md#attacking-transitions-practice-pitch-28) | no |

Results: `practice/RESULTS.md`. The practice pitch: `practice/README.md`.

**Done, from the TV camera:** when the ball goes to the right wing, all ten slide right together. You can see who defends deep and who defends
high. When the ball is lost, some teams swarm it and some sprint back. It never looks like one hand is moving them all.

## The idea

**A team has no brain of its own.** Real teams don't. They have eleven brains that have **trained the same things** and **watch each other**.

So nothing works out where everyone should stand. Each player asks himself one question, many times a match:

> **What is the most useful place for me now, given what my team-mates already have covered?**

- **Without the ball,** useful means stopping danger nobody else can get to.
- **With the ball,** useful means being somewhere good that nobody on their side can get to.
- **Against that,** the price of leaving his place among the team-mates he can see.

**He weighs what a move does, not what a spot is worth.** Before choosing he imagines the next moments and asks:

- What will my marker do if I go? What will the man on the ball do?
- Does it open something for a team-mate, even if I never get the ball?
- Is somebody already doing this job?
- Will the chance still be there when I arrive, with the pace I'm running at now?
- What if we lose the ball while I'm there?

The same question, both ways round, for all eight pieces below. There is no attack mode, defend mode, press mode or counter mode.

## What the game does today

Read in the code. The shape was measured for two clubs with the ball in five places.

| | Today | Problem |
|---|---|---|
| Sliding across | **None.** With the ball on the left, middle or right, the team's centre stays exactly on the middle of the pitch | The most visible fault in this layer |
| Shape without the ball | Every team fits a 35 × 40 m box, always 8 m behind the ball | All teams defend alike |
| Shape with the ball | Every team fits a 40 m long box | Same |
| Up and back | Moves with the ball, all together, by a formula | Right idea, but no one decides it |
| Someone out of place | Nobody covers. His place is his place | Gaps stay open |
| Ball lost or won | Everyone is sent from one box to the other | Nobody asks "chase it or run back?" or "counter or keep it?" |
| Pressing | One to three nearest go, the number fixed per club | Belongs in 3.1 |
| Support for the man on the ball | Three players are given spots by one shared calculation with everyone's exact positions | Good idea, but it is one brain for three players, and it knows everything |

Worth keeping: separate shapes with and without the ball, the support calculation's way of scoring a spot (open lane, space, threat), and `pitch_value`.

## What research says

| Finding | Source |
|---|---|
| Players in a team act as one unit because each adjusts to the others and to what the game offers. If one doesn't do his job, others change theirs to make up for it | 1 |
| Practising together shortened the delay before team-mates adjusted to each other. 15 weeks, once a week, recreational players: small gains | 2 |
| In one professional club, tired teams (matches every three days) moved together less: 38.5% of the time against 41.3% sideways | 3 |
| Spread: 52 ± 7 m wide and 39 ± 5 m long with the ball, 39 ± 7 and 35 ± 6 without. One professional match | 4 |
| Mid-block at the 2022 World Cup: 27 m long and 40 m wide on average | 5 |
| Being compact as a whole team hardly separated good defending from bad. Only the five nearest the ball were tighter, slightly | 6 |
| Passes that pull the defence out of shape led to more successful attacks. A small effect | 7 |
| **Counters beat patient attacks when the defence is out of balance** (odds 1.64 times higher) | 8 |
| Top Bundesliga teams won the ball back about a second sooner than others. Every group was quickest when losing | 9 |
| Losing and better teams won the ball higher up in the Champions League knockouts | 10 |
| At Euro 2020, **long** goal kicks led to more successful attacks than short ones. The authors had expected the opposite | 11 |

**Studies disagree on losing teams:** in the Premier League they did not win it higher (layer 1, source 2). So it is not a target.

**Not found:** how many metres a team slides for each metre the ball moves. That must be judged by eye until someone measures it.

## 2.1 The shape

- The shape is **places relative to each other**, not spots on the pitch: "I am 12 m to the left of him and a bit behind".
- Each player knows two, with the ball and without, plus his role in each (from layer 1).
- He works out his place from the team-mates **he can see**. If they move, his place moves.
- The manager's **width** dial sets how wide the with-ball shape is.
- Knowing the system decides how exactly he remembers his place. A new signing is a few metres out.

## 2.2 Moving together

Nobody is told to slide. The ball moves, so the danger moves, so the useful places move, and team-mates follow each other.

**Tried in a throwaway test:** ten defenders, only the question above. No sliding, dropping or covering rule.

| Test | Result |
|---|---|
| Ball goes 26 m to the side | **The whole team slides about 12 m that way** |
| Ball goes up or down the pitch | Back line at 56, 37 and 16 m from goal with the ball at 75, 52 and 30 |
| No agreed shape at all | Still slides, but stretches to 50 m or more. **The shape keeps them compact, not the sliding** |
| One centre-back missing | The gap closes by itself from about 24 m to 21 m, or 22 m to 18 m |
| Each sees only 5 team-mates, 2 m wrong | Holds together. With only 3 it stretches a little |
| Width | Set by the shape. It proves nothing about real width |

It was a still picture, not a match: nobody had to run there, and there were no opponents.

**What stops the shape drifting off or turning.** If each man only follows the next, small mistakes add up and the whole shape can wander. So his place comes
partly from team-mates and partly from things everyone can see: the ball, the pitch and his own goal. Nobody has to be in charge.

**What stops twitching and swapping jobs.** Nothing forbids changing his mind. He carries on with what he is doing while doubt builds up, and changes when the
doubt is worth it: at once when he is clearly wrong, slowly when it is close. That is how people settle choices in the lab (drift diffusion).

**On the practice pitch,** with 22 players: .29 m across for each metre the ball moves (real .41), no drift in ten minutes. Covering for a missing centre-back didn't happen.

**What a defender has to see the point of.** Measured in four real matches; pressure was also checked on three kept aside. It lives in one place,
`practice/mind/worth.cpp`, and attackers and defenders both use it, so every later layer gets it for nothing.

| Idea | What real football shows | In the brain |
|---|---|---|
| **Delay.** Get in front of the man on the ball | In 3 s the ball comes 7.1 m nearer when nobody can get in front, and .3 m when somebody is there | `in_front`, `DELAY`: the time the attack loses is time everyone else has to get back |
| **Pressure.** Be close | The ball is lost within 2.4 s 47% of the time with a man under .4 s away, 24% at .7 to 1 s, 11% at 1.3 to 1.6 s, 2% at 2.1 to 3 s. Kept aside: 45, 16, 10, 1% | `Moment::loses`: it helps long before he arrives |
| **Don't dive in** | nearest defenders are goal side 77 to 85% of the time | a missed tackle is looked at as far ahead as every other choice |
| **Leave your place when it matters** | the nearest man closes a free man in midfield at 11 to 12.6 km/h | his place is priced by an ordinary attack, not by how dangerous this one is |

Delay has not been shown to predict goals: seven matches have too few. It rests on how far the ball comes on. The nearest study found that how close a defender stands to
the ball depends on how near the goal is (Headrick and others 2011, doi 10.1080/02640414.2011.640706).

**Tested since: missing cover is not the main cause.** Forcing a covering man made things worse (`practice/RESULTS.md`). **Found since:** he didn't know that holding the ball up gives everyone time to fill the gap he left; now he does (fifth version in `practice/RESULTS.md`). And he took a late side's place for the right one: corrected (sixth version). Covering for a mate does come out by itself. Open: too few men goal side, attacks that arrive at a rush, and centre-backs who never step out. The earlier test: the pull of a man's place was turned down to see (24 runs each, trying things out, not a final test):

| Pull | Nearest man closes at | Defenders goal side (real 5.5) | What else happened |
|---|---|---|---|
| 2, kept | 4 to 6 km/h | 3.0 | |
| 1 | 9 to 12 km/h | 2.2 | more shots and goals |
| .5 | 11 to 12 km/h | 3.1 | 44 m long, real is 33 |
| .25 | 12 km/h | 5.3 | the shape falls apart: 61 m long, and players hardly run |

So no setting of that one weight gives both a press and a shape.

## 2.3 Starting an attack

- The keeper and defenders use the ordinary choice: what could this pass gain, and what if we lose it here?
- **Pressure is not a mode.** It is opponents who could get there soon, which makes the short pass riskier and leaves space further up.
- So a team that can pass through a press draws them on and goes past. One that can't goes long, or gets caught.
- Directness and risk decide how much of that danger a team accepts. **Short isn't scored as better**, given the evidence above.

## 2.4 Moving it up the pitch

- A pass is worth where it leaves us, including **how many opponents it takes out**. That comes from `soon`: after it, who can still get in the way?
- **Switching sides needs no rule.** Once the other team slides over, the far side is free, so the long pass across becomes worth it.
  Today nobody slides, so there is never a far side to find.
- Long balls are the same: a good chance of a big gain against losing it far from our goal.

## 2.5 Breaking them down

- A packed defence leaves few free places, so the best choice is often a safe pass, then another. **That is patience, and tempo sets how long it lasts.**
- Every pass makes defenders move. Now and then someone is late, and a place opens. Attackers who are looking see it.
- **Width** pulls them apart; **risk** decides how many go forward, and so who is left behind (3.7).
- **Making room for others.** A run can be worth it for what it does to the defence. Studies split this in two: space you gain, and space you
  make by dragging an opponent away [12, 13, 14]. So he asks what the move is worth **if his marker comes along, and if he doesn't**, and expects the defender to pick
  whichever hurts us least. A striker can then find that running away from the ball helps more than getting it. No decoy run is written anywhere.
- **On the practice pitch** a first version showed that belief raising runs away from the ball a little, from 13% to 17%. The second version didn't (20% without it, 16% with it), so this is an idea, not a result.
- **No forced spacing, runs or patterns** to hide bunching.
- It should be hard. A deep block that never tires or errs should be the hardest thing in the game to beat.

## 2.6 High, middle or deep

- The **height** dial shifts the preferred shape without the ball, including the midfield. It does not set a player's destination or change the spacing between the preferred places. Each player weighs his place against the attack he sees.
- A higher line leaves more grass behind it. Staying deep leaves more room upfield. Whether either choice helps depends on pressure on the passer, where a runner can go and when teammates move.
- The early version could not find a useful retreat when the ball was already behind a high line. The current brain considers longer moves and retreats in the controlled version of that situation. See the [2.6 evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/TEAM_SHAPE.md#defensive-line-height-practice-pitch-step-5-26) for the remaining judgment and coordination limits.

## 2.7 Just lost it

- The question doesn't change, but the picture does: they suddenly have the ball, and we are still spread out from attacking.
- Players near the ball can get there soon, so chasing is worth a lot. Players far away can't, so going back is worth more.
- The **after losing it** dial sets how much winning it at once is worth to this team. Tired legs make chasing cost more.
- So one team swarms and another drops, and **a player who judges it wrong leaves a hole.** Layer 3 covers who goes.

## 2.8 Just won it

- The other team is out of place, so forward places are free that normally aren't. **That is what a counter is.** It fades as they get back.
- So no timer. A counter ends when it stops being the best choice.
- The **after winning it** dial sets how much losing it again straight away worries this team.

- 30 December: [current transition evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/TEAM_SHAPE.md#attacking-transitions-practice-pitch-28) confirms the direction of open-path, support and safety choices; early deep progression and selected retention remain unresolved. No new counter mechanism or change to the brain.

[Runner coverage evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/RUNNER_COVER_AND_COMBINATIONS.md#sharing-responsibility-for-a-runner-practice-pitch-step-6-33) distinguishes changes of nearest defender from changes in lane protection. Quiet-ball runners had more open lanes against practice defenders. The evidence does not tie this to the Step 5 width or line-height gap.

## What decides if a team is good together

Each has one job here, so nothing is counted twice. Layer 10 has the final list.

| | Its one job in this layer |
|---|---|
| Positioning (without) and off the ball (with) | How well he judges which place is useful |
| Teamwork | How much leaving his place costs him, and how much he thinks of his mates' jobs when he can't see them |
| Knowing the system | How exactly he remembers his place, and reads team-mates |
| Work rate | How much a run costs him |
| Vision and looking around (layer 6) | How many team-mates and opponents he is going on |

There is no "teamwork boost" or "chemistry" that improves the team. Eleven good judges who know the system simply leave fewer holes.

## How we'll know it's right

Expected values are written down before running: for the practice pitch in `practice/experiments.py`, for the full engine in the owning [benchmark evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/BENCHMARKS.md#case-specific-acceptance-criteria-and-measurements). **None of these may be typed in.**

What each check gave so far is in `practice/RESULTS.md`.

| Check | Expected |
|---|---|
| Ball to the wing | The team slides across. The far-side player comes in, but not all the way |
| Spread without the ball | Around 40 m wide and 27 to 35 m long [4, 5] |
| Spread with the ball | Clearly wider than without, around 52 m [4] |
| Same players, height low then high | You can see it. Chances against change type: in front of them, or behind |
| Take a player out of place | Team-mates close some of the gap without being told |
| Counters | Better than patient attacks **only** when the defence is out of place [8] |
| Time to win it back | Better teams a little quicker [9] |
| Tired or unfamiliar team | Moves together less, with nothing written to cause it [2, 3] |
| Show someone a match without telling them the formation | They can name it |
| Move a player he can't see | His own choice doesn't change |

## For the C++

It is written: `practice/mind/`. The game's engine doesn't use it yet.

- **Three shared pieces.** `soon`: who gets there first. `worth`: how good a moment is, in goals. `imagine`: what the next moments look like if I do this. Choosing,
  doubt and looking around are their own small pieces. Not everything is squeezed into one sum.
- **It replaces** `physical_shape`, `support_targets` and `press_targets` when it goes in, with their fixed boxes and the fixed count of pressers.
- **Shared by a side:** the plan and the shapes. **Never shared:** what each player sees.
- **Cost:** about two minutes of thinking for 90 minutes of football on one core.
- Small early versions of later layers are in it because this one can't be tested without them: seeing (6), expecting (7), choosing (8) and "mine!" (5). **They are not agreed
  designs.** Those layers can still change all of it.

## Not proved yet

- **Defending still gives away too much,** and the man on the ball is left too free (`practice/RESULTS.md`). Missing cover (3.1) was tested and is not the main cause.
- **4.6 defenders goal side where real sides have 5.5** (3.6 before the tenth version). Against the same real attacks ours have as many as real sides, so what is left comes from losing the ball near home: passes cut out close to the passer.
- **Attacks are too narrow.** The 30 December [width audit](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/TEAM_SHAPE.md#attacking-width-and-spatial-intelligence-practice-pitch-21-24-83) found the largest gap in settled/deep possession, not all compact attacks, and traced inward runs to the generic place price rather than the #112 support belief. Role and anticipation judgment remain open; a deep block is not yet harder to beat.
- **Anything with full bodies.** The circles are set against real players; the detailed body starts, stops and turns slower than those.
- How big each weight is. Set by watching and by some of these numbers.

## Sources

Read as abstracts, except 4 (thesis table) and 5 (web article). 2, 3, 9 and 10 came through PubMed.

1. Araújo & Davids 2016, review of team synergies. https://doi.org/10.3389/fpsyg.2016.01449
2. Silva et al. 2016, two new recreational teams, 13 matches. https://doi.org/10.1016/j.humov.2015.11.017
3. Folgado et al. 2015, six matches of one English professional club. https://doi.org/10.1080/02640414.2015.1022576
4. Zhang 2022, MPhil thesis, one professional match, not a journal paper. https://researchonline.ljmu.ac.uk/id/eprint/19091/
5. FIFA 2023, 2022 World Cup analysis, not peer reviewed. https://www.fifatrainingcentre.com/en/fwc2022/technical-and-tactical-analysis/controlling-the-game-without-the-ball--the-mid-block-and-compactness.php
6. Forcher et al. 2023, 153 Bundesliga matches. https://doi.org/10.1177/17479541231172695
7. *The "Hockey" Assist Makes the Difference* 2021, 258 Eredivisie matches. https://doi.org/10.3390/e23121607
8. Tenga et al. 2010, 163 Norwegian top-division matches. https://doi.org/10.1080/02640410903502774
9. Vogelbein et al. 2014, all 306 Bundesliga matches of 2010-11. https://doi.org/10.1080/02640414.2013.879671
10. Almeida et al. 2014, 28 Champions League knockout matches. https://doi.org/10.2478/hukin-2014-0048
11. 2023, 595 goal kicks at Euro 2020. https://doi.org/10.5114/hm.2023.125924
12. Fernandez & Bornn 2018, Wide Open Spaces, conference paper. https://www.lukebornn.com/papers/fernandez_ssac_2018.pdf
13. Teranishi et al. 2023, valuing players who create chances for team-mates. https://doi.org/10.1007/978-3-031-27527-2_5
14. *Chasing Shadows: Detecting and Valuing Decoy Runs* 2026, conference paper.
