# Testing standard

**Binding, permanent rules.** Read this before designing or interpreting tests. Development instructions live in [AGENTS.md](../AGENTS.md).

**Simulation tooling:** choose the [existing parallel runner](../README.md#fast-testing--use-the-existing-tools) before designing a batch; use [`practice.lab.many()`](../practice/README.md#fast-parallel-2d-experiments) for independent 2D brain simulations, not a new serial harness. Keep the fixed CPU comparison interleaved and isolated from concurrent work.

Read only the relevant evidence (older code comments that refer here by check ID can use the benchmark index):
- [ATTRIBUTE_CALIBRATION.md](ATTRIBUTE_CALIBRATION.md): rating scales, scientific anchors and numbered sources.
- [BENCHMARKS.md](BENCHMARKS.md): accepted benchmark configurations, latest recorded measurements and the index of case-specific checks.
- [Research index](RESEARCH_INDEX.md): find relevant research, tools and conflicting targets.
- [Research archive](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/README.md): complete historical experiments, rejected proposals, original pre-registered criteria and detailed findings.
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
the expected values and limits in the PR description or a verified pre-run checkpoint before opening it, and the result after. The sets, the lock and how far to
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

Use this higher-evidence route when a change affects common perception, prediction, uncertainty, value scales, choice architecture, broad defensive responsibilities or multiple positions; also for coordinated unit/team intelligence, claims of quantitative match improvement and uncertain recurring faults. Related previous practice: [#124](https://github.com/vitalvightz/cartoon-football-engine/pull/124), [#126](https://github.com/vitalvightz/cartoon-football-engine/pull/126), [#127](https://github.com/vitalvightz/cartoon-football-engine/pull/127), [#128](https://github.com/vitalvightz/cartoon-football-engine/pull/128), [#129](https://github.com/vitalvightz/cartoon-football-engine/pull/129); [archived evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/PASSING_AND_MOVEMENT.md).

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

Keep this file for reusable rules only. Put rating scales and their source evidence in the calibration document; update the current benchmark snapshot when a new measurement supersedes it. Record experiment-specific expectations **before** running; record results, limitations and rejected variants concisely in the PR description and preserve detailed evidence in a verified pinned checkpoint or authorised external evidence archive. Update an existing active document only when its present state or reusable rule changes. Do not create a new report, experiments directory or raw-data copy for routine investigations. Historical results remain pinned to their date, configuration and revision; never silently relabel them as current.

For older references and check IDs (B1–B8, P1–P6, etc.), consult the [historical anchor directory](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/TESTING_STANDARD.md) and [original benchmark index](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/BENCHMARKS.md). The historical directory has not been copied into this active file.
