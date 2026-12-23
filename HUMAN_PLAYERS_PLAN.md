# Making players human: plan

A plan only. Building it waits until anatomy, locomotion and ball physics are finished.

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
- **Reuse:** `sees`, `use_neck`, `look_round`, `gaze`. `sees` must follow the head; today it
  follows the body.

How often players look round has been measured in Premier League matches: 0.44 times a
second on average, with central midfielders and centre-backs most and forwards least [21]. This one is
usable directly. Award winners looked round no more than their elite teammates [22], so
looking more is not a superpower. What he does with it matters.

### 2. Memory

- For each player: where, which way, how fast, and **when he last saw him**.
- It gets less certain with time. It is never quietly refreshed from the real world.
- He can also know from a touch, or a teammate's shout.
- **Reuse:** `aware`, `notices`, `sure_of`. They hold when, but not where. That is the one
  thing to add.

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

## One job per attribute

Each attribute acts in **one** stage. Where the code already uses it elsewhere, that use is
removed when the new one goes in.

| Attribute | Its one job | What it does today | What happens to that |
|---|---|---|---|
| **Anticipation** | Prediction: reading what comes next | Shortens reaction time (`cue`); reads slides (`reading`); part of support runs | `cue` share goes. Slides stay, as the same job. Out of support runs |
| **Decisions** | Judgement: weighing options well | Shortens reaction time; sharpens the choice | Only the choice stays |
| **Vision** | Observation: how much he takes in from a look | Hides danger from the passer (`route_value`) | Goes: he misses what he didn't see |
| **Composure** | Execution: clean technique under pressure | Kicking and touch; also dulls vision | Only kicking and touch stay |
| **Concentration** | Observation: not missing looks late on | Nothing | New |
| **Positioning, off the ball** | Judgement: where to be | Shape in the normal league; off the ball also drives support runs | Reused |
| **Marking** | Observation: how often he checks his man | Nothing | New |
| **Bravery** | Judgement: accepting being hurt | Taking a hit or avoiding it | Stays |
| **Aggression** | Judgement: going for 50-50s | Deliberate fouls | Both are willingness, on different choices |
| **Work rate, determination** | Judgement: how long a chase is worth it | Work rate: ground covered in the normal league. Determination: nothing | New here |
| **Flair** | Judgement: liking unusual options | Skills | Being hard to read follows by itself |
| **Teamwork, leadership** | Memory: shouts to teammates | Support runs | Shouts are new |
| **Keeper positioning / reflexes** | Judgement / reaction time | Save chance in the normal league | Same stages as everyone else |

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

The first version added about 6% to running time in short clips without full bodies. The
limit for this one: **no slower than the code before it**.

## Checking it

| Check | Passes when |
|---|---|
| Same kick, different ratings | Same ball flight, exactly |
| Change something he hasn't seen | His choice stays the same |
| Change the pass before it's struck, with the kicker's body the same | Nobody nearby reacts early |
| Turn each stage's mistakes on alone | Each gives its own kind of error |
| Raise one attribute | Only its own stage changes |
| Recreate the pitch drill in [19]: a 15.5 m run at passes of 10.8 to 13.3 m/s | Faster passes mean fewer attempts **and** fewer won |
| Compare with match footage | Defenders keep adjusting speed until the end, as in [13] |
| Looks round | Near 0.44 a second, with the right order by position |
| Slow motion, several angles | Head turns first; no twitching; giving up looks natural |

Interception totals are a rough check only. Two sources give about 8 per team per match in
the Premier League now [23, 24], but one recorded 17 ten years earlier. Much of that could be
a change in how they are counted.

## Order of work

1. ~~Other threads merge.~~ Done: PR #15 was the last one open.
2. **Speed up body geometry**, with identical results.
3. Anatomy, locomotion and ball physics are declared finished.
4. Build, one step at a time, each shown before the next:

| Step | What | What you'd see |
|---|---|---|
| a | Eyes follow the head; remember where people were | A defender caught by a runner behind him |
| b | Simple guesses replace the perfect forecast for chases and interceptions | Overrunning a pass that dies |
| c | Surprise, adjust, give up | Setting off, then pulling out |
| d | Can I / should I | Last man holds, striker gambles |
| e | Reading the kicker, with wrong guesses | Stepping in early, or sold the wrong way |
| f | Passers use the same picture | A pass to someone who can't reach it |
| g | Keepers use the same picture | Coming for a cross and not getting there |

Step b also removes the old attribute effects it replaces, in the same change.

## Known problems to fix on the way

- `earliest_reach` checks every quarter of a second and plans to **stop** at the ball, so
  defenders don't run through a pass.
- After a touch, nobody else can think again for up to 2 seconds (`trace_contact_response`).
- `contest` never offers a pass a teammate can't reach, so the passer can't misjudge one.
- Planning for a player mid-stumble can crash (`landed_short` with no landed foot). Seen in
  the first version, before PR #15 merged; to be checked again.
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
