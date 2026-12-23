# Batch 2B: initial sampling audit

Source commit: f5591b8c9591b0266bcff694581ea78782af44ff. Reanalysis of benchmark_compare_360_100.json engine_rows grouped by fixture and seed, preserving action order. No new simulation executed.

| Action ordinal | Attempts | Nearest opponent <4m | Backward (>2m negative advance) | Completed | Mean nearest opponent (m) |
|---|---:|---:|---:|---:|---:|
| 1 | 27 | 0 | 19 | 27 | 13.19 |
| 2 | 27 | 0 | 24 | 19 | 16.27 |
| 3 | 24 | 5 | 10 | 20 | 12.14 |
| 4 | 22 | 0 | 11 | 21 | 12.63 |

All five close-pressure attempts occur at ordinal 3. First two ordinals account for 43/64 backward passes. Engine.py physical validation requires kickoff (858–875), initializes stationary compact shapes with opponent kickoff exclusion (326–348), and selects immediate short passes with release clearance and positive lane-margin shortlist (876–902). The sample is not representative open play. Lane filtering can affect receiver direction but cannot directly change the current passer's nearest opponent distance; it can change subsequent possession geometry. Causal contributions remain unmeasured. Visible-only StatsBomb opponents can bias nearest distances upward, not explain the engine's much larger distances by themselves.

Reference: committed STATS_BOMB_360_PASS_BASELINE.csv and STATS_BOMB_360_PASS_SOURCE.json, https://github.com/statsbomb/open-data. 1684 filtered ground passes, 866 within 4m versus 5/100 engine. CSV lacks start/end coordinates, so direction requires joining original event IDs to source events. Do not invent directional targets.

Next controlled diagnostic: compare identical kickoff seeds at longer caps, record stop reasons and ordinal distributions, then use separately labelled established-possession scenarios and log candidate direction before and after clearance and lane filtering. Compare actual holder and ball positions at decision/release and defender motion. No production change justified yet. Full root-cause experiment remains pending.
