# Layer 1: the manager

**Status:** proposed 24 December 2026, waiting for the user's yes. Design only: no engine code. Part of `PLAYER_INTELLIGENCE_MAP.md`.

**Done, from the TV camera:** you could tell two teams apart with their shirts swapped. A team that goes behind, loses a man or
protects a lead visibly changes, and you could say why.

## The idea

**The manager is a mind too.** He sees the match imperfectly, thinks he spots a problem, picks an answer and tells the team.
He never moves a player. He sets one **game plan**, and layers 2 to 4 turn it into jobs.

```
before the match:  his style + his players + scouting report ──> game plan
during it:         what he has seen ──> what he thinks is wrong ──> change the plan or the players ──> players hear it
```

A person playing the game sets the same plan on a screen. Computer managers get no extra powers.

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
- Every dial has a price that comes from the pitch, not a rule: height leaves space behind, pressing tires legs, risk leaves fewer at the back.

## 1.3 Picking the team

- Each manager has a favourite shape and one or two others he has trained. Untrained shapes cost understanding.
- Shapes with and without the ball are separate, as now.
- He fills each place with the best mix of: how well the player fits it, how good **the manager thinks** he is, how fresh he is, and recent form.
- So a tired star can be rested, and a poor judge picks the wrong man.

## 1.4 Planning for the opponent

- A short scouting report from **past matches only**: their usual shape, height, most dangerous player and weaker side. Never their real ratings.
- He nudges a few dials. An adaptable manager moves further from his own style; a stubborn one hardly at all.
- Facing a stronger side or playing away, most lean direct, deeper and less risky, as the research shows.

## 1.5 During the match

**When he thinks:** about every five minutes, at half-time, and after a goal, a red card or an injury. Not at three fixed minutes.

**How:**
1. **See:** the last 15 minutes or so. Where chances came from, where the ball was lost, who looks tired, the score and time left.
2. **Judge:** which one problem matters most *for this score*, against what he normally expects. "We lose it in the middle" only counts if it is worse than usual. That is what fixes the 90-in-98 fault.
3. **Answer:** the smallest that fits: move a dial, move a player, substitute, or change formation.
4. **Wait:** give it 10 to 15 minutes, then keep it or undo it. This stops him changing his mind constantly.

| Situation | What he does |
|---|---|
| Losing | Risk and height go up as time runs out. Extra attackers late. Not automatically longer passes |
| Winning | Risk, tempo and height come down; more counter-attacks |
| Red card | At once, a ten-man shape prepared beforehand. A lost defender is replaced first, by moving someone or taking off an attacker |
| Tired player | Substitution, as now |
| Five substitutes, three stoppages | As now |

Players hear a change at the next stoppage or half-time, or from the nearest side of the pitch first. Red-card shapes are known, so they happen straight away.

## 1.6 How strictly players obey

**A price, not a wall.** Leaving his job costs a player, and he does it only when what he sees is worth more.

- **The manager** sets how high the price is: strict or free.
- **The player's teamwork** sets how much he feels it.
- So a disciplined full-back holds, a maverick wanders, and either can be right.

## What each manager rating does

One effect each, so nothing is counted twice.

| Rating | Its one job |
|---|---|
| Tactical | How good his answers are |
| Judgement | How well he reads what is happening, and his own players |
| Adaptability | How far from his usual style he will go |
| Risk | How much he will gamble when the score calls for it |
| Decisiveness | How soon he acts |

## How we'll know it's right

Written down before anything is built. The exact ratings and tolerances go in `TESTING_STANDARD.md` when it is. The changes are how much one study's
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

**These must come out of the play, not be typed in.** Nobody writes "19% more direct when winning". The manager lowers risk, the losing side
comes forward, and space opens for long passes. If that doesn't happen, the fault is in layers 2 to 8.

## For the C++

```cpp
struct GamePlan { float directness, tempo, width, risk, on_win, height, press, on_loss, steer, strict; int8_t shape_with, shape_without, shape_ten; };
```

- 44 bytes a team at most. It replaces `line`, `press`, `width`, `risk` and `patience` in the draft's `TeamPlan`, which then only holds what layer 2 works out from it.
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
