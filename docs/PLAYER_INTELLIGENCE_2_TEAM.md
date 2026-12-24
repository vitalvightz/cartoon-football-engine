# Layer 2: the whole team

**Status:** proposed 24 December 2026, waiting for the user's yes. Design only: no engine code. Part of `PLAYER_INTELLIGENCE_MAP.md`.

**Done, from the TV camera:** when the ball goes to the right wing, all ten slide right together. You can see who defends deep and who defends
high. When the ball is lost, some teams swarm it and some sprint back. It never looks like one hand is moving them all.

## The idea

**A team has no brain of its own.** Real teams don't. They have eleven brains that have **trained the same things** and **watch each other**.

So nothing works out where everyone should stand. Each player asks himself one question, many times a match:

> **What is the most useful place for me now, given what my team-mates already have covered?**

- **Without the ball,** useful means stopping danger nobody else can get to.
- **With the ball,** useful means being somewhere good that nobody on their side can get to.
- **Against that,** the price of leaving his place among the team-mates he can see.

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
- It should be hard. A deep block that never tires or errs should be the hardest thing in the game to beat.

## 2.6 High, middle or deep

- The **height** dial is one more thing to stay near: an agreed line on the pitch, with a price for leaving it like any other place.
- In the test it moved the back line from 24 to 49 m with the ball at 75, by itself. The line is what they want, and the danger can pull them off it.
- High leaves space behind. Deep gives the ball away in front. Neither is told about the other.
- **A fault the test found:** with a very high line and the ball already behind them, they stayed upfield. Each only considered places within 3 m, and none
  helped. So **a player must also consider far places**, such as running all the way back. Test it early.

## 2.7 Just lost it

- The question doesn't change, but the picture does: they suddenly have the ball, and we are still spread out from attacking.
- Players near the ball can get there soon, so chasing is worth a lot. Players far away can't, so going back is worth more.
- The **after losing it** dial sets how much winning it at once is worth to this team. Tired legs make chasing cost more.
- So one team swarms and another drops, and **a player who judges it wrong leaves a hole.** Layer 3 covers who goes.

## 2.8 Just won it

- The other team is out of place, so forward places are free that normally aren't. **That is what a counter is.** It fades as they get back.
- So no timer. A counter ends when it stops being the best choice.
- The **after winning it** dial sets how much losing it again straight away worries this team.

## What decides if a team is good together

Each has one job here, so nothing is counted twice. Layer 10 has the final list.

| | Its one job in this layer |
|---|---|
| Positioning (without) and off the ball (with) | How well he judges which place is useful |
| Teamwork | How much leaving his place costs him |
| Knowing the system | How exactly he remembers his place, and reads team-mates |
| Work rate | How much a run costs him |
| Vision and looking around (layer 6) | How many team-mates and opponents he is going on |

There is no "teamwork boost" or "chemistry" that improves the team. Eleven good judges who know the system simply leave fewer holes.

## How we'll know it's right

Expected values are fixed in `TESTING_STANDARD.md` before running, as always. **None of these may be typed in.**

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

```cpp
struct Shape    { float dx[11], dy[11]; int8_t role[11]; };   // places relative to the middle of the team: trained, one per shape
struct TeamPlan { GamePlan plan; Shape with, without; };      // what a side shares. No positions of real players in it, ever
```

- **One new function,** `useful(self, picture, plan, place)`. It is `soon` (who gets there first) and `worth` (what it matters) from the draft, for a place.
  Everything in 2.1 to 2.8 is this function, plus the ordinary choice for the man on the ball.
- **It replaces** `physical_shape`, `support_targets` and `press_targets`, along with their fixed boxes and the fixed count of pressers. Less code, not more.
- **Shared by all:** the map of how much each part of the pitch matters. **Never shared:** who can get where, because each player's picture differs.
- **Cost:** a throwaway C++ version took about **15 millionths of a second** per player per think (700 spots, 21 other players, 17 places to
  consider). All 22 thinking four times a second is about 1.3 thousandths of a second for each second of match.
- Watch for **twitching:** two players swapping the same job back and forth. The rule for sticking with a choice (8.6) must stop it.

## Not proved yet

- **Attacking.** I tried the same question for ten attackers and it failed: they bunched up around and behind the ball, 39 to 41 m wide. A free place behind the ball
  counted as much as one that hurts the other team. Being useful with the ball must include **moving defenders and making space for others**. That is
  the hard part of 3.5, 3.6 and 8.3, and it must be tried in a small test before anyone builds this.
- Whether 22 players doing this at once, while running, settles down or wobbles.
- How big each price is. To be tuned by watching.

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
