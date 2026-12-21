# Batch 3B — replay, counterfactuals and expanded holdout

## Results

Replayed the eight Batch 3A failed phase passes from identical scenario/seed prefixes. Release snapshots, predicted candidates/margins, actual launch velocity, terminal ball position, first contact, touch chain and terminal holder are retained in the two raw JSON files. The original eight outcomes reproduce: six opponent controls, one opponent contact followed by teammate control, and one touchline exit without player contact.

The launch direction error against the selected intended target was **0.76–2.85 degrees** across the eight replays. Seven first contacts were player-foot contacts; the remaining event was a touchline exit. The ball endpoints show why completion failed: opponent contacts redirected the ball into opponent control, and one trajectory reached y=68.11 m. In the case with an opponent touch followed by teammate control, the engine correctly kept completion false because an opponent touched the pass first. Release telemetry records receiver and defender positions, velocity, orientation and movement targets; the contact events record the actual contacting player's position/time and velocity. These are release snapshots and contact observations, not complete player trajectories at every integration tick.

### Alternative forward candidates

Four failed release states had an unselected forward candidate in the actual lane shortlist. Each counterfactual replays the same scenario, seed and all earlier decisions from fresh state and RNG copies, makes the same original receiver-selection RNG draw, then substitutes one forward candidate. Runs stop after that pass.

| Scenario / seed / pass | Original candidate and margin | Forward alternative and margin | Result for alternative |
|---|---|---|---|
| Deep / 1 / 3 | Rude Ralph, +5.784 m | Perfect Peter, +1.274 m | Completed; intended receiver controlled |
| Midfield / 2 / 2 | Perfect Peter, +5.722 m | Goody Goody Gordon, +5.110 m | Completed; intended receiver controlled |
| Attack / 0 / 2 | Moody Mike, +0.500 m | Perfect Peter, +6.508 m | Failed; Pedro Pony intercepted |
| Attack / 0 / 3 | Goody Goody Gordon, +4.719 m | Perfect Peter, +4.191 m | Failed; Suzy Sheep intercepted |

This supports that the chosen receiver can matter in individual release states, but it also shows that a forward option with a larger margin can still be intercepted. Four cases do not justify changing the selector or lane filter, and no production change was made. Four other failures had no eligible unselected forward candidate in the lane shortlist, so a forward-candidate counterfactual was not available there.

### Expanded matched seeds

Five new seeds were run in each of four scenarios, paired baseline versus phase. Seeds 3–5 are exploratory; seeds 6–7 are reserved as holdout.

| Split | Mode | Attempts | Completed | Rate | Runtime |
|---|---|---:|---:|---:|---:|
| Exploratory (3–5) | Baseline | 48 | 47 | 97.92% | included in scenario totals |
| Exploratory (3–5) | Phase | 45 | 37 | 82.22% | included in scenario totals |
| Holdout (6–7) | Baseline | 32 | 29 | 90.62% | included in scenario totals |
| Holdout (6–7) | Phase | 32 | 27 | 84.38% | included in scenario totals |

Across all new seeds, baseline was 76/80 (95.00%) and phase was 59/77 (76.62%). The phase had three restart stops and fewer attempts. By scenario, baseline/phase were: deep 18/20 vs 14/18; midfield 20/20 vs 14/19; high press 18/20 vs 20/20; attacking third 20/20 vs 16/20. Combined runtime was **111.338 s baseline** and **118.915 s phase**. These bounded, constructed-zone chains are not representative match estimates. The holdout does not show an aggregate completion improvement and was not used to choose a code change.

## Root cause and decision

All eight selected passes passed the existing approximate lane shortlist, yet actual ball/player contact or a boundary determined the outcome. The lane margin uses sparse flight samples and predicted movement; it is a risk estimate, not a guaranteed open lane. Existing swept contact and boundary solvers then resolve the actual trajectory chronologically. Replay evidence does not identify a bug in those solvers, the launch direction, or the completion rule. The alternative tests reveal no consistent selection defect. **No fix was made**; preserving real interceptions and mistakes is the supported choice.

## Validation

- `python -m unittest -v test_ball_state`: **192 tests passed** in 49.243 s.
- Canonical legacy 30-match regression: **24,435 passes, 21,264 completed, 87.02%**, matching the prior reference.
- `python -m py_compile benchmark_batch3b_replays.py` and `git diff --check` passed.

## Real-world evidence and limitations

The committed StatsBomb 360 reference has 1,602/1,684 eligible ground passes completed (95.13%), with nearest-visible-opponent buckets documented in `BENCHMARK_COMPARE_360_RESULTS.md`. It supplies event-level pressure and outcomes, not continuous trajectories of all players. These constructed engine scenarios differ in state selection, defender visibility and pass selection; the reference is not a target rate and was not used to tune this experiment.

All original and expanded runs start from constructed open-play zone states and stop after at most four pass decisions. The counterfactual set contains only four release states with a viable alternative forward candidate. Per-tick receiver and defender paths were not recorded; actual contacts and release-time player snapshots are recorded. There is no confirmed defect and no justified production fix. Larger naturally occurring possession samples and continuous player-path telemetry remain future validation needs; no specific physical parameter is currently indicated for calibration.
