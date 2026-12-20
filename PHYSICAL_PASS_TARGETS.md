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
