# Offline possession value

This is reporting only. No game decisions, physical outcomes, RNG or trained
PlayerRank V7c weights change. V7c's xT feature remains passing-only; use
`expected_threat(report, grid, kinds=("pass_events",))` for that feature, not the
combined report. No new model has been fitted.

## What is measured

- Full statistical matches: completed passes and dribbles with valid recorded
  coordinates. Separate per-action-type team/player totals and counts make
  stationary dribbles and missing data visible. A canonical player ID is used
  for both passes and dribbles. Carry events are accepted if an actual feed is
  supplied; the current full match does not produce them. A zero count is not
  proof of zero carries: inspect whether that event feed exists.
- Bounded physical runs: value completed passes and continuous retained
  dribbles/carries using the authoritative ball endpoints, not intended targets
  or contact-shadow guesses. A player can retain and move the ball without
  beating a defender. A teammate picking it up, or an opponent touching it
  before the carrier regains it, is not credited as uninterrupted progress.
- Confirmed opponent control after a non-shot action: report the attacking
  player's threat at action start as lost, and the receiving opponent's threat
  at the recovery endpoint as gained. These are separate descriptive estimates,
  not a fitted turnover model, a measure of tackling skill, or an additive
  defensive rating. Do not equate loss with any failed dribble/pass.
- Loose balls without a confirmed owner, out-of-play and restart actions,
  shots and invalid coordinates are not treated as confirmed losses.
- The regular statistical-match dribble endpoint can remain stationary even on
  a successful take-on. The reporting code does not invent a displacement or
  use contact-shadow outcomes as ground truth.

CLI for ordinary match exports:
`python -m stats.report_xt report.json xt_grid.json scored.json`.
For a JSON export of bounded physics actions add `--home TEAM --away TEAM`
using the exact canonical team keys. No grid is bundled or fetched by this code.

## Further work (not part of this PR)

1. Full-match authoritative carry/dribble start and end locations and possession
   changes, including confirmed recovery identity and location. The statistical
   feed does not yet support accurate full-match carry/loss/recovery valuation.
   Validate on real exported matches first; keep the physics as the source of truth.
2. Open-play xG: verify body-part mapping and complete pre-shot context before
   using an advanced model; never add shot results to the predictors.
3. Post-shot xG: only use actual authoritative shot trajectories and keeper
   outcomes, not mismatched shadow outcomes.
4. Assisted xG: verify final-pass-to-shot linkage, including deflections and
   changes of possession.
5. Player ratings: checked on real players, see
   [PLAYER_RATING_VALIDATION.md](PLAYER_RATING_VALIDATION.md). A scale for each
   position on the engine's own matches is still to do.

Tests are software behaviour tests, not real-world benchmarks. Synthetic
coordinates and confirmed holders test orientation, identity, zero progress,
missing possession, and recovery attribution. They do not establish the model's
accuracy on live full matches.

## Implementation checklist (26 December 2026)

### 1. Engine foundations
- [ ] Fix existing Mainn test failures separately: 11 failures, 2 errors and 1 unexpected success at the PR #49 baseline. Do not weaken assertions to hide regressions.
- [ ] Establish authoritative full-match movement and possession before using physical action values. Reuse existing carry/touch mechanics; never substitute contact-shadow outcomes or invent coordinates.

### 2. Full-match possession analytics
- [x] Separate pass, dribble and carry xT reporting (PR #49).
- [x] Score bounded physical actions and confirmed possession changes (PR #49).
- [ ] In match/build_up.py, distinguish beating a defender from actual ball displacement; record authoritative start/end and holder only when available.
- [ ] In match/reporting.py, expose actual carry and recovery events with canonical player IDs and chronological ordering.
- [ ] In stats/xt.py, prevent overlapping take-on/carry displacement from being counted twice. Keep missing movement distinct from measured zero movement.
- [ ] Attribute losses/recoveries only on confirmed opposition control; exclude unresolved loose balls and restarts. Recovery value is not danger prevented.
- [ ] Extend tests/test_xt.py and full-match integration tests: both pitch directions, retained possession, turnovers, missing data, no double counting and unchanged passing-only xT.
- [ ] Audit exported matches for coverage, event ordering and possession consistency. Compare fixed-seed baseline and candidate; reporting-only changes must not change gameplay or RNG. Any physics integration requires its own reviewed gameplay change.

### 3. Rating model and later analytics
- [ ] Integrate frozen PlayerRank V7c using the exact training feature definitions, including passing-only xT. Held-out team winner accuracy: 83.63%; not individual rating accuracy.
- [ ] Validate individual ratings and scale separately; do not retrain V7c merely to add reporting metrics.
- [ ] Validate advanced open-play xG inputs, assisted xG linkage and authoritative post-shot xG.
- [ ] Evaluate enhanced possession features in a separate future model only after reliable full-match data and held-out validation exist.

Keep changes minimal, reuse existing mechanics, and separate reporting changes from gameplay changes. No new dependencies unless necessary.
