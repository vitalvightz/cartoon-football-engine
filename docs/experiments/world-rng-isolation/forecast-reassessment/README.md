# Forecast covariance on separated random streams — 31 December

Independent correction: sight and execution use distinct cursors, not new perception/physics probabilities. Tested local equivalent Mainn `7d99264` plus split `0e19a5b`; same split applied to original #146 evidence tip (`3bb93b1`, corrected mean/variance code unchanged) at local `6aa2708`. Exact runtime world files are identical between split-only and split-plus-forecast. Both use the same stream seeds, no median tuning, no new learning/reserved datasets. The earlier [adverse isolation](https://github.com/vitalvightz/cartoon-football-engine/blob/af0b3b82b9ecaf54666ad03d3500d9f20129f964/docs/experiments/forecast-behaviour/adverse-causal/README.md) and [shared RNG audit](https://github.com/vitalvightz/cartoon-football-engine/blob/af0b3b82b9ecaf54666ad03d3500d9f20129f964/docs/experiments/forecast-behaviour/world-rng/README.md) remain historical evidence, not overwritten. This new comparison does not make all later draws identical after different prior actions/observations.

## Repeat all paired behavioural starts

Reused the [original run.py](https://github.com/vitalvightz/cartoon-football-engine/blob/af0b3b82b9ecaf54666ad03d3500d9f20129f964/docs/experiments/forecast-behaviour/run.py) and [analyze.py](https://github.com/vitalvightz/cartoon-football-engine/blob/af0b3b82b9ecaf54666ad03d3500d9f20129f964/docs/experiments/forecast-behaviour/analyze.py) unmodified for both versions with the original seven German full-pitch learning matches plus controlled scenes. All 645 matched keys reproduced. [Complete results](behaviour.log).

| Rating-75 live starts (96) | Split-only | Split + forecast |
| --- | ---: | ---: |
| Pass released | 93 | 96 |
| Intended receiver controls | 69 | 72 |
| Other teammate controls | 2 | 0 |
| Opponent controls | 14 | 15 |
| Unresolved | 8 | 9 |
| Last-touch side at last recorded frame (3.4s) | 83 | 83 |
| Action kind/recipient changes per start | .375 | .375 |
| Mean ball progress | -4.296m | -5.763m |

The earlier 86→83 last-touch and .354→.469 switch deterioration did **not** reproduce as aggregate effects at the archived sampling point. The exact-endpoint check below corrects the apparent gain. This is not proof shared RNG alone caused the original losses (new stream addressing also changes realised observations and contacts). The backward-progress difference persists: paired delta -1.467m (48 mirror-cluster descriptive 95% interval [-2.722, -.262]); comparable releases -0.900m forward progress ([-2.090, -.062]). No required tactical statistic and no tuning.

- First thought identical semantic choice in 96/96, 768 common pass choices; probability down beyond 1e-6 in 556, unchanged within tolerance in 212; worth up/down/unchanged 68/692/8. Same-geometry covariance and pressure proof remains.
- Rating 40 initial regret .0000970→.0000969, retain 27→27/32; rating 95 .00000408→.00000338, retain 30→30/32. Kind/receiver changes unchanged in both skill groups. Human-like skill distinction preserved within the existing chooser; not claim about observed human ratings.
- 101 real starts: common 68 inferred receiver offers, 26 choices, top three 68 unchanged; probability .92625→.92567; team Brier .054304→.054354, actual receiver Brier .173369→.173307. In prescribed actual launches, receiver control 70→70, opponent 6→6; one unresolved→other teammate. Same eight invalid launches, separate from unresolved.
- 96 defensive runner starts: aggregate eligible danger .31713 unchanged (real .24421); open eligible lane without cover unchanged. 64 cross/hold/stop/reverse controls: 63 identical late outputs, one tiny stop-run movement difference. Private-intention pairs identical 48/48; zero early false reads/pursuit, 32/32 real releases read, late directed 10 each.
- Real off-ball replay 84 paired observations: free share .25043 unchanged, distance 23.121→23.133 (real 24.569), speed 9.905→9.697 km/h (real 8.802), tiny/context-limited improvements. Future holder credible/blocked/immediate/unsafe movement choices 64/64 identical; credible weight ~.0882 vs blocked ~.0035. 2/8 misleading and 3/8 abandoned tracking paths exactly identical; different paths are not themselves faulty anticipation.

No new match batches. The model still values uncertain opportunities relatively differently; more or earlier backward releases merit causal inspection rather than a statistic target. Skill, danger and uncertainty remain distinct.

## Correct the endpoint label, not gameplay

The archived live function used frames[-1] after running to 3.5s. Frames are saved before the tick every .1s, so this is **3.4s**, and side is last-touch side, not actual ownership. One apparent favourable difference is an opponent controlling at 3.458s, after that last frame. Reused the same 96 rating-75 starts for a single extra tick to expose the exact 3.5s frame; penultimate frame agrees with all archived measures. [Reproducible endpoint evidence](endpoint.py) / [output](endpoint.log). No new seeds, no runtime change.

| At exactly 3.5s | Split-only | Split + forecast |
| --- | ---: | ---: |
| Last touch our team | 83 | 82 |
| Actual our holder | 45 | 33 |
| Actual opponent holder | 6 | 8 |
| Ball loose | 45 | 55 |
| Progress | -4.375m | -5.938m |

More balls are still in flight/loose; last touch is not retention of physical control and a fixed end frame does not judge whether passing was worthwhile. Mirror-cluster descriptive interval for progress delta -1.562m [-2.875,-.277], holder delta -12.5 points [-25,0]. Keep earlier data labelled as its sampled proxy rather than fabricate corrected historical values. More/backward releases and fewer held-ball states here; cause, not statistics, is the decision gate.

## Four causal traces (unchanged thought and physics inputs for frozen crossover)

Reuse the [original four-mode frozen-thought method](https://github.com/vitalvightz/cartoon-football-engine/blob/af0b3b82b9ecaf54666ad03d3500d9f20129f964/docs/experiments/forecast-behaviour/adverse-causal/README.md) and its evaluator. Select only the two last-touch differences at 3.4s and the two largest adverse-progress differences, before inspecting options. [Scenario and sight logging patch](trace.patch), [compact output](trace.log). Replace only the chosen cases and log the separated sight cursor; actual execution still logged with the physical cursor. 1,402 natural thoughts and 27,925 aligned semantic draws reproduced; 14 material differences, of which two are the same timeline decision on the two snapshots. **This time a spread-only crossover is sufficient in that actual adverse-progress path.**

- Case 0 (74102 stationary, pressured, mirrored): identical first pass at .258s, exact kick RNG and velocity (7.949, 10.834)m/s. Mainn-split teammate 10 plays first-time at 2.275s; corrected opponent 16 controls at 2.283s, both hold chance 1 and identical first-touch roll .473. Observation stream splits at 1.117s while execution state still equal. No material old/new action changes on either frozen state through 3.5s. Different beliefs/paths, not a direct execution-randomness change or a demonstrated median-only abandoned chase.
- Case 1 (74102 forward wide, mirrored): identical .258s pass and execution draw. Opponent 18 contacts at 2.833s vs 3.458s, same roll and chance 1. Apparent gain at sampled 3.4s disappears at 3.5s; no material old/new frozen action change on either path.
- Case 2 (74102 forward wide/pressured, nonmirrored, largest adverse progress): at .450s same physical state, ball and execution stream; carrier 6 stays with carry 58 on old forecast vs switches to carry 62 on corrected. Both modes agree on the preferred slot 62 and stable draws. Raw preference actually narrows (.000349→.000342), but median spread also narrows (.000701→.000637) and normalized accumulated doubt rises .497→.535, crossing existing .525 threshold. Hold corrected raw values and restore old scale: doubt .487, stays. Hold old raw values and use corrected scale: doubt .547, switches. Same on both captured pictures. This establishes a real median-driven persistence change, independent of execution randomness or a stronger raw belief. Different subsequent attention/movement and actual release (1.750s toward 7 vs 1.058s toward 3) accompany -19.09m progress difference. Does not prove the first switch alone caused the eventual loss of progression or was inherently wrong; does demonstrate unresolved architectural interference in a meaningful live trajectory.
- Case 3 (74101 forward wide, deep, nonmirrored): baseline holds until cutoff, candidate passes to keeper at 1.658s, received 3.000s. At .550s raw benefit of changing carry shrinks enough to stay, even with old spread; at 1.450s on candidate picture old raw prefer pass to 7 (.006883 vs keeper .006811), corrected prefer keeper (.006690 vs 7 .006636); restores still choose keeper. Plausible relative valuation change rather than median-only switch. The adverse progress and additional pass are not intrinsically wrong, and no evidence supports forcing a different target.

**Judgement:** the corrected marginal forecast remains scientifically and mathematically supported; worse play is not proven by progress alone. But the actual pure-median persistence effect in case 2 and endpoint control difference mean independent downstream judgement is not yet validated. Keep #146 as an open experiment until the median issue is resolved; preserve forecast calibration, do not penalise uncertainty or tune to possession outcomes. Split-only correction is independently valuable for fair comparisons. No clearance resumption.

Raw paired JSONL SHA256 (not committed because duplicates learning-derived rows): base 580bdf61c01a3906ed1963b9cbf3b9b3f8a09fac254b65a64b7a3c38dd527d0f, candidate 1e14a9bf10f42738e585a5e52cd6af0a0cabdfd6ff66648f99b0460f75041348.

Regression: 65/65 on both corrected-foundation versions, J8 original unchanged; native covariance and RNG gates both pass. [Regression summary](../regression.log).

Full interleaved computing gate [output](../cpu.log): refreshed Mainn 100.3%, split-only 99.5%, same split + forecast 99.0%, all under 110%. Independent computing gate passes; no repeat or tuning. The forecast candidate remains held for the specific median/behaviour findings above rather than on computing or regression grounds.
