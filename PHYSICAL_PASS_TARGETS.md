# Physical passing and reception targets — 7e.4e

These are validation targets, never predetermined outcome probabilities. Physical contact, movement, skill and tactical decisions must produce the results. The bounded validation mode remains separate from full matches.

## Real-world reference data

| Measurement | Observed reference | Context |
|---|---:|---|
| Short pass completion | 86% | 5–15 yd (4.6–13.7 m), all pass heights |
| Medium pass completion | 85% | 15–30 yd (13.7–27.4 m), all pass heights |
| Long pass completion | 59% | >30 yd (>27.4 m), all pass heights |
| All pressured passes | 82.9% | Senior World Cup, SkillCorner |
| Difficult passes under high pressure | 51.1% | Senior World Cup, SkillCorner; xPass <65% |
| Player speed at reception | 10.3 ± 0.9 km/h (2.86 ± 0.25 m/s) | 30 Ligue 1 matches, 28 players; study of ball runs |
| Distance to opponent at reception | 4.0 ± 1.2 m | Same Ligue 1 study |
| Individual possession duration and touches | ~1 s, ~2 touches | Same Ligue 1 study; not pass flight time or first-contact duration |
| Short-pass drill ball speed | 42–48 km/h (11.7–13.3 m/s) | Recreational vs professional adult players, 4.2–7.9 m; drill data, not universal match launch speed |

References:
- Cordón-Carmona et al. (2023), five European leagues, 2017/18–2020/21, [The Influence of Pass Length and Height](https://www.opensportssciencesjournal.com/VOLUME/16/ELOCATOR/e1875399X263057/FULLTEXT/), Table 2.
- SkillCorner / SCOUTED (2024), [Making the Leap, Part 1](https://skillcorner.com/it/articles/making-the-leap-1). Difficult-pass definition is provider-specific, not a simulation rule.
- Carling (2010), [Analysis of physical activity profiles when running with the ball](https://doi.org/10.1080/02640410903473851).
- [Effects of age on soccer-specific cognitive-motor performance](https://pmc.ncbi.nlm.nih.gov/articles/PMC5617197/), short-pass testing discussion; cites recreational/professional comparison.
- FIFA [Pass pressure definitions](https://www.fifatrainingcentre.com/en/resources-tools/football-language/in-possession/distributing-the-ball/pass/pass-pressure/index.php): no, indirect, direct. Label passer and receiver pressure independently; distance alone is not pressure.
- Hudl StatsBomb [xPass 360](https://blogarchive.statsbomb.com/articles/soccer/xpass-360-upgrading-expected-pass-models/): opponent and teammate positions matter to difficulty.

## Proposed engineering acceptance targets

| Scenario | Target range |
|---|---:|
| Accurate, reachable, uncontested stationary ground delivery | 95–100% controlled |
| Accurate, reachable, uncontested moving ground delivery | 90–98% controlled |
| Representative short/medium pass completion | 80–90% |
| Representative passes under pressure | 75–85% |
| Difficult passes under high pressure | 45–60% |
| Impossible physical contact, mid-play teleport or clock/ownership discontinuity | 0 |

Reception ranges are provisional engineering goals, not published first-touch rates. Match ranges require a representative pass mix, and difficult pressure categories cannot be compared numerically until mapped to the provider definition. Do not optimize the aggregate by avoiding risky passes or relabeling recoveries as completions.

## Validation

- Measure launch/arrival speed and pass length; compare like-for-like drill speeds, and don't force every strike to a single speed.
- Separate accurate delivery, first deliberate contact, immediate control, later recovery, opponent touch, turnover and boundary exit. Measure time from launch to first contact and contact to control separately.
- Test stationary and moving receivers (1–7 m/s, toward, across and away from delivery), quality, delivery pace, 5/10/20/30 m, defender in lane vs approaching receiver, and chance to choose a safer outlet.
- For representative calibration, target at least 1,000 physical attempts over diverse fixtures/seeds and stratify by length/direction/pressure. Record sample counts and uncertainty. Small smoke sweeps are diagnostics, not a calibrated match benchmark.
- Existing legacy outcomes must remain unchanged while opt-in physical validation is developed; keep full match authority disabled pending validation.

## Ground delivery pace — A1 (2026-12-20)

Available empirical anchors (do not treat different drills as one distance-speed curve):

| Evidence | Distance | Ball speed | Caveat |
|---|---:|---:|---|
| Adult recreational/pro short passing (reported in 2017 study) | 4.2–7.9 m | 42/48 km/h (11.7/13.3 m/s) | Test task, not a distribution of match arrivals |
| Football boot padding study (2018) | 14 m | 20.6 ± 1.3 / 20.5 ± 1.3 m/s initial | 64 ground passes per boot type; preselected match-pace drill, faster than a routine cushioned delivery |
| Reception technique study (2021) | Isolated machine-fed ground ball | 19 ± 0.5 km/h (5.28 ± 0.14 m/s) | Standardized test, not match arrival distribution |
| SIAM modelling report, Mjällby AIF tracking | Selected passes ≥0.8 s | 16.2 m/s estimated initial mean | Student modelling report, selected smooth traces; no distance-stratified ground-only distribution |

References:
- https://pmc.ncbi.nlm.nih.gov/articles/PMC5617197/
- https://doi.org/10.1007/s12283-018-0284-z
- https://www.researchgate.net/publication/351644613_A_Novel_Approach_for_Comparison_of_Reception_Performance_in_a_Technique_Test_and_Small-Sided_Games
- https://www.siam.org/media/3xfb1w2c/s166633r.pdf
- https://www.fifatrainingcentre.com/en/resources-tools/football-language/in-possession/distributing-the-ball/pass/pass-pressure/index.php
- https://www.fifatrainingcentre.com/en/resources-tools/football-language/in-possession/receiving-the-ball/receiving-pressure/index.php

Routine ground pace now targets 5 + .06 * distance m/s at the intended target; the existing slide/roll inverse determines the required launch speed. This is a **provisional engineering choice**, informed by the controlled reception drill, not a fitted match pace curve. Firm/driven passes and other delivery types still need separate intent and validation. The 14 m firm drill is not reproduced by the routine setting. The intended target arrival is not necessarily the actual first-contact speed; interception, error and movement can alter it. Continue to record both.

FIFA passer pressure is judged when a pass is played, receiver pressure at first touch. Direct pressure involves an active contest; indirect pressure involves restricting the available directions. A nearest-opponent distance is only a proxy, distinct from those labels. SkillCorner difficult-pass completion also requires its xPass difficulty model (not just a lane defender). Do not claim the distance bands or lane drills reproduce SkillCorner categories.

## Direct geometric pressure baseline — Hudl StatsBomb 360

Data source: **StatsBomb**, [Open Data](https://github.com/hudl/open-data), [official media assets](https://statsbomb.com/media-pack/). Derived research counts from Euro 2020 matches 3788758 (Ukraine–North Macedonia), 3788773 (Portugal–France), and 3788765 (Switzerland–Turkey). Exact event/360 blob SHA, coverage and exclusions are in STATS_BOMB_360_PASS_SOURCE.json. Reproduce against those blobs with `python benchmark_statsbomb_360.py /path/to/open-data`; per-event derived rows live in STATS_BOMB_360_PASS_BASELINE.csv.

Filter: ground passes without a special pass type, recorded length .486–30 m, converted from 120 × 80 normalized coordinates to 105 × 68 m. Match events to 360 frames by UUID. Only keep launches with a fully visible 4 m circle; measure nearest visible opposing outfield player from the launch event and count success when pass outcome is absent. 2,207 eligible attempts, 523 excluded for missing frame or incomplete visibility, 1,684 retained. The >4 m group cannot distinguish unobserved farther opponents; all within-4 m comparisons are conservative for visibility. Distances are normalized pitch metres, not each pitch's exact dimensions; recorded endpoints differ from the engine's intended destinations (especially failed passes). The sample may favour successful passes and is not a representative World Cup mix.

| Real sample | Completed / attempts | Rate |
|---|---:|---:|
| All selected ground passes | 1602/1684 | 95.1% |
| Nearest opponent <=4 m | 799/866 | 92.3% |
| Nearest opponent <=2 m | 279/315 | 88.6% |
| Opponent 2–4 m | 520/551 | 94.4% |
| Opponent >4 m | 803/818 | 98.2% |
| Tagged under_pressure by StatsBomb | 214/238 | 89.9% |
| 20–30 m and opponent <=2 m | 36/38 | 94.7% |
| 5–20 m and opponent <=4 m | 665/703 | 94.6% |
| 20–30 m and opponent <=4 m | 110/115 | 95.7% |

Mean recorded pass length 13.84 m. This is a genuine common **proximity proxy**, not FIFA direct pressure or SkillCorner xPass difficulty. In particular, long passes while a defender is near the passer can be easy if the recipient is open. Do not equate the 20–30 m / <=2 m subset with the senior World Cup 51.1% difficult-pressure category. The latter needs a comparable calibrated xPass model or provider data. Continue to publish both the raw counts and these limitations; no hardcoded percentages.

## A2 — collective shape, selection and pressure benchmarks (2026-12-20)

These are separate measured contexts, not success probabilities or hard limits on live player positions.

| Metric | Reference value | Context/source |
|---|---:|---|
| Team length / width | 31–46 / 35–48 m | 13 professional tracking studies, [Rico-González et al. (2022)](https://doi.org/10.5114/biolsport.2021.102921) |
| Stretch index / mean team area | 7–16 m / ~900 m² | Same review; definitions differ; area per player 79 ± 15 to 94 ± 16 m² refers to the combined 20 outfield players, not one team's hull |
| Defending goalkeeper to nearest teammate | 9 ± 6 to 30 ± 7 m | Same review; possession and pitch location matter |
| Defensive-to-midfield / midfield-to-attack line separation | 10.22 ± 3.76 / 13.30 ± 4.22 m | Successful defending phases, 153 Bundesliga matches, [Forcher et al. (2024), Table 2](https://doi.org/10.1177/17479541231172695); unsuccessful phases similar |
| Local defensive compactness | Small effect (d approximately −0.08 to −0.16) | Same study, closest five defenders, not whole-team compactness as a success predictor |
| Passes/team, mean length, completion | 471.5 ± 151.5; 20.5 ± 1.4 m; 81.3 ± 6.0% | 128 men's World Cup 2022 team observations, [Miyazawa et al. (2026), Tables 1–2](https://doi.org/10.2478/pjst-2026-0008); all heights, open play, first restart action excluded |
| Pass mix (under 10 / 10–under 30 / 30+ m) | 19.4 / 62.9 / 17.7% | Same WC study, Fig. 1 |
| Completion by those length bins | 75.5 ± 7.3 / 88.0 ± 4.9 / 64.0 ± 9.7% | Same WC study, Table 2; all heights, team-average not event-weighted |
| Nearest defender versus completion | OR 1.35 per 2.9 m (95% CrI 1.21–1.50) | [Women’s Euro 2025 final-third entries](https://pmc.ncbi.nlm.nih.gov/articles/PMC13753172/), 2,114 entries, 1,261 complete; context-specific, not causality |
| PPDA (home / away IQR) | 9.79–15.24 / 10.51–17.46 | EPL 2017/18, [Passes allowed per defensive action (2026)](https://doi.org/10.3389/fspor.2026.1972815); defensive actions and zone follow provider definitions |
| Opponent distance at kickoff | ≥9.15 m | [IFAB Law 8, 2026/27](https://downloads.theifab.com/downloads/laws-of-the-game-202627-double-pages?l=en#page=49), mandatory rule, not statistical reference |

No verified universal adult nearest-teammate mean, general closing-speed distribution, or pressure count is available. The cited PLOS study (https://doi.org/10.1371/journal.pone.0270052) manipulated player numbers in training games; its superiority-condition proximity values are not general professional match targets. The earlier 13.84 m ground-pass mean is valid only for our filtered Euro 2020 StatsBomb subset above, not an all-height benchmark. No calibrated relation between technique and reception absorption is inferred. Pass velocity definitions differ in published match data; retain the separate ground-kinematics audit. PPDA and pressure volume require continuous match events, not four-pass kickoff samples.

Use the raw benchmark below to compare geometry by possession state and pass stage. Do not force a player to remain in the reference ranges: tactical transitions, overlaps and wide attacks legitimately vary.

### A3 interpretation — moving-receiver build-up

The 81.3% men's World Cup reference is an all-height, open-play team average. For routine ground build-up, retain the separate filtered StatsBomb Euro 2020 baseline (95.1%, 1,602/1,684, with the above coverage/recorded-length caveats). In the repeated kickoff-chain experiment 64/70 committed attempts completed after improving prediction and selection, but only two of these attempts had a defender within 4 m of the passer; both failed. This is not proof of general pressured completion or representative 11v11 performance. Keep all failures and the two lost scheduled slots visible. See PHYSICS_AUTHORITY_AUDIT.md A3, including the rejected lead-only, release-only and soft risk weighting experiments. Do not increase/reduce physics performance to force an aggregate percentage.
