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
5. Player ratings: keep V7c fixed; validate the rating scale and individual
   player rankings separately from team winner classification.

Tests are software behaviour tests, not real-world benchmarks. Synthetic
coordinates and confirmed holders test orientation, identity, zero progress,
missing possession, and recovery attribution. They do not establish the model's
accuracy on live full matches.
