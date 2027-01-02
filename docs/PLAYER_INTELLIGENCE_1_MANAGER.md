# Layer 1: the manager

**Status:** agreed by the user on 24 December 2026, with their refinements built in. Design only: no engine code. Part of
`PLAYER_INTELLIGENCE_MAP.md`, whose first rule governs this: **programme the brain, not the behaviour**.

**Done, from the TV camera:** you could tell two teams apart with their shirts swapped. A team that goes behind, loses a man or
protects a lead visibly changes, and you could say why.

## The idea

**The manager is a mind too.** He sees the match imperfectly, thinks he spots a problem, picks an answer and tells the team.
He never moves a player. He sets one **game plan**, and layers 2 to 4 turn it into jobs.

```
before the match:  his beliefs + what he has trained + his players + scouting report ──> game plan
during it:         what he has seen ──> what he thinks is wrong ──> what he believes would help ──> players hear it
```

A person playing the game sets the same plan on a screen, under the same limits: same dials, same substitutions, same wait before players hear it.
Computer managers get no extra powers or information.

## What the game does today

Read in the code, and measured over 40 quick matches (80 team performances, each the first match of a season).

| | Today | Problem |
|---|---|---|
| Style | Two numbers per club: possession and pressing. Width exists but is the same for all | Teams can differ in only two ways |
| Defensive height | In the detailed-body match, every team's block sits the same distance behind the ball | No high or deep teams |
| Pressing | Sets how many go to the ball: 1, 2 or 3. One club gets 1, one gets 3, eight get 2 | Most clubs press alike |
| Starting eleven | Always the same eleven unless injured or banned | A tired player always starts; no choice for the opponent |
| Opponent | Not looked at before kick-off | No game plan |
| Spotting problems | Only at minutes 46, 61 and 76. **90 of 98 problems found were the same one**, losing the ball in the middle, whatever the score | He isn't really reading the match |
| Formation changes | **2 in 80** team performances | Almost never |
| His answer | One player shifts position a little | You would not see it |
| Losing or winning | Pressing goes up or down a little, only at 30, 60 and 75. Passing style ignores the score | Real teams change more, and differently |
| Red card | He can't change formation with ten men. **Losing a centre-back leaves one fewer defender** when defending at nine of the ten clubs, with every striker still on | Real teams fill that hole first |
| Substitutions | 3.6 per team; first planned one at 62 minutes on average, earlier when losing (57) than winning (68). 90% like for like | The best part. Keep it, but allow more changes of type |

**The detailed-body match has no manager yet.** It plays short sequences from minute 1, so nothing above that happens during a match reaches it.

Worth keeping: separate shapes with and without the ball, how well a player fits a position, five manager ratings, checking
later whether a change worked, and the substitution timing.

## What research says

| Finding | Source |
|---|---|
| Six separate things describe a team's style, giving twelve styles: direct or possession, crossing or not, wide or narrow, fast or slow going forward, winning it wide or centrally, pressing high or low | 1 |
| **Teams that are losing play less direct**, not more: more build-up and crossing. Teams that are winning go direct and counter | 2 |
| Losing teams did not win the ball higher up. Winning teams did so a little less | 2 |
| Away teams, and teams facing someone stronger, play more direct, build up less and win it high less | 2 |
| One Bundesliga club changed formation in 10 games one season and 22 the next, on average around minute 55. The effect depended on the coach | 3 |
| After a centre-back is sent off, coaches lean on a plan they already have. When chasing a game, they read the match first. Only 11 coaches | 4 |
| 74% of substitutions swap like for like, 20% are attacking, 7% defensive | 5 |
| More than half of attacking changes come when losing, and more than half of defensive ones when winning | 6 |
| Under the five-substitute rule at major tournaments: 4.3 ± 1.1 per team. Losing teams make the first one earlier | 7 |
| Leading teams take longer over goal kicks late on | 8 |

**Not found:** any good measurement of how strictly players follow instructions, or how squads are picked for an opponent. Pieces 1.3 and
1.6 rest on football sense, so they are **guesses** to tune by watching.

## 1.1 and 1.2 The plan: nine dials

Each runs from 0 to 1 and does one job. The six style findings all fit. Football Manager has about 26 settings; many of those are what
one player does, which belongs in layers 4 and 8.

| Dial | Low | High | Used by |
|---|---|---|---|
| **With the ball** | | | |
| Directness | Short, safe passes | Long, forward passes | 2.3, 2.4, 8.2 |
| Tempo | Patient, waits for an opening | Moves it at once | 2.4, 8.6 |
| Width | Narrow | Hugs the touchlines | 2.1, 2.5 |
| Risk | Keeps men behind the ball | Sends men forward | 2.5, 3.7 |
| After winning it | Settle and keep it | Counter-attack | 2.8 |
| **Without the ball** | | | |
| Height | Defends near its own box | Defends near the halfway line and beyond | 2.6, 3.4 |
| Pressing | Holds shape | Closes down often | 2.6, 3.1 |
| After losing it | Runs back | Tries to win it straight back | 2.7 |
| Steering | Shows them inside | Shows them wide | 3.1 |

- **Crossing is not a dial.** It should follow from width, risk and having someone to cross to.
- Dials change what a player **wants**. They never make him faster, see better or pass better.
- **The dials don't say what a role does.** Two managers can both play 4-3-3 with the same dials and still use a full-back differently.
  This layer **picks a role** for each place, one with the ball and one without (overlapping or inverted full-back, say). Layer 4 says what
  each role values. A role changes what a player wants, never a set run.
- Every dial has a price that comes from the pitch, not a rule: height leaves space behind, pressing tires legs, risk leaves fewer at the back.

## 1.3 Picking the team

- Each manager has a favourite shape and one or two others he has trained. Untrained shapes cost understanding.
- Shapes with and without the ball are separate, as now.
- He fills each place with the best mix of: how well the player fits it, how good **the manager thinks** he is, how fresh he is, recent form,
  and **how well he knows the system**: this shape, this role, this style.
- Knowing the system grows by training and playing it. It works through the mind only: he reads team-mates' intentions sooner and
  remembers his job better. It never makes him faster or more skilful. So a lesser player who knows the system can be the better pick.
- So a tired star can be rested, and a poor judge picks the wrong man.

## 1.4 Planning for the opponent

- A short scouting report from **past matches only**: their usual shape, height, most dangerous player and weaker side. Never their real ratings.
- He nudges a few dials. An adaptable manager moves further from his own style; a stubborn one hardly at all.
- He uses the same thinking as during a match (1.5): what does he believe gives the best result against *this* team?
- Real sides facing someone stronger play more direct and win it high less [2]. **That is a check, not a rule to type in.**

## 1.5 During the match

**There is no "if losing, do this" anywhere.** He wants points, and he has beliefs about football. The rest follows.

**How:**
1. **See:** what has happened, weighted towards lately. Where chances came from, where the ball was lost, who looks tired, score, time left.
2. **Judge:** how far each thing is from what he expected of *this* match. The biggest worry gets his attention. "We lose it in the middle"
   only counts if it is worse than expected, which fixes the 90-in-98 fault.
3. **Weigh:** for each change open to him, what does **he believe** it does to our chances and theirs? Which gives the best result from this
   score with this much time left? Against that: how far it is from what he has trained.
4. **Answer:** the best of those: move a dial, change a role, move a player, substitute, change formation, or leave it.
5. **Watch:** keep it, undo it or try something else, by the same judging.

**His philosophy is his beliefs plus what his team has trained.** Everyone uses the same thinking. One believes keeping the ball protects a
lead; another that space behind is what kills you; a third that the best defence is winning it high.

**Tried in a throwaway test,** with three managers and no rule about the score. Beliefs are made-up numbers, four dials only, 0 to 1:

| | Believes | Level | 1 up, 25 min left | 1 down, 25 min left | Level, stronger opponent |
|---|---|---|---|---|---|
| Possession | Keeping it protects us | direct 0, risk .9, height .9, press .9 | **risk .45**, still short, height .75, press .75 | risk and height stay .9, press .75: already all in | risk .6, height .75 |
| Deep block | Space behind kills us | direct .75, risk .3, height 0, press .3 | **risk 0**, stays deep | risk .45, height .3 | risk .15, press .15 |
| Heavy press | Winning it high is the best defence | direct .75, risk .75, height .9, press .9 | risk .45, height .75, **press stays .9** | risk .9 | risk .45, height .75 |

- Each protects a lead **his own way** and stays recognisable. Nobody wrote that.
- **It has two faults to fix when built.** Dials run to their ends too easily, because the beliefs are straight lines: too much of anything must stop paying.
  And nobody went *more* direct when ahead, though real teams do [2]. That may come from the pitch, as the losing side leaves space. If it doesn't, find out why.

**When he acts:** he looks about every five minutes and gives a change 10 to 15 minutes. Those are **normal habits, not limits**.
- What sets the timing is **how sure he is** against **what waiting costs**. A red card, an injury or a change that is plainly failing makes him sure at once.
- **One incident shouldn't sway him.** Each thing he sees shifts his view a little, against what he expected before. In the test, one chance conceded in five
  minutes moved his expected goals against from 1.35 to 1.45. A manager who trusts first impressions went to 1.69, and after three chances to 3.0, against 1.9.
  So steady and jumpy managers come from one number.
- **Red card:** ten men is just a new situation with new beliefs. His prepared ten-man shape is cheap to choose because it is trained, so it usually wins
  straight away. Today nine of ten clubs leave the hole.
- **Substitutions:** keep today's timing, which works, and let the type of change come from step 3.

Players hear a change at the next stoppage or half-time, or from the nearest side of the pitch first. A shape they have trained needs less explaining, so it takes hold sooner.

## 1.6 How strictly players obey

**A price, not a wall.** Leaving his job costs a player, and he does it only when what he sees is worth more.

- **The manager** sets how high the price is: strict or free.
- **The player's teamwork** sets how much he feels it.
- So a disciplined full-back holds, a maverick wanders, and either can be right.
- **The price is weighed against the danger or the chance he sees.** A disciplined centre-back leaves his place to stop a certain goal, because that
  is worth far more than any price. He doesn't for a small chance.
- **Neither is rewarded.** Obeying doesn't help him win the ball and wandering doesn't hurt him. Only what happens on the pitch does.
- If he judges the danger wrongly, he breaks the plan for nothing. That is a real mistake.

## What each manager rating does

One effect each, so nothing is counted twice.

| Rating | Its one job |
|---|---|
| Tactical | How close his beliefs are to how football really works |
| Judgement | How well he reads what is happening, and his own players: steady or jumpy |
| Adaptability | How little leaving his usual style costs him |
| Risk | How he weighs a draw against gambling for a win |
| Decisiveness | How sure he must be before he acts |

## How we'll know it's right

Written down before anything is built. The exact ratings and tolerances go in the owning [benchmark evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/BENCHMARKS.md#case-specific-acceptance-criteria-and-measurements) when it is. The changes are how much one study's
style scores moved against its level-score, home average, so match the **direction** and rough size.

| Check | Real football |
|---|---|
| Winning by one, against level | Direct +19%, counter-attack +29%, build-up −19%, crossing −28%, winning it high −12% [2] |
| Losing by one, against level | Direct −13%, build-up +26%, crossing +26%, winning it high no change [2] |
| Formation changes | Clearly more than today, and very different between managers [3] |
| Substitutions | 74 / 20 / 7% like for like, attacking, defensive [5]; about 4.3 per team [7] |
| Centre-back sent off | Back to a full defence within a stoppage or two |
| Two clubs, same players, different plans | You can tell which is which by watching |
| Same problem found every time | Must not happen |

**These must come out of the play, not be typed in.** If one doesn't, the fault is in a mechanism, here or in layers 2 to 8. Fix that, never the number.

**Tests of the brain itself:**

| Test | Passes if |
|---|---|
| Same squad, different managers | People can tell the styles apart |
| Same match situation, different managers | They answer differently, and each answer fits his beliefs |
| Same manager, ten different opponents | Still recognisably him |
| A problem planted in a match | He finds it himself, sometimes finds the wrong one, and corrects it |
| A situation nobody planned for | A sensible answer appears that no line of code names |
| A tactic with a known weakness, against someone who uses it | The weakness shows in chances, with nothing added to cause it |
| Computer manager against a person | Same dials, same limits, same information |

## For the C++

```cpp
struct GamePlan { float directness, tempo, width, risk, on_win, height, press, on_loss, steer, strict;
                  int8_t shape_with, shape_without, shape_ten, role_with[11], role_without[11]; };
struct Manager  { float beliefs[9][2], trained[9]; Ratings mind; };   // each dial: what it does to our chances and to theirs
```

- About 70 bytes a team. It replaces `line`, `press`, `width`, `risk` and `patience` in the draft's `TeamPlan`.
- Reuse `choose`, the players' own chooser, for his choice. A manager is another mind, not another system.
- Managers think a few dozen times a match, so the cost is too small to matter.
- He reads a small record of recent events, never `World`, so he can't cheat either.
- Rebuilds `diagnose`, `manage_teams` and `adjust_pressing`. Keeps the substitution timing and `player_fit`.

## Sources

2 and 7 to 8 were read as tables or abstracts, 3 and 4 as extracts, the rest as abstracts. 5 to 8 came through PubMed.

1. Fernandez-Navarro et al. 2016, Spanish and English elite teams. https://doi.org/10.1080/02640414.2016.1169309 , with the author's thesis: https://researchonline.ljmu.ac.uk/id/eprint/4464/
2. Fernandez-Navarro et al. 2018, 380 Premier League matches, 2015-16. https://doi.org/10.1080/24748668.2018.1479925
3. Forcher et al. 2022, one Bundesliga club, three seasons and coaches. https://doi.org/10.3389/fpsyg.2022.914915
4. Elstak et al. 2026, 11 high-level coaches. https://doi.org/10.1177/17479541251408666
5. Lorenzo-Martínez et al. 2022, 659 substitutions, Bundesliga 2016-17. https://doi.org/10.1080/02701367.2020.1828563
6. Wittkugel et al. 2022, 41,301 substitutions, four leagues. https://doi.org/10.1080/02640414.2022.2099177
7. Wei et al. 2024, World Cups and European Championships, men and women. https://doi.org/10.5114/biolsport.2024.134755
8. Siegle & Lames 2012, 16 Bundesliga matches. https://doi.org/10.1080/02640414.2012.667877
