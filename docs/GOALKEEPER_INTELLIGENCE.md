# Goalkeeper intelligence — Step 7 (4.1)

> **Current development method (1 January 2027):** The 46-point foundation was assessed, not a declaration of complete professional play. Develop remaining individual positional skills with [shadow-play coaching](POSITIONAL_COACHING.md), not a new full research/checklist cycle or mandatory 320 paired matches for each football lesson. Shared-brain and defensive-unit changes still use the [higher-evidence engineering route](TESTING_STANDARD.md#shared-brain-unit-and-team-changes-match-first). Historical experiment results and paused physical work remain unchanged.

**Status:** 46/46 foundational checklist items assessed and accepted (#152 merged). A/B retained; D and C validated judgement mechanisms accepted. No further goalkeeper development in this scope.  
**Scope:** foundational goalkeeper responsibilities, not specialist roles (4.9), new physical actions, or set-piece development.  
**Current task:** None in this completed foundational scope.
**Next action:** Consult the [roadmap](MASTER_ROADMAP.md#current-development-state) for the current approved position.

Binding references: [positional standard](POSITIONAL_INTELLIGENCE_STANDARD.md), [development order](PLAYER_INTELLIGENCE_ORDER.md), [roadmap](MASTER_ROADMAP.md), [brain map](PLAYER_INTELLIGENCE_MAP.md), [research index](RESEARCH_INDEX.md), [testing standard](TESTING_STANDARD.md).

Detailed evidence is split below. Read the checklist and acceptance first; open research or historical investigations only for the specific task.

## Historical research workflow (completed; do not restart)

[Read the evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/positions/goalkeeper/HISTORY.md#historical-research-workflow-completed-do-not-restart).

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

[Read the evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/positions/goalkeeper/RESEARCH_1_2.md#section-1--understanding-the-position).

### Section 2 — Understanding the game

[Read the evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/positions/goalkeeper/RESEARCH_1_2.md#section-2--understanding-the-game).

### Section 3 — Perception and anticipation

[Read the evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/positions/goalkeeper/RESEARCH_3_4.md#section-3--perception-and-anticipation).

### Section 4 — Decision-making

[Read the evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/positions/goalkeeper/RESEARCH_3_4.md#section-4--decision-making).

### Section 5 — Relationships and coordination

[Read the evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/positions/goalkeeper/RESEARCH_5_6.md#section-5--relationships-and-coordination).

### Section 6 — Research and evidence

[Read the evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/positions/goalkeeper/RESEARCH_5_6.md#section-6--research-and-evidence).

## Section 7 — Architectural audit (code-and-evidence review; controlled goalkeeper validation still required)

*Historical pre-acceptance audit; not a current gate.*

[Read the evidence](positions/goalkeeper/ARCHITECTURE.md#section-7--architectural-audit-code-and-evidence-review-controlled-goalkeeper-validation-still-required).

## Engineering handoff — next bounded checkpoint (Section 7.4)

*Historical proposal; no work authorised here.*

[Read the evidence](positions/goalkeeper/ENGINEERING.md#engineering-handoff--next-bounded-checkpoint-section-74).

## Section 7.4 — Controlled engineering evidence (31 December)

[Read the evidence](positions/goalkeeper/ENGINEERING.md#section-74--controlled-engineering-evidence-31-december).

### Method and pre-stated expectations

[Read the evidence](positions/goalkeeper/ENGINEERING.md#method-and-pre-stated-expectations).

### Two narrow causal checks, no runtime edits (historical)

[Read the evidence](positions/goalkeeper/ENGINEERING.md#two-narrow-causal-checks-no-runtime-edits-historical).

### Historical proposals before approval (D and C subsequently validated)

[Read the evidence](positions/goalkeeper/ENGINEERING.md#historical-proposals-before-approval-d-and-c-subsequently-validated).

## Section 8 — Implementation and validation (foundational acceptance complete)

| Proposed change | Evidence / proven gap | Expected controlled result | Dependencies | Status |
|---|---|---|---|---|
| D: loss-consequence judgement | Fixed loss location, identical harm despite distinct conditional shot risk | Distinguishes protected/exposed goal; support unchanged | [D evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/experiments/goalkeeper/D_VALIDATION.md); no physics | Validated, accepted by user |
| C: next-shooter anticipation | Current-holder scene lacks explicit future shooter; generic receiver risk exists | Credible versus screened weight and judgement, abandoned receiver dropped | [C validation](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/experiments/goalkeeper/C_VALIDATION.md); no physics | Validated, accepted by user |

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

[Read the evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/positions/goalkeeper/HISTORY.md#checkpoint-log).

