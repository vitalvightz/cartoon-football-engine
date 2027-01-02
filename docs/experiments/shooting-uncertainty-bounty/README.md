# Bounty #3 — shooting under existing perception uncertainty (historical investigation and subsequent approved experiment)

## Confirmed architectural inconsistency

`practice/mind/think.cpp::with_it` constructs the release scene at 0.15 s, including the existing per-axis position covariance `Scene.unsure`. The preceding covariance correction propagates the perceived position, velocity and cross-covariance. Peripheral updates can improve the estimate even when the last clear observation is old (`Notes.age` measures elapsed time since clear observation, not uncertainty).

`practice/mind/worth.cpp::shot_at` chooses one of four fixed aiming lanes using the perceived/forecast goalkeeper position. It discounts shot value for goalkeeper reach using signed ray offset (then absolute distance), time to the keeper and the existing smooth goalkeeper protection kernel. It never reads the corresponding `Scene.unsure`. This is direct source evidence. Native diagnostic `bounty3_native.cc` linked to the actual combined #183/#184 sandbox library proves the fault without changing the runtime: varying only keeper variance {0,.25,4,16,36} m² leaves the returned shot value and chosen aim identical, for all three keeper positions. No age threshold is proposed.

## Offline mathematical reference, not a replacement model

Reuse the original finite-ray eligibility and goalie protection kernel, including the existing flight/reach calculation. For the offline reference only, assume isotropic Gaussian positional uncertainty with the existing variance; the covariance estimate does not establish the true goalkeeper distribution. Integrate over possible keeper positions **per fixed aimed shot**, then compare the four expected lane values. Never choose the best aim separately for each hidden position. All other obstruction and execution assumptions remain unchanged. The two-axis integration also tests when long-axis uncertainty changes eligibility or time-to-keeper. Unbounded Gaussian is only a reference, not a calibrated keeper-specific prior.

Native control with ball (80,34), keeper x=100, finishing .75, hurry 0, all outfield opponents absent:
- centred keeper y=34: zero variance 0.039386757; offline both-axis expected value at variance16 (4 m SD) 0.062021.
- displaced keeper y=39: zero variance 0.094270192; offline both-axis at variance16 0.081630.
- far-displaced keeper y=43: zero variance 0.094337545; offline both-axis at variance16 0.092010.
Both increasing and decreasing expected shot value are possible. A fresh, genuinely exposed goal remains valuable; uncertainty is not a new shot penalty.

Sixteen actual repeated long-shot thoughts from the independent #183 normal-match audit, not 16 independent shots: their release covariance was reconstructed from the existing observed memory/covariance equations and actual diagnostic snapshots. Under the two-axis expectation, the originally aimed shot is highest raw-valued at 10/16 rather than 14/16. This is a fixed-aim estimate with other options held constant, not a rerun of decision-making or proof that four shots would disappear. Recent-sight seed8600004 at71.417s remains favoured (raw .05799 -> .05535 vs .03793 alternative). At seed8600005 80.433s raw .05633 -> .04835 vs .05376 alternative. Original matched-professional context and actual-current keeper substitution are in the independent #183 evidence commit 5aedc6c.

The one-dimensional reference examined 1,107 mathematical cases (three cover widths, 41 offsets, nine variances) and the 16 actual contexts. Naively widening the original one-sided sigmoid overstates high-variance coverage (at var36 MAE .14755, max .43489). A finite-interval widened logistic is closer but differs at zero variance; direct substitution changes existing calibrated shot values. Normalizing the finite-interval approximation to reproduce the zero-variance kernel gives grid MAE .008454/max .085599, actual lateral coverage MAE .017939/max .025550. That approximation is not accepted; two-axis vs lateral-only exact expected protection differs MAE .009219/max .042959 in the actual contexts. Derivation: with s=.5, c=cover width, x=signed ray offset, multiply the widened bilateral logistic difference by (1+exp(-(c+abs(x))/s))/(1-exp(-2*c/s)); widened scale sqrt(s²+3*variance/pi²). It is a candidate for comparison, not a tuned parameter or runtime recommendation. A cheap method must be checked against the full kernel including the ray endpoints; using only lateral uncertainty may be insufficient.

## Candidate acceptance criteria (before any runtime experiment)

- Preserve the exact zero-uncertainty shot model, finishing, pressure, body obstruction, nominal movement forecast and existing aim choices. Absence sentinels stay absent; zero-uncertainty keeper_exposure calls retain results.
- Apply the existing positional uncertainty, not elapsed sight age. Fresh/peripheral observations that narrow the existing distribution must update confidence automatically.
- Show value can increase or decrease depending on plausible keeper occupancy. Integrate per aim before maximizing; no forced shot targets, frequency constraints, or extra denial/reach score.
- Compare candidate approximation against a reference integrating both axes, using actual scene variance and realistic keeper-position distributions; explicitly test lateral and longitudinal boundary cases and uncertainty calibration. Do not assume Gaussian tails or lateral-only approximations are calibrated human beliefs.
- Inspect complete real-football learning passages and new native controls including high, low and peripheral uncertainty, exposed goals and genuinely protected goals. Compare actual decision menus at identical starts and preserve legitimate mistakes. Protected datasets remain locked.
- Only retain a correction after fresh paired 320 ordinary matches, professional learning replays, full relevant regressions and fixed cumulative CPU <=110% vs 4859ec6. Combined #183/#184 currently 107.7458% in same-session 96x25s gate; little cost headroom.
- No production change or new PR here. #183 factual correction remains independent. This is an evidence-only backup.

Reproduction: run `bounty3_expectation.py` and `bounty3_two_axis.py` in this folder (NumPy/SciPy); compact input files preserve the fields directly used by these scripts from the generated ordinary-match diagnostic. Build the native probe against the actual practice lib for the combined runtime. The compact grid can be regenerated; no protected recordings are included.

## Completion of the separately approved experiment

See [football and final gate evidence](FOOTBALL.md) and [exact numerical reuse](CACHE.md). The user approved an isolated runtime experiment after this investigation; the original point-estimate bug is corrected using the existing variance and shot kernel. The optimised candidate passes 106.62% fixed CPU and all 65 practice regressions; all 320 per-seed cached outcomes are byte-identical to the uncached candidate, and 20 complete match trajectories plus 64 complete professional replay trajectories/1,249 note menus are exact. The 320 candidate versus Mainn comparison does not establish better match performance. Adverse association tracing and remaining loose-ball/protection limitations are documented. Independent review/CI and explicit merge approval are still required.

The 12 complete ordinary underlying recordings (six matched seeds × two variants) and all 12 full direct/alternate thought-menu streams were backed up to the owner's Library with the exact seed/variant names. The analysis/trace/render scripts and compact summaries here allow recreation and extension. No protected match data was opened.
