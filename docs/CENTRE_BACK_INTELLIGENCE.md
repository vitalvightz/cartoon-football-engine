# Centre-back intelligence — Step 7 (4.2)

**Status:** 0/46 checklist items assessed; research setup only.  
**Scope:** foundational centre-back intelligence in the independent C++ practice pitch. Study the defensive unit as context, develop the individual footballer's understanding. No specialist centre-back roles (4.9), set pieces, new physics or central defensive controller.  
**Current task:** Section 1 — Understanding the position (1.1–1.5), not yet started.  
**Next action:** Research sections 1–3 in order and save the first evidence checkpoint before sections 4–6. Engineering remains locked until research, architectural audit and explicit handoff approval.

Binding references: [AGENTS](../AGENTS.md), [positional standard](POSITIONAL_INTELLIGENCE_STANDARD.md), [development order](PLAYER_INTELLIGENCE_ORDER.md), [roadmap](MASTER_ROADMAP.md), [brain map](PLAYER_INTELLIGENCE_MAP.md), [research index](RESEARCH_INDEX.md), [testing standard](TESTING_STANDARD.md), [benchmarks](BENCHMARKS.md).

## Starting state — 31 December 2026

- Dedicated branch `brain/step7-centre-back` from verified Mainn `5e960178148cf35efbd8f9afb0da35cc005bd06f`, the merge of [PR #152](https://github.com/vitalvightz/cartoon-football-engine/pull/152).
- [Goalkeeper foundational completion](GOALKEEPER_INTELLIGENCE.md): 46/46; A/B existing cover/interception judgement retained, D loss-goal exposure and C next-shooter anticipation accepted. 65/65 practice regressions and 106.8% cumulative cost (D 104.9% in the same session), fixed reference `4859ec6`, limit 110%. 3.2 percentage points remain at that measurement; not a fresh benchmark. Controlled judgement and qualitative football agreement established, not quantitative match improvement.
- [Merged Sandbox workflow](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53003596143) succeeded. [Engine tests workflow](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53003596092) reported failure; the accepted goalkeeper record reports no new detailed-engine failures. This research setup did not rerun or independently compare detailed failure logs.
- Open PRs checked: #149 and #131 archived/superseded evidence, #59 paused physical match, #56 defensive threat metric research and #48 experimental match analytics/ratings. Do not build on or merge their changes. No centre-back branch existed under the searched prefix before setup.
- Detailed physical body and continuous-match authority paused pending Unreal/Chaos evaluation and approval. No protected datasets opened. No code changes, new tests or runtime measurements in this checkpoint.

## Research and review workflow

1. Head of engineering owns research and independent review; Dot implements only a narrowly approved handoff after section 7. Verify current base and overlapping work before changes. Read relevant brain/body maps, roadmap, actual implementation, existing tests and prior PRs/experiments before proposing engineering.
2. Research sections 1–6 in order. For each item record finding, original source/link and relevant passage, evidence type (measured / coaching guidance / inference / unknown), limits, implication for an individual centre-back's judgement and unresolved question. Check population, protocol and measurement when using studies. Consult published professional player/coach explanations, FIFA/UEFA material, original studies and useful public match evidence; reuse valid prior research, do not re-open reserved data.
3. Save results under their matching section. Commit and verify remote SHA after sections 1–3 and 4–6, updating the next task. Section 6 checks evidence coverage, not a reason to repeat searches. Research ticks signify sufficient evidence for scope, not a working runtime.
4. Section 7 traces actual source, callers, tests and archived trials. Separate understood intelligence, demonstrable gap, execution limitation and dependency on unfinished positional responsibilities. Use existing diagnostics first; do not repeat a rejected proposal without new causal evidence. No runtime edits during research.
5. Only after the research/audit handoff and explicit approval may Dot conduct bounded investigations. Pre-state matched control expectations; inspect what the defender sees, expects, values and chooses. Unchanged movement need not mean unchanged judgement; a changed choice alone is not proof. Prefer minimal changes to shared calculations, no duplicate scores or information unavailable to the player.
6. Section 8 follows targeted, proportionate coordination/regression/visual checks and the binding 110% cumulative gate (same reference, same established timing method). Preserve existing intelligence, no statistical tuning, no threshold changes to pass. Quantitative match benefit requires separate proof.
7. Complete applicable items with evidence or explicitly approved dependency-based deferral (exact dependency and resumption condition); not applicable requires a reason. Recurring independently fixable foundational faults cannot be deferred just to finish. Update roadmap and map, verify checkpoint and secure approval before advancing.

## Prior evidence to preserve — not new centre-back findings

| Topic | Established evidence and boundary |
|---|---|
| Shared defending and marking (3.1–3.2) | [Step 4 tests](history/testing/BRAIN_FOUNDATIONS.md) show pressure/cover and mixed marking already emerge; wrong-side episodes were investigated without an isolated cause. Do not equate imperfect outcomes with no cover intelligence. |
| Runner handovers (3.3) | [Runner coverage](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#sharing-responsibility-for-a-runner-practice-pitch-step-6-33): existing projected teammate protection and personal-place costs; quiet-ball gaps, but no isolated recurrent wrong valuation of who takes a runner. Role assignments, fixed replay attackers and proximity measures limit inference. |
| Rejected cover proposals | [Proposal 2 / #141](history/testing/DEFENSIVE_COVER.md) compared future cover timing and teammate-only timing; controlled discrimination did not justify adverse replay changes, including choice-spread coupling. Both exact patches archived and rejected. Do not resurrect either patch or re-label it as centre-back intelligence. |
| Defensive line (2.6, 3.4) | [Line-height audit](history/testing/TEAM_SHAPE.md#defensive-line-height-practice-pitch-step-5-26): manager setting affects depth; runner threat and offside consequences already valued. 23 selected runner clips: real selected defender retreats 6.59 m vs 4.17 m with one practice replacement and 3.80 m with all replacements; perfect sight barely closes the gap. Selected clips, unknown tactics and fixed attackers; not a fixed movement target or isolated cause. Step-up lag and mutual timing remain open. |
| Transition and rest defence (2.2, 2.7–2.8, 3.7) | [Transition/recovery evidence](history/testing/TRANSITIONS_AND_RECOVERY.md) and [team-shape evidence](history/testing/TEAM_SHAPE.md) retain existing recovery, pressure, possession and deep-progression mechanisms. Partial shortfalls are leads, not proof of missing role understanding. |
| Positional price | [Proposal 3 audit](history/testing/POSITIONAL_PRICE.md): team coverage-sensitive cost relief already exists; standalone personal-price change skipped since no isolated recurring conditional-relief failure was shown. |
| Shared forecast, future-holder and goalkeeper | [#140](https://github.com/vitalvightz/cartoon-football-engine/pull/140), [#146](https://github.com/vitalvightz/cartoon-football-engine/pull/146) and [goalkeeper record](GOALKEEPER_INTELLIGENCE.md) already address bounded anticipation, covariance and keeper-specific threat/protection. Reuse where applicable; do not generalise keeper-specific changes or repeat uncertainty audits without evidence. |
| Clearance | [#142](https://github.com/vitalvightz/cartoon-football-engine/pull/142) distinguishes arrival, likely control and recovery. Further clearance refinement is paused; aerial/physical execution is not a brain deficiency by default. |

The brain map's partial statuses in 2.2, 2.6, 2.7, 3.1–3.4, 3.7 and 6.4 are not a shopping list for new code. Determine whether a centre-back's individual responsibilities explain an actual recurring problem, existing judgement already handles it, or another role/physical layer must be finished first.

## Ordered checklist

The 46 items mirror the binding universal standard. Sections 1–6 research; section 7 architecture; section 8 implementation and validation. All items remain open.

### 1. Understanding the position

- [ ] **1.1** Purpose: why does this position exist?
- [ ] **1.2** Objectives: what is the player trying to achieve?
- [ ] **1.3** Responsibilities: what is he responsible for personally and collectively?
- [ ] **1.4** Priorities: what matters most, and when?
- [ ] **1.5** Trade-offs: what does he sacrifice by pursuing one objective over another?

### 2. Understanding the game

- [ ] **2.1** Responsibilities when his team has possession.
- [ ] **2.2** Responsibilities when the opposition has possession.
- [ ] **2.3** Responsibilities immediately after winning possession.
- [ ] **2.4** Responsibilities immediately after losing possession.
- [ ] **2.5** How pitch location influences his judgement.
- [ ] **2.6** How pressure, space and time influence his judgement.
- [ ] **2.7** How formations and manager instructions influence his priorities.

### 3. Perception and anticipation

- [ ] **3.1** What information does he actively look for?
- [ ] **3.2** Which teammates and opponents matter most?
- [ ] **3.3** What movements and threats does he anticipate?
- [ ] **3.4** What information is uncertain or unavailable?
- [ ] **3.5** What makes him reconsider his expectations?

### 4. Decision-making

- [ ] **4.1** What decisions are available to him?
- [ ] **4.2** What makes each decision attractive or dangerous?
- [ ] **4.3** When is leaving his position worthwhile?
- [ ] **4.4** When should he commit, hesitate or reconsider?
- [ ] **4.5** How do his physical capabilities and technical attributes influence his decisions?

### 5. Relationships and coordination

- [ ] **5.1** How does he understand neighbouring positions?
- [ ] **5.2** How does he support teammates?
- [ ] **5.3** How does he understand cover and shared responsibilities?
- [ ] **5.4** How does another player's movement change his own judgement?

### 6. Research and evidence

- [ ] **6.1** Consult professional coaches and players (published explanations or existing evidence; no need to contact anyone).
- [ ] **6.2** Consult governing-body coaching material, e.g. FIFA and UEFA.
- [ ] **6.3** Consult relevant scientific studies.
- [ ] **6.4** Examine real match footage and tracking data where useful, keeping reserved datasets locked.
- [ ] **6.5** Separate measured evidence from coaching opinion, inference and assumptions.
- [ ] **6.6** Identify differences between ordinary and elite players.

### 7. Architectural audit

- [ ] **7.1** Read the relevant [brain map](PLAYER_INTELLIGENCE_MAP.md), body development map in the [roadmap](MASTER_ROADMAP.md) and its linked phase documents, and the current roadmap.
- [ ] **7.2** Trace the actual implementation, its interactions, previous PRs, experiments and regression tests; identify what the brain already understands.
- [ ] **7.3** Identify reusable shared calculations.
- [ ] **7.4** Identify genuinely missing intelligence and recurring football problems attributable to it.
- [ ] **7.5** Identify unfinished physical dependencies.
- [ ] **7.6** Avoid duplicating mechanisms or introducing scripted behaviour.

### 8. Implementation and validation

- [ ] **8.1** Make the smallest justified change, if any.
- [ ] **8.2** Test individual judgement in controlled situations, with expectations stated before changes.
- [ ] **8.3** Test coordination with neighbouring positions.
- [ ] **8.4** Compare against real football using relevant evidence.
- [ ] **8.5** Visually observe the resulting play.
- [ ] **8.6** Preserve existing intelligence and regression tests.
- [ ] **8.7** Maintain the [cumulative CPU budget of 110%](TESTING_STANDARD.md#regression-and-computing-gates).
- [ ] **8.8** Document outstanding limitations and update the brain map and roadmap.

## Research record

### Section 1 — Understanding the position (next)

Questions to establish, not accepted findings:
- 1.1 Purpose: what does a central defender contribute that neighbouring positions do not?
- 1.2 Objectives: what is he trying to protect, prevent or enable, with and without the ball?
- 1.3 Responsibilities: identify his individual responsibilities and how they relate to his goalkeeper, fellow centre-back(s), full-backs, defensive midfielders and opposing attackers/runners.
- 1.4 Priorities: what changes his judgement of danger, possession support and protection of space? Avoid fixed ranking without evidence.
- 1.5 Trade-offs: when might stepping out, staying, following a runner, covering a teammate or being available in possession sacrifice a different objective? Establish the reason, not an automatic movement.

Start with relevant existing sources indexed for group defending, positional play and runner coverage, then verify direct published footballer/coach accounts, FIFA/UEFA guidance and original research appropriate to centre-backs. Record differences in context (formation, pressure, ball location, opponent and available cover) without assuming one tactical system defines the position. Source claims must be verified before being marked researched.

### Section 2 — Understanding the game

Pending section 1.

### Section 3 — Perception and anticipation

Pending section 2.

### Section 4 — Decision-making

Pending first research checkpoint.

### Section 5 — Relationships and coordination

Pending section 4.

### Section 6 — Research and evidence

Pending section 5; cross-check supplied evidence, limitations and elite/ordinary distinctions.

## Section 7 — Architectural audit

Pending sections 1–6. No independently demonstrated centre-back-specific intelligence gap claimed at setup. Link the actual implementation, callers, previous experiments and existing tests when assessed.

## Section 8 — Implementation and validation

Locked until research and architectural audit are completed and the bounded engineering handoff is approved. Dot must not independently start runtime investigations.

## Checkpoint log

- 31 December 2026 — Verified merged goalkeeper base, read positional standard and relevant prior evidence, created ordered research record. 0/46 assessed. Next: section 1. Documentation only; reserved datasets untouched.
