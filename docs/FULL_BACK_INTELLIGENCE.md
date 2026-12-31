# Full-back intelligence — Step 7 foundational position (4.3)

Research checkpoint, 31 December 2026. Sections 1–6 drafted (32/46); Section 7 partial audit (3 additional items recorded, 35/46 total); no runtime approval. Programme the brain, not the behaviour. Ordinary full-back only; specialist inverted full-backs and wing-backs excluded. Follow [positional standard](POSITIONAL_INTELLIGENCE_STANDARD.md). Previous centre-back #154 accepted; fixed CPU gate 110% against 4859ec6.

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
- [ ] 7.1 Maps and roadmap
- [ ] 7.2 Implementation, PRs, experiments and tests
- [x] 7.3 Reuse: belongs, Places, Way, imagine, Moment::worth, future-holder prediction, existing covariance and keeper recovery.
- [ ] 7.4 Genuine recurring gaps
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

Next: finish 7.1–7.2 audit and confirm 7.4 through bounded investigation after approved handoff. No runtime approval.

## Sections 4–6 evidence record
- [FIFA wide areas](https://www.fifatrainingcentre.com/en/game/game-insights/using-wide-areas.php); [UEFA Bodo/Glimt vs Tottenham](https://www.uefa.com/uefachampionsleague/news/029e-1edad93db147-4fb49a772fee-1000--in-the-zone-how-bodo-glimt-gave-tottenham-a-scare/); [FIFA full-back positioning](https://www.fifatrainingcentre.com/en/game/tournaments/fcwc/2025/team-analyses/emerging-positioning-of-the-inverted-full-back.php). Specialist examples inform ordinary responsibilities only.
- Baptista et al. 2018: 23 matches, 18 players, five full-backs; modal high-intensity bout 6–10m versus 1–5m for other groups, more >90-degree turns than centre-backs. One club; not a target.
- Jordet et al. 2020: 27 players, 21 matches, 9,574 possessions; scanning varies by context, mainly before reception. Roca et al. 2013: skilled players adapt anticipation and information gathering in video tasks; not full-back-specific calibration. 2023 tactical running study: 244 EPL players, overlapping/underlapping and covering demands. Exact original links for these studies and Liverpool match examples still need recording; earlier individual examples remain provisional. No independent match-performance validation.

## Section 7 partial source audit
Reviewed Mainn think.cpp, worth.cpp, brain map, TEAM_SHAPE, RUNNER_COVER_AND_COMBINATIONS and POSITIONAL_PRICE. Full body/roadmap, current regression and PR audit remains outstanding (7.1–7.2 open). No fresh simulations.
- think.cpp: moment forecasts perceived players, including bounded keeper recovery (#154); belongs supplies ball-relative manager shape; Places separates personal reference and collective occupancy costs; Way uses felt legs; imagine moves observer and partially follows with nearby marker, recomputing team worth. without_it compares prior/drift/place and 5/15m rings, pressure/screen/duel, effort, recovery and position; #140 blends plausible successor. worth.cpp Moment::move updates routes, cover and offside; worth rewards distinct opportunities and discounts loss. Space creation already represented.
- A (priority): investigate situational positional reference/duty. Historical #130 settled width 43.9m vs 54.3m Bundesliga; 24 far-side clips show inward drift. #139 staged diagonal gain .0133–.0145 vs price .0225–.0260. Proposal 3 skipped: removing/reweighting personal price does not isolate wrong situational duty; team relief already exists. Do not revive without new causal evidence.
- B (conditional): investigate whether existing .9/1.6s horizons and #140 future-holder influence adequately value developing attacking opportunities; no horizon extension without evidence.
- C: verify wide defensive judgement with isolated winger versus overlap, cover available/unavailable, central versus far-side danger. Existing shared mechanisms may suffice. #141 cover timing variants rejected; do not repeat.
- 7.4 remains open: recurring width difference is established historically, but specific missing intelligence not isolated. Inspect perception, option availability, raw gain, price, effort, uncertainty and selected action separately. No runtime changes or handoff authorised. Fixed cumulative 110% CPU gate against 4859ec6; protected datasets locked.
