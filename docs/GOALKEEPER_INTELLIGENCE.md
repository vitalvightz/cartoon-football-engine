# Goalkeeper intelligence — Step 7 (4.1)

**Status:** research started; checklist not yet closed. No implementation authorised by this record.  
**Scope:** foundational goalkeeper responsibilities, not specialist roles (4.9), new physical actions, or set-piece development.  
**Current task:** **7. Architectural audit** (sections 1–6 recorded).  
**Next action:** Read brain/body maps, roadmap, implementation and prior tests; establish actual gaps before proposing runtime changes. Section 8 remains locked pending approval.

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

## Section 7 — Architectural audit (not started in full)

Prior code-reading observations from the initial discussion, to verify against the actual branch before treating them as audit findings:

- `practice/mind/think.cpp`: `keeps_goal()` provides a ball-relative goalkeeping position; existing movement choices also score options. Verify how the keeper's own move is valued, and how defenders and alternative threats affect that value. Do not assume the positional formula is the sole cause of poor positioning.
- Shared perception, ball-path, race, risk/reward and decision mechanisms are potential reuse points. The general future-holder feature (#140) was validated for outfield judgement only; goalkeeper applicability is unproved.
- #142's shared contact/control/rebound forecast is available to clearance judgement; do not claim every goalkeeper action already uses it. Read the accepted scope and preserve it.
- The detailed physics has keeper hand-save, jump and dive planning. The practice pitch uses simplified execution; audit the boundary before proposing new actions.

No fault is proven, no runtime changes have been made, and the earlier informal research claims require source verification before checklist completion.

## Section 8 — Implementation and validation (locked pending research, audit and approval)

| Proposed change | Evidence / proven gap | Expected controlled result | Dependencies | Status |
|---|---|---|---|---|
| None approved | Pending sections 1–7 | Pending | Pending | Not started |

## Checkpoint log

- 31 December 2026 — Created the ordered working research record. All checklist items open pending evidence; previous informal findings retained only as investigation leads. Next: section 1.

- 31 December 2026 — Sections 1–3 recorded (17/46 foundational checklist items addressed, with limitations). Verified core FIFA sources and Murphy abstract; outstanding secondary leads reserved for section 6. Next: sections 4–6, then commit. No runtime changes.

- 31 December 2026 — Sections 4–6 recorded; 32/46 items addressed. Verified core original study abstracts and FIFA published match analyses; excluded unverified secondary claims. Next: section 7 architectural audit. No runtime changes.
