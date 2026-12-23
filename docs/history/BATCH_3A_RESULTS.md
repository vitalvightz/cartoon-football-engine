# Batch 3A: physical pre-pass possession phase

## What changed

`engine.py` now runs a one-second controlled possession phase before pass selection in bounded physical validation. The carrier stays on the ball while players advance on the existing shared physical clock. Player movement uses `PhysicalPlayer.target` and `PhysicalPlayer.advance`, player-specific movement limits, and the existing reaction cues and tactical instructions.

The phase estimates which defenders can reach the carrier within the assessment window, using `movement.player_arrival_time`. The tactical press intensity sets one to three closing slots; an active assigned defender is preferred if reachable. Other defenders move toward their existing physical shape targets. Up to three attacking teammates receive support targets; remaining players go to their existing shape targets. These are movement targets, not forced player positions or guaranteed pressure distances.

The phase holds the ball only while the integrated carrier remains within the 1.2 m control radius. It then rebases the held ball at the advanced physical clock, preserving player velocity and clock continuity for the existing pass solver. Pass physics, release clearance, lane-margin filtering, and receiver scoring are unchanged.

On the normal physical validation path, the first pass remains the legal kickoff pass. The possession phase begins after that release. `physical_scenario` is a diagnostic-only open-play setup used for the four controlled field zones; it does not change normal match kickoff or legacy match execution.

## Validation

- Full unit suite: `python -m unittest -v test_ball_state` — **192 tests passed** (171.903 s).
- Legacy regression: **30 matches**, 24,435 passes, 21,264 completed (**87.02%**). This matches the pre-change legacy baseline of 87.02%.
- Benchmark: `python benchmark_batch3a_possession.py` — paired baseline and possession-phase runs using seeds 0, 1, and 2 in four controlled scenarios. Raw pass events, per-decision player states/targets, filtering stages, and run runtimes are in `benchmark_batch3a_possession.json`.
- Static checks: `python -m py_compile benchmark_batch3a_possession.py engine.py test_ball_state.py` and `git diff --check` passed.

## Paired results

Each row has three matched fixture/seed runs and a four-pass upper bound. An attacking-third phase run ended at a restart, so it produced 11 rather than 12 phase attempts. Direction uses the engine's pass event label. Pressure is nearest defender distance at the pass event. Spacing is the mean of each player's nearest teammate distance at pass-decision snapshots. Possession duration uses the paired baseline's first pass start as the common start, so the candidate's initial one-second hold is included.

| Scenario | Mode | Attempts | Completion | Mean nearest defender | Under 4 m | F / B / S | Mean teammate spacing | Mean possession duration | Runtime |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Deep build-up | Baseline | 12 | 11/12 (91.67%) | 8.81 m | 0 | 3 / 6 / 3 | 11.98 m | 6.753 s | 19.027 s |
| Deep build-up | Phase | 12 | 10/12 (83.33%) | 6.89 m | 1 | 6 / 5 / 1 | 12.21 m | 10.596 s | 19.895 s |
| Midfield | Baseline | 12 | 12/12 (100%) | 9.94 m | 0 | 5 / 7 / 0 | 14.07 m | 5.904 s | 19.420 s |
| Midfield | Phase | 12 | 10/12 (83.33%) | 7.33 m | 2 | 3 / 6 / 3 | 13.70 m | 10.425 s | 24.139 s |
| High press | Baseline | 12 | 10/12 (83.33%) | 9.30 m | 5 | 3 / 7 / 2 | 15.17 m | 16.292 s | 27.422 s |
| High press | Phase | 12 | 12/12 (100%) | 7.68 m | 4 | 2 / 10 / 0 | 14.67 m | 11.199 s | 22.462 s |
| Attacking third | Baseline | 12 | 12/12 (100%) | 9.39 m | 0 | 5 / 7 / 0 | 16.68 m | 5.904 s | 19.509 s |
| Attacking third | Phase | 11 | 7/11 (63.64%) | 6.68 m | 3 | 5 / 5 / 1 | 13.97 m | 12.724 s | 23.068 s |

Across all scenario attempts, baseline completed 45/48 (93.75%) and the phase completed 39/47 (82.98%), a 10.77 percentage-point decrease. The phase improved the high-press cell by two completions but had lower completion in the other three small cells. Mean pass distance fell from 15.69 m to 11.16 m. Selected directions were nearly unchanged: baseline F/B/S = 16/27/5; phase = 16/26/5. This sample does not show a general completion benefit.

### Overall pressure distribution

| Nearest defender band | Baseline attempts | Completion | Phase attempts | Completion |
| --- | ---: | ---: | ---: | ---: |
| 0–2 m | 2 | 0/2 | 8 | 8/8 |
| 2–4 m | 3 | 3/3 | 2 | 1/2 |
| 4–6 m | 3 | 3/3 | 10 | 6/10 |
| 6 m+ | 40 | 39/40 | 27 | 24/27 |

These denominators are too small to support stable completion estimates, particularly in the 0–4 m bands. The phase increased the sample share below 4 m from 5/48 (10.4%) to 10/47 (21.3%).

### Defender motion and option filtering

Closing speed is relative defender velocity projected toward the carrier at each pass decision; positive values mean closing. The report includes every outfield-defender snapshot in the raw file, not just the nearest opponent. Snapshot closing is not a continuous trajectory measure.

| Scenario | Baseline mean closing speed | Baseline snapshots closing | Phase mean closing speed | Phase snapshots closing |
| --- | ---: | ---: | ---: | ---: |
| Deep build-up | +0.56 m/s | 47.5% | −0.20 m/s | 18.3% |
| Midfield | +0.43 m/s | 44.2% | +0.25 m/s | 42.5% |
| High press | +0.83 m/s | 41.7% | +1.14 m/s | 58.3% |
| Attacking third | +0.49 m/s | 45.0% | +0.61 m/s | 47.3% |

Forward candidate counts summed over decisions were baseline **132 before → 115 after release clearance → 50 after lane shortlist → 16 selected**. With the possession phase they were **123 → 118 → 47 → 16**. Thus, in this run, most forward-option loss still occurs at lane shortlisting. Candidate totals repeat across decisions and are not independent pass attempts. The phase did not increase the number of selected forward passes. Summed match runtime was 85.378 s baseline and 89.564 s phase runs; these are measured process timings and vary with host load.

## Committed real-world evidence

The committed StatsBomb 360 CSV contains 1,684 eligible passes, with 1,602 completed (95.13%). The prior independent bucket calculation in `BENCHMARK_COMPARE_360_RESULTS.md` reports:

| Nearest visible opponent | Attempts | Completion |
| --- | ---: | ---: |
| 0–2 m | 315 | 279/315 (88.57%) |
| 2–4 m | 551 | 520/551 (94.37%) |
| 4–6 m | 350 | 340/350 (97.14%) |
| 6 m+ | 468 | 463/468 (98.93%) |

The engine metric uses full simulation defender positions; the real-world metric uses visible opponents in StatsBomb freeze frames. The engine's pass selection also screens candidates before attempts, whereas the real-world data records eligible attempted passes. The real-world sample is therefore context, not a calibrated target for this controlled experiment. The committed CSV has no start/end coordinates, so it cannot validate direction. No pressure-distance or completion outcome was tuned to match these rates.

## Measured results versus engineering assumptions

Measured values are the paired runs and StatsBomb values above. The following are provisional engineering choices, not estimates taken from the research data: a one-second hold window; 1.2 m carrier control radius; 1.25 m reach radius; one to three pressers from `ceil(press intensity × 3)`; a 1.15 m closing target offset; three support slots at 6 m behind/ahead with 8 m lateral separation; and the player-limit formulas copied from `movement.step_player`. They need broader sensitivity testing before being treated as calibrated football behaviour.

## Limitations and remaining issues

- Only three seeds per scenario and four passes per run were measured. The phase changed later pass states, so the pair is controlled at initialization, not an action-by-action counterfactual after the first pass.
- The field-zone starts and tactical fixtures are constructed diagnostics. Only the high-press cell uses the fixture with the higher committed press tactic; the midfield, deep, and attacking-third cells use the lower-press fixture. No player is teleported to create pressure, but the open-play formations are initialized for this diagnostic.
- Defender motion is recorded at pass decisions, not every integration tick. It does not measure the full path or every moment of possession.
- Completion dropped in aggregate in this small sample and declined in three of four cells. The increased pressure and changed teammate spacing/options are observed together; this experiment does not isolate which caused the misses.
- The restart in one attacking-third phase run reduced that cell to 11 attempts. Pressure-band samples remain especially small.
- The default possession phase is limited to the bounded physical validation path (`physical_pass_limit`). Legacy match execution retains the existing 87.02% result. The result does not establish whether a longer possession window, more seeds, or natural in-match possessions would produce the same effects.

## Sources

- `engine.py`, bounded physical validation and `assess_physical_possession`.
- `movement.py`, player integrator, reach-time calculation, and attribute limit formulas.
- `passing.py`, unchanged release clearance and lane-margin logic.
- `BATCH_2B_SAMPLING_AUDIT.md` and `BATCH_2B_CONTROLLED_RESULTS.md`, previous diagnostic findings.
- `PHYSICS_AUTHORITY_AUDIT.md`, authority and integration notes.
- `BENCHMARK_COMPARE_360_RESULTS.md`, committed real-world completion buckets and comparison limits.
- `STATS_BOMB_360_PASS_BASELINE.csv` and `STATS_BOMB_360_PASS_SOURCE.json`, committed data and source provenance.
