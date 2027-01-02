# Testing standard

**Binding, permanent rules.** Read this before designing or interpreting tests. Development instructions live in [AGENTS.md](../AGENTS.md).

**Simulation tooling:** choose the [existing parallel runner](../README.md#fast-testing--use-the-existing-tools) before designing a batch; use [`practice.lab.many()`](../practice/README.md#fast-parallel-2d-experiments) for independent 2D brain simulations, not a new serial harness. Keep the fixed CPU comparison interleaved and isolated from concurrent work.

Read only the relevant evidence (older code comments that refer here by check ID can use the benchmark index):
- [ATTRIBUTE_CALIBRATION.md](ATTRIBUTE_CALIBRATION.md): rating scales, scientific anchors and numbered sources.
- [BENCHMARKS.md](BENCHMARKS.md): accepted benchmark configurations, latest recorded measurements and the index of case-specific checks.
- [Research index](RESEARCH_INDEX.md): find relevant research, tools and conflicting targets.
- [Research archive](history/testing/README.md): complete historical experiments, rejected proposals, original pre-registered criteria and detailed findings.
- [Master roadmap](MASTER_ROADMAP.md#current-development-state): current scope, dependencies and approval gates.

## Three kinds of test

- **Universal**: a mathematical invariant or physical law (momentum, grip,
  joint limits, body dimensions). No player ratings; never loosen it for one.
- **Software**: behaviour of the code (determinism, sharing one clock, legality,
  one rating moving one result). Ratings only as inputs to compare.
- **Research benchmark**: a number or pattern measured in people. The benchmark method below applies.

## Benchmark method

1. Record the population: age, sex, training, competitive standard, measured
   capabilities.
2. Name the attributes that bear on the result and give each one rating from its
   own scale in [attribute calibration](ATTRIBUTE_CALIBRATION.md). A measured capability beats the football standard. Do not assume
   technical, physical and mental ratings are equal.
3. Match conditions: starting speed, body mass, height, direction, effort,
   surface, task, measurement definition. Write down what cannot be matched.
4. Write the expected result and tolerance, and the reason, **before running**.
5. One configuration per benchmark. Add another only for a different behaviour,
   boundary or physical limit.
6. Run, then record the actual result. A miss is investigated in the mechanics:
   never change a rating or widen a tolerance to pass, never hardcode an outcome.
7. No defensible rating or source: mark it **provisional**.

Ratings are benchmark inputs, not universal-test pass conditions. For attribute benchmarks use the attribute's own scale (general table only as a fallback); only bold measured anchors establish expected values. Anchors help choose ratings, not create a checklist of tests. Behaviour and hidden ratings describe tendencies rather than ability.

Never widen a tolerance just to pass. A test limit may only be raised with the user's approval, one at a time, with the reason recorded, when the miss is not visible, changes no outcome and does not accumulate.

Capabilities come from the game's own mapping (`match/players.py`), through
`tests/body_helpers.footballer`, never from a copy of it in a test.

### Real matches kept unseen (practice pitch)

Tune on the seven Bundesliga matches and on `learn`; check a finished step once on `reserved`. Write
the expected values and limits in the owning evidence document before opening it, and the result after. The sets, the lock and how far to
trust them: [practice/README.md](../practice/README.md#the-real-matches). "Fitted on four, checked on the other three"
of the Bundesliga seven is still worth doing, but those three have been looked at in every step, so
they are not unseen.

In the A-League matches about a third of outfield positions are estimated, not tracked. The two are not equal
evidence: a limit may rest on them only for what happens within about 20 m of the ball, or on men really tracked.

<a id="player-intelligence-match-first-discovery-and-validation"></a>
## Positional coaching and match-first engineering: choose the right test

The [positional coaching method](POSITIONAL_COACHING.md) is the default for developing individual players **after** their foundational 46-point positional inventory. Do not treat teaching a full-back to identify a useful overlap as if it were a new psychological model requiring statistical proof of improved team results. Equally, a few scripted-looking movements cannot establish reliable intelligence.

### Scenario diversity: test football, not seed counts

Applies to both coaching and shared-brain scenario batches. **Vary the football situation before increasing repetitions.** A thousand seeds from one start measure consistency in that situation, not breadth of football understanding.

- Choose the relevant scenario families and the football cues that should change the decision before running. Use professional learning passages and human-designed coaching drills, including their documented variations, for football realism; use artificial starts for labelled causal or calculation drills, not as substitutes for professional evidence.
- Within each family use genuinely different feasible starts: positions and distances, moving players and ball, direction/speed and orientation, pressure, cover, available threats, abilities and tactics where relevant. Mirror flanks for symmetry; mirrors, changed seeds and baseline/candidate copies are not new football problems. Include cases where the desired action is wrong, difficult boundary cases and previously unused learning starts. Preserve independent decisions and ordinary imperfect perception.
- Use paired identical starts and seeds before/after changes. Run headless in the existing parallel C++ practice runner, typically 4–10 seconds of live play (at least 4 for coaching; extend until the relevant consequence/recovery is visible). A shorter isolated calculation check is fine but is not a complete football passage. Show representative successes, failures and opposite cases against relevant professional references; inspect the player's understanding as well as the outcome.
- Give one compact coverage summary with the results: scenario families, distinct starting situations (mirrors/repeats identified), seeds, builds, total runs and eligible opportunities. Judge breadth by the situations covered, not the total runs. No fixed quota, extra reporting process or mandatory rendering of every run; stop repeating a start when further seeds add little.

**Defending example (illustrative, not a quota):** for broad GK–CDM defending, cover different problems rather than repeatedly spawning one stationary free attacker.

| Football situation | What should vary / what to watch |
|---|---|
| 1v1 and containment | Carrier speed/direction, defender distance and momentum; when to press, jockey or delay |
| Central through ball | Moving runner, passer pressure, line height, goalkeeper position; when to drop, intercept or hold |
| Wide attack and overlap | Winger, overlapping runner and full-back/CB cover; when to engage or hand over |
| Switch of play and far-post threat | Ball travelling across the pitch, weak-side attacker, recovery speed; when to tuck or widen |
| Counterattack and recovery | Turnover, moving attackers and recovering defenders/CDM; prioritise reachable dangerous space |
| Cross or cutback | Delivery and runners, goalkeeper/defender responsibility; anticipate the danger without claiming unvalidated aerial execution |
| Numerical overload | 2v1/3v2, teammate availability, open lanes; avoid duplicate or impossible coverage |
| Settled defence | Carrier contained, dangerous runner already covered, no credible threat; hold shape rather than chase |

For example, 8 relevant families × 50 genuinely distinct, source-backed starts × 5 seeds × 2 builds = 4,000 runs covering 400 starts, if that many useful starts exist. By contrast, 1 artificial layout + its mirror × 500 seeds × 2 builds = 2,000 runs covering one football problem. The latter may isolate a fault but cannot establish broad defending competence. Use fewer families for a narrow lesson; add variety before seeds. Preserve the match-first requirements below for broad runtime changes, reserved-data locks, regressions and fixed CPU ceiling.

### Individual positional coaching (default)

1. **Set the lesson.** State the responsibility in football language and a clear case when *not* to perform it. Read the relevant position specification, existing brain map, code and previous experiments; no repeat of a completed 46-item audit.
2. **Short C++ shadow play.** Recreate realistic build-up, winger movement, attack, delivery or defensive passages on the existing practice pitch, a minimum of 4 simulated seconds of live play (normally 4–10; longer whenever the action or consequence needs it). Show about one second of pre-play setup context in selected recordings, separately from live simulation, and begin professional comparisons early enough to show the relevant cues. Observe the actual path and seen cues, expectations, choices and reasons. Run many **varied, relevant** headless starts with the existing parallel practice runner when useful; select representative recordings rather than rendering thousands. Count usable opportunities, not raw seeds. Use existing parallel tools and selective recordings without routine timing/worker reports; benchmark only if slow or investigating performance. Do not impose a destination or secretly give the player the answer.
3. **Vary the exercise.** Add pressure and competition in stages, reverse the flank, change support/cover or available targets, and include negative controls where the attractive-looking run would be wrong. Distinguish wrong judgement from poor physical execution.
4. **Coach only the gap.** If the brain already recognises the opportunity, don't change it. Otherwise make the smallest justified change using existing intelligence. No arbitrary space, overlap, crossing or tucking bonuses.
5. **Observe transfer.** Watch several complete passages with opposition and in ordinary matches; check realistic frequency *relative to actual opportunities* and how actions connect (support → forward run → delivery/recycle → recovery). Do not accept a capability from one hand-picked clip, and do not optimise a stat as a proxy for football realism.
6. **Protect and review.** Run targeted tests and relevant integration/regressions for changed code. Measure the fixed CPU ceiling if the runtime brain changed. Record compact visual evidence, variations, limitations and unintended consequences, then seek independent review before progressing.

**No automatic fresh 320-match requirement** for each individual lesson, basic position-specific judgement adjustment or documentation-only work. No requirement to demonstrate statistically significant increased shots, passing lanes or results merely to establish that a full-back recognises overlapping opportunities. Use counts, match replays or professional references where they help answer a specific question, not as gates to coach basic football.

### Shared-brain, unit and team changes (match-first)

Use this higher-evidence route when a change affects common perception, prediction, uncertainty, value scales, choice architecture, broad defensive responsibilities or multiple positions; also for coordinated unit/team intelligence, claims of quantitative match improvement and uncertain recurring faults. Related previous practice: [#124](https://github.com/vitalvightz/cartoon-football-engine/pull/124), [#126](https://github.com/vitalvightz/cartoon-football-engine/pull/126), [#127](https://github.com/vitalvightz/cartoon-football-engine/pull/127), [#128](https://github.com/vitalvightz/cartoon-football-engine/pull/128), [#129](https://github.com/vitalvightz/cartoon-football-engine/pull/129); [archived evidence](history/testing/PASSING_AND_MOVEMENT.md).

1. **Orient and freeze.** Read only the relevant maps, roadmap, implementation, old failures/accepted experiments and tests. Freeze a named accepted baseline and matched conditions; preserve ordinary imperfect perception and any approved overlapping work.
2. **Find the actual football problem.** Use existing normal-match evidence and professional learning recordings. For broad discovery or validation the standard batch remains **320 paired two-minute ordinary matches on identical seeds** unless sufficient existing evidence or a justified, event-based alternative is documented. Record eligible events, conditions, live minutes and uncertainty; a game with zero relevant episodes cannot validate the feature.
3. **Isolate the cause.** Trace perception, forecasts, available options, valuation, effort, commitment and physical execution. Use matched scenes, counterexamples and causal controls; imposed professional paths diagnose decisions, not alternative match outcomes. Distinguish real players responding to movement from the brain's *imagined* opponent response.
4. **Change one thing.** Prestate what the correction should achieve and what it must not damage. Reuse existing brain mechanisms; avoid forced professional averages, duplicate systems, scripts and unrelated adjustments.
5. **Validate the consequential change.** For major candidates run fresh paired 320-match comparison (or justified exposure-based replacement), relevant professional replays, predeclared controls, targeted and integration regressions, uncertainty checks and the fixed CPU gate. Record adverse effects, not just mean improvements.
6. **Independent gate.** Accept, revert or defer explicitly, document the remaining limitation and return for review before the next consequential capability. Do not infer professional realism from the original 46-point checklist or one aggregate metric.

If a seemingly individual lesson requires changing a widely shared model, **escalate the code change** to this route. But keep the football coach's original question central: is the player recognising and handling the situation realistically?

## Which way to miss

For a capability, aim at the central value. Small, credible deviations are
allowed on both sides, with slightly more leeway for beating human performance
than for falling short of it. Elite players may modestly exceed recorded human
performance without a separate source for each small deviation; exaggerated or
physically implausible performance is never acceptable. Do not chase an exact
match or artificially cap an emergent outcome. "Better" depends on the quantity:
a shorter sprint time is better, a higher joint load or an impossible speed is
not. This guides the tolerance fixed before running; it does not widen one after.

## Regression and computing gates

- Pre-register the relevant expectations and conditions. Execute targeted tests first, then affected integration and regression checks. Compare with the exact base; existing failures are not permission to introduce new failures. See [known test failures](KNOWN_TEST_FAILURES.md).
- Preserve the cumulative practice-brain computing budget: **110% of tenth version `4859ec6` or less**. Use the existing interleaved `practice.compare --cost --all` method and the same starts. See [latest verified gate](BENCHMARKS.md#latest-verified-measurements).
- Test independent judgement and actual outcomes separately; do not force behaviour to match statistics or alter ratings, tolerance or thresholds to meet an outcome. Preserve verified capabilities and the reserved-data lock.

## Maintain this documentation

Keep this file for reusable rules only. Put rating scales and their source evidence in the calibration document; update the current benchmark snapshot when a new measurement supersedes it. Record experiment-specific expectations **before** running and results, limitations, and rejected variants in the topical research archive (or existing owning evidence document). Link to them from the research index rather than appending long reports here. Historical results remain pinned to their date, configuration and revision; never silently relabel them as current.

<details>
<summary>Previous section links (for old references)</summary>

- <a id="attribute-reference-scales"></a>[Attribute reference scales](ATTRIBUTE_CALIBRATION.md#attribute-reference-scales)
- <a id="what-kind-of-rating-each-attribute-is"></a>[What kind of rating each attribute is](ATTRIBUTE_CALIBRATION.md#what-kind-of-rating-each-attribute-is)
- <a id="physical-scales"></a>[Physical scales](ATTRIBUTE_CALIBRATION.md#physical-scales)
- <a id="goalkeeping-scales"></a>[Goalkeeping scales](ATTRIBUTE_CALIBRATION.md#goalkeeping-scales)
- <a id="technical-criteria"></a>[Technical criteria](ATTRIBUTE_CALIBRATION.md#technical-criteria)
- <a id="mental-criteria"></a>[Mental criteria](ATTRIBUTE_CALIBRATION.md#mental-criteria)
- <a id="behaviour-and-hidden-attributes"></a>[Behaviour and hidden attributes](ATTRIBUTE_CALIBRATION.md#behaviour-and-hidden-attributes)
- <a id="football-manager-and-ea-fc"></a>[Football Manager and EA FC](ATTRIBUTE_CALIBRATION.md#football-manager-and-ea-fc)
- <a id="sources"></a>[Sources](ATTRIBUTE_CALIBRATION.md#sources)
- <a id="player-match-ratings-on-real-football"></a>[Player match ratings on real football](BENCHMARKS.md#player-match-ratings-on-real-football)
- <a id="benchmarks"></a>[Benchmarks](BENCHMARKS.md#benchmarks)
- <a id="collisions-between-players"></a>[Collisions between players](history/testing/BODY_CONTACTS.md#collisions-between-players)
- <a id="strength-in-shielding"></a>[Strength in shielding](history/testing/BODY_CONTACTS.md#strength-in-shielding)
- <a id="arms-sinking-into-bodies"></a>[Arms sinking into bodies](history/testing/BODY_CONTACTS.md#arms-sinking-into-bodies)
- <a id="the-practice-pitchs-legs"></a>[The practice pitch's legs](BENCHMARKS.md#the-practice-pitchs-legs)
- <a id="what-a-player-expects-practice-pitch-step-2"></a>[What a player expects (practice pitch, step 2)](history/testing/BRAIN_FOUNDATIONS.md#what-a-player-expects-practice-pitch-step-2)
- <a id="choosing-for-himself-practice-pitch-step-3"></a>[Choosing for himself (practice pitch, step 3)](history/testing/BRAIN_FOUNDATIONS.md#choosing-for-himself-practice-pitch-step-3)
- <a id="defending-in-twos-to-fours-practice-pitch-step-4"></a>[Defending in twos to fours (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#defending-in-twos-to-fours-practice-pitch-step-4)
- <a id="what-teamwork-does-practice-pitch-step-4"></a>[What teamwork does (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#what-teamwork-does-practice-pitch-step-4)
- <a id="offering-a-short-pass-practice-pitch-step-4"></a>[Offering a short pass (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#offering-a-short-pass-practice-pitch-step-4)
- <a id="marking-practice-pitch-step-4"></a>[Marking (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#marking-practice-pitch-step-4)
- <a id="the-back-line-and-staying-back-practice-pitch-step-4"></a>[The back line and staying back (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#the-back-line-and-staying-back-practice-pitch-step-4)
- <a id="going-forward-after-winning-it-deep-practice-pitch-a-narrow-piece-of-step-5-82-23"></a>[Going forward after winning it deep (practice pitch, a narrow piece of step 5: 8.2, 2.3)](history/testing/TRANSITIONS_AND_RECOVERY.md#going-forward-after-winning-it-deep-practice-pitch-a-narrow-piece-of-step-5-82-23)
- <a id="getting-back-together-after-losing-it-practice-pitch-step-5-first-task-27-with-22"></a>[Getting back together after losing it (practice pitch, step 5, first task: 2.7 with 2.2)](history/testing/TRANSITIONS_AND_RECOVERY.md#getting-back-together-after-losing-it-practice-pitch-step-5-first-task-27-with-22)
- <a id="the-first-seconds-after-the-ball-changes-sides-practice-pitch-step-5-second-task-27-and-28"></a>[The first seconds after the ball changes sides (practice pitch, step 5, second task: 2.7 and 2.8)](history/testing/TRANSITIONS_AND_RECOVERY.md#the-first-seconds-after-the-ball-changes-sides-practice-pitch-step-5-second-task-27-and-28)
- <a id="moving-the-ball-up-through-midfield-practice-pitch-step-5-third-task-24"></a>[Moving the ball up through midfield (practice pitch, step 5, third task: 2.4)](history/testing/TRANSITIONS_AND_RECOVERY.md#moving-the-ball-up-through-midfield-practice-pitch-step-5-third-task-24)
- <a id="going-to-meet-a-pass-practice-pitch-found-while-looking-into-patience-in-midfield-71-85"></a>[Going to meet a pass (practice pitch, found while looking into patience in midfield: 7.1, 8.5)](history/testing/TRANSITIONS_AND_RECOVERY.md#going-to-meet-a-pass-practice-pitch-found-while-looking-into-patience-in-midfield-71-85)
- <a id="winning-it-back-high-up-practice-pitch-step-5-27"></a>[Winning it back high up (practice pitch, step 5: 2.7)](history/testing/TRANSITIONS_AND_RECOVERY.md#winning-it-back-high-up-practice-pitch-step-5-27)
- <a id="why-a-lost-ball-isnt-won-back-more-often-practice-pitch-step-5-27"></a>[Why a lost ball isn't won back more often (practice pitch, step 5: 2.7)](history/testing/TRANSITIONS_AND_RECOVERY.md#why-a-lost-ball-isnt-won-back-more-often-practice-pitch-step-5-27)
- <a id="a-ball-above-the-knee-meets-a-body-practice-pitch"></a>[A ball above the knee meets a body (practice pitch)](history/testing/BALL_AND_RECEIVING.md#a-ball-above-the-knee-meets-a-body-practice-pitch)
- <a id="computing-cost-cut-with-play-unchanged"></a>[Computing cost cut with play unchanged](history/testing/COMPUTING_HISTORY.md#computing-cost-cut-with-play-unchanged)
- <a id="playing-a-ball-first-time-practice-pitch-82"></a>[Playing a ball first time (practice pitch, 8.2)](history/testing/BALL_AND_RECEIVING.md#playing-a-ball-first-time-practice-pitch-82)
- <a id="a-body-in-the-balls-way-practice-pitch-81-82"></a>[A body in the ball's way (practice pitch, 8.1, 8.2)](history/testing/BALL_AND_RECEIVING.md#a-body-in-the-balls-way-practice-pitch-81-82)
- <a id="watching-the-ball-that-is-coming-to-you-practice-pitch-6-83"></a>[Watching the ball that is coming to you (practice pitch, 6, 8.3)](history/testing/BALL_AND_RECEIVING.md#watching-the-ball-that-is-coming-to-you-practice-pitch-6-83)
- <a id="balls-an-opponent-can-reach-practice-pitch-73-81-first-touch"></a>[Balls an opponent can reach (practice pitch, 7.3, 8.1, first touch)](history/testing/BALL_AND_RECEIVING.md#balls-an-opponent-can-reach-practice-pitch-73-81-first-touch)
- <a id="the-first-touch-beside-3427-real-ones-practice-pitch-82"></a>[The first touch beside 3,427 real ones (practice pitch, 8.2)](history/testing/BALL_AND_RECEIVING.md#the-first-touch-beside-3427-real-ones-practice-pitch-82)
- <a id="arriving-with-the-ball-practice-pitch-84-with-31"></a>[Arriving with the ball (practice pitch, 8.4 with 3.1)](history/testing/PASSING_AND_MOVEMENT.md#arriving-with-the-ball-practice-pitch-84-with-31)
- <a id="looking-round-before-the-pass-practice-pitch-6"></a>[Looking round before the pass (practice pitch, 6)](history/testing/PASSING_AND_MOVEMENT.md#looking-round-before-the-pass-practice-pitch-6)
- <a id="risky-passes-practice-pitch-81-6"></a>[Risky passes (practice pitch, 8.1, 6)](history/testing/PASSING_AND_MOVEMENT.md#risky-passes-practice-pitch-81-6)
- <a id="safe-passes-practice-pitch-6-81"></a>[Safe passes (practice pitch, 6, 8.1)](history/testing/PASSING_AND_MOVEMENT.md#safe-passes-practice-pitch-6-81)
- <a id="attacks-through-midfield-practice-pitch-step-5-23-24-31-84"></a>[Attacks through midfield (practice pitch, step 5: 2.3, 2.4; 3.1, 8.4)](history/testing/PASSING_AND_MOVEMENT.md#attacks-through-midfield-practice-pitch-step-5-23-24-31-84)
- <a id="a-runner-and-the-man-in-front-of-him-practice-pitch-31-72-84"></a>[A runner and the man in front of him (practice pitch, 3.1, 7.2, 8.4)](history/testing/PASSING_AND_MOVEMENT.md#a-runner-and-the-man-in-front-of-him-practice-pitch-31-72-84)
- <a id="what-he-believes-about-his-own-legs-practice-pitch-72-83-84"></a>[What he believes about his own legs (practice pitch, 7.2, 8.3, 8.4)](history/testing/PASSING_AND_MOVEMENT.md#what-he-believes-about-his-own-legs-practice-pitch-72-83-84)
- <a id="attacking-transitions-practice-pitch-28"></a>[Attacking transitions (practice pitch, 2.8)](history/testing/TEAM_SHAPE.md#attacking-transitions-practice-pitch-28)
- <a id="defensive-line-height-practice-pitch-step-5-26"></a>[Defensive line height (practice pitch, step 5: 2.6)](history/testing/TEAM_SHAPE.md#defensive-line-height-practice-pitch-step-5-26)
- <a id="attacking-width-and-spatial-intelligence-practice-pitch-21-24-83"></a>[Attacking width and spatial intelligence (practice pitch, 2.1, 2.4, 8.3)](history/testing/TEAM_SHAPE.md#attacking-width-and-spatial-intelligence-practice-pitch-21-24-83)
- <a id="reading-movement-around-the-ball-practice-pitch-step-6-opening-74"></a>[Reading movement around the ball (practice pitch, Step 6 opening, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#reading-movement-around-the-ball-practice-pitch-step-6-opening-74)
- <a id="reading-movement-before-a-pass-or-turnover-practice-pitch-step-6-74"></a>[Reading movement before a pass or turnover (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#reading-movement-before-a-pass-or-turnover-practice-pitch-step-6-74)
- <a id="reading-a-possible-run-from-the-situation-practice-pitch-step-6-74"></a>[Reading a possible run from the situation (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#reading-a-possible-run-from-the-situation-practice-pitch-step-6-74)
- <a id="body-orientation-before-a-run-practice-pitch-step-6-74"></a>[Body orientation before a run (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#body-orientation-before-a-run-practice-pitch-step-6-74)
- <a id="reading-a-possible-pass-before-release-practice-pitch-step-6-74"></a>[Reading a possible pass before release (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#reading-a-possible-pass-before-release-practice-pitch-step-6-74)
- <a id="private-pass-plans-and-observable-evidence-practice-pitch-step-6-74"></a>[Private pass plans and observable evidence (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#private-pass-plans-and-observable-evidence-practice-pitch-step-6-74)
- <a id="observable-preparation-before-release-practice-pitch-step-6-74"></a>[Observable preparation before release (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#observable-preparation-before-release-practice-pitch-step-6-74)
- <a id="keeping-options-open-under-uncertainty-practice-pitch-step-6-74"></a>[Keeping options open under uncertainty (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#keeping-options-open-under-uncertainty-practice-pitch-step-6-74)
- <a id="passing-into-movement-practice-pitch-step-6-74"></a>[Passing into movement (practice pitch, Step 6, 7.4)](history/testing/PASS_RECEIVE_COORDINATION.md#passing-into-movement-practice-pitch-step-6-74)
- <a id="from-choice-to-contact-practice-pitch-step-6-74"></a>[From choice to contact (practice pitch, Step 6, 7.4)](history/testing/PASS_RECEIVE_COORDINATION.md#from-choice-to-contact-practice-pitch-step-6-74)
- <a id="interception-after-release-practice-pitch-step-6-74"></a>[Interception after release (practice pitch, Step 6, 7.4)](history/testing/PASS_RECEIVE_COORDINATION.md#interception-after-release-practice-pitch-step-6-74)
- <a id="sharing-responsibility-for-a-runner-practice-pitch-step-6-33"></a>[Sharing responsibility for a runner (practice pitch, Step 6, 3.3)](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#sharing-responsibility-for-a-runner-practice-pitch-step-6-33)
- <a id="attacking-combinations-practice-pitch-step-6-36"></a>[Attacking combinations (practice pitch, Step 6, 3.6)](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#attacking-combinations-practice-pitch-step-6-36)
- <a id="who-is-onside-practice-pitch-34-81-83"></a>[Who is onside? (practice pitch, 3.4, 8.1, 8.3)](history/testing/RULES_AND_INSTINCTS.md#who-is-onside-practice-pitch-34-81-83)
- <a id="knowing-the-rules-planned-steps-7-and-8-and-the-referee"></a>[Knowing the rules (planned: steps 7 and 8, and the referee)](history/testing/RULES_AND_INSTINCTS.md#knowing-the-rules-planned-steps-7-and-8-and-the-referee)
- <a id="getting-set-for-a-hit-instincts-step-1"></a>[Getting set for a hit (instincts, step 1)](history/testing/RULES_AND_INSTINCTS.md#getting-set-for-a-hit-instincts-step-1)
- <a id="flinching-from-a-ball-instincts-step-2"></a>[Flinching from a ball (instincts, step 2)](history/testing/RULES_AND_INSTINCTS.md#flinching-from-a-ball-instincts-step-2)
- <a id="hands-up-instincts-step-3"></a>[Hands up (instincts, step 3)](history/testing/RULES_AND_INSTINCTS.md#hands-up-instincts-step-3)
- <a id="arms-heads-and-boots-instincts-step-4"></a>[Arms, heads and boots (instincts, step 4)](history/testing/RULES_AND_INSTINCTS.md#arms-heads-and-boots-instincts-step-4)
- <a id="results-2026-12-23"></a>[Results (2026-12-23)](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#results-2026-12-23)
- <a id="phase-1a-rerun"></a>[Phase 1A rerun](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#phase-1a-rerun)
- <a id="traction-and-braking-follow-up"></a>[Traction and braking follow-up](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#traction-and-braking-follow-up)
- <a id="driving-off-from-standing"></a>[Driving off from standing](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#driving-off-from-standing)
- <a id="open-failures"></a>[Open failures](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#open-failures)
- <a id="where-the-game-and-the-evidence-disagree-2026-12-23"></a>[Where the game and the evidence disagree (2026-12-23)](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#where-the-game-and-the-evidence-disagree-2026-12-23)
- <a id="benchmark-ratings-to-revisit"></a>[Benchmark ratings to revisit](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#benchmark-ratings-to-revisit)
- <a id="audit-of-the-existing-tests"></a>[Audit of the existing tests](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#audit-of-the-existing-tests)
- <a id="not-calibrated-and-why-provisional"></a>[Not calibrated, and why (provisional)](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#not-calibrated-and-why-provisional)
- <a id="full-run-2026-12-23"></a>[Full run (2026-12-23)](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#full-run-2026-12-23)
- <a id="future-ball-holder-anticipation-proposal-1-practice-pitch-step-6-7483"></a>[Future ball-holder anticipation, Proposal 1 (practice pitch, Step 6, 7.4/8.3)](history/testing/FUTURE_HOLDER.md#future-ball-holder-anticipation-proposal-1-practice-pitch-step-6-7483)
- <a id="targeted-receiver-selection-correction-31-december-user-approved"></a>[Targeted receiver-selection correction (31 December, user approved)](history/testing/FUTURE_HOLDER.md#targeted-receiver-selection-correction-31-december-user-approved)
- <a id="continuous-influence-31-december-one-approved-experiment"></a>[Continuous influence (31 December, one approved experiment)](history/testing/FUTURE_HOLDER.md#continuous-influence-31-december-one-approved-experiment)
- <a id="independent-research-and-architecture-review-31-december"></a>[Independent research and architecture review (31 December)](history/testing/FUTURE_HOLDER.md#independent-research-and-architecture-review-31-december)
- <a id="credible-defensive-cover--proposal-2-investigation-31-december-3384"></a>[Credible defensive cover — Proposal 2 investigation (31 December, 3.3/8.4)](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--proposal-2-investigation-31-december-3384)
- <a id="credible-defensive-cover--one-controlled-experiment-31-december"></a>[Credible defensive cover — one controlled experiment (31 December)](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--one-controlled-experiment-31-december)
- <a id="present-protection-versus-future-cover--proposal-2-follow-up-31-december"></a>[Present protection versus future cover — Proposal 2 follow-up (31 December)](history/testing/DEFENSIVE_COVER.md#present-protection-versus-future-cover--proposal-2-follow-up-31-december)
- <a id="teammate-only-cover-timing--approved-targeted-experiment-31-december"></a>[Teammate-only cover timing — approved targeted experiment (31 December)](history/testing/DEFENSIVE_COVER.md#teammate-only-cover-timing--approved-targeted-experiment-31-december)
- <a id="proposal-2--adverse-replay-decision-audit-31-december"></a>[Proposal 2 — adverse replay decision audit (31 December)](history/testing/DEFENSIVE_COVER.md#proposal-2--adverse-replay-decision-audit-31-december)
- <a id="personal-place-price--mandatory-architectural-audit-before-proposal-3-31-december"></a>[Personal place price — mandatory architectural audit before Proposal 3 (31 December)](history/testing/POSITIONAL_PRICE.md#personal-place-price--mandatory-architectural-audit-before-proposal-3-31-december)
- <a id="decision-variability-and-reset-aware-leg-judgement-31-december"></a>[Decision variability and reset-aware leg judgement (31 December)](history/testing/DECISION_UNCERTAINTY.md#decision-variability-and-reset-aware-leg-judgement-31-december)
- <a id="decision-uncertainty-representational-sampling-versus-real-uncertainty-31-december"></a>[Decision uncertainty: representational sampling versus real uncertainty (31 December)](history/testing/DECISION_UNCERTAINTY.md#decision-uncertainty-representational-sampling-versus-real-uncertainty-31-december)
- <a id="context-reference-calibration--bounded-validation-31-december"></a>[Context-reference calibration — bounded validation (31 December)](history/testing/DECISION_UNCERTAINTY.md#context-reference-calibration--bounded-validation-31-december)
- <a id="forecast-reliability-and-missing-velocity-uncertainty-31-december"></a>[Forecast reliability and missing velocity uncertainty (31 December)](history/testing/DECISION_UNCERTAINTY.md#forecast-reliability-and-missing-velocity-uncertainty-31-december)

</details>
