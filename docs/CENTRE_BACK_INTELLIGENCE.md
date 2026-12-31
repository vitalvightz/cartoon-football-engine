# Centre-back intelligence — Step 7 (4.2)

**Status:** 32/46 checklist items researched (sections 1–6); architectural audit and engineering not started.  
**Scope:** foundational centre-back intelligence in the independent C++ practice pitch. Study the defensive unit as context, develop the individual footballer's understanding. No specialist centre-back roles (4.9), set pieces, new physics or central defensive controller.  
**Current task:** Section 7 — Architectural audit (7.1–7.6), no runtime changes.  
**Next action:** Trace existing implementation, tests and prior experiments before proposing a bounded handoff. Engineering remains locked until research, architectural audit and explicit handoff approval.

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

The 46 items mirror the binding universal standard. Sections 1–6 research; section 7 architecture; section 8 implementation and validation. Items 1.1–6.6 are marked researched; all architectural and validation dispositions remain open.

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

### Section 1 — Understanding the position (1.1–1.5; researched)

**Individual purpose, objectives and responsibilities — 1.1–1.3.** The centre-back protects the central route to goal, reduces promising attacking space, competes for dangerous balls, supports defensive teammates and helps possession advance from the back. The player does not necessarily need to win the ball: delay, denial, and making a pass or shot difficult can be valuable. He must account for the goalkeeper, partner centre-back(s), full-backs, midfield screening, ball carrier and off-ball runners. **Evidence:** [FIFA: Lehmann, defending with a back four](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php) explicitly describes compactness, central protection, marking, line/midfield relationships and body orientation; [FIFA: Skinner, building from the back](https://www.fifatrainingcentre.com/en/practice/elite-sessions/in-possession/building_from_the_back_skinner.php) describes the centre-back carrying and selecting alternatives as passing lanes close. **Type:** governing-body coaching guidance; specific examples, not a universal best-action proof.

**Priorities — 1.4.** Relative urgency depends on proximity to goal, whether the ball carrier has time and options, credible receiver/runner threats, teammate coverage and recoverability. A defender may prioritise blocking a dangerous route over a tackle. [FIFA U-20 World Cup 2023 centre-backs](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php) includes real tournament clips of early engagement, the need to see threats and teammates narrowing to cover a vacated space. **Type:** professional technical observation and selected match examples, not frequencies or a measured rule.

**Trade-offs — 1.5.** Stepping out may prevent an attack while creating a gap behind; tracking one runner may free another; staying deep may protect goal while surrendering pressure; carrying forward may increase progression while weakening transition cover; clearance may lower immediate danger while giving away the ball. [FIFA rest defence](https://www.fifatrainingcentre.com/en/game/tournaments/olympic-football-tournament/moft/rest-defence.php) establishes why a side protects against losing possession while attacking. **Type:** coaching/tactical analysis plus explicit inference from competing outcomes. No weights, fixed actions, one-man marking system or movement targets inferred.

**Engineering question, not a gap:** Does existing threat/cover/possession valuation already represent these competing interests for an individual centre-back? Audit later; preserve the prior rejected defensive-cover and personal-price trials.

### Section 2 — Understanding the game (2.1–2.7; researched)

| Item | Judgement required | Source, evidence type and limits |
|---|---|---|
| **2.1 Own possession** | Provide a passing option, weigh progressive carry/pass/recycle against exposure on loss; recognise available cover behind an advancing teammate. | [FIFA Skinner](https://www.fifatrainingcentre.com/en/practice/elite-sessions/in-possession/building_from_the_back_skinner.php) and [FIFA rest defence](https://www.fifatrainingcentre.com/en/game/tournaments/olympic-football-tournament/moft/rest-defence.php). Coaching plus selected tournament footage, not quantified optimum. |
| **2.2 Opposition possession** | Judge current carrier, probable receiver, penetrating runner, goal danger, the value of pressure/cover, and whether another defender handles the primary threat. | [FIFA Lehmann](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php), [FIFA centre-back clips](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php). Coaching and observational examples; no automatic press/retreat rule. |
| **2.3 Immediately winning possession** | Recognise a potential counterattack, but distinguish secure possession and genuine progression from a risky ball under renewed pressure. | [FIFA Skinner](https://www.fifatrainingcentre.com/en/practice/elite-sessions/in-possession/building_from_the_back_skinner.php), [FIFA rest defence](https://www.fifatrainingcentre.com/en/game/tournaments/olympic-football-tournament/moft/rest-defence.php). Tactical guidance; counterattacking opportunity depends on opponents and actual control. |
| **2.4 Immediately losing possession** | Revalue immediate intervention against recovering cover and preventing penetration; consider rest-defence teammates and exposed runners. | [FIFA rest defence](https://www.fifatrainingcentre.com/en/game/tournaments/olympic-football-tournament/moft/rest-defence.php), [FIFA Johnson](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/johnson-defending-principles.php). Coaching; cannot prescribe every player's reaction. |
| **2.5 Pitch location** | Context changes cost of error: near-goal chances, central access, width, space behind and progression potential matter more than arbitrary zones. | [FIFA Lehmann](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php), [FIFA U-20 examples](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php). Inference from tactical contexts, not measured coordinate thresholds. |
| **2.6 Pressure, space, time** | An unpressured passer can exploit a runner; pressing and available cover alter whether defending high is safe. Consider ball flight and future reach, not simply static distance. | [FIFA back-four coaching](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php), [FIFA U-20 clips](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php). Tactical examples; temporal danger must be established by engine controls, not assigned constants. |
| **2.7 Formation and manager instruction** | Changes of line height, press and two/three-centre-back structure affect neighbours, acceptable risk and available cover; instructions inform priorities but do not eliminate immediate context. | [FIFA rest-defence structure](https://www.fifatrainingcentre.com/en/game/tournaments/olympic-football-tournament/moft/rest-defence.php), [FIFA Lehmann](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php). System-specific coaching, not a universal formation rule. |

**Supporting measured context:** [FIFA Qatar 2022 physical analysis](https://www.fifatrainingcentre.com/en/fwc2022/physical-analysis/how-do-various-positions-cover-distances.php) reports that centre-backs and defensive midfielders recorded approximately 70–85% of their high-intensity/sprint distances **without possession**. This describes match movement demand, not a brain target, and cannot distinguish a good decision from a bad one.

**Existing engine leads only:** See [team shape](history/testing/TEAM_SHAPE.md), [transition/recovery](history/testing/TRANSITIONS_AND_RECOVERY.md) and [runner handovers](history/testing/RUNNER_COVER_AND_COMBINATIONS.md). Prior runner/line gaps may reflect perception, judgement, roles, attackers or execution; no centre-back-specific defect shown.

### Section 3 — Perception and anticipation (3.1–3.5; researched)

**3.1 Actively sought information.** Ball and carrier, nearby and blind-side attackers, paths to goal, probable pass targets and runs, supporting defenders, goalkeeper's space, orientation and available cover. Scanning has an opportunity cost when a duel or interception is imminent. [FIFA U-20 centre-backs](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php) discusses avoiding blind-side danger; [FIFA Lehmann](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php) emphasises orientation to see attackers. **Type:** elite coaching/match examples; not a mandated search sequence.

**3.2 Which players matter.** Weight opponents by credible future danger and teammates by ability to cover or receive, not by nearest distance alone. The goalkeeper/partner/full-back/defensive midfielder can change what this centre-back personally needs to handle. [FIFA U-20](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php) presents a Senegal defender advancing while colleagues narrow into the space he vacated and England players handling switching forwards. **Type:** selected match observation; positions and responsibilities are context-dependent.

**3.3 Forecasting.** Consider credible through balls, receivers, striker drops and turns, blind-side runs, dribbles, teammate engagements and second-order spaces. Predict with uncertainty rather than assume a pass happens. [FIFA U-20](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php) provides engagement examples; [FIFA back-four session](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php) describes how teams seek or deny spaces. **Type:** coaching/qualitative; no quantitative pass prediction target.

**3.4 Unavailable/uncertain information.** Distinguish currently observed players and ball movement, stale remembered locations, predicted paths, and unknown hidden intent. Opponent intention is not directly observable. The existing [research index](RESEARCH_INDEX.md#find-the-existing-research-and-executable-checks) identifies player memory, perception and anticipation as shared foundations. [Pokolm et al. 2022](https://pubmed.ncbi.nlm.nih.gov/35468590/) analysed 17 selected UEFA youth matches and 239 players; scanning related to passing success, body orientation and pressure. **Type:** peer-reviewed video observational study, predominantly an in-possession association, not centre-back out-of-possession causal evidence.

**3.5 Revision cues.** Re-evaluate on an observed change of carrier pressure, ball trajectory, receiver availability, runner direction, teammate cover/engagement or opponent position. Do not force constant reactivity when a decision remains justified. [FIFA U-20](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php) includes strikers exchanging positions and defenders adjusting. **Type:** qualitative selected footage; exact reconsideration cost/delay remains an engineering audit question.

**Defender scanning measurement and limits:** [2026 visual exploratory activity study](https://www.tandfonline.com/doi/full/10.1080/24748668.2026.2680761) reports 16 English academy defenders (one match each), scanning rates: pre-set-piece **0.32/s** (95% CI 0.29–0.35), prolonged defending **0.24/s** (0.20–0.28), preceding positive defensive action **0.17/s** (0.14–0.21). **Type:** observed phase associations, youth-defender sample, not professional centre-backs specifically; *not* evidence that low scanning causes successful tackles or that the engine should replicate rates. Set pieces remain outside this foundation.

**Architecture questions deferred to section 7:** Trace what a defender genuinely perceives and remembers, which opponents are valued, future-holder and runner prediction, credibility of teammate cover, time-to-ball, reaction/reconsideration, and uncertainty. The existing perception/forecast/coverage/possession stack may already support all five requirements; do not create centre-back-only vision, new danger scores or perfect sight. No runtime test was performed.

### Section 4 — Decision-making (4.1–4.5; researched)

- **4.1 Available decisions:** pressure, delay, tackle, intercept, block, track, cover, adjust depth; in possession pass, carry, recycle, clear, support and retain transition protection. [FIFA defending principles](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/johnson-defending-principles.php) and [building from the back](https://www.fifatrainingcentre.com/en/practice/elite-sessions/in-possession/building_from_the_back_skinner.php). Coaching guidance; audit existing action options rather than introduce role-specific actions.
- **4.2 Value and danger:** assess probability of successful intervention, danger prevented, space exposed, opponent alternatives and credible teammate protection. [FIFA U-20 centre-backs](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php). Selected examples, not fixed risk weights. Existing coverage and positional-price evidence must be preserved.
- **4.3 Leaving position:** advancing can deny a receiver a turn or dangerous pass even without winning possession; compare that benefit against exposed runners and recovery ability. FIFA's U-20 examples show teammates narrowing behind an advancing defender. The Fluminense–Dortmund 2025 Club World Cup example discussed in research illustrates a similar striker-drop/runner problem; exact original article link not recovered here, so treat that example as a lead, not independent validation. No mandatory stepping-out behaviour.
- **4.4 Commitment and revision:** poor touch, constrained receiver orientation and predictable pass may improve intervention prospects; changing runner, cover or ball trajectory can invalidate an earlier choice. [FIFA back-four coaching](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php). Qualitative guidance; balance premature intervention against missed opportunity. No arbitrary commitment timers.
- **4.5 Capabilities:** acceleration, speed, agility, strength/balance, tackle execution, control and passing affect feasible outcomes; anticipation and concentration affect available information. [UEFA changing central defender](https://www.uefa.com/uefachampionsleague/news/025a-0ea6ac084b48-b8f76e031844-1000--the-changing-face-of-the-central-defender/) and [attribute calibration](ATTRIBUTE_CALIBRATION.md). Coaching and engineering inference; no direct rating mapping. Use existing reach, execution and uncertainty; physical execution dependencies remain separate.

### Section 5 — Relationships and coordination (5.1–5.4; researched)

- **5.1 Neighbours:** goalkeeper protection and interception, partner centre-back engagement/cover, full-back wide responsibility, defensive midfielder screening, advanced teammates' pressure and passing availability. [FIFA back-four session](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php). Role context, not a central controller.
- **5.2 Support:** protect space a teammate cannot defend, screen routes, offer a passing outlet and preserve protection on loss. [FIFA small-group defensive coordination](https://www.fifatrainingcentre.com/en/practice/talent-coach-programme/zonal-defending/developing-defensive-coordination-in-small-groups.php), [rest defence](https://www.fifatrainingcentre.com/en/game/tournaments/olympic-football-tournament/moft/rest-defence.php). Coaching guidance; proximity alone is not support.
- **5.3 Shared responsibilities:** [FIFA strong centre-back partnerships](https://www.fifatrainingcentre.com/en/game/tournaments/fu17wc/2023/post-tournament-analysis/strong-centre-back-partnerships.php) discusses Germany's Jeltsch/Odogu partnership and coordination with full-backs. Responsibilities may transfer as threats and coverage change. Selected youth tournament examples, not proof of universal marking rules. Preserve [runner handover evidence](history/testing/RUNNER_COVER_AND_COMBINATIONS.md).
- **5.4 Teammate movement:** partner stepping out, full-back advancing, midfielder screening a runner, goalkeeper advancing or teammate losing a duel changes expected protection; pressure on passer changes pass feasibility. [FIFA U-20 centre-backs](https://www.fifatrainingcentre.com/en/game/tournaments/2023-u20-fwc/centre-backs-defending-on-front-foot.php). Inference from match examples; audit marginal contribution to protection and uncertainty, not automatic coordinated movement.

**Measured supporting evidence:** [Fernandes et al.](https://doi.org/10.3389/fpsyg.2021.798201) observational analysis of defensive interaction in 32 World Cup matches; [Freitas et al.](https://doi.org/10.1177/17479541251353215) 94 Portuguese top-flight matches, five-second loss episodes without recovery, interpersonal alignment associated with opposition progression. The latter omits orientation, speed and tactical systems; neither establishes an optimal defensive distance or causal handover rule. [Research index](RESEARCH_INDEX.md) records existing source and applicability limits. Do not revive rejected #141 timing proposals without new causal evidence.

### Section 6 — Research and evidence (6.1–6.6; researched)

| Item | Evidence and disposition |
|---|---|
| **6.1 Professional accounts** | Published coaching/player perspectives in FIFA back-four, build-up and U-20 technical analysis linked above, plus UEFA central defender article. They support adaptability, awareness, intervention timing and possession contribution; expert guidance is not experimental proof. |
| **6.2 Governing bodies** | FIFA and UEFA sources throughout sections 1–5 cover central protection, build-up, transitions, individual intervention and shared cover. No drill instructions copied into runtime. |
| **6.3 Science** | Fernandes, Freitas and the scanning studies in section 3 provide observational evidence. [Roca et al., perceptual-cognitive skills](https://doi.org/10.1037/a0031026) and North, Hope & Williams (2016), *The relative importance of different perceptual-cognitive skills during anticipation*, are relevant expertise research leads. Video/lab tasks do not establish live centre-back decision thresholds. Some research was reviewed via abstracts/excerpts, not full papers. |
| **6.4 Match evidence** | FIFA U-17 partnership and U-20 front-foot articles document selected Germany, England and Senegal examples of cover, switching responsibilities and early engagement. These are published technical observations, not independently recoded footage or fresh tracking measurements. Reuse existing [team shape](history/testing/TEAM_SHAPE.md) and [runner evidence](history/testing/RUNNER_COVER_AND_COMBINATIONS.md); reserved datasets remain locked. |
| **6.5 Evidence classification** | Measured associations: scanning and defensive interactions in stated samples. Coaching/observation: when cover and intervention may be valuable. Inference: candidate individual judgement requirements. Unknown: universal optimal spacing, exact weights, actual missing centre-back intelligence and quantitative match benefit. No new acceptance targets. |
| **6.6 Skill differences** | Expertise studies suggest skilled players anticipate better and select information according to context, including body cues near the ball and collective patterns further away. The conversation reported North et al. 12 skilled/12 less-skilled and 58.3% vs 36.1% final-pass prediction accuracy; original table and exact source link not independently recovered at this checkpoint, so numbers remain provisional, not calibration targets. Skilled/less-skilled experimental groups are not necessarily elite/ordinary professional centre-backs. Audit existing anticipation, concentration and uncertainty attributes before considering changes. |

**Research conclusion:** All 32 research questions covered within foundational scope. Evidence supports context-dependent judgement, not prescribed movements. Section 7 must establish whether existing perception, forecasts, risk, coverage, possession and positional cost already satisfy these requirements. No demonstrated new intelligence gap, runtime experiment or quantitative match improvement. Unrecovered source details remain provisional; verify original sources before using them as acceptance evidence.

## Section 7 — Architectural audit

Next: trace actual implementation and existing evidence. No independently demonstrated centre-back-specific intelligence gap claimed at setup. Link the actual implementation, callers, previous experiments and existing tests when assessed.

## Section 8 — Implementation and validation

Locked until research and architectural audit are completed and the bounded engineering handoff is approved. Dot must not independently start runtime investigations.

## Checkpoint log

- 31 December 2026 — Verified merged goalkeeper base, read positional standard and relevant prior evidence, created ordered research record. 0/46 assessed. Next: section 1. Documentation only; reserved datasets untouched.

- 31 December 2026 — Sections 1–3 recorded against verified FIFA material and published scanning studies. 17/46 researched, not runtime-complete. Source types/limits and audit questions preserved; next section 4. No runtime, protected data or handoff.

- 31 December 2026 — Sections 4–6 research checkpoint; 32/46 researched. Source limitations and provisional leads retained; next section 7. No runtime changes, protected data access or engineering handoff.
