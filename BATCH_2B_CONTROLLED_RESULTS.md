# Batch 2B controlled diagnostic results

Source checkout: `aaa6c3d0b8d3c3f00ac1fdd2abf54e1a6202a6ac`. Instrumentation wraps `passing.physical_pass_options` and records its returned candidates plus the same engine lane shortlist calculation. No production module was edited.

## 1. Kickoff sampling and pass caps

Matched fixture/seed pairs: (0,0), (1,1), (2,2). Every run still starts from kickoff; only `physical_pass_limit` differs. Outcomes across limits are therefore matched by fixture and seed, but later pass ordinals naturally diverge when a restart/no-receiver stop occurs.

| Cap | Attempts / 3 matches | Completed | Completion | Direction: F / B / S | Close (<4 m) | Stops | Runtime |
|---:|---:|---:|---:|---:|---:|---|---:|
| 4 | 11 | 9 | 81.82% | 2 / 7 / 2 | 1/11 | pass_limit 2, restart 1 | 16.169 s |
| 12 | 27 | 22 | 81.48% | 8 / 17 / 2 | 3/27 | pass_limit 2, restart 1 | 40.992 s |
| 24 | 34 | 27 | 79.41% | 10 / 19 / 5 | 3/34 | no_short_receiver 1, restart 2 | 48.838 s |

*Exact per-run runtimes are in the raw JSON. Caps do not guarantee that many passes: restart ends a run, and the 24 cap also hit `no_short_receiver`. The three 4-cap sequences reproduce the initial ordinal pattern (only ordinal 3 was under 4 m). In longer sequences, close pressure also appears at ordinals 6 and 10, but remains rare.

## 2. Defender behaviour

Telemetry was sampled at each pass decision/release, across all outfield defenders then present. These are **decision-time snapshots**, not continuous trajectories. Closing speed is projected defender velocity toward the carrier; positive means closing.

| Cap | Defender snapshots | Mean all-defender distance to carrier | Under 4 m | Mean projected closing speed | Snapshots closing | Mean active-target distance |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 110 | 31.56 m | 1/110 (0.91%) | -3.61 m/s | 10/110 (9.1%) | 4.30 m |
| 12 | 270 | 30.83 m | 3/270 (1.11%) | -1.88 m/s | 70/270 (25.9%) | 5.52 m |
| 24 | 340 | 31.09 m | 4/340 (1.18%) | -1.41 m/s | 120/340 (35.3%) | 5.20 m |

At these snapshots defenders are generally far from the carrier and, on average, moving away along the carrier line. The share closing grows in longer possessions, so there is some active pressure, but the sample supports “mostly holding/returning to shape at release snapshots” more than continuous aggressive pressing. This cannot establish motion between decision snapshots or represent pressing tactics not sampled by these three fixtures/seeds.

## 3. Pass option filtering

Direction is attack-relative: forward/backward requires more than 2 m longitudinal displacement; otherwise sideways. Counts are **candidate options across decisions**, not pass attempts. Columns: before filtering → passed release clearance → passed lane shortlist → actually selected.

| Cap | Direction | Before | Clearance pass | Lane shortlist | Selected |
|---:|---|---:|---:|---:|---:|
| 4 | Forward | 18 | 17 | 3 | 2 |
| 4 | Backward | 22 | 19 | 12 | 7 |
| 4 | Sideways | 8 | 6 | 5 | 2 |
| 12 | Forward | 56 | 52 | 16 | 8 |
| 12 | Backward | 60 | 52 | 33 | 17 |
| 12 | Sideways | 11 | 8 | 7 | 2 |
| 24 | Forward | 72 | 66 | 22 | 10 |
| 24 | Backward | 70 | 59 | 38 | 20 |
| 24 | Sideways | 15 | 11 | 10 | 4 |

Forward candidates fail release clearance 1/18, 4/56, and 6/72 times at caps 4/12/24. Of those passing release clearance, lane filtering removes 14/17, 36/52, and 44/66. The remaining safe forward choices are not always selected: 1, 8, and 12 respectively are passed over by tactical receiver selection. Thus the largest measured reduction is lane shortlist filtering, followed by tactical choice among survivors; release clearance is a smaller contributor. In one matched decision the clear list was empty; production fallback used all options before lane filtering, and that decision had only a sideways candidate, so the forward counts above are unaffected.

This identifies where forward candidates disappear in this sample. It does not establish that lane filtering alone caused all backward passes: the option counts repeat across decisions, later positions are changed by earlier outcomes, and the decision weighting independently favours safety. Raw per-decision candidates, margins, selected receiver, and defender snapshots are retained in `benchmark_batch2b_controlled.json`.

## Sources and limitations

- `BATCH_2B_SAMPLING_AUDIT.md` identifies kickoff bias and the exact production decision sequence.
- `engine.py` physical validation block requires kickoff, then stops on pass limit, restart, or no short receiver.
- `passing.py` computes release clearance and lane margin; `engine.py` selects from clear/viable and safe options afterward.
- StatsBomb reference provenance is documented in `STATS_BOMB_360_PASS_SOURCE.json` and `BENCHMARK_COMPARE_360_METHODS.md`. StatsBomb’s committed CSV contains no event start/end coordinates, so it cannot supply pass direction; this experiment makes no direction claim about real-world data.

Only three matched fixture/seed pairs were tested. The “12” and “24” caps are upper bounds, not achieved denominators. All sampled matches start from kickoff and use the engine’s natural pressure; no pressure placements or established-possession states were constructed. Defender motion is summarized at pass decisions only. These findings are diagnostic and do not justify production changes or yet support population-wide conclusions.

