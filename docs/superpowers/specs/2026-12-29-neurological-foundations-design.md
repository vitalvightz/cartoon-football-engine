# Instincts and protective responses: findings and plan

Written 29 December 2026 on `Mainn` at `b7b2e75`. The measurements in sections 1 to 3 are from before anything was built; each step is built only once the user approves it. Status lives in the [master roadmap](../../MASTER_ROADMAP.md).

## In short

- **Our players protect themselves in a fall, and hardly anywhere else.** A ball struck at a player's face gets no response at all: the head moves 0.0 cm and the hands stay 80 cm away.
- **Our players brace for things they cannot know yet.** A rival who appears .15 s before contact is braced for 4 ms later, at full strength. A person needs about .2 s to notice.
- **Recommendation:** one small "is something about to hit me, and since when could I tell?" estimate, shared by the ball, bodies and limbs. It sets the targets the engine already has for head, hands and bracing. No new physics.
- **Four small branches**, in this order: bracing waits until he has noticed; he flinches from a ball at his head; his hands come up if there is time; the same for an arm, head or boot.
- **What this will not fix.** Much of the robotic look is physical and stays deferred: arms that swing about twice too hard, a perfectly level running head, a neck that barely gives, and pushed limbs that all spring back the same way. This work adds missing reactions. It does not make ordinary running look looser.

**Done, from the broadcast camera:** a shot is hit at a man's head. He flinches, and if he is far enough away his hands get there; if he is too close, it hits him. A man who sees a challenge coming is set for it; a man hit from behind is not. Men who mean to head the ball still head it.

## 1. What the research says

Every study here was read as an **abstract only**, except [20], [36] and [37], read in full on 29 December 2026, and where the repository already records more. Under the [testing standard](../../TESTING_STANDARD.md), a number must be checked in the full paper before it becomes a fixed benchmark. Numbered references are at the end.

### Established findings

| Topic | Finding | Source and people |
|---|---|---|
| Falls | Protective movements in unexpected falls are repeatable, not random. The wrist lands almost together with the pelvis (38 ms apart) | [1] adults 22-35 |
| Falls | From a warning, hands reach a protective position in 530 ± 60 ms forwards and 658 ± 80 sideways, noticing included | [2] women 18-35 |
| Falls | Arm muscles tense about 100-120 ms before landing whatever the speed; how hard depends on the speed | [3] 13 younger adults |
| Falls | Hands down do not guarantee a safe head: hands hit in 74% of falls, the head in 37%, with no clear link. Turning helped | [4] 227 falls, older people in care |
| Falls | Technique is learnable: 30 minutes' training cut hip force 17%. Judo novices' heads whip back more than experts' | [5], [6] |
| Balance | Arms answer a slip or a shove as early as the legs do, and more for a bigger shove | [7], [8] |
| Balance | Arms help a trip mostly by delaying the body's turn; the arm on the other side does most | [9] 10, [10] younger adults |
| Balance | Even the first arm response depends on the direction of the shove. It also differs a lot between people | [11] 12 young adults |
| Things coming at us | Adults flinch their heads from an approaching shape mostly when distracted. Concentrating adults hold the flinch back | [12] |
| Things coming at us | A startle comes first and is the same on both sides. A second response follows, aimed at the threatened spot | [13] monkeys |
| Things coming at us | The body keeps a "safety margin" 20-40 cm from the face. It is larger in more anxious people | [14] 15 adults |
| Things coming at us | Boxers' trained guard changes this reflex | [15] 13 boxers, 13 others |
| Things coming at us | **In real play**, softball pitchers start to defend themselves .202 s after a ball is hit back at them, amateurs and professionals alike, sooner the greater the threat. Abstract only | [38] 84 balls, nine tournaments |
| Things coming at us | Told to guard the head, waiting for it, best of 8 tries: hands start after 105 ± 19 ms from 8.25 m and 71 ± 15 from about 5 m, ball at 76 km/h; 143-182 ms more to get there (men) | [36] 24 adults |
| Things coming at us | Busy with a task, a sharp tip coming at the eyes from the side of their view: the **head** starts back mostly after 200-400 ms, most often about 300, whatever the task, and sooner from nearer | [37] 11 and 9 adults |
| Football | Women shut their eyes 1.9 frames before a header, men 1.6, so even a wanted header has a late blink. 4% of head impacts were not meant | [39] 973 impacts, 2023 World Cup |
| Startle | It shows earliest in the neck muscles, and fades with repetition | [16], [17], [18] |
| Getting set | Catchers tense about 100 ms before impact, timed by when it will arrive and sized by the momentum they **expect** | [19] |
| Getting set | When a shoulder push is predictable the body sways 17 ± 5.5 mm, when it is not 28 ± 9.6 | [20] 8 adults |
| Getting set | Surprised men's neck muscles reacted 260% more strongly than warned men's, and their heads still accelerated more | [21] |
| Getting set | Youth ice hockey players who saw a collision coming tended to have less severe head impacts | [22] |
| Conscious or not | A fast reach corrects itself at 125-160 ms and cannot be reversed at will; from about 160 ms it can | [23], [24] |
| Conscious or not | Balance responses beat any voluntary movement, but the brain sets them up beforehand from warning and experience | [25] |
| Conscious or not | Thinking hard about something else barely changed young adults' balance recovery | [26] 15 adults |
| Head and arms | The head stays level within about 20° while walking, running and hopping | [27] 10 adults |
| Head and arms | Arm swing in running is mostly passive: the arms damp the body's turn | [28] 10 adults |
| Differences | People who avoid thrills show a stronger startle under threat; thrill-seekers a weaker one | [29], [30] |
| Differences | Fear (standing at a height) makes arm and leg responses earlier and larger | [31] 26 young adults |
| Differences | Tiredness worsens movement most when the turn is unexpected | [32] 45 female footballers |
| Football | Of 192 head incidents, 58% were heading duels. An arm, elbow or hand hit the head in 41%, a head in 32%, a foot in 13% | [33] 313 elite matches |
| Football | Unexpected ball contacts and head-to-head hits give the highest head accelerations | [34] review |

### What we would be assuming

These have no direct measurement and stay **provisional**.

| Assumption | Why this value |
|---|---|
| A flinch from something seen starts after .20 s (was .15; changed 29 December, before anything was run) | What pitchers do in real play, .202 s [38]. People told to expect it manage about .1 [36]; people busy with something else take about .3 [37]. Those are hands and whole-body defences, and heads fleeing a robot's tool: nobody has timed a footballer's head |
| He flinches only once it will arrive within .6 s | Adults seem to judge by time left [12], and a full answer with the hands takes about .53-.66 s [2]: anything later than that can be dealt with, so is no shock. Nobody flinches from a lofted ball two seconds away |
| Chin down 45°, face 45° from the ball | Photographs only: a defender hit by a shot, a coach beside the pitch, a man ducking a shoe. No study measured the angles |
| The hands' guard starts after the player's own reaction time | It is aimed and slower than the startle [13]. Ours (.18-.38 s) plus 279 ms of movement [35] gives .46-.66 s, around the measured 530 ± 60 |
| A threat is worth guarding against if it will pass within 20-40 cm of the face | [14] measured this with a reflex to the hand, not with a ball |
| Bravery relates to thrill-seeking and low anxiety | Reasonable, but nobody measured football bravery. It supports a direction, not a size |
| Ordinary adults stand in for footballers | No study here measured professional footballers' protective reflexes |

**Not found:** guarding the face from a **football** in open play, how footballers' instincts differ by level, or a link between aggression and reflexes. Aggression therefore gets no reflex effect here.

## 2. What we have now

I measured this on the engine's own scenes with scratch scripts and changed nothing. Each setup ran once.

### Existing abilities

| Ability | Where | Judgement |
|---|---|---|
| Arms save a fall, chin tucks, lying leg folds | `native/physics/falling.cpp` | **Good.** Hands land first, as in people |
| Arms thrown out when off balance, tripped or slipping | `throw_arms`, `native/movement/strides.cpp` | Good timing and direction |
| Tensing for a hit from a body | `foresees`, `native/movement/awareness.cpp` | Right idea; notices too soon |
| Going round or hopping over a man on the ground | `avoids` | Good; waits for his reaction time |
| Remembering who is near, less surely with time | `notices`, `sure_of` | Good, but keeps no position |
| Eyes follow the ball | `use_neck`, `native/physics/hands.cpp` | Always the ball, even when he could not see it |
| Arm across a rival, holding off in the air | `native/physics/arms.cpp` | Works; on the ground no match code asks for it |
| Seeing, attention, memory and doubt | practice brain, `practice/mind/` | The proper long-term source of what he perceives. Phase 7 owns it |

### Measurements

| Test | Result | Meaning |
|---|---|---|
| Ball at the face from 10 m at 50, 80 and 110 km/h | Head 0.0 cm, hands never within 80 cm, bravery no effect | **No response at all** |
| Man running at a standing player at 10, 18 and 25 km/h, facing him | Tenses about .6 s before; hands stay 40-53 cm **below** the shoulders | He balances; he does not guard |
| The same from behind | No tensing; arms move 12-17 ms after the touch | Right not to tense. The arms answer early: people take about 100 ms [9] |
| Rival first in view .35, .25, .15 or .08 s before contact | Tenses 4 ms later, at full strength, every time | **Ignores reaction time** |
| The same runner at 60 kg and at 95 kg | Tenses 4.4 against 6.7 m/s² | Knows his exact mass |
| Falls: front, back, side, running, tripped | Hands before hips and head in most; front wrists .65/.77 s, pelvis .82 (people .68 and .72) | Close to real |

### What is missing

1. Any response to a ball, arm, head or boot coming at the head.
2. A moment of noticing. "He is in view" counts as "he has already reacted".
3. A second, aimed response after the startle. The hands only ever balance.
4. A link between intention and instinct: nothing decides between "I'm heading this" and "protect yourself".
5. A difference between surprised and prepared, beyond tensed or not.

### What is a fixed response rather than a reaction

| Where | What is fixed | Suggested handling |
|---|---|---|
| `foresees` | `if (sees(...)) sure = 1` | Fix in step 1 |
| `throw_arms` | One set of three numbers for every upset | Keep. Research supports one direction-led response [11] |
| `leans_in` | Untidiness in the air is a sine of the take-off time | List: a disguised dice roll. Belongs to jumping |
| `holds_off` | Push in the air is `.5 × bravery` | Move to aggression in Layer 10 |
| `use_neck` | Always looks at the ball | Leave to the brain's own looking |
| `fall_arms` | Same save however long he had, or what his hands are doing | Later; falls were just reworked in #87 |
| Theatrics | Chosen by the player's luck number | Leave; deliberate behaviour, not instinct |

### Hidden knowledge

| He knows | How often it matters | Handling |
|---|---|---|
| A rival is coming the instant he appears | Often: blind-side contact | Step 1 |
| Where an unseen rival is **now** | Sometimes | Wait for the brain's remembered picture. Building a second memory would duplicate it |
| A rival's exact mass | Rarely matters: people can see most of a man's build | List only |
| Where the ball is when it is behind him | Shows only in where he looks | Wait for the brain's own looking |

## 3. Ways to build it

| Way | For | Against |
|---|---|---|
| A. Patch each mechanism separately | Smallest first change | Ball, body, elbow and boot each get their own idea of "coming at me". Four rules to keep in step |
| **B. One shared estimate, feeding existing targets (recommended)** | One rule for noticing and timing; works for anything that moves; easy to move to another physics engine | Needs a little care not to change ordinary contacts |
| C. A separate reflex system with states such as flinching, guarding and bracing | Easy to picture | Named states and a second intelligence, both of which you ruled out |

## 4. The design

### One estimate

For the ball, a rival's trunk, or a rival's arm, head or boot, the player asks:

1. **Can he see it?** The existing `sees`.
2. **Will it hit, where and when?** Closest approach, from its position and speed. `foresees` already does this sum for trunks; it becomes shared.
3. **Since when could he tell?** The first moment it was both in view and on course for him. This is the only new memory: one time for bodies and one for things at his head. A deflection that newly threatens him starts the clock again. A brief break shorter than his reaction time does not, so jostling in a crowd does not keep resetting it.

### Three levels

| Level | Starts | Decides | Examples |
|---|---|---|---|
| **Reflexive** | .20 s after he could tell | Nothing: it fires for every threat, whoever he is; larger the nearer and more sudden | Chin tucks, head turns away |
| **Automatic** | After his reaction time | Aim and size, from time left and how sure he is | Hands to the face, tensing for a shoulder, arms for balance |
| **Conscious** | When the brain says | What he is trying to do, and what risk he accepts | Heading it, staying in the duel, pulling out |

### Who wins when they disagree

There are no states. Each level proposes a target for a body part, and each target has a weight.

- The automatic weight rises smoothly from 0 to 1 as the time left shrinks towards the time the movement needs, plus a small margin. With plenty of time, he carries on.
- **A ball he has set himself to play is not a threat.** It is no surprise to him, so neither the flinch nor the hands start. This matches people holding the flinch back while concentrating [12], and it depends on what he is doing, never on how brave he is. Something else coming at him, such as an elbow, still counts.
- **Bravery can shrink the margin of the automatic level. It cannot touch the reflex.**
- Hands already saving a fall keep doing that.

### What it hands over

Targets only: where a body part should go, how soon, and how firmly. Nothing about forces, joints or contacts.

| Intention | Existing channel |
|---|---|
| Tense for a hit | `awaited` |
| Turn or tuck the head | `gaze` target |
| Hand to a place | arm target in `arms.cpp`, which today accepts only a rival's trunk |
| Arms for balance | `throw_arms`, unchanged |

Today's engine turns these into movement. If Chaos later replaces part of the body, it would receive the same targets. No adapter is needed or proposed.

### Attributes

The first four steps add **no** attribute effects; they use only the existing reaction time. Your rule is that mechanisms come first and attribute work belongs to Layer 10. This table is the proposal for then.

| Attribute | Should affect | Must not affect | Today |
|---|---|---|---|
| Bravery | How late he breaks off his own action to protect himself; whether he enters at all | The reflex: when it starts and how large it is | Costs him in `avoids`; pushes in the air |
| Anticipation | How early he can tell, from the kicker's shape or a runner's line | Reaction itself | Also shortens reaction in `cue`, so it would count twice. The human players plan already removes that |
| Composure | Keeping his eyes and his action under pressure | Reflex, strength | Brain only |
| Concentration | How fresh his picture is, so a lapse means he can tell later | Balance responses [26]. No dice roll | Brain only |
| Decisions | Which way out he picks | Reaction, reflex | Shortens reaction in `cue`; options in `avoids` |
| Aggression | How willingly he goes into contact, and how hard he holds off | Any protective response (no evidence) | Not in movement |
| Balance | How big an upset he recovers from | Noticing | Already works |
| Fatigue | Strength and quality of the response, more so when surprised [32] | A second penalty on reaction | Already in `freshness` and the mental ratings |

## 5. What can be done when

**Now, with the body as it is**

- Bracing that waits until he has noticed.
- Flinch of the head.
- Hands to the face, if there is time.
- The same for arms, heads and boots.

**Design now, build after other work**

| What | Waits for |
|---|---|
| Remembering where an unseen rival was; a glance at a rival before contact | Phase 7 brain joined to the body |
| Bravery, composure, concentration and aggression effects | Layer 10 |
| Hands already up in a free-kick wall; choosing to turn away | Brain: deliberate choices |
| Forearm between himself and a man he sees coming | Phase 2 duels ([#59](https://github.com/vitalvightz/cartoon-football-engine/pull/59)): it adds a real push, so it changes contacts |
| Fall arms that depend on time and on what the hands hold | A look at falls as merged in #87; no attribute for fall technique exists, and I don't suggest one |

**After the Unreal and Chaos assessment** (already documented in the [physics library investigation](../../PHYSICS_LIBRARY_INVESTIGATION.md))

- A neck that gives and shoulders that shrug. Until then, tensing the neck has almost no effect on the head.
- Limbs with their own momentum and stiffness. Until then, a raised arm costs the trunk nothing, and a tensed arm is no firmer.
- Passive arm swing, and running head movement. Research calls arm swing mostly passive [28], so faking it from the brain would be the wrong layer.

## 6. Steps and checks

One behaviour and one branch each, merged and approved before the next. Line counts are my estimates.

| Step | What changes on screen | Code | Main risk |
|---|---|---|---|
| **1. Getting set takes noticing** (built, [results](#step-1-results-29-december-2026)) | A man hit just as he turns, or blind side, is caught out | No new estimate or time was needed: being in view counts only once `sure_of` says he has noticed. `awareness.cpp`, `contacts.cpp`, 4 lines | More falls from surprise hits. Contacts seen in good time must not change |
| **2. Flinch** (built, [results](#step-2-results-29-december-2026)) | Head tucks and turns from a ball at it | `use_neck`, one new time (`alarmed`). About 25 lines ([plan](../plans/2026-12-29-flinch.md)) | Spoiling headers |
| **3. Hands up** | Hands reach the face if he is far enough away | Arm target may be a point in front of his own face. `arms.cpp`, target choice only. About 30 lines | **Handball:** a guarding hand could be an offence. The rules have no detector for a hand touching the ball yet, so nothing is given today; whoever adds one must allow for this |
| **4. Arms, heads and boots** | Flinch and guard in aerial duels | Same estimate on near rivals' limbs. About 20 lines | Cost in crowds |

For steps 2-4 I'd first compare with a handful of real photographs, as your rules ask.

**How far away is far enough?** With a typical .23 s reaction and 279 ms to raise the hands [35], a ball at constant speed needs about 7 m at 50 km/h, 11 m at 80 and 16 m at 110. Closer than that it should hit him. This comes out of the timing; nothing in the code would say it.

### Acceptance checks

Fixed now, before anything is built. Each goes into the testing standard in the first commit of its step.

| Id | Step | Kind | Check | Accept |
|---|---|---|---|---|
| I1 | 1 | Software | Rival appears .35, .25, .15 and .08 s before contact, reaction .23 | No tensing sooner than .23 s after he appears, so none at all in the last two |
| I2 | 1 | Software | Rival from behind, never seen | No tensing before the touch, as now |
| I3 | 1 | Software | Facing run-ins at 10, 18 and 25 km/h, seen for longer than his reaction | Identical to before (`tools/checks/same.py` or the scene's own numbers) |
| I4 | 1 | Benchmark, provisional | Sway when a shoulder push is unexpected against expected [20] | Ratio 1.6; accept 1.3-2.0. **Read the paper first**; drop it if the push cannot be matched |
| I5 | 2 | Software | Ball at the head at 50, 80 and 110 km/h from 10 m | Head starts .20 s after the strike, within a tick (4 ms) |
| I6 | 2 | Software | Same with bravery 1 and 99 | Head movement identical |
| I7 | 2 | Software | Ball passing 1 m wide; ball from behind; lofted ball in the air for 2 s | No response; for the lofted ball, none until .6 s before it arrives |
| I8 | 2, 3 | Software | A ball he means to head, take on the chest or jump for, connected bodies on. (The sandbox `header` scene has no ball near it, so it proves nothing here) | Ball leaves exactly as before |
| I9 | 3 | Benchmark, provisional | From when he could tell until the hands guard [2] | 530 ms; accept 410-590 (one SD slower, two faster). Reaction .28, the model's average, as B6 |
| I10 | 3 | Software | Ball at 50 km/h from 10 m; 110 km/h from 10 m | Hands there first; hands not there |
| I11 | 4 | Software | Rival's forearm at the head, seen and unseen | Flinch only when seen |
| I12 | all | Software | Time of the affected scenes and a 22-man crowd | No more than 10% slower; I expect under 2%, not yet measured |
| I13 | all | Visual | Sandbox and drawings, slow motion, side and front | Judged by you from the broadcast view |

I9's people are ordinary young women, not footballers, so it guards against nonsense and does not prove realism. The full suite has [eight known failures](../../KNOWN_TEST_FAILURES.md); no step may add one.

**Stopping rule:** if step 1 changes a contact that was seen in good time, it goes no further until I understand why.

### Step 1 results (29 December 2026)

Base `3ef1e92` against the change; same scenarios, connected bodies on. The player stands and a runner comes at 10, 18 or 25 km/h on five lines up to 20 cm off centre, so 15 runs a row.

| Check | Before | After | Result |
|---|---|---|---|
| I1: in view .35 / .25 / .15 / .08 s before contact, reaction .23 | Set 4 ms after he appears | Set at .237 s in 13 / 2 / 0 / 0 of 15 | Met |
| The same, reaction .18 and .28 | 4 ms | .188 and .287 s: each man's own time | Met |
| I2: from behind, never seen | Never set | Never set, 15 of 15 identical | Met |
| I3: seen for longer than his reaction | | 30 of 30 identical | Met |
| Turns round to find a runner (60 runs) | Set before his reaction time in 36 of 36 | 0 of 21 | Met |
| Seen, lost and seen again | Set at once | Set at once: no second wait (unit test) | Met |
| Hit before he noticed (30 runs) | | 29 identical to the engine's own `heedless` man, so nothing is added to the touch response | Met |
| I4: sway ratio | | | **Dropped**. Corrected: I said only the abstract could be read, but the paper is free. Read in full, it still cannot be matched: a light weight on a string knocks both **outstretched hands**, and our players get set only for bodies. Raising how much getting set helps would also be body physics, which these steps may not touch |
| I12: 22 men spread / 10 crowding / 6 pairs, ms a tick (medians of 3) | 1.44 / .56 / .87 | 1.40 / .57 / .83 | Met: no measurable cost |
| I13: drawings, side and front | A wide bracing step .24 s before the hit | No step; caught upright | For the user to judge |

**Every other difference, and its cause.** Each half of the change was run alone.

- *When play opens, whoever is in front of him is already known.* Without this, 38 of 73 two-player sandbox scenes changed, because many start with a rival within .3 s and he would have had to notice him from nothing. With it, 4 move differently (`tackle_shin`, `slide`, `headon6`, `headon_both6`): he also knows the man for his other uses of awareness from the first tick, not only for getting set. Over 25 starts up to 2.6 cm apart, falls went from 21 to 25 for the man slid at in `slide`, and from 21 to 13 in `headon_both6`, where they meet .11 s after the start. It matters only in the first fraction of a second of a scene.
- *Getting set takes noticing.* 3 of 18 connected-body passages of the full engine play out differently (`deep_build_up` 3, `high_press` 2, `kickoff` 2). Whole matches with connected bodies off are identical.

**Tests:** contacts 68, the same five known failures with the same numbers; gait, the same two as on the base commit; arms, tackles, body shape, shared clock, native, ball contact and control, jumps, feet, keeper, styles, match and the practice brain (51) all pass.

**Limits**

- A man he has already noticed who suddenly changes course is still braced for within 4 ms, as before. The full cure is a clock that restarts, which needs a new time in the player row.
- Being caught out shows in the body more than in the result. When the runner appeared late, 57 of 60 fell against 55 before, and ground given was within 10%. Even a man set in good time is knocked as far (2.01 m) as one hit from behind (1.99 m). That is the body's own bracing strength, which this step may not touch.

### Step 2 results (29 December 2026)

Base `9cb1131` against the change, connected bodies on. Acceptance numbers were fixed before the first run.

| Check | Result | |
|---|---|---|
| I5: head starts to move after a strike from 10 m at 50 / 80 / 110 km/h | .200 s each (pitchers in real play .202 s) | Met |
| I6: bravery 1 and 99 | Identical | Met |
| I7: ball 1 m wide, knee high, or from behind | No flinch | Met |
| I7: lofted, 2 s in the air | Watches it, then flinches within the last .6 s | Met |
| I8: ball headed, chested or jumped for | Ball leaves exactly as without the reflex | Met |
| I12: 22 men spread / 10 crowding / 6 pairs / 22 with a ball driven through them, ms a tick (medians of 5) | 1.63 / 1.01 / .79 / 1.41 before; 1.63 / 1.01 / .80 / 1.43 after | Met: no measurable cost |

**How far he gets is not set anywhere; it follows from the time he has.** Of the full 45° down and round:

| Strike | Time | Chin down, face away | Head moves |
|---|---|---|---|
| 80 km/h from 5 m | .22 s | 1° | 0 cm: it simply hits him |
| 110 km/h from 10 m | .32 s | 20° | 3 cm |
| 80 km/h from 10 m | .44 s | 35° | 6 cm |
| 50 km/h from 10 m | .70 s | 44° | 8 cm |

**What else changed.** Nothing in 114 sandbox scenes, nor in the actions and outcomes of 66 passages of the full engine. A closer look at 60 passages found flinches only in the trials a kicker runs before choosing how to strike it, never by the man a pass was meant for. In 24 lofted balls contested by two men with a third behind them, 22 ended the same and 2 with the ball about 1 cm away; the third man often ducks a ball coming on at him.

**Drawings:** `lone_flinch`, `lone_flinch_front` and `lone_flinch_side` in the sandbox. Beside the photographs the head bows and turns the same way. In the photographs the shoulders rise and a hand comes up too; ours do not.

**Tests:** `tests/test_flinch.py` (6). Contacts and gait keep the same five and two known failures; arms, tackles, body shape, shared clock, native, ball contact and control, jumps, feet, keeper, styles, match, sandbox and the practice brain all pass.

**Limits**

- The size of the flinch comes from photographs, not measurements. The .20 s comes from the summary of [38]; its full text could not be opened.
- A ball that only just misses (passing within 40 cm of the middle of his head) makes him flinch too, so the head goes down and comes back up. People do this.
- He judges the ball by gravity alone, so a swerving one is recognised a little late or early.
- Any speed counts: a gentle ball he has no plan to play makes him turn away as a hard one does.
- Passages of play with a shot at someone's head are rare, so this is proven in set-up scenes more than in matches. Whole matches run with connected bodies off and do not show it at all.

## 7. Keeping clear of other work

- **Brain (Phase 7):** nothing in `practice/` is touched. When the brain joins the body, its picture replaces `sees` as the source of "can he tell?", and nothing else changes.
- **Arm-spring trial:** paused, and it edits `arms.cpp`, `contacts.cpp` and `hands.cpp` too. Resuming it later will need a small merge.
- **Joints, stiffness, torque, inertia and collisions:** not touched.
- **Gait and cutting:** not touched. A hand near the face shifts his weight slightly, as any arm movement does today.

## References

According to PubMed and OpenAlex. Abstracts only, but for 20, 36 and 37.

1. Hsiao & Robinovitch 1998, J Biomech, [10.1016/S0021-9290(97)00114-0](https://doi.org/10.1016/S0021-9290%2897%2900114-0)
2. Robinovitch 2005, J Gerontol A, [10.1093/gerona/60.12.1553](https://doi.org/10.1093/gerona/60.12.1553); also quotes the real-fall times (wrist 680 ± 116 ms, pelvis 715 ± 160)
3. Borrelli 2023, J Biomech, [10.1016/j.jbiomech.2023.111515](https://doi.org/10.1016/j.jbiomech.2023.111515)
4. Schonnop 2013, CMAJ, [10.1503/cmaj.130498](https://doi.org/10.1503/cmaj.130498)
5. Weerdesteyn 2008, J Electromyogr Kinesiol, [10.1016/j.jelekin.2007.06.010](https://doi.org/10.1016/j.jelekin.2007.06.010)
6. Koshida 2017, J Sports Sci, [10.1080/02640414.2016.1210194](https://doi.org/10.1080/02640414.2016.1210194)
7. Marigold 2003, J Neurophysiol, [10.1152/jn.00683.2002](https://doi.org/10.1152/jn.00683.2002)
8. McIlroy & Maki 1995, Neurosci Lett, [10.1016/0304-3940(94)11200-3](https://doi.org/10.1016/0304-3940%2894%2911200-3)
9. Pijnappels 2010, Exp Brain Res, [10.1007/s00221-009-2088-7](https://doi.org/10.1007/s00221-009-2088-7)
10. Roos 2008, Gait Posture, [10.1016/j.gaitpost.2007.05.001](https://doi.org/10.1016/j.gaitpost.2007.05.001)
11. Corbeil 2013, Gait Posture, [10.1016/j.gaitpost.2012.07.017](https://doi.org/10.1016/j.gaitpost.2012.07.017)
12. King 1992, Perception, [10.1068/p210245](https://doi.org/10.1068/p210245)
13. Cooke & Graziano 2003, J Neurophysiol, [10.1152/jn.00513.2003](https://doi.org/10.1152/jn.00513.2003)
14. Sambo & Iannetti 2013, J Neurosci, [10.1523/JNEUROSCI.0706-13.2013](https://doi.org/10.1523/JNEUROSCI.0706-13.2013)
15. Biggio 2019, Sci Rep, [10.1038/s41598-019-43258-8](https://doi.org/10.1038/s41598-019-43258-8)
16. Brown 1991, Brain, [10.1093/brain/114.4.1891](https://doi.org/10.1093/brain/114.4.1891)
17. Blouin 2006, J Physiol, [10.1113/jphysiol.2006.108274](https://doi.org/10.1113/jphysiol.2006.108274)
18. Nijhuis 2010, J Neurophysiol, [10.1152/jn.01080.2009](https://doi.org/10.1152/jn.01080.2009)
19. Lacquaniti & Maioli 1989, J Neurosci, [10.1523/JNEUROSCI.09-01-00134.1989](https://doi.org/10.1523/JNEUROSCI.09-01-00134.1989)
20. Santos 2010, J Electromyogr Kinesiol, [10.1016/j.jelekin.2010.01.002](https://doi.org/10.1016/j.jelekin.2010.01.002)
21. Siegmund 2003, Spine, [10.1097/01.BRS.0000051911.45505.D3](https://doi.org/10.1097/01.BRS.0000051911.45505.D3)
22. Mihalik 2010, Pediatrics, [10.1542/peds.2009-2849](https://doi.org/10.1542/peds.2009-2849)
23. Day & Lyon 2000, Exp Brain Res, [10.1007/s002219900218](https://doi.org/10.1007/s002219900218)
24. Pisella 2000, Nat Neurosci, [10.1038/76694](https://doi.org/10.1038/76694)
25. Jacobs & Horak 2007, J Neural Transm, [10.1007/s00702-007-0657-0](https://doi.org/10.1007/s00702-007-0657-0)
26. Small & Neptune 2022, Gait Posture, [10.1016/j.gaitpost.2022.04.010](https://doi.org/10.1016/j.gaitpost.2022.04.010)
27. Pozzo 1990, Exp Brain Res, [10.1007/BF00230842](https://doi.org/10.1007/BF00230842)
28. Pontzer 2009, J Exp Biol, [10.1242/jeb.024927](https://doi.org/10.1242/jeb.024927)
29. Lissek 2005, Emotion, [10.1037/1528-3542.5.4.396](https://doi.org/10.1037/1528-3542.5.4.396)
30. Lissek & Powers 2003, Biol Psychol, [10.1016/S0301-0511(03)00053-X](https://doi.org/10.1016/S0301-0511%2803%2900053-X)
31. Cleworth 2016, Gait Posture, [10.1016/j.gaitpost.2016.04.006](https://doi.org/10.1016/j.gaitpost.2016.04.006)
32. Alimoradi 2024, PLoS One, [10.1371/journal.pone.0302144](https://doi.org/10.1371/journal.pone.0302144)
33. Andersen 2004, Br J Sports Med, [10.1136/bjsm.2003.009357](https://doi.org/10.1136/bjsm.2003.009357)
34. Caccese & Kaminski 2016, Sports Med, [10.1007/s40279-016-0544-7](https://doi.org/10.1007/s40279-016-0544-7)
35. DeGoede 2001, J Gerontol A, [10.1093/gerona/56.9.M584](https://doi.org/10.1093/gerona/56.9.M584); older women took 335 ms
36. Lipps 2013, J Sports Sci, [10.1080/02640414.2012.746726](https://doi.org/10.1080/02640414.2012.746726); full text PMC3608833
37. Hattori 2012, J Robotics Soc Japan, [10.7210/jrsj.30.648](https://doi.org/10.7210/jrsj.30.648); in Japanese; times read off its Figs 5 and 7
38. Lyu 2025, Sports Eng, [10.1007/s12283-025-00523-6](https://doi.org/10.1007/s12283-025-00523-6); the publisher's page would not load, read it in full before setting a benchmark on it
39. Peek 2024, BMJ Open Sport Exerc Med, [10.1136/bmjsem-2024-002066](https://doi.org/10.1136/bmjsem-2024-002066); abstract
