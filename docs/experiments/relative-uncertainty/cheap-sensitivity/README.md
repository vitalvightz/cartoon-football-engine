# Cheaper pair-specific uncertainty in the existing movement cost

**31 December, evidence-only follow-up to #149.** Mainn #148 `3453752`; #146 corrected covariance used unchanged in disposable frozen-thought probes. No production change, no new match benchmarks, no reserved data, #146 and clearance held. [Pre-set expectations](EXPECTATIONS.md), [full compact results](summary.log).

## Architecture and component finding

Rechecked AGENTS/CLAUDE, brain map 6–8, body/locomotion/authority maps, roadmap, implementation, #143–149 experiments, relevant regressions and CPU gate. `without_it` already evaluates an ordinary run as tactical gain minus positional price minus effort (own body/path). `Places` computes price from role coverage, nearest team-mate, threats and the man's own formation anchor; the two-horizon price also uses the existing probability of holding up the enemy. `Moment` generates gain; on-ball choices do **not** use this positional-price component. `choose` still uses median scale for residual skill noise and persistence. Do not confuse decision-outcome risk with uncertainty in the difference.

Reused the exact 96 fixed ordinary go/go positive challenges in the previous feasibility probe. Decomposed the same local covariance-block directional changes, rather than fitting new coefficients. Price SD dominates gain SD in 85/96; price/full SD median .989, rank correlation .992; gain/full median .121; fixed-path effort has zero relative error. Gain and price covariance may in principle cancel/reinforce, and gain dominates eleven comparisons. This is why a cheap price estimate is valuable, but not a complete uncertainty estimate.

## 1. Direct derivative: correct locally, not enough at real uncertainty

Derived the existing nearest-cover/shape/threat arithmetic, including the bilinear XT gradient, rather than adding a value model. Conditional geometric price derivative verified against small finite differences of the *same* Places component (median relative gradient error .00368). Added existing clamped formation anchor dependence, known holder velocity via belongs, then existing selected loose-ball meet time (no new race/selector in runtime). Exact nominal full option values unchanged.

| Variant | Within factor two of full one-SD relative sensitivity | Rank correlation |
|---|---:|---:|
| Direct geometry only | 45/96 (46.9%) | .593 |
| + formation and held-holder anchor | 64/96 (66.7%) | .821 |
| + selected loose-ball meet time | 65/96 (67.7%) | .852 |

For known-holder, zero-held-factor cases, the analytic price derivative matches infinitesimal (.05 SD) price sensitivity (median gradient error .00050, rank .994). However the one-SD perturbation produces different active nearest/role/race branches; median small-vs-one-SD price gradient error is .399 in this group. Correct local calculus doesn't capture those actual uncertainty-sized discontinuities. Local top-two price sensitivity identifies the full dominant source only 69.8% of cases (median captured variance 80.6%, 10th percentile 2.8%). Don't select arbitrary defenders or use partial derivative as complete confidence.

## 2. Cheap nonlinear cost-only evaluation

Reuse the **existing** Places construction, role anchor (belongs), existing race only for loose ball, existing carrier forecast and exact HERE protection probability. Calculate price for the two already-chosen targets/pace under the *same* covariant picture. No full Moment valuation, no candidate enumeration, no brain rerun, no new weights. The disposable implementation reuses the ordinary held/loose calculation; exact nominal price error ≤2.1e-9 goals, held weights exactly reproduced. The sampled per-player covariance and 32 antithetic directions are the same as prior #149; no new data-fit. Pair uncertainty is not affected by additional irrelevant options for the same fixed pair/context.

| Estimate (same 96 cases) | SD within 2× full 32-picture pair SD | Rank correlation with full SD |
|---|---:|---:|
| Price geometry, held factor frozen, 8 samples | 85.4% | .887 |
| Price with existing cover recalculated, 8 samples | 91.7% | .951 |
| Same, 16 samples | 92.7% | .970 |
| Same, 32 samples | 93.8% | .979 |

32-draw held-aware sample margin correlations median .985, sign-probability absolute error .024 vs full. 8-draw SD median .962 times full (10–90th .590–1.351). Full prior 96×32 fixed-pair values reproduced **exactly**, no missing/stale reference draws. A final existing p_without reweighting of already-calculated attacking/defending gains in loose play changed almost nothing and introduced 121 unavailable-side samples; reject that added complexity. The remaining tail is genuine unmodelled tactical gain sensitivity: in case 6 price SD is .180 of full and gain .902; case 93 price .461 and gain .914. Do not invent a floor or pretend price equals total confidence.

### Computing (inclusive timing, no concurrent local work)

Same 96 midpoint challenges, 12 interleaved repeats, ordinary nominal thought vs complete cheap samples including antithetic draw generation:

| | Full thought | 8 cost pictures | 16 cost pictures |
|---|---:|---:|---:|
| All mean µs | 569 | 66 | 118 |
| Held ball mean µs | 571 | 28 | 51 |
| Loose ball mean µs | 566 | 115 | 204 |

Previously measured relevant ordinary positive go/go reconsiderations: 36.1% of movement thoughts. Extrapolated extra movement thinking 4.2% (8) / 7.5% (16), substantially below old two full-pair evaluations (~19%). Plausibly affordable for that bounded purpose relative to 110% cumulative budget, **not a new full production CPU gate**, and not a guarantee when gain sensitivity/on-ball purposes are included. No change to original skill or random streams.

## 3. Behavioural diagnosis and decision

Exact same 96 fixed pairs, one true current-geometry revaluation each (same model, no true outcome labels). Existing pair Gumbel preference Brier .145, cheap held-aware 8-sample sign fraction .151, 16 .132, 32 .137, full reference .134. Small selected sample; not human subjective confidence calibration or proof of gameplay improvement. Avoid choosing a draw count solely from this panel.

If we directly replace the existing evidence denominator with relative SD, keeping previous doubt/urgency identical for **one frozen thought**, old 57/96 switches become 89/96 at 8 samples, 90/96 at 16 or 32, full reference 90/96. Geometry-negative switches 9 → 16 even with full reference. This is not a real-world judgement label or continuous-match experiment, but reveals a separate issue: the present evidence units/urgency threshold were tied to the numerical median. **Do not replace the denominator blindly or tune a threshold to reproduce old switch totals.** Even a perfectly evaluated comparative uncertainty is not interchangeable with the old evidence scale.

**Disposition:** preserve the exact cheap positional-cost component as research evidence. No runtime replacement: omitted tactical gain, receiving/passing and action availability, and interpreting relative confidence as persistence evidence remain open. Existing noise, skill and forecasts are unchanged; #146 open and #142 paused. The next minimal high-value decision is to establish a defensible confidence-to-evidence interpretation on the already-computed full pair references, independently of sampling implementation, and investigate cheap sensitivity of the missing tactical gain from existing cached Moment contributions. No second brain, hand-selected defender, artificial floor, coefficient fitting to match statistics or repeated full-thought evaluation.

Because the accuracy/evidence gate did not pass for total runtime confidence, no live implementation, new regression suite, or full CPU benchmark was run. Verified unchanged production tree relative to #149 evidence and Mainn #148; prior 65/65 local tests and CI identical 16 pre-existing engine failures/errors remain the runtime checkpoint. Running unchanged regressions again would not establish the missing estimator's correctness.

## Reproduce

Use prior #149 disposable `cost-eval` and its same 96 frozen panel files. All sources here are offline diagnostics, not loaded by practice/runtime. Compile each driver with the same existing `mind/guess.cpp sight.cpp worth.cpp` as documented in parent. `components.cpp` uses unmodified #149 disposable cost evaluator; apply `components-small.patch` for infinitesimal variant. `analytic.patch` + `direct.cpp` then `anchor.patch`, then `race-anchor.patch` for successive direct price estimates. Separately apply `nonlinear-price.patch` to the baseline disposable evaluator plus `price.cpp`, then `nonlinear-held.patch`, then `reweighted.patch` for subsequent variants. Use `timing.cpp` against the held-aware variant, `reference.patch` + `reference.cpp` against original disposable cost evaluator. `run.py` runs each compiled probe on existing captures; sequential for CPU timing. Output names as in `analyze.py`. Copy scripts into scratch next to earlier capture folders. Retain aggregate results only; no raw tracking, binary captures, or sample arrays committed.
