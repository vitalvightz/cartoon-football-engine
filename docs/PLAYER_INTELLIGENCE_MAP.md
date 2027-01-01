# Player intelligence: the map

The full list of what has to be designed, biggest to smallest.

> **The order of work changed on 28 December 2026, agreed by the user:** nine steps across the layers, `PLAYER_INTELLIGENCE_ORDER.md`. It also says how well each of the 67 pieces works. The layers and pieces here stay as they are.

If a later layer shows an earlier one is wrong, it is unticked and fixed. No change to the game's engine happens here.

**A tick means the design is agreed.** It doesn't mean it works yet. `practice/` tries the thinking out with simple bodies, and only the full engine can prove it.

`[ ]` not agreed, `[~]` written up and waiting for the user's yes, `[x]` agreed. **(notes)** means `PLAYER_INTELLIGENCE_DESIGN.md` or `HUMAN_PLAYERS_PLAN.md` already
has something on it. Those notes are material to check, not decisions.

**About "what the game does today":** gameplay was put together quickly on purpose, so the physics could come first. Those tables say what
to **replace**, and the few parts worth keeping. They are not a list of bugs to fix in the old code.

**About the tests in these files:** results from the practice pitch say so. Unless they say otherwise, the rest are small throwaway sketches: dots on a flat pitch, with no bodies, no real
ball and no opponents reacting. They show whether an idea can work, never that the game plays well.

**Finishing a piece:** research it, see what the game does now, say what is fake or missing, agree how it should work, write it down.

<!-- rule -->
# The rule for every layer: programme the brain, not the behaviour

Set by the user on 24 December 2026. We build how footballers see, remember, expect, judge, want, talk, learn and move. We don't build a
collection of football moves. The football should come out by itself.

- **No "in this situation, do that".** What someone does comes from what he sees, understands, wants and thinks he can manage.
- **Rules say what is possible,** never what happens.
- **Research informs how the brain works and checks the result.** It is never typed in as the answer.
- **One shared way of deciding** beats many special cases.
- **Physics alone decides what physically happens.** No rating boosts, forced movements, scripted sequences or fixed outcomes.
- **Add nothing that isn't needed.** Reuse first, and simplify before adding.

**Who does what:**

| Level | Does | Never does |
|---|---|---|
| Manager (1) | Sets what the team intends | Moves a player |
| Team (2 to 5) | Turns that into shared jobs and places | Thinks for a player, or knows more than its players |
| Player's mind (6 to 8) | Sees, expects, weighs up, chooses | Changes what his body can do |
| Body (9) | Carries it out, within its limits | Decides |
| Physics | Settles the outcome | Knows who should win |

**Ask of every piece before it is agreed:**
1. Is there a hidden "if this, do that"? What belief, want or sight would cause it instead?
2. Does anyone use something he couldn't know?
3. Is any real-football number an input when it should be a check?
4. Does it push a result, or a body, directly?
5. Does something we already have do this job?

# Part A: The team. What is my job?

## 1. The manager
How does this team want to play?
<!-- Agreed: PLAYER_INTELLIGENCE_1_MANAGER.md -->
- [x] 1.1 With the ball: short or long, fast or patient, wide or narrow
- [x] 1.2 Without the ball: how high to defend, how hard to press
- [x] 1.3 Picking the formation and the players for it
- [x] 1.4 Planning for the opponent
- [x] 1.5 Changing things during the match: score, time, tiredness, substitutions, red cards. Each player's own sense of score and time is 8.1
- [x] 1.6 How strictly players must obey

## 2. The whole team
What do all eleven do together?
<!-- PLAYER_INTELLIGENCE_2_TEAM.md. 2.2 and 2.5 are open: tried on the practice pitch, not good enough yet -->
- [x] 2.1 Shape with the ball and shape without it
- [~] 2.2 Moving together: up, back and across with the ball (notes)
- [x] 2.3 Starting an attack, with and without pressure
- [x] 2.4 Moving the ball up the pitch, including long balls
- [~] 2.5 Breaking them down near their goal
- [x] 2.6 Defending high, in the middle and deep (notes)
- [x] 2.7 Just lost it: win it straight back or run back (notes)
- [x] 2.8 Just won it: counter-attack or keep it

**Capability map** (28 December 2026, through step 4 on the practice pitch; 2.2, 2.4, 2.7 and 2.8 brought up to 29 December, with #112; evidence in `PLAYER_INTELLIGENCE_2_TEAM.md`, for those four in the step 5 parts of `PLAYER_INTELLIGENCE_ORDER.md`):

| | Works | What is missing |
|---|---|---|
| 2.1 Shape | partly | 30 Dec width audit: 40.9 m vs 47.2 in 11v11, settled 43.9 vs 54.3. Wide men drawn inward by generic-place price, not primarily #112 or sight. Role/anticipation judgment remains open; full-back A confirms reference/price outweighs weak gains in selected clips, but no isolated wrong duty. Reopen when a genuinely valuable wide opportunity is undervalued despite adequate defensive cover ([resumption gate](FULL_BACK_INTELLIGENCE.md#resumption-conditions)); [Proposal 3 audit](history/testing/POSITIONAL_PRICE.md#personal-place-price--mandatory-architectural-audit-before-proposal-3-31-december) recommends skipping standalone personal-price relief (existing team relief; no isolated fault). [evidence](history/testing/TEAM_SHAPE.md#attacking-width-and-spatial-intelligence-practice-pitch-21-24-83). |
| 2.2 Moving together | partly | Slides, steady, covers a gap, and men get back. Comes up behind the ball since 29 December, still not enough (back four 24 m behind it, before 28, real 13). 3.5 goal side, real 5.5. Runs back too eagerly |
| 2.3 Starting an attack | partly | Gets over halfway as often as real sides, just (.25); runs and passes from the back still hardly go forward |
| 2.4 Moving it up | partly | From deep as far as real sides. In midfield he still goes forward and long too soon (.75 and .34 of his first balls, real .43 and .11). After winning it deep 20 m up in 7 s (real 17.5). Rarely switches sides; 30 Dec selected long ground passes undervalued, no distinct switch-specific cause proved.  CDM A controls discriminate context, but exploratory phase filter yielded no rows, eligibility not established, no isolated faulty belief; [reopen when recurring incorrect judgement is demonstrated](DEFENSIVE_MIDFIELDER_INTELLIGENCE.md#resumption-conditions). |
| 2.5 Breaking them down | partly | Gets into the box as often as real sides, against 3 defenders where they have 4 |
| 2.6 High, middle, deep | partly | The manager moves the line. Danger can pull a defender deeper, but in matched runs he still drops too little. The full defence also steps up less evenly. Timing and coordination remain open. See [evidence](history/testing/TEAM_SHAPE.md#defensive-line-height-practice-pitch-step-5-26). |
| 2.7 Just lost it | partly | Wins it back within 5 s as often as real sides near our goal (.44, real .48) but not in their half (.28, before .19, real .44, keepers left out). Since 29 December men stand closer to it there (within 15 m 1.3, before 1.0, real 2.1); what is left: a ball that is cut out is still under control at once too often (.72, real .29): he can play it first time now (8.2), but nobody heads it (step 7). Caught short deep no more often than real sides since 29 December; after a deep loss with 4 to 6 men behind the ball it is still theirs 3 s later .81 of the time, real .52 |
| 2.8 Just won it | partly | 30 Dec: few-defender wins .094 vs .124, many-defender breaks .215 vs .209; recognises open/blocked options and recovery cost. Deep first seconds remain slow, retention high in selected spells. [New evidence](history/testing/TEAM_SHAPE.md#attacking-transitions-practice-pitch-28); no separate defect proved, J2/AA6/BB5 open.  CDM A controls discriminate context, but exploratory phase filter yielded no rows, eligibility not established, no isolated faulty belief; [reopen when recurring incorrect judgement is demonstrated](DEFENSIVE_MIDFIELDER_INTELLIGENCE.md#resumption-conditions). |

## 3. Small groups
Who works with whom?
- [~] 3.1 One presses, others cover. Step 4: one goes and the other covers; staying goal side is still missing: looked into on 29 December, no one cause found, again with step 5 (notes; "How the nearest man gets on the wrong side" in `PLAYER_INTELLIGENCE_ORDER.md`)
- [~] 3.2 Marking: guard an area, guard a person, or a mix. Step 4: a mix that nobody is told: places and their men are both looked after by whoever is nearest. As close to real attackers as real men
- [ ] 3.3 Passing a runner on to a teammate. Defenders already value cover by a nearby teammate. Quiet-ball tracking exposes more open lanes in replays. [Runner coverage evidence](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#sharing-responsibility-for-a-runner-practice-pitch-step-6-33) [Proposal 2 investigation](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--proposal-2-investigation-31-december-3384) finds a timing approximation, not proof of an intention/handovers defect. [Approved experiment](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--one-controlled-experiment-31-december) distinguished direction but overcharged some safely covered moves, with no aggregate replay benefit; first patch archived. [Narrower teammate-only experiment](history/testing/DEFENSIVE_COVER.md#teammate-only-cover-timing--approved-targeted-experiment-31-december) preserves existing shared-lane judgement and distinguishes potential timing under controlled geometry; mixed replays and unintended choice-spread coupling; user rejected both Proposal 2 runtime variants, archived. Intent and robust runner handover remain open.
- [~] 3.4 The back line: stepping up, dropping, offside. Step 4: stands and moves like real lines without being told; one man still hangs back too often, and offsides are about 3 a side, real 1.7 (they were about 10: players misjudged who was onside)
- [~] 3.5 Giving the player on the ball short options. Step 4: mates move for him about as real ones do; from the back he still seldom runs or plays forward
- [~] 3.6 Combinations: existing value accounts for a marker following and the routes opened for others. Fewer quick return exchanges, but similar forward-moving return share in the selected tracking screen. Joint timing, judging the next holder’s options and role-dependent runs remain open. [Future-holder trial](history/testing/FUTURE_HOLDER.md#future-ball-holder-anticipation-proposal-1-practice-pitch-step-6-7483) was reverted: selecting only eligible alternative receivers fixed the ranking fault, but none crossed the unchanged confidence cutoff. [Continuous influence](history/testing/FUTURE_HOLDER.md#continuous-influence-31-december-one-approved-experiment) approved for Mainn in [#140](https://github.com/vitalvightz/cartoon-football-engine/pull/140) as a validated judgement mechanism: distinguishes credible from blocked opportunity values without forcing different movements. Live-match effectiveness, actual combination coordination and sustained defensive protection remain unvalidated. [Evidence](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#attacking-combinations-practice-pitch-step-6-36)
- [~] 3.7 Staying back in case we lose it. Step 4: as many stay as in real sides, without being told; but lost deep, the ball still has only 3 men behind it, real 6. Going forward after winning it deep is mended in part

## 4. Positions
What is this one player's job, in each moment? Apply the [positional intelligence checklist](POSITIONAL_INTELLIGENCE_STANDARD.md) **once** to a new foundational position, then develop it through [shadow-play coaching](POSITIONAL_COACHING.md). GK, CB, FB and CDM foundation inventories are already assessed. A tick is not proof of professional match realism. Specialist styles (4.9) are separate.
- [x] 4.1 Goalkeeper — foundational scope accepted (46/46); A/B retained, D loss-goal exposure and C next-shooter judgement approved (65/65, 106.8% CPU). Qualitative real-football agreement; match-performance improvement unproven. Physical, collective and specialist dependencies deferred. [Completion and resumption conditions](GOALKEEPER_INTELLIGENCE.md#84--real-football-comparison-and-foundational-acceptance-31-december-2026).
- [x] 4.2 Centre-back — foundational 46/46 (#154); capability 1 accepted and merged (#159), opponent successor judgement, not proven match improvement. Capability 2 optional pre-release screen rejected/reverted: all existing values exact, 12/48 new option raw best, 0/66 eligible professional thoughts raw best or chosen; fresh 320 paired matches inconclusive; 65/65 and CPU 105.80% vs same-session 102.26%. [Evidence](experiments/centre-back/receiver-screen/RESULTS.md). Coordinated defensive depth next, independent review before progressing; physical and specialist dependencies remain.
- [x] 4.3 Full-back — ordinary foundational scope accepted (46/46), A/C retained, B skipped; no runtime change. 198 matched diagnostic starts/replays, 13/13 focused regressions; last accepted CPU 103.4% of `4859ec6` (110% limit). **Attacking width remains unresolved**: reopen only for demonstrated undervaluation of a genuinely valuable wide outlet or teammate-space benefit despite adequate defensive cover; check route/receiving valuation and role reference, not forced width. Qualitative research agreement, match-performance validation deferred. Wing-back/inverted specialist roles untouched. [Completion and resumption conditions](FULL_BACK_INTELLIGENCE.md#84--real-football-comparison-and-foundational-acceptance). Await next handoff.
- [x] 4.4 Defensive midfielder — ordinary foundational scope accepted (46/46), A/B retained, C skipped; no runtime change. 208 matched starts, 14/14 focused regressions; last CPU 103.4% of 4859ec6 (110% ceiling). **Settled midfield possession and deep-regain progression remain unresolved** (exploratory phase filter zero rows; eligibility not established; no isolated CDM-specific faulty belief). Reopen on evidence of a recurring incorrect conditional judgement, not numerical averages. Qualitative football research agreement, match-performance validation deferred. Specialist roles untouched. [Completion and resumption conditions](DEFENSIVE_MIDFIELDER_INTELLIGENCE.md#84--real-football-comparison-and-foundational-acceptance). Await next handoff.
- [ ] 4.5 Central midfielder
- [ ] 4.6 Attacking midfielder
- [ ] 4.7 Wide player
- [ ] 4.8 Striker
- [ ] 4.9 Different styles in the same position, such as a target man or a false nine

## 5. Set pieces
What happens when play restarts?
- [ ] 5.1 Kick-offs and goal kicks
- [ ] 5.2 Throw-ins
- [ ] 5.3 Corners, attacking and defending
- [ ] 5.4 Free kicks and walls: what a free kick from here is worth, and what a wall covers
- [ ] 5.5 Penalties

# Part B: One player's mind. What do I do?

## 6. Seeing and remembering
What do I actually know?
- [~] 6.1 What he can see, and what he misses (`PLAYER_INTELLIGENCE_PERCEPTION.md`)
- [~] 6.2 Looking around before the ball comes (same)
- [~] 6.3 Remembering who was where, and forgetting (same)
- [ ] 6.4 Shouts from teammates (notes). A loose-ball claim exists. Communication about a runner still needs evidence.

## 7. Expecting
What happens next?
- [ ] 7.1 Where the ball is going (notes). Step 2: balls in the air slow and hang as real ones do, and it passes its checks. 29 December: he meets a pass where he is surest to have it, not at the first spot he can just reach
- [ ] 7.2 Where players are running (notes). A small part was needed early for layer 2: beaten men run back, and being near a pass isn't cutting it out. Step 2: a defence drops off as the ball comes at it; mates' runs still open. [31 Dec forecast audit](history/testing/DECISION_UNCERTAINTY.md#forecast-reliability-and-missing-velocity-uncertainty-31-december): fresh-look near-player RMS .93/2.19m at .9/1.6s; existing velocity/cross covariance is lost when projecting uncertainty. Offline normal-sight 95% coverage .63→.95/.66→.93 using existing covariance. [#146 covariance propagation](experiments/forecast-behaviour/REFRESH.md) independently validated on current Mainn (65/65 practice tests, 97.1% CPU): preserves observed means, adds existing velocity/cross variance to forecast position error, including rebasing at reception. Corrected forecasts, not proven match improvement.
- [ ] 7.3 Who gets there first (notes). Step 2: real races called about right, on the ground and in the air, and it passes its checks
- [~] 7.4 Reading a pass, shot or feint before it happens. The practice pitch revises from observed ball motion and uses positional context. The private pass-plan shortcut is removed. Reading visible preparation remains open. [Evidence](history/testing/MOVEMENT_AND_INTENT.md#private-pass-plans-and-observable-evidence-practice-pitch-step-6-74) [Professional match footage](history/testing/MOVEMENT_AND_INTENT.md#observable-preparation-before-release-practice-pitch-step-6-74) separates visible preparation from physical commitment. [Movement under uncertainty](history/testing/MOVEMENT_AND_INTENT.md#keeping-options-open-under-uncertainty-practice-pitch-step-6-74) already values several available routes. [Live passing into movement](history/testing/PASS_RECEIVE_COORDINATION.md#passing-into-movement-practice-pitch-step-6-74) finds shorter travel along comparable runs. [Choice to contact](history/testing/PASS_RECEIVE_COORDINATION.md#from-choice-to-contact-practice-pitch-step-6-74) found loose balls inflated the difference. Discrete aims already allow for error. [Interception after release](history/testing/PASS_RECEIVE_COORDINATION.md#interception-after-release-practice-pitch-step-6-74) now compares sight, launch and response. Runner responsibility (3.3) and combinations (3.6) have evidence checkpoints, not full solutions. **Approved subcomponent (Proposal 1, [#140](https://github.com/vitalvightz/cartoon-football-engine/pull/140)):** in perceived held possession, an outfield observer continuously blends one plausible future receiver’s scene with present judgement. 64 matched activations, stronger credible-vs-blocked evaluation, 26 checks and 97.2% full cost; [scientific evidence and limits](history/testing/FUTURE_HOLDER.md#independent-research-and-architecture-review-31-december). Visible preparation, actual match outcomes and broader prediction remain open; proposals 2/3 paused. See [the order](history/intelligence/STEPS_5_AND_6.md#step-6-consolidation-31-december).

## 8. Choosing
What is my best option?
- [ ] 8.1 What I could gain against what I could lose (notes). The part step 2 needed is built early: how sure he can be, and what losing it really costs. Step 3: losing it costs what it really costs; pictures count as far as they deserve. Step 4: what being further up is worth, and being robbed
- [ ] 8.2 With the ball: pass, dribble, shoot, cross, hold or clear (notes). Built in step 3; step 4: he no longer turns back for fear of being robbed. Since 29 December he can also play a ball as it comes (S1 to S9; S3 fails: too little more often under pressure). He sees an opponent's body in the way of a low pass, and of the first 4 m of a high one (V1 to V7; V3 and V4 fail). Known fault: too sure of who gets to a pass at its other end
- [ ] 8.3 Teammate has it: support, run or stay (notes). Built in step 3; step 4: he knows his marker follows only partly. 30 Dec: clear and diverse lanes valued; wide men still drift inward from their starting places; the role/anticipation cause remains open (steps 6/7). **Approved subcomponent (#140):** one possible future holder can influence movement-option worth proportionately to uncertainty, preserving present options, effort and recovery costs. Controlled judgement validated; actual movement and match improvement not demonstrated.
- [~] 8.4 Opponent has it: tackle, hold him up, block, mark or cover (notes). Step 4: closes down like real men against real attackers; holding him up still falls short. Later: what a foul or a second yellow costs
- [ ] 8.5 Nobody has it: chase or leave it (notes). Step 2: he goes for a ball that is his. 29 December: and meets it where he is surest to have it, and keeps his eyes on one he is going to meet (W1 to W8; W3 fails by a hair)
- [ ] 8.6 When to change his mind, and when to stick (notes). Step 3: his price for stopping and turning; sticking longer made no difference. The median scale can weaken evidence for changing intention when inferior samples are introduced; context-independent reference failed pressure controls. [Merged #148 reaffirmation audit](experiments/persistence-reaffirmation/README.md): consume resolved permission to change when current intention remains preferred, without removing genuine new evidence or noise. Median scale still uncalibrated; [reference boundary](experiments/decision-reference-boundary/README.md) isolates optional extensions without changing commitment. [Evidence](history/testing/DECISION_UNCERTAINTY.md#decision-uncertainty-representational-sampling-versus-real-uncertainty-31-december). Later: playing on until the whistle
- [ ] 8.7 Bad choices that make sense (notes). 31 Dec merged #143: player/look/purpose/semantic-option keyed draws and exact-action deduplication pass controls and final sandbox suite. [Independent uncertainty audit](history/testing/DECISION_UNCERTAINTY.md#decision-uncertainty-representational-sampling-versus-real-uncertainty-31-december): distinct-option median still changes residual judgement and persistence; fixed units or pressure/stakes reference are not adequate. [Approved calibration](history/testing/DECISION_UNCERTAINTY.md#context-reference-calibration--bounded-validation-31-december) rejected on pressured reception and held actual-receiver evidence, despite enumeration invariance. [Merged #147 world RNG isolation](experiments/world-rng-isolation/README.md) separates vision from execution, not brain choice variability. Independent goal-value forecast errors now measured; strongly shared error between views (not independent option noise). Existing predictive covariance omission identified separately in 7.2; no calibrated relative-choice scale or new runtime constant. Clearance #142 refreshed after #146; original independent reference verified. [Clearance audit](experiments/clearance/REFRESH.md) finds a specific gap between possible teammate contact and credible teammate control. [Bounded contact/control/recovery correction](experiments/clearance/CONTROL_REPORT.md) distinguishes pre-reaction reach, direct control and loose-ball recovery; validated 65/65 and 100.1% CPU; accepted for merge with one residual overconfident rebound documented. Clearance refinement paused.

## 9. Doing
How does the choice become a real movement?
- [ ] 9.1 What the mind asks the detailed body for (on the practice pitch the legs now answer like real ones: starting, stopping and turning, [P1 to P6](BENCHMARKS.md#the-practice-pitchs-legs))
- [ ] 9.2 Timing: a run, a jump, a tackle
- [ ] 9.3 Correcting on the way (notes)
- [ ] 9.4 When it goes wrong: a slip, a push, a bad touch

# Part C: Making it work. Is it real, and is it quick?

## 10. What makes players different
Why would two players do different things here?
<!-- Today's ratings, what each does and what is wrong with it: ATTRIBUTE_AUDIT.md -->
- [ ] 10.1 Which rating does what, counted once each (notes). Step 2: anticipation counts once. Step 4: teamwork is a price and an understanding, not a boost
- [ ] 10.2 Habits and traits
- [ ] 10.3 Pressure and tiredness (notes)
- [ ] 10.4 Confidence and temper
- [ ] 10.5 Learning an opponent during the match

## 11. Proving it looks real
How do we know it worked?
- [ ] 11.1 Short situations to watch (works: small scenes, and real passes and attacks played back, `practice/replay.py`)
- [ ] 11.2 Numbers from real football to compare with
- [ ] 11.3 Checks that nobody knows what he hasn't seen (notes)
- [ ] 11.4 Watching full matches

## 12. Making it fast
How do 22 minds run quickly in C++?
- [ ] 12.1 Calculations every player shares (notes)
- [ ] 12.2 How often each thing is worked out (notes)
- [ ] 12.3 How the data and files are laid out (notes)
- [ ] 12.4 Build order and speed limits (notes)

# Knowing the rules
The referee enforces a rule; a player understands it when it changes what he thinks something is worth. So it is no piece of its own: it sits in 1.5, 3.4, 4.1, 5.1 to 5.4, 8.1 to 8.4, 8.6 and 10.4. The referee's own eyes are not on this map: Phase 8 of `MASTER_ROADMAP.md`. What they know now, and when each comes: "Knowing the rules" in `PLAYER_INTELLIGENCE_ORDER.md`.

# Where the map comes from

- **Levels in Part A:** a review of tactics research sorts them into individual, group, team and match tactics [1]. Positions and set pieces are split out here because each is a lot of work.
- **Moments:** FIFA's match analysis names 20 phases: seven with the ball, nine without, four set plays [2]. The table shows where each went.
- **Principles:** coaches and researchers use ten core principles, five attacking and five defending [3].
- **Games:** Football Manager 26 now gives each player one role with the ball and another without it, plus team instructions for each [4]. That is why 2.1 and layer 4 cover both.
- **Part B:** the five stages in `HUMAN_PLAYERS_PLAN.md`, with its own research. **Part C** is this project's needs, not research.

| From the research | Where it is |
|---|---|
| Build-up (opposed, unopposed) | 2.3 |
| Progression, long ball | 2.4 |
| Final third | 2.5 |
| Attacking transition, counter-attack | 2.8 |
| High, middle and low press; high, middle and low block | 2.6 |
| Defensive transition, counter-press, recovery | 2.7 |
| Corner, free kick, throw-in, penalty | Layer 5 |
| Penetration (attack the goal with the ball) | 2.4, 8.2 |
| Offensive coverage (help the player on the ball) | 3.5 |
| Mobility (run in behind) | 3.6, 8.3 |
| Width and length (spread out) | 2.1 |
| Offensive unity (attack together) | 2.2 |
| Delay (hold him up) | 3.1, 8.4 |
| Defensive coverage (back up the presser) | 3.1 |
| Balance (enough players in the right places) | 3.2, 3.7 |
| Concentration (protect the dangerous middle) | 2.6 |
| Defensive unity (defend together) | 2.2, 3.4 |

1. Rein & Memmert 2016, peer reviewed. https://doi.org/10.1186/s40064-016-3108-2
2. FIFA 2022, *Enhanced Football Intelligence*. https://www.fifatrainingcentre.com/media/native/world-cup-2022/Enhanced%20Football%20Intelligence%20EN.pdf
3. Teoldo da Costa et al. 2011, FUT-SAT, peer reviewed. https://revistas.rcaap.pt/motricidade/article/download/121/112/249
4. Sports Interactive, Football Manager 26 tactics. https://www.footballmanager.com/fm26/features/possession-out-possession-fm26s-new-tactical-evolution

Read as extracts, not whole papers.

### Responsibility recognition checkpoint (4.2 / 2.2 / 3.3)

Responsibility recognition: the shared `Moment::protection` query separates observed direct body screening, possible interception, pressure, delay, arrival and existing uncertainty by defender and legal route. It does not establish intention or guarantee a handover. 32 paired coaching passages exactly unchanged; native and 5 focused regressions pass; CPU 108.38% fixed ceiling (same-session Mainn 107.35%). Diagnostic alternative screen options did not demonstrate a recurring gap; no new decision scorer or option retained. Coordinated future response remains open pending independent approval. [Evidence](experiments/centre-back/responsibility-query/RESULTS.md).

### Forecast availability correction (1 January 2027)

Forecast availability correction: an absent-player sentinel could become a phantom deepest defender during the retreat forecast; an uncertain-player pressure prior also counted absent slots. Two factual guards preserve absence and neutral pressure; real unseen players retain uncertainty. New native regressions fail before and pass final. 14 full-roster passages exact, 58 inspected ghost slots → 0 in sparse/dismissal controls, 65/65 initial-guard and 19/19 affected final checks, final CPU 106.12% (fixed 110%, #166 104.49% same session). No cooperative judgement improvement claimed. [Evidence](experiments/centre-back/absence-forecast/RESULTS.md).

### CB pair coaching — unresolved early containment (2027-01-01)

[Coaching evidence](experiments/centre-back/pair-coaching/RESULTS.md): corrected sparse exercise inception to seed initial perception with the intended six-player roster. Two clean mirrored accelerating-carrier failures recur; some ordinary transfers already elicit complementary protection. Endpoint-based assumed carry stop diverges from existing on-ball pressure/path robbery estimate. Three proposed replacements rejected (including calibrated robbery substitution: paired and fixed-attacker passages do not restore early protection). No runtime retained; #166 recognition and #168 availability remain prerequisite reviews. Reopen only with a validated conditional route feasibility/observable acceleration and pressure estimate that protects accessible high-threat paths without predicting fixed intention, duplicating scores or sacrificing other current protection. CB professional-level collective depth remains unfinished.

### Shared proactive danger — timing and recovery (2027-01-01)

[Evidence](experiments/centre-back/proactive-danger/RESULTS.md): exact same-clock carry example exposes fictional recovery time (2.299s immediately vs 3.572s projected). Late-holder pressure can discount an already possible early route. Forced diagnostic of an existing movement option on identical frozen opposition shows early cover physically feasible, but 0.9s waiting removes it. Three bounded experiments (clock, conditional pressure, existing positional-delay relief) failed live and frozen cooperative coaching; all rejected, no runtime changes or broad gate. Preserve #166/#168. Reopen with a coherent shared feasible-action/recovery horizon including real coverage and other responsibilities, not another drift forecast or shape discount.

### Shared decision architecture — positional responsibility (2027-01-01)

[Evidence](experiments/shared-decision-architecture/RESULTS.md): formation provides manager anchoring, global reserve shape, an uncertain teammate-location prior and latent opponent marking (the sole marking-attribute runtime use), not all covered by immediate tactical value. Sparse 2v2 still priced ten nominal roles; two-role test-only diagnosis changed costs but did not repair defending. Original carrier-delay relief reduces negative occupied-space benefits and discounts already-existing nominal debt almost entirely unrelated to the contemplated movement. Signed-only and marginal-only corrections rejected in paired play. Integrated same-clock, conditional-pressure and causal new-vacancy relief improved exact local raw early-cover ranking and one fixed-path defender but exposed full-roster protection and new goals. No production retained, no broad gate. Reopen only with coherent responsibility consequences over own action, uncertain future role/coverage and succession/loose-ball states that preserve actual cooperative football; do not lower formation weights or repeat generic peer forecast/discount experiments.

### Whole-passage cooperative defending diagnosis (evidence only)
[#171 rejected integrated variant was mixed independently by team with exact replay parity](experiments/whole-passage-defense/RESULTS.md). Experimental defenders alone caused earlier shots and loss of protective depth; actual contact slowed/redirected the carrier without dispossession. Same mirrored initial retreat could succeed when subsequent pace and partner cover persisted. Existing endpoint robbery and fitted goal-side delay cannot express the conditional consequence of reachable non-dispossessing obstruction on remaining recovery time. No runtime adopted. Reopen only after uncertainty-aware single-clock path/pressure/recovery representation is validated against complete native passages (including cases where early pressure exposes defence), and before broader match/CPU validation. Do not resume detailed physics or repeat generic pressure/formation tuning. Full held-out/protected data remain locked.

### Human-source coaching evidence
[Complete professional passages](experiments/human-sourced-defense/RESULTS.md) replace invented geometry for discovery: source FIFA/FA drills cannot faithfully execute under fixed 105×68 and goal/entry/restart contracts; actual fixed-camera German learning passage (29.4s, preceding own possession through clearance, second attack and actual stoppage) shows individual shadow trajectories diverge before turnover. Next question is rest-defence positioning/receiving readiness and simultaneous recovery, not automatic pressure/position adjustments. Exact native/direct trace and extension parity; no runtime claims or changes, no protected data and no new benchmark. SkillCorner broadcast inferred frames annotated separately.

### Complete counterattack evidence (no runtime changes)
[83 genuine professional source passages, 166 exact independent CB shadows](experiments/professional-counterattack-audit/RESULTS.md). German76 (67 source clusters) primary: 46/116 relevant shadows sustained loss of protective depth; 36 already shallower, seven deeper at loss, three similar. Matched non-adverse flags: scanning14→15, urgency3→5 and reconsideration1→3 not enriched; anticipatory readiness6→1 (five source passages, five already loose-model holder), physical starting motion7→3, 24 unclassified each. Do not infer universal fault or human intent. Next bounded question: existing anticipation and movement readiness for uncertain/loose-ball possession and likely receivers, before actual recovery. No proposed code, protected data, CPU or new 320 gate; await independent review.


### Positional discipline (all phases; four variants rejected)

[Professional source discipline review](experiments/positional-discipline/RESULTS.md) finds excess longitudinal travel across original 318 ownership spans and tests 22 outcome-independent full settled phases (44 CB shadows). A consistent possession-conditional role cost improves some trajectories but fails case1006; preserving the original perception/role reference does not rescue it. A factual late-holder `held` relief correction alone and its combination fail real settled case1008 (ball-side threat abandoned despite available central teammate cover). No runtime retained. Same-identified-holder controls show noisy anchor does **not** generally cause extra reversal, so do not smooth or force line. Reopening requires one consistent time-indexed representation of continuing responsibility, attainable disruption at contact, and actual role release after uncertain ownership change, reusing existing `race`, `Way`, `Moment` and `Places`. No 320/CPU gate before a functional candidate, no protected data or physics changes; capability 1 incomplete, later positional capabilities await review.

### Continuing responsibility follow-up (four further variants rejected)

[Evidence and exact trial patches](experiments/continuing-responsibility/RESULTS.md): the centre-back can value actual lane screens, and an existing menu option can substantially improve the relevant route-arrival forecast, yet hypothetical future coverage and independent nominal role cost often outweigh early responsibility. Four separate opponent-mark substitutions failed complete real passage controls (including #1006, #1008), even when the new-mark reward was removed while preserving manager shape. No runtime retained or 320/CPU gate claimed. The next independently reviewed architectural boundary is aligning `Way`, `race`, `Moment` and the residual `Places` role responsibility on the same event timeline, preserving current screen vs uncertain future support and not conflating reaching with resolved danger. No further local mark/cost tuning without new evidence; positional discipline remains incomplete.

### Event-clock refactor and conditional availability evidence

[Event-clock experiments](experiments/event-clock/RESULTS.md) isolate candidate scene time alignment, current-holder response timing and conditional role release. All five runtime variants fail complete real-source control gate; no production retained, no 320/CPU claim. Exact #1008 matched-state diagnostic shows actual same-time wide movement substantially improves own interception/delay, but strongest existing forecast teammate stop dominates correlated aerial landing. Conditional unavailability of that teammate on the wide route increases the defensive difference 6.85x, still insufficient after uncertainty relative to independent manager/effort costs. Do not infer private intention or remove correlated aerial rule. Next approved investigation distinguishes physical future reach from availability without abandoning another actual responsibility, preserves simultaneous current screens and existing uncertainty. No fixed assignment/route bonuses; capability 1 remains incomplete.

### Shared availability / collective consequences follow-up

[Evidence and exact rejected trial patches](experiments/shared-availability/RESULTS.md): physically possible intervention is not necessarily available when an existing threat would become exposed; compatible simultaneous screens remain valid. Exact diagnostic across 12 genuine learning passages proves conditional conflicts and occasionally material team-value effects, not teammates’ intentions. Five bounded runtime variants including the final decision-time-anchored helper trajectory failed source controls, despite partial individual improvement. No runtime retained, no 320 or fixed CPU gate claim. Positional discipline remains incomplete. Further work would require a reviewed common time-indexed public protection consequence representation, not another helper selection or positional-cost adjustment. Existing #166/#168 intelligence preserved.

### Movement decisions and conditional coverage

[Worked score trace and diagram](experiments/movement-ledger/README.md) cover perception, races, shared forecasts, valuation, doubt, pace and execution. On the development branch, practice/mind/think.cpp reuses Way at conditional contact, gives outcomes independent delay evidence and reads defensive Places from the same scene as Moment. Generic formation vacancies saturate at the existing formation interval. Current disposition is in the roadmap.
