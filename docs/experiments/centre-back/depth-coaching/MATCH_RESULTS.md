# Fresh ordinary match gate — bounded own-role recovery
Candidate source blob `2e1c31ce990c492ad557ec15308b7f82369cad1a`; frozen accepted base runtime as Mainn 41ba003 (same #159). [Coaching evidence](COACHING.md). 320/320 ×120s per version, seeds 8990001–8990320, 4-3-3 all75 ordinary imperfect sight, equal starts. Both complete. No reserved data, new physics, rating changes or tuning. First 15s excluded by the established analysis. Paired whole-seed bootstrap 2,000 draws; descriptive intervals, not proof of independence within matches.

| Measure | Base → experiment | Paired 95% difference interval |
|---|---:|---:|
| Near deepest gap mean | 2.470→2.251m | −.383 to −.061m |
| Near isolated CB >3m | 482/2590 (18.61%)→468/2670 (17.53%) | −4.26 to +1.95pp |
| Mid isolated CB >3m | 781/3650 (21.40%)→613/3774 (16.24%) | −7.78 to −2.70pp |
| Near second-deepest line depth | 15.15→15.73m | +.016 to +1.139m |
| Mid second-deepest line depth | 36.07→37.21m | +.757 to +1.525m |
| Near goal-side CB count per sample | 1.125→1.155 | −.029 to +.089 |
| Near dangerous open routes | 42.80→41.71% | −3.81 to +1.77pp |
| Near no outfielder goal-side (existing inferred-control proxy) | 303/2590 (11.70%)→372/2670 (13.93%) | +.11 to +4.40pp |
| Central within 20m no outfielder goal-side (same proxy) | 176/1049 (16.78%)→226/1060 (21.32%) | +.80 to +8.30pp |
| Near runners geometrically made legal by deepest CB / sample | .0903→.1240 | +.0084 to +.0576 |
| Mid runners geometrically made legal by deepest CB / sample | .2808→.3508 | +.0289 to +.1093 |
| Pass retention | 75.42→74.23% | −2.68 to +.31pp |
| Threatening deliveries | 375→366 | −66 to +46 |
| Shots after threatening reception | 147/237→134/226 | −12.24 to +6.37pp |
| All shots | 620→625 | −56 to +63 |
| Goals | 101→103 | −25 to +29 |
| Tackles | 312→246 | −114 to −19 |
| Authoritative offside decisions | 28→57 | +12 to +47 |
| Clearances | 240→248 | −34 to +48 |

### Trace the stronger adverse signal
The pre-existing carrier proxy infers control from proximity and relative velocity (including between touches); some candidate's uncovered samples have no authoritative holder while a loose ball travels. Do not mistake the entire proxy difference for control. Separate follow-up on exact holder and existing sample eligibility: near exact holder no outfielder goal-side 283/2542 (11.13%)→341/2649 (12.87%), interval −.50 to +3.99pp; central within 20m exact holder 205/1249 (16.41%)→239/1257 (19.01%), interval −1.06 to +6.06pp. Those effects alone are inconclusive. However exact-held geometrically enabled runners persist near .0913→.1253, +.0088 to +.0588; middle .2887→.3582, +.0292 to +.1089. Near exact isolated CB 18.14→17.93%, inconclusive; middle 21.48→16.02%, improvement.

At actual pass releases, nearest previous 10Hz geometry estimates whether the intended receiver would have been offside if the deepest CB had not been deepest (ball and keeper included). The classification is an approximate counterfactual, not an actual whistle. Match-event intended recipient and shots are authoritative events. Trace all such actual passes:

| Measure | Base→candidate | Paired count difference interval |
|---|---:|---:|
| Geometrically enabled releases | 36→60 | +5 to +43 |
| Intended receiver actually collects | 14→32 | +5 to +32 |
| Such reception followed by same-side shot within 5s | 10→23 | +2 to +25 |

Examples: seed 8990211 candidate t40.958, passer19→recipient20, ball19.10m/receiver16.34m from defending goal, deepest CB14.67m vs next line16.53m; intended actual collection42.11. Same seed 109.792 passer2→recipient9, receiver26.76, line22.21 vs next28.67; actual collection110.78. Seed8990234 t48.192, 16→20 receiver23.53m, line21.40 vs next26.15, collects49.04. Differences in later match trajectories are not proofs of isolated first-choice causality. Seed8990291 t15.6–18.6 opponent carrier advances from x21.6 to11.6 while back four recover too slowly and all become ball-side; team later play differs from baseline. Preserve these exact counterexamples.

### Assessment
Original recording and coached individual ability improved; the shared unit does not reliably provide actual coverage after this correction. Mean line pushed higher, residual isolated players more often keep attackers legal, and actual intended receptions followed by shots increase in that context. General shots/goals are inconclusive. This is not defensible acceptance merely because local judgement and isolation improved. Recommend revert runtime, preserve evidence, keep capability 3 open. The recovery calculation considers own physical ability to restore a role by an estimated time, but not whether the subsequent evolving attack/other defenders' actions will require him to do so; all defenders independently exercising that permission can underprotect collectively. That is a plausible mechanism, not a proof of every changed match. No new system should be introduced or another tuning variant attempted without review.

J8 on GitHub failed setup guard because slot5 held the ball (distance .257862m; baseline source-ball distance8.516m). Corrected test selects an outfielder using only edit-instant contact-free and ball-away preconditions; preferred slot5 unchanged when valid, candidate selected slot1. Both Mainn and candidate pass the actual original 8cm displacement assertion, exact guards unchanged. No runtime changes for this test fix. Full regression and CPU pending. Detailed engine CI had the identical known eight failures/eight errors/seven expected failures, 697 tests; benchmark and physics checks pass. Sandbox CI failed only the old J8 setup guard.

Full local corrected-fixture practice suite: 65/65 passed in candidate; standalone corrected J8 passed both accepted baseline and candidate with original 3m/5m fixture guards and exact .08m displacement unchanged. Test-only fixture correction retained for independent review because it verifies the intended invariant across legitimate gameplay changes; no candidate runtime or its native-only test retained. [Full regression](REGRESSIONS.log), [baseline J8](J8-base.log), [candidate J8](J8-candidate.log), [candidate patch](REJECTED_BOUNDED_ARRIVAL.patch), [fixture patch](J8_FIXTURE.patch). CPU and targeted adverse trace still pending; no further hypothesis, code change or benchmark tuning.

## Targeted actual adverse passage and fixed computing gate
Native seed 8990211 was replayed to 43s, only the three seconds preceding candidate's geometrically enabled delivery recorded. Base and challenger have already diverged, so this is a trace of different passages, not identical-state attribution. At 37.975s CB3 perceives opponent15 controlling the ball, chooses x19.83 (gain −1.755, cost 0, effort .305 per 100); CB2 at 38.283 selects x16.12 (cost 0). By 38.775/38.783 both perceive loose ball; current experimental own-role discount is inactive during these notes. At 40.575 CB3 chooses x7.34 despite tactical gain −1.727, formation price −6.328. CB2 at 40.583 chooses x7.42, price −.243. At 40.958 the actual passer19 delivers to receiver20; actual receiver collection42.11. Prior 10Hz frame deepest CB14.67m versus next16.53m, receiver16.34m. The old nominal price and perception of a loose ball still affect both defenders; one cannot attribute the extra reception to the new relief at the release thought. The experiment can alter earlier movement and exposure, while responsibility across possession changes remains unsolved. See exact [baseline trace](BASE_ADVERSE_TRACE.json.gz) and [candidate trace](CANDIDATE_ADVERSE_TRACE.json.gz), with the earlier [event audit](RELEASE.json).

The full isolated interleaved 96×25s benchmark against 4859ec6 finished. Fixed reference 87.3201s, frozen Mainn 90.4881s (103.63%), candidate 89.4574s (**102.45%**, limit 110). Thought counts 125614/113238/112452. Lower whole-run ratio is not proof the new calculation is faster per thought; match paths and thought counts change. [Raw runs](CPU.json).

**Final recommendation: do not retain the runtime.** 65/65 tests and CPU passed, the exact clip and shadow coaching improved, some learning retreats improved; however the 320 matched actual matches still exposed more geometrically enabled receivers, intended receptions and shots, and fewer tackles. Direct cause differs by passage. Keep the capability open and investigate responsibility continuity across actual opponent-held, loose-ball and future receiving situations at a later approved checkpoint. Do not reintroduce rejected role-price shifts or infer teammate intention from reachability. All runtime and added native candidate-specific test restored to Mainn, only the verified contact-free J8 fixture correction retained for independent review.
