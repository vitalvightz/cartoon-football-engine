# Goalkeeper intelligence — Step 7 (4.1)

**Status:** research started; checklist not yet closed. No implementation authorised by this record.  
**Scope:** foundational goalkeeper responsibilities, not specialist roles (4.9), new physical actions, or set-piece development.  
**Current task:** **7. Architectural audit — controlled validation gate.** Code and history reviewed; no recurring goalkeeper decision fault established.  
**Next action:** Execute the bounded Section 7.4 engineering handoff below (A–D), then report a causal judgement gap or documented disposition. No runtime changes without approval.

Binding references: [positional standard](POSITIONAL_INTELLIGENCE_STANDARD.md), [development order](PLAYER_INTELLIGENCE_ORDER.md), [roadmap](MASTER_ROADMAP.md), [brain map](PLAYER_INTELLIGENCE_MAP.md), [research index](RESEARCH_INDEX.md), [testing standard](TESTING_STANDARD.md).

## How to resume (read this first)

1. Read AGENTS.md, the roadmap's current state and this file. Verify the branch/base and overlapping work; keep protected datasets closed.
2. Follow the **Current task** above. Research sections 1–6 in order. Gather evidence as needed within a section; section 6 is the cross-check of the source coverage, not a reason to repeat previous searches.
3. For every checklist ID, record: **finding**, **source/link and relevant section**, **type of evidence** (measured / coaching / inference / unknown), **limits**, **implication for goalkeeper judgement**, and **unanswered question** if any. Reuse valid prior evidence and references. Do not invent rates or treat observations as rules.
4. Save the evidence under its matching heading. Tick research items only when the question is adequately researched for foundational scope, or a limitation and disposition are recorded. A research tick is not proof that the engine implements the capability.
5. After each batch of three research sections (1–3, 4–6), update **Current task / Next action** and commit on the working branch; verify the remote commit. Save audit and implementation checkpoints separately. Leave partial results recorded if blocked. No new PR per section; no merge without approval.
6. After sections 1–6, complete section 7: trace actual implementation, body dependencies, earlier experiments and tests against the research. Record each item as already handled/validated, missing and testable, deferred with dependency and resumption condition, or not applicable with reason.
7. Before section 8, propose a minimal implementation plan with pre-written expectations and request approval. Do not modify runtime during research. Run targeted tests before proportional regression, visual and CPU checks. The 110% cumulative gate uses the existing reference, not a new baseline.
8. Update the roadmap/map as appropriate. Apply the binding completion gate before asking to advance to another foundational position. No specialist roles until the foundational pass is complete.

## Ordered checklist

The item order mirrors the binding universal checklist. Sections 1–6 are research; section 7 is audit; section 8 is implementation and validation. No research item is ticked merely because it was discussed in chat.

### 1. Understanding the position

- [x] **1.1** Purpose: why does this position exist?
- [x] **1.2** Objectives: what is the player trying to achieve?
- [x] **1.3** Responsibilities: what is he responsible for personally and collectively?
- [x] **1.4** Priorities: what matters most, and when?
- [x] **1.5** Trade-offs: what does he sacrifice by pursuing one objective over another?

### 2. Understanding the game

- [x] **2.1** Responsibilities when his team has possession.
- [x] **2.2** Responsibilities when the opposition has possession.
- [x] **2.3** Responsibilities immediately after winning possession.
- [x] **2.4** Responsibilities immediately after losing possession.
- [x] **2.5** How pitch location influences his judgement.
- [x] **2.6** How pressure, space and time influence his judgement.
- [x] **2.7** How formations and manager instructions influence his priorities.

### 3. Perception and anticipation

- [x] **3.1** What information does he actively look for?
- [x] **3.2** Which teammates and opponents matter most?
- [x] **3.3** What movements and threats does he anticipate?
- [x] **3.4** What information is uncertain or unavailable?
- [x] **3.5** What makes him reconsider his expectations?

### 4. Decision-making

- [x] **4.1** What decisions are available to him?
- [x] **4.2** What makes each decision attractive or dangerous?
- [x] **4.3** When is leaving his position worthwhile?
- [x] **4.4** When should he commit, hesitate or reconsider?
- [x] **4.5** How do his physical capabilities and technical attributes influence his decisions?

### 5. Relationships and coordination

- [x] **5.1** How does he understand neighbouring positions?
- [x] **5.2** How does he support teammates?
- [x] **5.3** How does he understand cover and shared responsibilities?
- [x] **5.4** How does another player's movement change his own judgement?

### 6. Research and evidence

- [x] **6.1** Consult professional coaches and players (published explanations or existing evidence; no need to contact anyone).
- [x] **6.2** Consult governing-body coaching material, e.g. FIFA and UEFA.
- [x] **6.3** Consult relevant scientific studies.
- [x] **6.4** Examine real match footage and tracking data where useful, keeping reserved datasets locked.
- [x] **6.5** Separate measured evidence from coaching opinion, inference and assumptions.
- [x] **6.6** Identify differences between ordinary and elite players.

### 7. Architectural audit

- [x] **7.1** Read the relevant [brain map](PLAYER_INTELLIGENCE_MAP.md), body development map in the [roadmap](MASTER_ROADMAP.md) and its linked phase documents, and the current roadmap.
- [x] **7.2** Trace the actual implementation, its interactions, previous PRs, experiments and regression tests; identify what the brain already understands.
- [x] **7.3** Identify reusable shared calculations.
- [ ] **7.4** Identify genuinely missing intelligence and recurring football problems attributable to it (pending controlled proof; candidate gaps documented).
- [x] **7.5** Identify unfinished physical dependencies.
- [x] **7.6** Avoid duplicating mechanisms or introducing scripted behaviour.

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

### Section 1 — Understanding the position

Verified sources used below (coaching and match analysis, not calibrated numerical rules):
- [F1: FIFA goalkeeping framework](https://www.fifatrainingcentre.com/en/resources-tools/football-language/goalkeeping/index.php)
- [F2: FIFA transition analysis, Mendy and Andrada](https://www.fifatrainingcentre.com/en/game/individual-qualities/goalkeeping/goalkeeper-positioning-in-transition-from-attack-to-defence.php)
- [F3: FIFA Women's World Cup space defence, including Nadine Angerer](https://www.fifatrainingcentre.com/en/game/tournaments/fifa-womens-world-cup/2023/post-tournament-analysis/defending-the-space.php)
- [F4: Tim Dittmer, defending goal or space](https://www.fifatrainingcentre.com/en/practice/elite-sessions/goalkeeper/defending_the_goal_or_the_space.php)
- [F5: FIFA defensive-line connection](https://www.fifatrainingcentre.com/en/fwc2022/technical-and-tactical-analysis/goalkeeper-height-and-connection-with-the-defensive-line.php)
- [F6: FIFA saves and space defence](https://www.fifatrainingcentre.com/en/game/tournaments/fifa-womens-world-cup/2023/emerging-trends/goalkeeping-saves-and-defending-space.php)
- [S1: Murphy et al., 2025, PMID 38530231](https://pubmed.ncbi.nlm.nih.gov/38530231/), original study abstract verified.

1.1 Purpose: prevent goals and developing chances while supporting team possession (F1–F3).
1.2 Objectives: save, intercept, protect exposed space, organise defenders, retain and progress possession (F1).
1.3 Responsibilities: individual positioning, preparation and distribution; collective cover, communication and passing support (F1,F3,F6).
1.4 Priorities: immediate shooting danger versus developing threats and possession support; adapt to defender pressure and numerical balance (F2,F3).
1.5 Trade-offs: advancing can reduce shooting space or intercept but exposes goal; staying deep protects goal but yields space. Short distribution can retain possession but risks nearby loss; longer distribution may bypass pressure but reduce retention (F1–F4; latter trade-off is inference).
Limits: coaching framework and selected match examples establish responsibilities, not universal optimal distances or weights. Audit existing goal protection and shared risk valuation before changing anything.

### Section 2 — Understanding the game

2.1 Own possession: offer passing angles, receive, circulate or progress, maintain cover against a turnover (F1,F2).
2.2 Opposition possession: judge whether to protect goal, defend space or support a defender; prepare for current and emerging shooting threats (F3,F6,S1).
2.3 Winning possession: assess quick progressive distribution against safe retention and teammate recovery. F1 supports control of tempo/direction; specific counterattack choices are tactical inference, not measured rules.
2.4 Losing possession: reassess defender pressure, numbers, body orientation and interception opportunity. F2 illustrates Mendy retreating with defensive numerical advantage and advancing on a loose touch; neither response is automatic.
2.5 Location: ball-to-goal angle, distance, time to shot and exposed space affect options; no fixed pitch zones (F2,F4).
2.6 Pressure, space, time: assess whether defenders delay the attack, whether the keeper can arrive in time, and whether preparation or safe distribution is feasible (F1,F3,F4).
2.7 Formation/instructions: adapt depth and support to defensive line and team strategy; F5 reports differing tournament positioning profiles and explicitly rejects a single absolute position.
Limits: no measured optimal thresholds or causal effect established. Audit shared perception, arrival, future threats, possession support and team shape.

### Section 3 — Perception and anticipation

3.1 Information: ball motion, attacker touches/orientation, off-ball threats, defender pressure/shape, defensive line and own movement/reach (F2,F4,F6; own capability awareness is inference).
3.2 Relevant players: current carrier, pressing and covering defenders, plausible future shooters; importance changes with threat rather than distance alone (F2,F3,S1).
3.3 Anticipation: likely shooters, passes behind the line, cutbacks, loose touches and rebounds. S1 used progressively revealed 11v11 video sequences; elite keepers identified the eventual shooter earlier and more accurately than sub-elite/amateur keepers. This supports game reading, not exact anticipation weights or live movement effects. Audit #140 future-holder applicability.
3.4 Uncertainty: private intentions, occluded information, exact shot path, teammate intervention/control and unfamiliar capabilities cannot be assumed known. Design inference consistent with imperfect game reading; S1 does not quantify these uncertainties.
3.5 Revision: new touches, defender beaten or recovering, emerging receivers, blocked routes and deflections should alter expectations when observed (F2,F4; some examples are inference). Anticipation is distinct from physical commitment.
Limits: no direct gaze measurements from S1 abstract, no universal attention ranking, reaction threshold or proof that earlier commitment improves saves. Earlier chat claims about Lamas percentages, Lehmann, 669-shot analysis and 2026 1v1 framework remain unverified leads; do not use their figures or attribution until section 6 checks originals.

### Section 4 — Decision-making

4.1 Options: reposition, hold, intercept, support defender, save, recover, collect legally, distribute or clear. FIFA framework and space-defence analysis (F1,F3); physical feasibility to audit.
4.2 Value: compare arrival, goal exposure, attacker control, cover and consequences; F2 illustrates loose-touch interception versus retreat with defensive advantage.
4.3 Leaving position: Shafizadeh et al. (2016), https://pubmed.ncbi.nlm.nih.gov/26652039/ — 42 EPL 1v1 actions, 20 keepers, 22 saves and 20 goals. Relative velocity, distance and time to contact associated with interception; delayed closing in conceded cases. Observational, no universal rushing rule.
4.4 Commitment: F2 shows holding, advancing and retreating as evidence changes. Anticipation differs from commitment. Audit existing reconsideration and effort mechanisms; no scripted stages.
4.5 Attributes: acceleration, braking, reach, balance, handling, passing and touch constrain feasible actions (engineering inference). Lamas et al. (2018), https://doi.org/10.1371/journal.pone.0191431 supports assessing decision quality separately from execution. No calibrated attribute effects established.
Limits: earlier 2026 framework and Piechota timing figures not independently verified in this checkpoint; excluded from quantitative conclusions.

### Section 5 — Relationships and coordination

5.1 Neighbours: understand defenders' pressure, cover and line, midfield/outfield passing support (F1,F2,F3). Position-specific examples are tactical inference, not fixed duties.
5.2 Support: passing outlets, space protection and communication (F1,F2).
5.3 Shared cover: F3 describes defending space, protecting goal or supporting engaging defender; Nadine Angerer explains shared understanding developed in training. Complementary responsibilities, not automatic handover.
5.4 Revision: F2 Mendy retreats with 2v1 defensive advantage, advances on loose touch in dangerous 1v1; Andrada adjusts to changes in attack. Reassess when cover, control or threat changes.
Measured example: https://www.fifatrainingcentre.com/en/game/individual-qualities/goalkeeping/goalkeeper-and-defensive-line-distances-when-defending-in-the-final-third.php — Monterrey 2021 Club World Cup, defensive-third ball location: keeper 4.8m, line 17.4m from goal. One team's tactical profile, not a target.
Limits: no calibrated trust, communication or cover reliability; audit existing shared mechanisms before adding any. Earlier Van Domselaar example not independently verified here.

### Section 6 — Research and evidence

6.1 Professional testimony: Pascal Zuberbühler in FIFA transition and defensive-line analyses; Nadine Angerer in FIFA 2023 Women's World Cup space-defence analysis (F2,F3 and section 5 link).
6.2 Governing body: FIFA goalkeeping framework https://www.fifatrainingcentre.com/en/resources-tools/football-language/goalkeeping/index.php ; transition https://www.fifatrainingcentre.com/en/game/individual-qualities/goalkeeping/goalkeeper-positioning-in-transition-from-attack-to-defence.php ; space defence https://www.fifatrainingcentre.com/en/game/tournaments/fifa-womens-world-cup/2023/post-tournament-analysis/defending-the-space.php . Verified published text.
6.3 Original studies verified: Murphy et al. (2025), https://pubmed.ncbi.nlm.nih.gov/38530231/ (progressive 11v11 video segments, elite/sub-elite/amateur, eventual shooter identification); Shafizadeh et al. (2016), section 4 link; Lamas et al. (2018), section 4 link (position optimised in 83.33% of saves versus 21.87% of goals in studied situations; association, not causation). Abstract-level verification for these claims, not full protocol replication.
6.4 Published real-match analyses: Mendy, Andrada and Monterrey measured depths, sections 2 and 5. No independent footage coding or raw tracking analysis performed; reserved datasets untouched. Sufficient for foundational qualitative research, further targeted data only if audit identifies a gap.
6.5 Measured evidence distinguished from coaching and inference throughout. Unknown exact attention weights, commitment thresholds, trust and attribute effects. Earlier unverified Lehmann attribution, 669-shot analysis, 2026 framework, Piechota timings and other secondary leads are excluded from accepted evidence; revisit only if needed for a specific gap. No fabricated calibration.
6.6 Elite versus ordinary: Murphy supports earlier and more accurate shooter identification; no perfect knowledge, no universal earlier commitment, no numerical skill mapping. Other differences require targeted evidence if implementation needs them.
Disposition: foundational research covered with stated limitations. Audit actual code next; no new runtime authorised.

## Section 7 — Architectural audit (code-and-evidence review; controlled goalkeeper validation still required)

**7.1 — Maps and roadmap reviewed [x].** Read `AGENTS.md`, `PLAYER_INTELLIGENCE_MAP.md` (4.1 and shared limitations), `PLAYER_INTELLIGENCE_ORDER.md`, the positional standard, current `MASTER_ROADMAP.md` and physical authority audit. Practice brain remains independently developable; detailed body and unified physical-match authority are paused pending Unreal/Chaos evaluation. The brain map does not say foundational goalkeeper intelligence is already validated.

**7.2 — Actual implementation traced [x, with validation gap].** In `practice/mind/think.cpp`:
- `place_everyone`, `what_matters`, `watch` and `think` use individual observations, sight age and uncertainty and revise thinking on events and at normal cadence. `race`, `meets` and `path` forecast ball arrivals. `without_it` constructs possible possession outcomes, offers stay/move/intercept/press/goal-side choices and uses `choose` after effort and risk costs. `with_it` considers pass, carry, shot, cross, holding and clearance, with shared judgement. This is not a goalkeeper-only reflex script.
- `keeps_goal` (lines ~75–80) derives a basic goal-relative reference from the ball and own possession. `belongs` returns it directly for player 0 (~266), and `moment` uses it to place an imagined opposing goalkeeper (~212). The keeper does **not** automatically follow that reference: `without_it` competes movement alternatives and penalises deviation from his reference via `Places::costs` (~300). Shared possession futures and defenders alter those alternative values. Thus “keeper ignores defenders” cannot be claimed as an observed failure without comparing decisions.
- `without_it`'s `successor` future-holder possibility excludes keeper observer (`s.me` must be nonzero), loose ball, hands and restarts (~432); #140 only demonstrated outfield judgement, **not keeper early anticipation**. Keeper can nevertheless anticipate the *current* holder, near future ball and potential interception through shared scenes.
- `mind.hpp` `Kind` has six general options (go/win/pass/cross/carry/shoot); no independently verified specialised catch/parry, 1v1 set/wait or goalkeeper communication decision among these. `Shout` only conveys `mine` on a loose-ball winning choice (~543); no wider tactical command channel was demonstrated by this audit.
- `practice/RESULTS.md` reports keeper collecting 38% of central behind-line balls versus 36% in its real comparison; `keeps_goal` was previously corrected from a static position based on seven matches. Those historical checks **do not validate** varied 1v1, near-post/cutback, defensive-cover, short build-up or rebound choices. `practice/README.md` says saves are simplified odds and bodies are circles. No new live scenario run was performed for this audit.

**7.3 — Calculations to reuse [x].** Reuse observed positions and uncertainty (`place_everyone`), ball trajectory/arrival and keeper-capable contact reach (`path`, `race`, `meets`), forecast possession scenes (`moment`, `Moment::worth`, `imagine`), teammate pressure/cover (`in_his_way`, `Places`), risk/effort/turning and stable choice/reconsideration (`Way`, `weigh`, `choose`). Keeper-specific `keeps_goal` is a reference, not proven optimal. `with_it` already handles possession options. Check any new keeper judgment at those existing interfaces, not in a parallel keeper brain.

**7.4 — Missing intelligence assessment [partial, not proven recurring fault].** The evidence supports *questions* but has not established a recurrent mismatch or attributable root cause:
1. Does the keeper appropriately respond to defender cover, goal angle, an available passing outlet and the risk of advancing, **despite** the ball-relative reference penalty? Run matched controlled choices with the ball held fixed and defensive cover varied. Measure movement, chosen alternative, goal exposure and actual arrival, not just preferred standing point.
2. Does he anticipate a plausible **next** shooter before a pass when one defender is beaten? The general successor hook excludes `s.me==0`; test observational scene differences first, and if absent trace whether existing `moment` already yields it. Do not copy #140 automatically.
3. Does he offer the right support during short build-up and distinguish legal handling, catching versus parrying, rebound recovery and command-to-defender effects? Review actual physical/practice authority separately; do not infer missing intelligence solely from an option enum.
4. Existing research already indicates a broadly credible central-ball behind-line claim rate (38% vs 36%); preserve it as a regression anchor, not a forced outcome target.
**Disposition:** reproducible failures and causal code paths are **not yet proven**. No runtime patch is justified until matched controls/visual episodes expose a meaningful repeated wrong decision.

**7.5 — Physical dependencies [x, explicitly deferred].** `native/physics/keeper.cpp` `physics_plan_keeper` forecasts ball trajectory, reaches with hand sweeps and lean/crouch, assesses jump/dive launch and recovery using body limits. `tests/test_keeper.py` covers dive takeoff/flight/landing and inability to steer after launch; `ATTRIBUTE_CALIBRATION.md` calibrates reflex/dive and documents uncertain keeper-specific scales. This physical planner is **not equivalent** to the practice brain or a unified authoritative match. `PHYSICS_AUTHORITY_AUDIT.md` / roadmap document paused single-authority integration, actual handling and timed/legal possession, contact, restarts and rebound physical dependencies. Defer real catch/parry vs deflection, complete aerial saves, keeper handling laws and authoritative match behaviours **until** their physical event and integrated test gates reopen; do not fake these as brain choices.

**7.6 — Architectural guardrail [x].** Preserve shared options, perception, uncertainty, chance values, running cost and intention/reconsideration. Any changes must improve observed role-aware *judgment* without fixed positioning zones, automatic sweep/charge or specialist sweeper-keeper logic; avoid a duplicate gaze/forecast/risk/communication system. Current audit recommends **no code change yet**.

**Evidence audit limits:** Source inspection and existing historical tests, **not** new controlled A/B runs, 90-minute outcomes, CPU runs or independent visual review. Earlier research tick marks mean foundational questions addressed, not runtime correctness. Section 8 is gated: controlled goalkeeper scenarios first establish an issue; only then request approval for the smallest solution and measure the cumulative 110% CPU budget.

## Engineering handoff — next bounded checkpoint (Section 7.4)

**Decision:** prioritize foundational goalkeeper judgment of goal protection versus defending space, then next-shooter anticipation and possession support in the same audit. Do not start specialist roles, physics integration, set pieces or another general uncertainty investigation. The research in Sections 1–6 is finished for this scope; reuse it rather than repeat it.

**Before running anything:** read AGENTS.md, this entire record, the positional standard, relevant brain-map 4.1/shared layers, body/authority limitations, roadmap and testing-standard rules. Verify branch/base and open overlapping work. Read the actual callers of the named functions and existing goalkeeper/replay fixtures. Reuse these; only build minimal offline instrumentation if the existing trace cannot answer a question.

| Priority / matched pair | Expected judgement (not a prescribed movement) |
|---|---|
| A: Same ball and keeper state, defender actively delaying/covering versus beaten, route exposed | Assess who can prevent the shot or reach the ball; account for remaining goal danger. Do not assume closer or further is always better. |
| B: Same geometry and cover, loose heavy touch versus controlled ball; vary realistic arrival time | A reachable loose ball improves the interception option relative to holding; a controlled ball with an opponent able to shoot raises the danger of committing. |
| C: Same carrier position, credible open next shooter versus screened receiver | Future shooting threat should affect relative option worth before release only to the extent observable evidence supports it; revise if the lane closes. Investigate the keeper exclusion from #140 only if existing scene valuation does not already account for this. |
| D: Own team in possession, safe available outlet angle versus covered passing lane and exposed goal on loss | The keeper should value useful support versus goal protection using existing possession/space calculations; no mandatory forward movement. |

Start with A/B; include C/D in this bounded audit. Use mirrored positions and matched seeds/ratings, ordinary imperfect sight, identical current ball/keeper state within each pair, and at least one case where staying is best. Trace perceived scene, candidates, raw value components (arrival, threat, place, effort, uncertainty), final ranking and chosen action. Inspect a short natural continuation and visual example per relevant class. Distinguish absent information, unavailable action, wrong valuation, choice uncertainty and physical execution. Do not count forced movement or a changed score alone as proof of improved judgment; equally, unchanged winning action does not prove an option's value is irrelevant. Existing 38% vs 36% behind-line claim evidence is a preservation anchor, not a calibration target.

**Stop condition:** one concise evidence table covering A–D, cite exact function/path and prior tests, mark each gap as handled, demonstrated and independently fixable, or deferred with dependency. If recurring or clearly causal bad judgment exists, recommend the smallest shared-mechanism correction and state a falsifiable prediction before coding; otherwise recommend closing the relevant item with explicit limitations. No speculative changes, parameter sweeps, or broad match batches before a causal controlled result. Preserve #140/#142/#146 and existing tests. Keep protected datasets closed; no runtime change, PR opening or merge until approved. Once approved, use focused tests, coordination examples, real-football comparison, visual and proportional regression checks plus cumulative CPU gate (110% of established reference) before closing Section 8. Commit evidence and update the roadmap/current task; report commit hash and next concrete decision. The head-of-engineering review decides the next implementation, not an aggregate metric alone.

## Section 8 — Implementation and validation (locked pending research, audit and approval)

| Proposed change | Evidence / proven gap | Expected controlled result | Dependencies | Status |
|---|---|---|---|---|
| None approved | Section 7 code audit done; recurring decision failure not established | Matched controls and visual evidence first | Physical match integration remains paused | Not started |

## Checkpoint log

- 31 December 2026 — Created the ordered working research record. All checklist items open pending evidence; previous informal findings retained only as investigation leads. Next: section 1.

- 31 December 2026 — Sections 1–3 recorded (17/46 foundational checklist items addressed, with limitations). Verified core FIFA sources and Murphy abstract; outstanding secondary leads reserved for section 6. Next: sections 4–6, then commit. No runtime changes.

- 31 December 2026 — Sections 4–6 recorded; 32/46 items addressed. Verified core original study abstracts and FIFA published match analyses; excluded unverified secondary claims. Next: section 7 architectural audit. No runtime changes.

- 31 December 2026 — Section 7 code/architecture checkpoint: shared vision, arrival, risk, decision and possession reused; ball-relative keeper reference interacts with alternatives, not an automatic script. Identified proof gaps, physical-authority deferrals; 37/46 items assessed, 7.4 remains open for recurring controlled evidence. No runtime code modified.
