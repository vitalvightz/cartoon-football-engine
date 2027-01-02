# Positional coaching — training the existing football brain

**Current Step 7 method after foundational positional review.** Read [AGENTS.md](../AGENTS.md) for global rules and [TESTING_STANDARD.md](TESTING_STANDARD.md) for safety gates. This document is the practical coaching workflow. It does not replace archived experiments or the 46-point foundational checklist.

## Principle

**We are football coaches developing players, not rebuilding the general brain for every position.** Programme the brain, not the behaviour. Make a player understand the opportunity, responsibility and trade-off; never order an overlap, force a line, or reward a particular movement simply because it looks desirable.

The 46-point checklist is a *foundation inventory*, not a command to rerun 46 investigations. GK, CB, FB and CDM foundational inventories have already been assessed. A tick does not prove professional positional realism. Develop remaining football ability through shadow play and increasingly realistic practice.

## Coaching loop (default for individual positional capabilities)

1. **Choose one football lesson.** State in plain language what the player ought to notice and why, with a reasonable exception.
2. **Set up shadow play.** Use the existing 2D practice pitch, initially without opposition pressure if appropriate. Use natural ball/teammate sequences; do not set the desired move as the player's target.
3. **Watch the whole passage.** Show the player's starting point, view, expected developments, options considered, choice, actual movement and subsequent outcome. A decision trace supports the recording; it does not replace it.
4. **Change the circumstances.** Add a credible opponent, close a passing lane, change the winger's movement, remove defensive cover, reverse the flank, introduce uncertainty or a turnover. Include cases where *not* making the move is correct. A rehearsed single scene is not competence.
5. **Coach the misunderstanding.** Distinguish not seeing a cue, not anticipating it, lacking an option, misjudging value, changing mind too late and being physically unable to execute. Inspect only relevant code and earlier tests; reuse shared intelligence. A small code change is justified only for a demonstrated gap. Do not introduce dedicated scripted positional moves.
6. **Rewatch the same and varied situations.** The player should recognise appropriate opportunities and decline inappropriate ones. Evaluate judgement and football realism, not whether one predetermined path was followed.
7. **Raise difficulty.** Unopposed → 1v1/2v1 → nearby players → positional unit → ordinary matches. Confirm the lesson transfers without breaking defending, passing or other positions.
8. **Record and review.** Save a short before/after passage, relevant counterexamples, what changed, remaining limitation and the recommendation. Ask for independent review at the agreed capability checkpoint before advancing.

A competent position is judged across meaningful sequences, not by a single average position, passing-lane count, xG, run total or victory rate. The frequency of overlaps, deliveries and recovery matters **relative to genuine opportunities**; more of an action is not always better.

## Fast, varied 2D scenario batches (default training workload)

**Short simulated passages, not mini 90-minute matches.** For individual coaching, run the existing C++ practice brain and simplified 2D pitch for the shortest time that includes the football decision and its consequence: **at least 4 seconds of live play**, typically 4–10; extend to 10–20 seconds or longer for a linked passage such as receiving and choosing the next action, turnover and recovery. Start the recording with about **one second of visible setup context before the live clock** (or an earlier professional reference segment); include the approach and enough after the key decision to see its consequences. The setup view is not counted as live simulation. Never cut a meaningful decision off to meet a time limit.

- **Scale by meaningful opportunities.** Start with a handful of clearly observed cases to identify the lesson, then cheaply generate hundreds or thousands of **different, legal and relevant** starts. A batch of 1,000 × 5 seconds equals 5,000 simulated seconds (83 minutes 20 seconds), not 1,000 independent matches. It should be much less simulated time than 320 × 120 seconds (640 minutes), although actual wall-clock speed **must be measured**, not assumed. Compiling, Python orchestration, set-up and rendering can dominate a tiny run.
- **Vary the football.** Sample ball location and direction, starting player positions, winger width/movement, teammate cover, possible receiving lanes, nearby opponent pressure, score/tactics where relevant, player attributes and imperfect sight. Use mirrored left/right scenes and cases where holding or recovering is better than advancing. Preserve physically/legal plausible configurations and realistic frequencies where known; don't flood the curriculum with contrived favourable starts.
- **Headless and parallel first.** Use the existing [`practice.lab.many()` process pool](../practice/README.md#fast-parallel-2d-experiments) with `lab.Run(..., keeps=False).go(seconds)` or `lab.play` for independent starts; reuse the native C++ brain and existing diagnostics to run the batch **without exporting full video or dumping every frame/thought**. Save compact inputs, selected decisions/trajectories, outcome tags and timing. Generate human-viewable 2D recordings and the existing inspector only for a small, representative set of successes, failures, boundaries and before/after differences. Do not add a second simulator, build a new ML trainer or rewrite working tooling simply to increase counts.
- **Inspect judgement, not a quota.** Report how many scenarios actually contained a usable opportunity and whether the full-back saw it, considered alternatives, moved at a sensible time and retained defensive responsibility. Follow the binding [scenario diversity rule and defending example](TESTING_STANDARD.md#scenario-diversity-test-football-not-seed-counts): 1,000 repetitions of a single start test consistency, not football breadth; starts with no relevant opportunity do not validate that opportunity. A full-back shouldn't overlap in every scenario; look at decisions conditioned on the actual cues.
- **Pair changes fairly.** Keep an unchanged seed-and-start suite for baseline versus candidate, with identical initial states, team settings, ordinary imperfect sight and relevant random streams. Include new varied starts or withheld scenarios for transfer; don't tune to or repeatedly hand-pick the same recorded four clips. Compare observed decisions and connected passages, including negative cases and other positions. Variation in later play may be caused by changed earlier decisions.
- **Keep performance work proportional.** Reuse the existing parallel runner and avoid heavy exports. Benchmark throughput only when batches are unexpectedly slow, an optimisation is being considered or a measured speed claim is needed. Do not require routine reports of workers, timing or CPU allocation. Distinguish simulated time, actual running time, seeds and meaningful football decisions when investigating a bottleneck.
- **Do not hide broad changes.** This high-volume coaching workload **replaces neither** the normal-match transfer check nor the [match-first shared-brain/unit/team validation](TESTING_STANDARD.md#shared-brain-unit-and-team-changes-match-first) when common decision mathematics or collective behaviour is changed. Retain focused regressions, reserved-data locks, paused physical development and the cumulative 110% CPU ceiling against `4859ec6`.

**Practical progression:** 4–12 initial visual starts (about one second of setup view, at least four seconds of live play) → varied headless short scenarios (hundreds to thousands if cheap and informative) → inspect selected recordings/decision traces → correct one genuine gap if needed → replay paired and unseen variations → introduce live opposition and normal-match passages. Don't make a raw scenario count a completion gate: stop when the player shows sound judgement across the relevant variation and there are no recurring contradictions. Review each coached lesson before progressing.

### When to use quantitative studies

- **Individual coaching:** visual shadow play, varied scenarios, inspected decisions and representative match passages are primary. No automatic 320-match requirement or requirement to prove statistical team improvement before teaching a basic football responsibility.
- **Positional partnerships and defensive units:** inspect coordination with realistic teammates and opponents, matched scenarios, match recordings and enough cases to distinguish consistent failure from an isolated scene. Use counts when useful, not as forced targets.
- **Whole-team systems, shared-brain algorithms, broad risk/valuation changes and performance claims:** follow the [match-first engineering protocol](TESTING_STANDARD.md#shared-brain-unit-and-team-changes-match-first), including fresh paired 320 ordinary matches when warranted. Preserve causal controls and uncertainty; statistics can reject unsupported claims.
- **All runtime changes:** run applicable targeted regressions; check other positions and gameplay for adverse effects. Keep protected real datasets locked, detailed-body work paused, and cumulative practice-brain CPU at or below **110% of `4859ec6`**. The reference never resets. Benchmark costs when the change affects thinking runtime; no meaningless rerun for documentation-only work.

Historical hypotheses are reference material, not active instructions. Do not repeat rejected tuning or rewrite old evidence to imply it was successful.

## First coaching programme: full-backs

Use [FULL_BACK_INTELLIGENCE.md](FULL_BACK_INTELLIGENCE.md) for responsibilities, the [brain map](PLAYER_INTELLIGENCE_MAP.md) for existing mechanisms, and [practice/README.md](../practice/README.md) for tools. Coach **one exercise at a time**:

| Training passage | Observe, including when the action would be wrong |
|---|---|
| Build-up and progression | Wide/deeper support, useful outlet, space for centre-back/midfielder |
| Winger comes inside | Recognises and times an outside overlap if playable |
| Winger holds width | Recognises underlap, supporting position or no run |
| Winger + full-back versus defender | Creates/uses a genuine 2v1; sees the recovering cover defender |
| Advanced wide possession | Chooses cross, cutback, pass back or carry based on real targets and blocks |
| Secured attack versus risky attack | Understands whether advancing improves attack enough to expose the flank |
| Turnover after advancing | Presses, delays or recovers based on threats and available support |
| Opposite-side attack | Protects central/far-post space while monitoring an actual wide threat |
| Complete passages | Links advancing, combining, delivery/recycling and recovery without a scripted sequence |

Begin with **build-up support in shadow play**. For each scene show the 2D recording and the player's *what I see / what I expect / what I considered / why I chose* in simple football language. Include negative and mirrored situations. If a lesson passes shadow play, expand opposition and finally watch it in normal matches. Do not claim that the practice pitch proves aerial execution, full-body contact or whole-match realism.

### Report format (short)

**Lesson and scenario → observed decision and recording → correct alternatives and variations → cause of any misunderstanding → minimal reused change or no change → regressions/CPU as applicable → transfer to tougher play → outstanding issue and next lesson.**

Keep permanent documents short; link full recordings and experimental evidence from the PR to a verified pinned checkpoint or authorised evidence archive. Do not add generated evidence to Mainn.
