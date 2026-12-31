# Separate the decision reference from optional alternatives — 31 December

Mainn #148 (`3453752`). [Expectations](EXPECTATIONS.md), [exact behavior signatures](exact-hashes.log), [causal arithmetic and independent forecast reassessment](summary.log). #149 wider experiments archived; no commitment development, no clearance/body/forecast runtime changes in this candidate.

## Scope: one controllable mathematical fault

Rechecked AGENTS/CLAUDE, roadmap and brain map 8.1/8.6/8.7, body/authority boundary, actual `think.cpp`, native tests and [previous rejected scale/commitment experiments](../../history/testing/DECISION_UNCERTAINTY.md). #143 separated semantic keyed draws, #147 isolated world sight/execution streams, #148 consumed resolved reconsideration. Neither changes the median formula. Existing position/arrival uncertainty, tactical gain/price/effort, expected loss, skill, Gumbel, urgency and accumulated evidence remain untouched.

Previously the same chooser both sampled the median from its **whole final menu** and selected an action. Merely appending inferior samples widened residual noise and diluted evidence for existing alternatives. The original median calibration is provisional, but changing it to a constant, current absolute worth, pressure/stakes proxy, or direct paired-error SD has repeatedly altered previously validated behaviour. Fixing the menu-population dependence is distinct from calibrating judgement or improving decisiveness.

The smallest reversible correction is an explicit reference boundary:
- Calculate the **exact existing** half(best−upper median) once on the deliberate reference search, with the existing values and units. This is already the current menu on Mainn; two call sites, movement and possession/reception.
- Supply that scalar to the existing chooser. If a caller extends the search with optional candidates, preserve the reference it already computed. All candidates still compete normally, with their keyed draws; a genuinely better or plausibly mistaken alternative may win. No filters, added evaluation, fitted number, new parameters, memory or time logic.
- Recompute the reference from each new situation, not over a past commitment. A real change of perceived value inside the reference may change the scale; changes to attention/shortlisting from genuine new options are separate. This is **not** a universally candidate-independent calibrated uncertainty estimator. It fixes insertion/enumeration distortion *outside the defined reference*, not arbitrary modifications to reference values (including #141 same-menu cases). Exact invariance to every possible menu change while preserving every existing median is impossible: different original menus already imply different scales. This makes the remaining choice of reference explicit instead of changing the whole brain.

Existing post-choice gear refinement already stays outside the original sample; no change to it. For future extension, use the completed ordinary search as reference before optional extras rather than adding special thresholds to `choose`. Clearance #142 remains paused (nothing integrated here). If a new alternative genuinely changes existing tactical value, e.g. the best release changes what holding is worth, compare those changed values normally. Same-value old options should not get noisier just because two additional poor alternatives exist. The proposed refactor does **not** claim to solve current same-menu value coupling or automatically protect a caller that changes its reference.

## Direct validation

Recorded #142 replay 37: 24 baseline choices plus two additional clearances; all 24 raw worths exactly identical, reference .000776977→enlarged median .000872284 (+12.27%), evidence for same improvement weakened by 10.93%. Reference restricted to existing search is exactly .000776977 even with both added candidates. Other captured replays 26/19 also recovered prior reference; some raw values genuinely differ, so no claim of identical choice. Replays use the original archived sequential draw records for raw values only; native comparisons use current #143 keyed randomness.

Native control: 1,024 seeds × three existing purposes × three skills = **9,216 exact** common felt-value, choice, doubt, bound and persistence checks when eight very poor distinct candidates are appended and reference order reversed. 9,216/9,216 clearly stronger additional options win; 2,089 viable nearby-value additional options win under realistic choice noise. Existing native skill split 422/285 inferior picks, 472 later epoch changes, 1,023/1,024 stronger wins, #148 reaffirmation 631/227 and useful stronger 631, and execution/sight isolation all unchanged. No threshold tuning. Six exact pre-existing timing starts, 91001–91006 ×15 s, byte-identical frame/thought/event SHA256 and counts on Mainn and candidate. No reserved data.

Full practice regressions and interleaved 110% CPU gate pending; do not merge without these and approval.

## #146 independent merge dependency

Corrected forecast covariance is a mathematical correction supported by measured normal-sight calibration (at .9s/1.6s 95% region coverage 63→95%/66→93%; existing error scale improves without new parameters). It belongs to forecasting; median reference affects residual valuation/commitment elsewhere. Historical #146+148 combined runtime already passed 65/65 and 99.7% of cumulative CPU vs 110%; #148 96.5%. Exact previously paired endpoint differences (holder −8.3pp, ball progress −1.191m) have mirror-cluster descriptive intervals including zero; no established downstream regression, no claim of improved possession.

Expanded previous four-case crossover to the same existing 96 captured learning starts. No matches rerun. Each frozen thought uses old/corrected covariance, then for changed choices both cross-swapped natural scales (all with #148 calculation and exact same keyed noise). Compare same semantic action and .5m/gear tolerance. Actual-geometry values are from the same brain under corrected covariance with other-player posterior means replaced by recorded positions/velocities; **not actual outcomes or human preference**. Historical trajectories predate #148; each evaluator uses #148 on frozen state.

| Purpose | Comparable | Material selected changes | Old scale restored old choice | Both directions demonstrate scale sufficient | Strict actual-geometry value matched (corrected better / worse) |
|---|---:|---:|---:|---:|---:|
| Movement | 17,090 | 95 | 7 | 2 | 46 / 38 |
| Possession | 447 | 66 | 3 | 1 | 22 / 13 |
| Reception | 327 | 14 | 0 | 0 | 1 / 0 |
| Total | 17,864 | 175 | 10 | 3 | 69 / 51 |

All three scale-only cases share the same strictly matched candidate menu (not insertions; this boundary does not hide them). Their model-relative margins are −.001332, +.001792, +.000273 goals. Previously alarming case 76 carrier 6 at .450s is the latter: raw preference shrank, scale shrank more, crossed bound, but model current-geometry value supports new route. It does not prove the ensuing adverse progress was preferable; indeed one of three scale-driven comparisons is worse on geometry. Across 120 strictly matched changed choices, mean relative difference +.000247 goals, not independent sample or proven match outcome. One-sided restorations ten; not all changes attributable to forecast vs scale are cleanly separable.

**Recommendation:** #146 does not require solving universal median calibration first. Correcting future covariance neither introduces the old median coupling nor establishes a systematic adverse judgement dependency here. Preserve the known coupling in the evidence, don't claim it solved. #146 on GitHub diverged from current Mainn (six behind, four ahead); must refresh branch on Mainn with #147/#148, keep forecast correction alone and verify current CI/regression/cost before merge. No merge or rebase performed pending review. Clearance remains paused.

## Reproduction

Native `python -m unittest practice.test_practice.DecisionVariability`; entire suite separately. Six starts using existing `variability-evidence/uncertainty-sample.py` pattern (provided in prior archive). `crossover.cpp` uses existing disposable #149 evaluator + audit snapshots in previously captured panel; compile against guess/sight/worth with same flags, use run-crossover.py and analyze.py as siblings of prior evidence folders. No raw tracking, binary captures or large JSONL committed.
