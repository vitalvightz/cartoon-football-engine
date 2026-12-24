> **Read this first (24 December 2026).** Copied unchanged from the unmerged branch `claude/eager-newton-vht8gu`
> (`65c3150`), so the research and the audit are not lost. Steps marked done here are done **on that branch only**:
> `Mainn` still has the old code. Decision-making is now to be written directly in C++, following
> `PLAYER_INTELLIGENCE_DESIGN.md`, which takes over wherever the two differ.

# Making players human: plan

File and line references below are to the old single files; `README.md` maps where each now is: chasing is in
`physics/chase.py`, what a player sees and remembers in `movement/player_awareness.py`, the C steps in `movement/stepping.c` (all the C: see `README.md`).

Approved in principle. The order is: check today's code against it (below, done), speed up
body geometry, then build it one step at a time.

## The rule

**The world is exact. What a player thinks about it is not.** Physics always uses the real
ball, bodies and speeds. Ratings change the player, never the ball. Nobody is told "you fail
this one".

## What was wrong with the first version

It gave each player a slightly wrong ball, then ran the engine's perfect forecast on it:
every bounce, every bit of drag, the exact finish. That is a computer with bad glasses.

People also **forecast** badly, in known ways. They remember some things and not others,
weigh up whether it's worth going, and fix mistakes on the move. So the plan now has five
separate stages, and each can go wrong in its own way.

| Stage | The question | A mistake made here |
|---|---|---|
| **1. Observation** | What did he see, and when? | Never looked over his shoulder |
| **2. Memory** | What does he still hold in his head? | Thinks the winger is where he was 2 s ago |
| **3. Prediction** | What does he think happens next? | Expects the pass to keep its speed, so it dies in front of him |
| **4. Judgement** | Can I get there, and is it worth it? | Dives in and leaves the space behind him |
| **5. Execution** | Can his body do it? | Right idea, heavy touch |

Each stage hands on only what it knows. Prediction may read memory, never the real world.

## What today's code gives away

Checked line by line on 23 December 2026, for the mode that plays matches with physics.
**Players knew nearly everything.** Line numbers are from commit `53ac51c`. Numbers 1, 3 to 8, 11,
13 and 14 are now fixed; 2, 9, 10 and 12 are still to do.

| # | What he is told but never found out | Where | Fix |
|---|---|---|---|
| 1 | **The ball's exact future**, up to 8 s ahead, bounces and all | `plan_pursuit` (`physics_clock.py:1915`) | His own simple guess goes in as `path`. `earliest_reach` stays |
| 2 | The same, for the keeper, up to 4 s | `plan_keeper` (`:2523`) | Same guess |
| 3 | **His exact touch**, planned at the kick for a ball still seconds away | `plan_receiving_control` (`:1736`) | Plan the foot only as the ball arrives. Until then he just runs |
| 4 | **Who the pass is for**, the moment it is struck | `shadow_execution` (`engine.py:665-672`) | Delete. Pressing and support follow where the ball seems to go |
| 5 | **Exactly when and where the receiver will meet it** | `plan_pursuit` (`:1948-1951`, `:1965-1983`) | Delete. He judges the receiver he can see |
| 6 | **Who else is going**: one brain ranks everybody's true arrival time and sends the best | `plan_pursuit` (`:1941-1959`) | Delete. Each decides alone; two may go, or nobody |
| 7 | **That a ball can't be reached**, so nobody ever tries and fails | `plan_pursuit` (`:1948-1957`) | Goes with 1 and 6 |
| 8 | Which pressers arrive first, from everybody's real speed | `press_targets` (`engine.py:461`) | Each presser judges himself. The manager's instruction stays |
| 9 | **Where all 21 others are**, seen or not | `route_value`, `shot_value`, `delivery_routes`, `lane_margin`, `carry_routes`, `physical_support`, `nearest` | Give these functions his own picture instead of the real players |
| 10 | Everyone's true top speed, reaction time and jump | `contest`, `lane_margin`, `carry_routes`, `route_value` | An ordinary player's, unless he has seen better |
| 11 | How a pass will turn out: body contacts, rebounds, and **the teammate's actual first touch** | `obstruction` (`passing.py:136`), `receivable` (`:243`) | Delete the simulations. A body he can see in the lane is enough |
| 12 | Which slides will reach the ball, from its exact path | `plan_slide` (`physics_clock.py:2452`) | His guess. The slide itself stays as built |
| 13 | Where someone behind him is **now**, if he knew a moment ago | `foresees`, `leans_in` (`movement.py:1545`, `physics_clock.py:418`) | Where he **was**, carried on |
| 14 | What his chest faces, not what his eyes face | `sees` (`movement.py:1531`) | Follow the head |

**Nobody thought again during a pass.** Every plan was made at the kick and run to the end.
That only worked because the forecast was perfect. Steps b and c changed it.

**What is fine and stays exact:** the ball and body physics (`trace_live_pass`,
`trace_contact_response`, `advance_tick`), a player's knowledge of his own body, and guiding
his own foot onto a ball he is about to touch (`plan_carry_touch`, `plan_sole_touch`,
`follow_ball`, `plan_ground_touch`; well under a second). There the skill is in the foot, and
that error already exists.

**Nearly fine:** everyone knows where the ball is (`physical_shape`). It is the one thing
nearly all of them watch, so it comes last.

### How it is kept honest

One rule in the code: **choosing functions never receive the real players or the real path.**
They already take `players` and `path` as inputs. So each player's own picture, in the same
form, goes in instead. No second set of functions, and nothing to leak through.

The test: move someone he hasn't seen, or change the ball's future, and his choice must come
out **identical**.

## What the research says

### How people judge where a ball is going

- They keep updating a rough guess instead of making one good forecast [1, 2]. When the
  ball is hidden, the guess goes bad quickly [2].
- They largely ignore speeding up and slowing down. They expect the ball to carry on as it
  last looked [1, 3].
- They don't allow for sidespin bending a free kick [4]. Expert footballers are fooled too [5].
- Researchers still argue about how much forecasting goes on in the head. We don't need to
  settle it: "rough guess, updated often" fits both sides.

### How they recognise movement

- **From far away they read the pattern of players; close up they read the kicker's body** [6].
- Skilled players judged corners better by reading the attackers' runs. The kicker alone
  wasn't enough [7].
- What they expect counts most when the view is poor, and least when it is clear [8].
- In a memory test footballers held about eight players plus the ball. They were **no more
  precise** than non-players at what they remembered, but **better at guessing the rest** [9].
  So experience belongs in prediction, not in a sharper memory.

### How they decide whether they can get there

- They compare the speed needed with the speed they think they have [10].
- **Footballers overrate their own reach**, and are slow to notice when the target is
  faster [11]. That is a small early study (26 university players).
- Expert footballers made fewer cautious errors than less expert ones [12]. Better players
  don't just say no more often.

### How they correct

- In futsal matches, defenders kept adjusting their speed until the ball arrived [13].
- Corrections lag what the eyes see by about 0.15-0.25 s [1, 2]. A planted foot adds more,
  which the body model already handles.

### Moving early is a gamble

- In professional tennis matches, players moved early in only 6-13% of situations, nearly
  always when already in trouble. Those early moves were sometimes wrong [14].
- A review of returning serves in realistic conditions found no evidence that experts move
  before the ball is hit [15].

### Pressure and tiredness

- Worry made expert footballers work harder mentally, but **not less accurate** [16].
- Tiredness is mixed. Body and mind tired together made skilled players anticipate worse [17].
  Another study found slower or faster answers but no loss of accuracy [18]. A third found
  tired players tried, and won, as many interceptions [19].

## Using lab numbers

A lab percentage depends on how hard the test was. "85% right" says as much about the balls
chosen as about the people. The old target of 85% is **dropped**. A football study also found
that lab test scores did not predict how players performed on the pitch [20].

| Evidence | What we may take from it |
|---|---|
| Measured in real matches | The number itself, if we count the same way |
| Football players, on a pitch, set-up drill | Recreate the drill in the engine and compare |
| Football players watching video | Which way an effect goes, not how big |
| Other people, screens, other sports | Which kind of mistake exists, nothing more |

Every number that goes into code is labelled **measured in football**, **borrowed** or **guess**.

## What I tried outside the game

Scratch scripts only, using the engine's own ball. The runner was a simple stand-in, not the
real body.

**1. Mistakes appear with nothing random added.** A player who expects a pass to keep its
speed is wrong by:

| Looking ahead | Rolling pass | Hard curling ball, sideways |
|---|---|---|
| 0.4 s | 0.2 m too far | about 0.5 m |
| 0.8 s | 0.75 m too far | about 2 m |
| 1.2 s | 1.7 m too far | about 3 m |

The error shrinks as the ball gets close and he looks again, just like a person's.

**2. Better forecasting is not what makes a good reader.** On 900 close calls, once players
kept correcting, a poor forecaster won 542 and an excellent one 550.

**3. Starting earlier is.** The same player, changing only when he sets off:

| Sets off after the kick | Balls won, of 900 |
|---|---|
| 0.45 s | 426 |
| 0.28 s | 554 |
| 0.15 s | 631 |

**4. But guessing has to be able to fail.** Going almost at once won 702 if he always read
the kicker right, 546 if right 6 times in 10, and 511 if right half the time. Waiting won
554. So an early move only pays if he reads it right more than about 6 times in 10.

**5. Willingness decides the lost causes.** Going when up to 1 m short raised failed chases
from 34 to 199, and won 47 more.

So anticipation mostly means **seeing it coming**, not doing better sums. The sizes above
come from a stand-in runner. They show what matters, not match numbers.

## The five stages

### 1. Observation

- He sees what is in front of his **eyes and head**, not his chest, and not through bodies.
- The ball comes first. He glances away when it is safe: just after a touch, or while a
  pass is travelling.
- Looking round is a real head turn on the real neck, so it takes time and he misses things
  while he does it.
- Far away or at the edge of his view, he knows roughly where someone is, not exactly.
- **Reuse:** `sees`, `use_neck`, `look_round`, `gaze`. `sees` now follows the head.

How often players look round has been measured in Premier League matches: 0.44 times a
second on average, with central midfielders and centre-backs most and forwards least [21]. This one is
usable directly. Award winners looked round no more than their elite teammates [22], so
looking more is not a superpower. What he does with it matters.

### 2. Memory

- For each player: where, which way, how fast, and **when he last saw him**.
- It gets less certain with time. It is never quietly refreshed from the real world.
- He can also know from a touch, or a teammate's shout.
- **Reuse:** `aware`, `notices`, `sure_of`. They now hold where as well as when.

### 3. Prediction

Never the engine's forecast. Three simple guesses instead:

| About | How he guesses | What experience adds |
|---|---|---|
| **The ball** | Carries on from its last look, slowing by what he's used to | Knowing that passes die, and by how much on a wet or dry pitch. Not swerve, which fools experts too |
| **A player he can't see** | Carries on for a moment, then drifts to where his role should be | A better idea of the team's shape (`physical_shape`) |
| **What comes next** | Before the kick: the likely pass, from the pattern when far and the kicker's body when close | Earlier and more often right, but still a guess |

Every guess carries **how unsure he is**, which grows with time ahead, distance and an old look.

The third guess must not peek at the pass already chosen. It may use only what shows:
where the kicker faces, his run-up, his planted foot, who is free. Disguise and flair then
work for free, because they change what shows.

### 4. Judgement

Two separate questions:

1. **Can I?** His guess of the ball against his idea of his own speed. That idea comes from
   how he's been running lately, so it lags when he tires.
2. **Should I?** What winning it is worth, against what it costs if he's beaten. A last
   defender and a striker pressing should answer differently, with no special rule.
   **Reuse** `pitch_value` and the turnover cost in `route_value`.

Score, time and team instructions change the second answer, never the first.

### 5. Execution

Already built: movement, balance, planted feet, first touch, kicking error. Nothing is
added here. A bad touch must never be used to fake a bad decision, or the other way round.

### Correcting on the run

He keeps going until a new look **surprises** him: the ball is further from where he
expected than he could have put down to being unsure. Then he thinks again: adjust, give
up, or gamble. No surprise means no new thinking, so there is no twitching and little cost.

## One effect per mechanism

An attribute may shape several things, as it does in a real person. The rule is about the
**mechanism**, the one place where something happens: how long he takes to react, how he
weighs options, how cleanly he strikes.

- Each attribute touches a mechanism **once**.
- One mistake is paid for **once**. If poor vision means he never saw the defender, vision
  can't also mark down the pass for danger he missed.
- When a new mechanism replaces an old shortcut, the shortcut goes in the same change.

| Attribute | Mechanisms it may shape | Today | Double count to remove |
|---|---|---|---|
| **Anticipation** | Reading the kicker; knowing how passes slow; guessing where unseen players are; reading a slide | 60% of the reaction-time share in `cue`; slides; support runs | Reaction time, once reading the kicker gives the head start |
| **Decisions** | How sharply he picks the best option; when to give up a chase; professional fouls | 40% of the share in `cue`; the choice; fouls; support runs | Reaction time |
| **Vision** | How much he takes in from one look; seeing a pass others wouldn't | Shrinks danger and hides hard receptions (`route_value`) | Both, once he only knows what he saw |
| **Composure** | Clean technique under pressure; still looking up under pressure; temper | Kicking and touch; dulls vision (`route_value`); fouls | The vision part |
| **Concentration** | Keeping up his looks late on | Nothing | - |
| **Positioning, off the ball** | Where he should be | Shape in the normal league; support runs | - |
| **Marking** | How often he checks his man; how tight he stays | Nothing | - |
| **Bravery** | Accepting being hurt | Taking a hit, leaning in | - |
| **Aggression** | Going for 50-50s; fouls | Fouls | - |
| **Work rate, determination** | How long a chase feels worth it | Work rate: ground covered in the normal league | - |
| **Flair** | Liking unusual options | Skills | Being hard to read is not added; it follows |
| **Teamwork, leadership** | Support runs; shouts | Support runs | - |
| **Keeper reflexes** | His reaction time | His reaction time; saves in the normal league | - |

Things that are **not** penalties of their own:

- **Pressure** takes away time and looks: with a man on him he watches ball and man, and
  sees less else. Premier League players really do look round less when pressed [21]. No
  extra mental penalty, as [16] suggests.
- **Tiredness** already lowers every mental rating (`eff`) and slows the body (`fatigue`).
  Nothing more is added, since the evidence is mixed.
- **Experience** has no rating of its own. It shows through anticipation and decisions.

`select_receiver` also mixes decisions, vision and anticipation, but only for the normal league,
so it stays as it is.

Reaction time then becomes a plain human delay, nearly the same for everyone. Good readers
start sooner because they saw it coming.

## Cost

| Idea | Why it's cheap |
|---|---|
| Simple guesses, not forecasts | One full ball forecast takes about 4.5 ms. A simple guess takes well under a thousandth of that |
| Think only when surprised or when something new happens | Most players, most of the time, carry on |
| Rule out no-hopers from **his** guess and distance | Never from the real path, or he'd know the answer |
| Look only at who matters to him | Not all 21 others at every glance |

`earliest_reach` asks a path only for points in time, its end and its events, so a player's
guess can take the place of the real path. No second planner is needed.

**Perfect knowledge is also the biggest cost.** With the full body switched on, one match
action (deciding, striking, the ball's whole trip) takes about 149 s to work out, against
about 5 s with the usual body. Nearly half of the 149 s is the passer running his teammates'
first touches (`receivable`, 40%) and the pass's rebounds (`obstruction`, 7%) in full physics
before choosing. Deleting those (11 in the table) is both the honest fix and the fast one.

The first version added about 6% to running time in short clips without full bodies. The
limit for this one: **no slower than the code before it**.

## Checking it

| Check | Passes when |
|---|---|
| Same kick, different ratings | Same ball flight, exactly |
| Change the pass before it's struck, with the kicker's body the same | Nobody nearby reacts early |
| Turn each stage's mistakes on alone | Each gives its own kind of error |
| Raise one attribute | Only the mechanisms listed for it change, each once |
| Move a player he hasn't seen | His choice is identical |
| Recreate the pitch drill in [19]: a 15.5 m run at passes of 10.8 to 13.3 m/s | Faster passes mean fewer attempts **and** fewer won |
| Compare with match footage | Defenders keep adjusting speed until the end, as in [13] |
| Looks round | Near 0.44 a second, with the right order by position |
| Slow motion, several angles | Head turns first; no twitching; giving up looks natural |

Interception totals are a rough check only. Two sources give about 8 per team per match in
the Premier League now [23, 24], but one recorded 17 ten years earlier. Much of that could be
a change in how they are counted.

## Order of work

1. ~~Other threads merge.~~ Done: PR #15 was the last one open.
2. ~~Check today's code against the plan.~~ Done, above.
3. ~~Speed up body geometry, with identical results.~~ Done: about a quarter less time over 20
   drawing scenes, up to half where the ball is close. Every position, pose and body part
   matched exactly, and so did two short matches.
4. Build, one step at a time, each shown before the next. Each step deletes what it replaces,
   and is tested for behaviour, numbers and speed.

| Step | What | Deletes (numbers from the table above) | What you'd see |
|---|---|---|---|
| ~~a~~ done | Eyes follow the head; remember where people were | 13, 14 | He is readier for a bump from the side he is watching |
| a2 | Glances round on the neck, when it is safe | - | Checking his shoulder before the ball comes |
| ~~b~~ done | Simple guesses replace the perfect forecast for chases, each player for himself | 1, 3, 4, 5, 6, 7 | Overrunning a pass that dies |
| ~~c~~ done | Surprise, adjust, give up | One plan for the whole pass | Setting off, then pulling out |
| d | What winning it is worth, against the risk | 12 | Last man holds, striker gambles |
| e | Reading the kicker, with wrong guesses | Anticipation and decisions in `cue` | Stepping in early, or sold the wrong way |
| f | Passers use their own picture | 9, 10; vision and composure in `route_value` | A pass to someone who can't reach it |
| g | Keepers use their own picture | 2 | Coming for a cross and not getting there |

Step a is in `sees`, `notices` and `pictures` (`movement.py`). `pictures` gives one player's
own idea of another, and the later steps ask it too. It works only with the full body switched
on, since the usual body has no neck. So far it changes bracing, leaning in and fending off in
the air. Seeing through other bodies is still allowed.

### Steps b and c: chasing the ball

Each player near a loose ball or a pass in flight has a small private mind (`Chase` in
`physics_clock.py`). `chase` is one look and what he does about it. It is given the ball as he
last saw it, his own `pictures` of the others and their shirts, and never another player's mind.

| Stage | What he does |
|---|---|
| Observation | Looks about four times a second. If the ball isn't in view, or isn't where he thought, he turns to find it |
| Memory | The ball and the others as he last saw them, carried on |
| Prediction | The ball goes on as it looked, slowing by a share that depends on his reading of the game |
| Judgement | Can I be there, at the pace I **think** I have? Is a mate or an opponent sooner? Take it, close down, or hold |
| Execution | The movement and foot control that were there already. The foot is planned only in the last half second |

- A look that agrees with what he expected costs him nothing. A surprise costs his reaction time.
- He keeps to a plan while it can still work. He changes it when it can't, or when it's worse
  by more than he is unsure of.
- He leaves a ball to a mate who looks nearer, but only for as long as the mate should need.
  Two can still go, or both can wait a moment.
- Tired players think they are faster than they are, by up to a quarter (**guess**, direction from [11]).
- If the ball would go between his legs or on to his shin, he puts out the nearest foot. This
  is for the full body only.

Gone: `plan_pursuit`, `pursue_loose_ball`, `press_targets`, `obstruction` and `receivable`.
Checking whether somebody stands in a passing lane is now one line of geometry per player.

**Cost**, old code and new timed on the same machine on the same day:

| | Before | After |
|---|---|---|
| Usual body, 11 short matches: per action | 5.75 s | 2.68 s |
| Usual body: per second played | 2.17 s | 1.36 s |
| Full body, 3 actions in 2 matches: per action | 175 s | 51 s |
| Full body: per second played | 39 s | 27 s |

Per action flatters the full body, because the two passages went differently and the new ones
were shorter. In one of the two matches it costs about the same per second played as before.
Body steps worked out, futures included: 157,000 before, 30,000 now.

What is left is nearly all the real thing being played out, not thinking: about 94% is the
ball in flight with everybody's body moving. Of the whole, roughly 60% is bodies meeting
bodies, 50% working out where each body part is (much of it inside the 60%), and 25% stepping.
That was the next thing to speed up, and is done, with every position staying exactly the same:

| Full body, first 600 steps of 2 matches | Before | After |
|---|---|---|
| Per player per step | 3.46 ms | 2.00 ms |
| Whole passage | 38.6 s | 23.3 s |

Each player's whole body was built every step, near anybody or not. Now one with nobody near
has only his arms built, which his hands need to swing, and is weighed only if something asks
(a knock, a slip, a turn in the air). A runner's lowest hip height is worked out only if his
hips are low. The usual body never did this work and costs what it did.

Then the hips' height, the swinging arms and the wrists went into C, again with every position
exactly the same. Same passages, timed again before and after (a second of football is 240 steps):

| Full body, first 600 steps of 2 matches | Before | After |
|---|---|---|
| Per player per step | 1.88 ms | 0.93 ms |
| Per second of football | 8.8 s | 4.6 s |

What is left: 32% stepping (no single sum in it over about 6%), 28% bodies meeting bodies (half
of it finding who touches whom, half of it players noticing each other, overlapping), 23% moving
and the ball against bodies, 13% choosing and planning, and 4% arms, which were 28%.

**In play** (usual body, 11 matches): passes kept by the passer's side went from 48 of 51 to 54
of 62, and intercepted ones from 2 to 6. More go to a teammate other than the one meant (13 of
62, before 4 of 51). Small numbers, not a check against real football.

What this step does **not** do yet:

- In the last half second he guides his foot by the ball's real path, spin included, if he can
  see it. Real players do correct until the end [1, 2], but not this exactly.
- He takes everybody else for an ordinary runner until step d or f gives him better.
- While running away from the ball he does not glance back (step a2).
- Nobody weighs what winning the ball is worth (step d).
- The engine still can't take a high ball down first time.

## Known problems to fix on the way

- `contest` never offers a pass a teammate can't reach, so the passer can't misjudge one.
- The normal league decides goals by chance, so none of this shows there.

## Still not known

- How big the errors are for professionals on a real pitch. The studies give directions,
  rarely sizes. These stay labelled as guesses until the drill in [19] is recreated.
- How often footballers move early. The best match figures are from tennis.
- Whether a surprise size that suits straight passes also suits curling ones.

## Sources

Read from abstracts, extracts and part of the text, not every full paper.

1. Brenner & Smeets 2018, *Continuously updating one's predictions underlies successful interception* (review). https://journals.physiology.org/doi/full/10.1152/jn.00517.2018
2. Zhao & Warren 2015, *On-line and model-based approaches to the visual control of action* (review). https://pmc.ncbi.nlm.nih.gov/articles/PMC4404165 . Delay range also from *Mechanisms of visuomotor interception*, 2026 (review). https://pmc.ncbi.nlm.nih.gov/articles/PMC13205071
3. *Humans can track but fail to predict accelerating objects*, eNeuro 2022. https://www.eneuro.org/content/9/5/ENEURO.0185-22.2022
4. Craig et al. 2006, *Judging where a ball will go: the case of curved free kicks in football*. https://link.springer.com/article/10.1007/s00114-005-0071-0
5. Craig et al. 2009, *Optic variables used to judge future ball arrival position in expert and novice soccer players*. https://pubmed.ncbi.nlm.nih.gov/19304642
6. Hope 2016, *Pattern recognition and anticipation expertise in soccer* (thesis). https://consensus.app/papers/details/w:ac9fe9db-175c-41f7-a8a3-b7786b6f407a/
7. Ivosevic & Stöckel 2025, corner kicks. https://consensus.app/papers/details/w:d26a1a8f-b375-4db9-b3a0-e5a79171c1c5/
8. Gredin et al. 2020, *Integrating explicit contextual priors and kinematic information during anticipation*. https://consensus.app/papers/details/w:4ef23019-e3c4-46fc-a26e-f6d008ffdf41/
9. *Quantity and quality of memory and guesses in pattern recall of complex soccer scenarios*, 2024. https://www.tandfonline.com/doi/full/10.1080/1612197X.2024.2369222
10. *Affordance-based versus current-future accounts of choosing whether to pursue or abandon the chase of a moving target*, 2020. https://pmc.ncbi.nlm.nih.gov/articles/PMC7405813
11. *Mastering the moment*, 2026 (not yet peer reviewed). https://osf.io/78ntk
12. *A comparison of perceived and actual ability level in expert and less expert athletes*, 2025. https://www.tandfonline.com/doi/full/10.1080/02640414.2025.2473154
13. *Informational constraints shape emergent functional behaviours during performance of interceptive actions in team sports*, 2012: 20 futsal passes, 10 of them intercepted. https://www.sciencedirect.com/science/article/pii/S1469029211001622
14. Triolet et al. 2013, *Quantifying the nature of anticipation in professional tennis*. https://consensus.app/papers/details/w:225c63a6-056e-460a-b39a-40b71a08c9bc/
15. Avilés Villarroel et al. 2018 (systematic review). https://consensus.app/papers/details/w:3269cc23-ab2f-47a4-a1d6-26f2e12fef84/
16. Broadbent et al. 2018, 12 expert footballers. https://consensus.app/papers/details/w:2493ad63-6736-4ceb-b806-7fecddf3d849/
17. Alder et al. 2020, 16 skilled footballers. https://consensus.app/papers/details/w:1180faff-eb45-4c8a-a756-a4dce40abb39/
18. Sheng et al. 2026 (not yet peer reviewed). https://consensus.app/papers/details/w:18592db3-b56f-404a-9be4-a2ee7331f904/
19. *Effects of fatigue on interception decisions in soccer*, 2018, 30 amateurs on a pitch. https://doi.org/10.1080/1612197X.2018.1478869
20. van Maarseveen et al. 2018, *Perceptual-cognitive skill and the in situ performance of soccer players*. https://journals.sagepub.com/doi/10.1080/17470218.2016.1255236
21. Jordet et al. 2020, *Scanning, contextual factors, and association with performance in English Premier League footballers*: 27 players, 9,574 possessions. https://consensus.app/papers/details/w:f189e165-06b0-46c9-ae50-339acf02faca/
22. Caso et al. 2024, *No evidence that visual exploratory activity distinguishes the super elite from elite football players*. https://consensus.app/papers/details/w:25511aa9-ca92-491e-86b4-7c0cc0c599fb/
23. https://socceranalytics.net/articles/defensive-actions-tackles-interceptions.html
24. https://www.withqwerty.com/research/the-enclosure-methods
