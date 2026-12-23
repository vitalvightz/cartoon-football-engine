# Batch 2: StatsBomb 360 comparison methods

## Data and provenance

The real-world reference is `STATS_BOMB_360_PASS_BASELINE.csv`, derived from three Hudl StatsBomb open-data Euro 2020 matches. `STATS_BOMB_360_PASS_SOURCE.json` records match IDs, event/frame blob hashes, and filtering counts; `benchmark_statsbomb_360.py` records the extraction/filter logic. The reference has 1,684 eligible rows after those filters.

## Eligibility and measurements

Both sets include ground passes with length 0.486–30 m and assign pressure bands from nearest outfield opponent to the passer at release/event start. Bands are half-open: 0–2 m, 2–4 m, 4–6 m, and 6 m or more. StatsBomb completion is absence of a recorded pass outcome. Engine completion means the intended teammate retained control in its bounded physical pass action. Distances are passer-to-nearest-opponent; they do not measure the nearest defender to the ball lane.

The engine run uses the production physical pass path with a four-pass cap per match, varied fixture/seed pairs, and naturally occurring gameplay pressure. It does not deliberately place defenders. The benchmark records pass length, forward/backward/sideways direction, launch speed, first contact identity/type, actual holder, completion, failure category, and wall-clock runtime.

## Important comparability limits

StatsBomb 360 contains only visible freeze-frame opponents and applies source-script visibility/data filters. Engine simulation has full defender states, so its nearest defender may be one that would not be visible in a real freeze frame. The engine sample is restricted to bounded physical short ground passes and is not a representative full-match pass population. Its physical completion rule (control by intended receiver) also differs from event outcome coding. StatsBomb `under_pressure` is retained in the source CSV but is not used as the distance-band definition.

These distinctions can explain completion-rate gaps: visible-only nearest opponents can make recorded pressure appear farther away; event outcomes and simulated physical control classify borderline contacts differently; the bounded sample and fixtures/seeds alter pass mix. The comparison is descriptive, not evidence that engine outcomes should be tuned to the aggregate real-world rate.
