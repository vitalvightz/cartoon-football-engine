# Full-back intelligence — Step 7 foundational position (4.3)

Research and controlled evidence checkpoint, 31 December 2026. **38/46 assessed**; Sections 1–7 assessed, A and C investigated, B conditional not triggered. No runtime change recommended; independent review pending. Programme the brain, not the behaviour. Ordinary full-back only; specialist inverted full-backs and wing-backs excluded. Follow [positional standard](POSITIONAL_INTELLIGENCE_STANDARD.md). Previous centre-back #154 accepted; fixed CPU gate 110% against 4859ec6.

## 1. Understanding the position
- [x] 1.1 Purpose: protect wide routes and support progression and width.
- [x] 1.2 Objectives: prevent penetration, dangerous deliveries and runs; create passing options, space and overloads.
- [x] 1.3 Responsibilities: understand centre-back cover, keeper protection, winger and midfield support, opposite-side balance and opposition threats.
- [x] 1.4 Priorities: immediate wide threat versus central danger; far-side protection while monitoring distant attackers.
- [x] 1.5 Trade-offs: advancing exposes space behind; pressing risks being beaten; staying deep sacrifices support; narrowing exposes width; tracking one runner may expose another; crossing risks possession.

## 2. Understanding the game
- [x] 2.1 Own possession: choose between advancing, width, support and rest defence; value timing of arrival rather than space alone.
- [x] 2.2 Opposition possession: restrict dangerous wide routes, account for support, balance central and far-side threats.
- [x] 2.3 Winning possession: assess counterattack, carry, pass or secure possession; recognise newly available space.
- [x] 2.4 Losing possession: compare pressure with recovery and exposed space; no automatic retreat.
- [x] 2.5 Pitch location: defensive third protection/progression; middle third support/penetration; attacking third chance creation/rest defence; far side balance/switch availability. Context, not fixed zones.
- [x] 2.6 Pressure, space and time: overlap value depends on delivery, interception risk and future availability.
- [x] 2.7 Formations and instructions: line height, pressing, width and risk priorities change option values, not forced actions.

## 3. Perception and anticipation
- [x] 3.1 Active attention: ball carrier, nearby opponents, cover and runners behind; information need rather than fixed scanning rate.
- [x] 3.2 Relevant players: opposing winger and overlapping runner, own centre-back, winger, midfielder and keeper; identify actual support rather than assume role-specific cover.
- [x] 3.3 Anticipation: crosses, switches, through balls, overlaps, turnovers and space opened by teammate movement.
- [x] 3.4 Uncertainty: stale observations reduce confidence; pressure may restrict scanning; uncertainty model is engineering inference, not a measured football formula.
- [x] 3.5 Revision: reconsider pressing/covering when new runner, support or ball information changes risk.

### Evidence status
Sections 1–3 are research drafts, not validated engine capabilities. Earlier discussion referenced FIFA Training Centre coaching and match examples (overlap timing, far-side protection, Marcos Acuña, Luka Posavec), UEFA wide-duel support and recovery analysis, and Jordet et al. (2020), *Scanning, Contextual Factors, and Association With Performance in English Premier League Footballers* (27 players, 21 matches, 9,574 possessions). Source links and exact claims require independent verification in Section 6; do not use unverified figures as calibration targets. Coaching guidance and examples are qualitative, not causal or quantitative match validation.

### Candidate shared mechanisms (not confirmed gaps)
Attention, memory, covariance, movement forecasting, event-driven revision, width, future-holder prediction, cover, positional costs, transition intelligence, pressure/delay, team shape and #154 keeper recovery. Audit actual code, maps, tests and prior rejected experiments before proposing any changes.

## 4. Decision-making
- [x] 4.1 Available decisions: Pass, carry, cross, retain, switch, press, delay, tackle, intercept, track, cover, offer width or deeper support.
- [x] 4.2 Attraction and danger: Compare attacking gain with turnover exposure, available cover, pressure and arrival timing.
- [x] 4.3 Leaving position: Runs may open routes for others even without receiving; compare team gain with vacated responsibility.
- [x] 4.4 Commitment and revision: Delay against secure control; reconsider as touches, runners and cover change; commit when winning is credible.
- [x] 4.5 Physical and technical capabilities: Pace, acceleration, agility, fatigue, passing, crossing and tackling affect feasible options, not prescribed actions.

## 5. Relationships and coordination
- [x] 5.1 Neighbouring positions: Understand actual keeper, centre-back, midfield, winger and opposite-side support.
- [x] 5.2 Support: Complement width, forward movement and deeper support; avoid duplicating occupied responsibilities.
- [x] 5.3 Cover and shared responsibility: Recognise available cover regardless of nominal position; delay can buy recovery time.
- [x] 5.4 Effects of others' movement: Winger movement changes available routes; advancing teammates change balance; keeper displacement changes protection.

## 6. Research and evidence
- [x] 6.1 Professional accounts: Solskjaer UEFA technical analysis of Bodo/Glimt: complementary width, runs and support.
- [x] 6.2 Governing bodies: FIFA wide-play guidance and UEFA match analysis support conditional timing and cover.
- [x] 6.3 Scientific studies: Baptista et al. (2018), Jordet et al. (2020), Roca et al. (2013), tactical-running study (2023); see evidence below.
- [x] 6.4 Match footage/tracking (reserved data locked): Published UEFA match analyses only; no independent footage coding or protected data access.
- [x] 6.5 Evidence classification: Measured running/scanning versus coaching guidance, match observations and engineering inference; no calibrated risk weights.
- [x] 6.6 Skill differences: Shared architecture; attributes affect anticipation and judgement. Full-back-specific elite differences not quantified.

## 7. Architectural audit
- [x] 7.1 Maps and roadmap: brain map 4.3 and outstanding collective layers, body roadmap, Phase 1A and authority boundaries reviewed.
- [x] 7.2 Implementation, PRs, experiments and tests: actual shared source and relevant regressions reviewed against merged Mainn; see audit below.
- [x] 7.3 Reuse: belongs, Places, Way, imagine, Moment::worth, future-holder prediction, existing covariance and keeper recovery.
- [x] 7.4 Genuine recurring gaps — [controlled evidence](experiments/full-back/RESULTS.md): recurring inward drift traced to existing price versus weak gain; isolated incorrect belief not established; retain C, conditional B not triggered. Await adjudication.
- [x] 7.5 Physical dependencies: Aerial contact/cross reception after reliable aerial execution; shielding/duels after balance/contact; repeated recovery after validated fatigue and movement; specialist roles after foundations.
- [x] 7.6 No duplication/scripts: No dedicated overlap system, fixed width, arbitrary bonuses, duplicated cover or central controller.

## 8. Implementation and validation
- [ ] 8.1 Smallest justified change
- [ ] 8.2 Controlled judgement
- [ ] 8.3 Coordination
- [ ] 8.4 Real-football comparison
- [ ] 8.5 Visual observation
- [ ] 8.6 Regressions
- [ ] 8.7 Fixed CPU gate
- [ ] 8.8 Limitations, maps and roadmap

Next: independent review of the controlled findings below. All eight Section 8 items remain open; no approved runtime change, no PR or merge.

## Sections 4–6 evidence record
- [FIFA wide areas](https://www.fifatrainingcentre.com/en/game/game-insights/using-wide-areas.php); [UEFA Bodo/Glimt vs Tottenham](https://www.uefa.com/uefachampionsleague/news/029e-1edad93db147-4fb49a772fee-1000--in-the-zone-how-bodo-glimt-gave-tottenham-a-scare/); [FIFA full-back positioning](https://www.fifatrainingcentre.com/en/game/tournaments/fcwc/2025/team-analyses/emerging-positioning-of-the-inverted-full-back.php). Specialist examples inform ordinary responsibilities only.
- [Baptista et al. 2018](https://doi.org/10.1371/journal.pone.0198115): 23 matches, 18 players, five full-backs; modal high-intensity bout 6–10m versus 1–5m for other groups, more >90-degree turns than centre-backs. One club; not a target.
- [Jordet et al. 2020](https://doi.org/10.3389/fpsyg.2020.553813): 27 players, 21 matches, 9,574 possessions; scanning varies by context, mainly before reception. [Roca et al. 2013](https://doi.org/10.1123/jsep.35.2.144): skilled players adapt anticipation and information gathering in video tasks; not full-back-specific calibration. [Ju et al. 2023](https://doi.org/10.5114/biolsport.2023.116003): 244 EPL players; wide defenders recorded more high-intensity overlap/underlap distance than other positions; contextualised tracking and video, not a prescription for runs. [Kerkez's published account](https://www.liverpoolfc.com/news/milos-kerkez-marseille-ucl-aims-recent-form-and-learning-andy-robertson) describes runs to free the winger or striker; [FIFA Lehmann back-four session](https://www.fifatrainingcentre.com/en/practice/elite-sessions/out-of-possession/defending-with-a-back-four.php) emphasises central protection and compactness. Earlier individual match examples without verified links remain provisional and are not handoff evidence. No independent match-performance validation.

## Section 7 source audit
Reviewed Mainn think.cpp, worth.cpp, brain map, TEAM_SHAPE, RUNNER_COVER_AND_COMBINATIONS and POSITIONAL_PRICE. Cross-checked Mainn cf8035c: AGENTS, brain map, roadmap (body Phases 1–5, linked practice/engine differences, Phase 1A and authority audit), intelligence order, positional standard, testing standard, research index, benchmarks and existing handoff. Merged PRs #130, #139, #140, #141, #146, #150, #154 reviewed; no fresh simulations.
- think.cpp: moment forecasts perceived players, including bounded keeper recovery (#154); belongs supplies ball-relative manager shape; Places separates personal reference and collective occupancy costs; Way uses felt legs; imagine moves observer and partially follows with nearby marker, recomputing team worth. without_it compares prior/drift/place and 5/15m rings, pressure/screen/duel, effort, recovery and position; #140 blends plausible successor. worth.cpp Moment::move updates routes, cover and offside; worth rewards distinct opportunities and discounts loss. Space creation already represented.
- A (priority): investigate situational positional reference/duty. Historical #130 settled width 43.9m vs 54.3m Bundesliga; 24 far-side clips show inward drift. #139 staged diagonal gain .0133–.0145 vs price .0225–.0260. Proposal 3 skipped: removing/reweighting personal price does not isolate wrong situational duty; team relief already exists. Do not revive without new causal evidence.
- B (conditional): investigate whether existing .9/1.6s horizons and #140 future-holder influence adequately value developing attacking opportunities; no horizon extension without evidence.
- C: verify wide defensive judgement with isolated winger versus overlap, cover available/unavailable, central versus far-side danger. Existing shared mechanisms may suffice. #141 cover timing variants rejected; do not repeat.
- 7.4 remains open: recurring width difference is established historically, but specific missing intelligence not isolated. Inspect perception, option availability, raw gain, price, effort, uncertainty and selected action separately. No runtime changes authorised. Fixed cumulative 110% CPU gate against 4859ec6; protected datasets locked.

### Architecture and diagnostic handoff (historical pre-investigation specification)
- Verified actual `practice/mind/think.cpp` (blob 5c630bd), `worth.cpp` (a8f0536), sight, look/world callers, lab/replay diagnostics and targeted regression definitions. `GoesByTheBallWithoutIt` and `OffersHimself` protect ball-relative reference against unrelated teammate displacement; `CoversForAMate`, `LeavesHisPlaceWhenItCanBeSpared`, `DefendsInTwos`, `LooksAfterTheirMen` and `SeesThePointOfDefending` protect shared cover and delay; `ArrivesWithTheBall`, `SeesLikeAMan`, `DecisionVariability` protect anticipation, imperfect perception and choice stability. These do not individually prove full-back judgement. #154 preserves prior centre-back/keeper work; 103.4% last verified cumulative CPU, not freshly measured here.
- **A — situational responsibility (priority):** matched far-side build-up with viable versus blocked switch, winger wide versus inside, credible replacement cover versus exposed rest defence. Inspect current and predicted locations, reference, personal versus collective price, team gain, effort and raw/felt order. Test whether the existing player understands when wider support has genuine value and when staying narrow protects the team. Historical width discrepancy is evidence to investigate, not a target. In `Places`, the team slots are reconstructed from the observer's `mine` and formation offsets; stale-teammate priors also use the observer's place. Do not inadvertently shift the whole perceived formation when examining individual duty, or duplicate existing collective relief.
- **B — developing attack (conditional):** only if A or new controlled evidence exposes insufficient anticipation, test an overlap/underlap or decoy opportunity with credible versus closing lane and teammate availability. Check reachable options, existing future-holder influence and effect on others, including changed judgement without changed chosen movement. #139 already established a static decoy benefit; #140 already gives uncertain successor value. No repeat of those experiments or horizon extension by default.
- **C — wide defending:** small matched isolated winger/overlapping runner, with and without credible teammate cover, central danger versus far-side threat. Inspect pressure, danger, responsibility, available movement and revision when a run is perceived. Keep #141 rejected timing variants archived and preserve #154; do not build a handover controller. If shared intelligence suffices, retain it.
- Use normal imperfect sight, fixed matched starts and targeted investigations. Prestate expected judgement relationships, include negative and mirrored controls, inspect actual thoughts and later revision where relevant; use controlled perfect sight only to isolate a demonstrated perception question. Distinguish missing option, wrong belief, valuation and execution limits. Stop as soon as evidence discriminates. Document findings and checklist/roadmap on working branch, verify remote checkpoint, return for independent review before any runtime change. Keep protected data locked. No specialists, fixed wide positions, arbitrary tuning, duplicate prediction or physics changes.


## Bounded engineering evidence — 31 December 2026

Synced against Mainn `cf8035c`; 36 practice source/test blobs exact. [Full report and reproducible evidence](experiments/full-back/RESULTS.md): 176 natural starts, 16 tracked C revisions, six targeted German learning clips; 198/198 exact diagnostic parity, 403 valid observations, 13/13 targeted regressions. No runtime edits or new CPU measurement; accepted #154 gate 103.4% against fixed 110% of `4859ec6` remains.

- **A — assessed, unresolved attribution:** four of six selected historical clips reproduced inward drift. Existing reference/personal and collective cost beats very small tactical gain, not a movement execution fault. Direct outlet was weak or blocked in those four; controlled open/blocked lane, winger width and credible replacement cover change actual option values. In short-route controls with an already-wide full-back, all eight stay wide when winger inside, three of eight move inward when winger already wide. No isolated incorrect situational duty demonstrated. Preserve width discrepancy for later role/route evidence; do not remove/reweight price or revive Proposal 3.
- **B — conditional not triggered:** no recurring missing anticipation isolated; #139 marker/team space value and #140 uncertain future-holder remain. Longer combination timing remains partial, not a new validated capability.
- **C — retain:** overlap risk increases 2.5–3.3× when available, falls with cover, central threat changes pressure/coverage trade-off. Actual tracked revision responds to an advancing runner; with a partner already delaying the carrier, five of eight first choices change when another teammate covers the overlap. Existing shared judgement adequate within tested ground scope; no fixed handovers or restarted #141.

Recommendation: no runtime correction at this checkpoint. Retain existing mechanisms, record genuine unresolved width/role discrepancy and physical/tactical dependencies. Do not complete Section 8 or advance until independent review. Protected datasets locked, body and specialist roles paused.
