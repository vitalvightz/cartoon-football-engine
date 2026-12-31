# Goalkeeper intelligence — Step 7 (4.1)

**Status:** 46/46 foundational checklist items assessed and accepted. A/B retained; D and C validated judgement mechanisms accepted. No further foundational runtime development; separate match-first evidence under review.  
**Scope:** foundational goalkeeper responsibilities, not specialist roles (4.9), new physical actions, or set-piece development.  
**Current task:** **Foundational goalkeeper complete (#152); match-first validation evidence under independent review.**  
**Next action:** review [normal match and same-real-start findings](experiments/goalkeeper-match/RESULTS.md) before authorising any further controlled correction; A–D retained. No specialist roles or physical work. After match validation accepted, repeat for CB, FB and CDM.

Binding references: [positional standard](POSITIONAL_INTELLIGENCE_STANDARD.md), [development order](PLAYER_INTELLIGENCE_ORDER.md), [roadmap](MASTER_ROADMAP.md), [brain map](PLAYER_INTELLIGENCE_MAP.md), [research index](RESEARCH_INDEX.md), [testing standard](TESTING_STANDARD.md).

## Historical research workflow (completed; do not restart)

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
- [x] **7.4** Identify genuinely missing intelligence and recurring football problems attributable to it (controlled architectural omission demonstrated in D; C partial, match impact unproven).
- [x] **7.5** Identify unfinished physical dependencies.
- [x] **7.6** Avoid duplicating mechanisms or introducing scripted behaviour.

### 8. Implementation and validation

- [x] **8.1** Make the smallest justified change, if any. A/B reused; D/C validated.
- [x] **8.2** Test individual judgement in controlled situations, with expectations stated before changes. D/C controls passed.
- [x] **8.3** Test coordination with neighbouring positions. Foundational A/B defender interaction, D outlet/pressure and C opponent/defender interactions tested; broader coordination remains a limitation.
- [x] **8.4** Compare against real football using relevant evidence. [A–D comparison](#84--real-football-comparison-and-foundational-acceptance-31-december-2026) explicitly closes foundational qualitative agreement by user approval; quantitative match-performance validation remains deferred.
- [x] **8.5** Visually observe the resulting play. D/C paired diagnostic trajectories inspected; full-body observation deferred.
- [x] **8.6** Preserve existing intelligence and regression tests. C 65/65 including D and new choice assertions.
- [x] **8.7** Maintain the [cumulative CPU budget of 110%](TESTING_STANDARD.md#regression-and-computing-gates). Same-session D 104.9%, C 106.8%.
- [x] **8.8** Document outstanding limitations and update the brain map and roadmap. Evidence and exact dependencies saved.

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

**7.2 — Original implementation traced [x, historical pre-C/D audit].** In `practice/mind/think.cpp`:
- `place_everyone`, `what_matters`, `watch` and `think` use individual observations, sight age and uncertainty and revise thinking on events and at normal cadence. `race`, `meets` and `path` forecast ball arrivals. `without_it` constructs possible possession outcomes, offers stay/move/intercept/press/goal-side choices and uses `choose` after effort and risk costs. `with_it` considers pass, carry, shot, cross, holding and clearance, with shared judgement. This is not a goalkeeper-only reflex script.
- `keeps_goal` (historically in think.cpp, now in `practice/mind/worth.cpp`) derives a basic goal-relative reference from the ball and own possession. `belongs` returns it directly for player 0 (~266), and `moment` uses it to place an imagined opposing goalkeeper (~212). The keeper does **not** automatically follow that reference: `without_it` competes movement alternatives and penalises deviation from his reference via `Places::costs` (~300). Shared possession futures and defenders alter those alternative values. Thus “keeper ignores defenders” cannot be claimed as an observed failure without comparing decisions.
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

## Section 7.4 — Controlled engineering evidence (31 December)

**Disposition: 38/46 items assessed.** A/B demonstrate reuse of existing shared intelligence. C has partial anticipation and a bounded missing future-shooter representation. D demonstrates a specific omitted consequence in the existing loss calculation; neither C nor D establishes a match-performance improvement or justifies changing the body. Section 8 remains locked pending approval.

### Method and pre-stated expectations

Ran the four handoff expectations above on unchanged `brain/step7-goalkeeper` (`6c90be2`, base `Mainn c28194b`). The branch differs from clearance merge `80df084` only in six documentation files; verified actual `think.cpp`, `worth.cpp`, `world.cpp`, and `lab.py` blob IDs against the local executable checkout. No reserved or learning match files opened. Two geometries, two lateral mirrors and seeds 87001–87004 per variant, both sides rated 75 including keeping: **128 natural 2.5-second starts**, 16 matched pairs per question. Normal sight, no perfect-information switch; start uses ordinary sandbox look-around bootstrap; later observations remain imperfect. Read `Run.inside` before selecting a winner (raw gain, positional price, effort, felt value, holder, risk, uncertainty, chosen action, expected positions), then actual continuation. First thought compares the same state, not outcomes with identical future actions. First-option hold/drift is the reference; best advancing option means aim >2 m further from goal, best lateral option means aim >2 m toward future shooter; these are measurement labels, not runtime rules. Controlled ball versus dropped ball necessarily changes ball state by 2.4 m in B. Geometry is a small diagnostic, not representative match frequency.

Reproduce from repo root using `PYTHONPATH=. python3 docs/experiments/goalkeeper/keeper_probe.py` and `PYTHONPATH=. python3 docs/experiments/goalkeeper/keeper_followup.py`. [Compact per-start evidence](experiments/goalkeeper/RESULTS.json) records exact scenario IDs, option components and selected paths, static and lane-closure checks. Visually inspected the near-goal top-down paths for one matched start of each question; these are diagnostic practice-pitch trajectories, not full-body video or proof of save quality. No full CPU rerun or regressions needed for evidence-only commit; last verified runtime 65/65 and 100.1% of the original budget, not a newly measured value.

| Control | Measured judgement and movement | Disposition |
|---|---|---|
| A: defender goal-side and retreating vs behind the attacker | All 16 pairs initially selected the same aim. For the 14 m angled carrier, staying worth -0.0662 covered vs -0.1067 exposed; best advancing option minus stay -0.00838 vs +0.00026 (gain +0.00602 vs +0.01415). For the 18 m central carrier, advancing remained worse (-0.02529 vs -0.03043); stay selected in all eight starts in both variants. | **Handled in these controls.** Defensive cover changes value, not necessarily action; direction of effect depends on angle. No basis for replacing ball-relative reference or scripting a rush. |
| B: controlled attacker vs 2.4 m loose ball, keeper initially 5 or 8 m out | All 16 controlled starts perceived holder 20 and selected go to close/screen; no win option offered. All 16 loose starts perceived no holder and selected win; best win relative to drift +0.07363 (5 m keeper) / +0.07829 (8 m). Positional price for winning dropped 0.02202→0.00188 with nearer keeper. Goals occurred in 8/16 controlled vs 1/16 loose continuations; catches in 0/16 vs 8/16 (not causal match-performance statistics). | **Handled for ground race/controlled possession distinction.** Charging a controlled attacker can still be reasonable at close range; no blanket prohibition. `race` still invokes default `meets` (not keeper/contact-aware hypothetical clearance extension), so hand reach, legal handling and full-body save feasibility are separate unvalidated boundaries. |
| C: credible weak-side shooter vs screened first pass | `notes.risk[10]` for receiver 21 in first geometry 0.08801 open vs 0.05800 screened; in second 0.05254 vs 0.06615 (the screen also changes other interactions). Exact static pass-to-feet chance open→screened 0.992→0.769 and 0.978→0.772. All 16 first matched aims unchanged; both anticipated holders always remained 20 and no successor weight. Existing risk does respond to receiver in first geometry, not a claim of total blindness. | **Partial.** Existing pass-space judgement already handles first lane. `without_it` builds only the current enemy holder scene; `successor` explicitly requires own held possession and non-keeper observer, and `imagine` only blends the attacking branch. `Moment::worth` evaluates an actual shot only from the current simulated holder. Consequently a credible next shooter's specific shot-angle trade-off is not explicitly represented. |
| D: own ball, accessible keeper vs screened outlet | Exact static pass-to-keeper chance at original location 0.99999→0.67246 and 0.99999→0.71233, so outlet is recognised by shared pass maths. All 16 first aims unchanged; best advance minus drift +0.00591→+0.00601 / +0.00609→+0.00611; underlying advance gain versus drift was near zero (−0.000150→−0.000058 and −0.000063→−0.000044), with positive ranking mainly from saving positional price. | **Specific omitted consequence, not a proof of wrong match movement.** Own-possession keeper reference moves up with ball regardless of available outlet; `Moment::covers(0)` explicitly neutralises keeper loss-cover arrays; `Moment::costs` values loss from outfield recovery/distance but cannot price the keeper's actual shot protection. `without_it` only adds loss-reference cost during the existing turnover window, not specific exposure after prospective lost passes. |

### Two narrow causal checks, no runtime edits (historical)

**Review correction:** the original lane-closure introspection mistakenly reconstructed untracked autonomous play from a checkpoint; its dynamic samples below are archival only and cannot establish tracked revision. The [correct actual tracked replay](experiments/goalkeeper/C_VALIDATION.md#review-correction--actual-tracked-revision) supersedes them. Live initial-start and direct static checks are unaffected.

- C: one extra matched 16-start replay (8 pairs, same held ball and receiver, one defender moves continuously toward lane over 2.4 s versus stays). At first thought identical risk 0.08801. At the 2 s observation (all 16 still perceive holder 20), receiver risk 0.05347 static vs 0.09053 closing; later 0.06573 vs 0.06944, but some perceived holders change and values are not directly comparable. The closing player is perceived at (14.94,33.84) vs (19.75,42.88). This is not a clean monotonic closure test: the forecast and keeper's own subsequent movement interact and a stationary-ball replay sometimes appears loose. Do not infer a causal anticipation failure from this late result. A direct call to the same `shot` function in known geometry verifies the competing actual threats: moving keeper from (5,32) to (5,37) raises current-holder shot estimate 0.10117→0.11744 while lowering next-shooter estimate 0.37523→0.24299 (second geometry 0.08224→0.09957 and 0.30165→0.20293). These are conditional model values, not observed scoring probabilities. They demonstrate what a future holder scene could add, not that the current best action was wrong.

- D: isolate a contested pass to teammate 3 at (14,30.5) and the opponent taking over at that very endpoint. Move only the keeper in the static shared value calculation; pass chance 0.6739005 and loss harm 0.0607907 are identical for keeper at (5,33), (13,30), (20,30). The existing `shot` calculation on the corresponding post-loss scene changes 0.16033→0.14752→0.28862. No private intention or new formula. This is a reproducible architectural omission: goal protection is absent from the actual pass-loss harm even when the same engine assesses materially different shooting danger. It is not an instruction to always stay deep: the intermediate keeper position actually improves protection under this geometry.

### Historical proposals before approval (D and C subsequently validated)

**Priority D: keeper's goal-protection consequence on loss.** Reuse the existing prospective loss destinations, `Moment::costs` and `shot` logic to account for the keeper's perceived projected position when assessing a *near-term credible turnover*. Start in the keeper's own off-ball evaluation only; do not broaden general outfield turnover modelling or add a separate penalty before establishing the least costly equivalent calculation. Keep existing outfield recovery cost and avoid counting the same chance twice; the conditional shooting risk must replace the corresponding component, not be piled on as an arbitrary reward/penalty. Confirm how much of `having_it` already captures generic goal risk before implementing. Pre-registered acceptance: same pass to the same losing endpoint differentiates its harm when goal exposure differs, safe possession/credible useful outlet remains valuable, no automatic retreat, and preserved existing A/B controlled decisions. Compare matched starts for open/screened outlet, safe retention, near and distant losses, keeper in better/worse protection and restoring cover; reject if the calculation duplicates existing threat or cannot stay within 110%. Need full regression and CPU gate after any runtime experiment.

**Then assess C independently.** Reuse a maximum of one credible alternative enemy receiver (existing pass option ranking, observed uncertainty, conditional direct-shot scene) and the existing continuous blend in `imagine` on the defending side only. Preserve current-holder consideration; use the successor as a replacement fraction, not a second reward or calibrated probability. Before authorising a patch, ensure existing generic pass values are not counted twice. Expected: credible potential shooter changes relative preference between the two positions above more than a screened route, retracts as lane evidence deteriorates, and never ensures commitment or accesses a private target. The closure replay's mixed perception/forecast means the exact mechanism is a hypothesis, not a demonstrated match error. Defer if no independent added value or computing headroom.

No changes to A/B suggested. No catch/parry, high ball, sweeping, communication or role-specific reaction work: those remain documented dependencies. At this checkpoint approval was needed before runtime experiments; D and C were subsequently approved, validated and accepted as recorded below.

## Section 8 — Implementation and validation (foundational acceptance complete)

| Proposed change | Evidence / proven gap | Expected controlled result | Dependencies | Status |
|---|---|---|---|---|
| D: loss-consequence judgement | Fixed loss location, identical harm despite distinct conditional shot risk | Distinguishes protected/exposed goal; support unchanged | [D evidence](experiments/goalkeeper/D_VALIDATION.md); no physics | Validated, accepted by user |
| C: next-shooter anticipation | Current-holder scene lacks explicit future shooter; generic receiver risk exists | Credible versus screened weight and judgement, abandoned receiver dropped | [C validation](experiments/goalkeeper/C_VALIDATION.md); no physics | Validated, accepted by user |

### 8.4 — Real-football comparison and foundational acceptance (31 December 2026)

This closes the checklist using the previously verified research in Sections 1–6, not new research, new matches or a fit to desired outcomes. A/B are retained shared intelligence; D/C are accepted controlled judgement mechanisms. The comparison establishes **qualitative agreement** with real football and measured internal discrimination, not a quantitative improvement in real-match performance.

| Control | Existing real-football evidence | Comparison with the engine and limit |
|---|---|---|
| A — Defender cover versus goal exposure | FIFA [transition analysis (F2)](https://www.fifatrainingcentre.com/en/game/individual-qualities/goalkeeping/goalkeeper-positioning-in-transition-from-attack-to-defence.php) illustrates Mendy retreating when defenders have numerical advantage, and Andrada changing depth with the attacking situation. [Space defence (F3)](https://www.fifatrainingcentre.com/en/game/tournaments/fifa-womens-world-cup/2023/post-tournament-analysis/defending-the-space.php) and [Dittmer (F4)](https://www.fifatrainingcentre.com/en/practice/elite-sessions/goalkeeper/defending_the_goal_or_the_space.php) describe complementary defender/keeper duties. Coaching and selected match observations. | In the matched angled geometry the value of advancing relative to holding differs with cover (covered −0.00864, exposed −0.00044 after C); in the central geometry advancing remains worse in both. The keeper values the changing threat rather than always rushing or always retreating. Same initial actions are compatible with that qualitative understanding. No claim of correct optimum depth, handover, or save rate. |
| B — Reachable loose ball versus controlled attacker | F2's Mendy example advances after a loose touch. [Shafizadeh et al. (2016)](https://pubmed.ncbi.nlm.nih.gov/26652039/) examined 42 EPL 1v1 actions involving 20 keepers; relative speed, distance and time-to-contact associated with interception. Observational, not a rule to rush. | All 16 loose-ball controls chose the winning/intercept option; all 16 controlled-attacker starts distinguished possession and selected positioning/closing instead. C leaves loose-ball evaluation unchanged. This agrees with judging arrival and control rather than distance alone; the simplified ground-contact and save outcomes do not validate real 1v1 timing, handling, dives or outcome distributions. |
| C — Possible next shooter | [Murphy et al. (2025)](https://pubmed.ncbi.nlm.nih.gov/38530231/) progressively revealed 11v11 video and found elite keepers identified the eventual shooter earlier and more accurately than sub-elite/amateur keepers. F2/F3 emphasise changing threats and space. Measured anticipation performance plus qualitative match analysis, not validation of a numerical blend. | Credible short pass confidence .2712 vs screened .0705; mean relative judgement change .00393 vs .00097. Current holder remains represented, and the nominated next receiver drops out when he abandons the opportunity (0/8 retain him from the first thought after .6 s in the corrected actual tracked replay; all 8 still perceive the current holder, 20). One of 48 extra initial choices changes; both versions catch that shot. Real-football anticipation and revision are qualitatively consistent; precise confidence, anticipation horizon, gaze behaviour, human skill differences and match benefit remain unvalidated. |
| D — Useful outlet versus protection after losing possession | [FIFA goalkeeping framework (F1)](https://www.fifatrainingcentre.com/en/resources-tools/football-language/goalkeeping/index.php) identifies possession support/distribution and goal/space defence; F2 links positioning to possession transitions. [FIFA defensive-line analysis (F5)](https://www.fifatrainingcentre.com/en/fwc2022/technical-and-tactical-analysis/goalkeeper-height-and-connection-with-the-defensive-line.php) shows tactics-dependent depth rather than a universal position. [Lamas et al. (2018)](https://doi.org/10.1371/journal.pone.0191431) distinguishes positioning/decision quality from outcomes (observational association in the studied sample). | Identical controlled loss harm now depends on protection: .07118 further back → .06612 advancing into protection → .12184 advancing beyond the attacker. Safe outlet net value .005276 remains identical. The direction agrees with balancing availability and goal exposure, not treating advancing as intrinsically dangerous. These model values are not observed goal probabilities, and this is not a claim of optimal build-up distribution or a match-performance improvement. |

**Disposition:** user approved C and retained D on 31 December and explicitly accepted existing verified real-football evidence for foundational item 8.4. All 46 items are assessed and resolved within foundational scope. Controlled work includes 128 original starts (all first choices preserved), 48 added C starts, closure/abandonment checks, and 65/65 practice regressions. Same-session CPU D 104.9%, C 106.8% against 110%; C adds 1.9 percentage points. No scores, tactical averages, individual attribute calibration or representative full-match effect are asserted. Reserved matches remain locked; no new benchmark is needed to close this item.

### Deferred dependencies and resumption conditions

| Dependency | Deferred scope / condition to resume |
|---|---|
| Detailed body and continuous match authority (Phases 1–2) | Actual hand reach/handling, catch/parry/deflection, dives, jump, balance, landing, rebound recovery, physical reaction timing and legal handling/back-pass/restart facts. Resume only after user approves Unreal/Chaos evaluation and the body/continuous integration gates reopen; validate using real contact/motion, one authoritative event stream and appropriate controlled physical tests. No synthetic save probabilities to close the gaps. |
| Perception/attributes and match-level proof (shared 6–7/Step 8 and physical integration) | Visible preparation, actual gaze and anticipation under occlusion, personal capability/teammate knowledge and keeper attribute differences; confidence is provisional. Resume when representative evidence or a recurring observed judgement fault identifies a missing mechanism, the relevant skill/perception layers are authorised, and meaningful independent calibration is feasible. Validate live judgement/real-match outcomes in a representative integrated environment with pre-registered criteria; reserved datasets require their existing explicit gate. Do not tune to match aggregate rates. |
| Collective tactical coordination (Steps 5–6 and neighbouring foundational roles) | Defensive-line/keeper connection, runner handovers, coordinated cover and communication, wider build-up support, collective transition and tactical identity. Resume only when neighbouring roles supply necessary responsibilities and an observed recurring problem is traced to a specific missing understanding. No scripted handovers or new team brain. Centre-back (4.2) is recommended next, awaiting the research handoff and separate approval. |
| Specialists and set pieces (4.9, 5.1–5.5) | Sweeper-keeper, specialist distribution/positioning styles, set-piece organisation, crosses/aerial claims and specific restart/penalty judgement. Resume only in their authorised roadmap stages after foundational role, reliable physical and rules dependencies are available. The basic role is not held open to perfect a specialist. |

**Stop:** foundational 4.1 is accepted and development paused. Merge only after relevant CI/no-new-failure checks; do not expand or resume anything above without its condition and approval.

## Checkpoint log

- 31 December 2026 — Created the ordered working research record. All checklist items open pending evidence; previous informal findings retained only as investigation leads. Next: section 1.

- 31 December 2026 — Sections 1–3 recorded (17/46 foundational checklist items addressed, with limitations). Verified core FIFA sources and Murphy abstract; outstanding secondary leads reserved for section 6. Next: sections 4–6, then commit. No runtime changes.

- 31 December 2026 — Sections 4–6 recorded; 32/46 items addressed. Verified core original study abstracts and FIFA published match analyses; excluded unverified secondary claims. Next: section 7 architectural audit. No runtime changes.

- 31 December 2026 — Section 7 code/architecture checkpoint: shared vision, arrival, risk, decision and possession reused; ball-relative keeper reference interacts with alternatives, not an automatic script. Identified proof gaps, physical-authority deferrals; 37/46 items assessed, 7.4 remains open for recurring controlled evidence. No runtime code modified.

- 31 December 2026 — A–D controls completed: 128 live starts + 16 matched lane-closure replays, static causal checks. Checklist 38/46 assessed; Section 8 remains open. D-first proposal, C independently conditional. No runtime changes, PR or merge.

- 31 December 2026 — Approved D implemented with relative keeper exposure within existing near-goal loss value; 128 paired controls, 65/65 and updated choice harness, 106.0% full CPU. A/B preserved; C reviewed and paused. [Validation](experiments/goalkeeper/D_VALIDATION.md).

- 31 December 2026 — Approved C implemented, 48 additional controls + 24 short closure/abandonment replays, all 128 originals preserve first actions; 65/65 and C/D same-session CPU 106.8%/104.9%. C retained as judgement only. 45/46 assessed; final 8.4 comparison disposition and foundational review remain. [Evidence](experiments/goalkeeper/C_VALIDATION.md).

- 31 December 2026 — User approved C, retained D and explicitly accepted the foundational evidence. Compared A–D with verified football research, closed 8.4 (46/46) and recorded resumption conditions. Goalkeeper development paused; merge authorised after checks. Centre-back awaits handoff.

- 31 December 2026 — PR review identified replay inspection dropping tracked inputs from checkpoint reconstruction. Corrected diagnostics only: capture notes while the actual track is being run, verify actual holder/ball/other-player coordinates at every captured thought; reran D/C closure and abandonment only. Revised evidence confirms the same qualitative C conclusion; no runtime changes or new experiments. [Corrected revision evidence](experiments/goalkeeper/C_VALIDATION.md#review-correction--actual-tracked-revision).


## Match-first validation checkpoint (31 December 2026)

User-approved change to the [positional validation method](POSITIONAL_INTELLIGENCE_STANDARD.md#match-first-gate-approved-31-december-2026). Foundational 46/46 and C/D controlled mechanisms remain accepted; match-first discovery accepted; separate match gate **not yet closed**. [Match report](experiments/goalkeeper-match/RESULTS.md) uses 64 ordinary 120s seeded games, seven German learning matches, 168 real keeper replacement replays, same initial states and actual tracks, 30 selected perfect-sight/historical comparisons. Recurrent 20–35m threat context: keeper x +1.81m vs matched real in natural play and +2.39m on the same real tracks; 14/32 replacement paths >3m further out at 4s. Perfect sight partly closes the gap; identical pre-#152 paths in 30 selected clips show this predates A–D. Existing reference/price dominates selected choices, not proof of wrong direct-shot protection. Own possession normal depth similar yet selected real roles retreat towards generic reference; test only if valuable coverage/outlet is undervalued. Shorter distribution and actual hand-release/receiver follow-up identify shared reception/physical/perception leads rather than proven keeper-specific transition or pass fault. Actual shot/loose-ball/catch limits explicitly documented. No runtime, physics, protected data, or cost gate change. User accepted discovery and approved bounded contextual positioning investigation. No next position.


### Contextual positioning investigation (31 December 2026)

[Evidence and proposal](experiments/goalkeeper-match/CONTEXT_RESULTS.md). Same frozen baseline, 153 factual-geometry static comparisons (64 real clips), 96 actual thoughts (32 clips), 28 valid controlled line starts. The generic expected place and positional price cannot distinguish line depth; existing threat, screen and anticipation valuation can. In discrepant paths, direct-shot protection often favours the replacement, but conditional next receiver sometimes favours the recorded keeper. No isolated reason to force a deeper line. Review a minimal contextual-reference hypothesis, not a score/weight change; no runtime candidate approved. Distribution and receiver coordination remain separate, prior C/D and physical dependencies retained. CPU unchanged (last verified 103.4% of 4859ec6). Await review.


### Bounded reference investigation (320-match standard)

[Results and disposition](experiments/goalkeeper-match/REFERENCE_RESULTS.md). Expanded same frozen ordinary configuration to 320 games; medium-depth gap persists, particularly with established cover. Exact forecast-anchor reuse responds to uncovered holder but shifts only .29m in discrepant clips; existing threat judgement already represents it. Line-only or duplicated next-holder mixture unjustified. No runtime change; recommend retain current reference with unresolved contextual match limitations. Acceptance conditions for reopening recorded; distribution remains separate. Await independent review before next step.


### Final positioning-purpose research (31 December 2026)

User accepted rejection of contextual-reference correction but kept the problem open. [Research, 320-match read-only motion/shot audit and reopening criteria](experiments/goalkeeper-match/PURPOSE_RESULTS.md). Professional coaches describe a changing purpose conditional on what defenders can cover, what residual threat remains and when the keeper can be ready to act; current ball-relative prior cannot distinguish those duties, although immediate shot/arrival/next-holder intelligence already does part of the work. Some strong-cover replays show extra following/advance; actual meaningful shot outcomes in that context are too sparse and save readiness/depth-height protection not physically represented. Keep existing reference and A–D; no new score or runtime correction. User accepted this research; retain the reference and keep the documented gaps open. Physical and tactical dependencies remain paused.

### Distribution match-first discovery (31 December 2026)

[Evidence, research, exact replay traces and reopening criteria](experiments/goalkeeper-match/DISTRIBUTION_RESULTS.md). Same 320 normal games, seven learning matches, 488 matched practice release exposures: 15.52 vs24.66m travel, retention 93.85% vs95.18% (uncertain difference). Fewer distant teammate options; exploratory matched teammate availability nearly equal forward progress. Actual delivery chronology 30/387 hand losses, 14/20 traceable ground failures initially teammate-first. 62 exact traced deliveries and eight focused receiver traces show differing physical race, perception, revision and position/effort effects. No isolated recurring keeper preference fault. A bounded shared receiving/meet diagnosis is recommended only after review; release waiting/technique and tactical opportunity dependencies remain open. No runtime or physics change, no protected data; CPU last accepted 103.4% of 4859ec6, fixed 110% ceiling. Positioning accepted with existing implementation, not solved. Await review before further work.

### Receiving responsibility and release timing (31 December 2026)

[Bounded evidence and proposal](experiments/goalkeeper-match/RECEIVING_TIMING_RESULTS.md). Existing passing preferences and price retained. A: four failures/four controls, 16 exact loose-ball thoughts; no recurring credible-arrival positional-price defect. B: 19 prior hand losses and 19 successful controls, exact held-ball forks; better raw/discounted offered opportunities in 12/19 and 9/19 within .7s. A fixed delay rescued some selected failures but also damaged successes; no general policy inference. Offline reused standing-wait forecast slightly favours wait for 3 losses and 2 successes. Current safe-hand exclusion prevents any timing judgement; recommend one bounded safe stationary WAIT experiment only after independent review and lawful existing-clock integration (eight seconds). Preserve ordinary passes, A–D, uncertainty/reference, no specialist/physics work. Fresh paired 320 matches and unchanged fixed CPU ceiling required for any candidate. No runtime change. Await review.

### Bounded goalkeeper WAIT runtime experiment — rejected (31 December 2026)

[Full evidence, patch and reproduction](experiments/goalkeeper-match/wait/WAIT_RESULTS.md). A receiving responsibility retained; B implemented only on isolated candidate. 38 identical states retain release menu/raw values/felt noise; four choose wait, two prior losses recovered, all 19 prior successes preserved. 168 same-real-track keeper paths unchanged; 32 real-start hypothetical hand controls 30→32 own. Fresh 320 paired ordinary matches show mean hold 1.52→3.56s and ten-second progress 24.16→20.51m (whole-seed interval −6.17 to −1.03m), 19/43 early long lanes gone; resolved retention no clear gain. Existing short safe wait repeatedly values deferral near release, with opportunity lost. 65/65 regressions, no expiry or illegal releases, full CPU 103.67% vs 110% fixed; **behavioural failure**, full candidate reverted; eight-second practice enforcement is archived with rejected patch, not active. A–D and all passing/receiving/positioning implementation unchanged. Reopen only with match evidence and a defensible existing-calculation treatment of time/opportunity while hands; no tuning or next position without approval.
