# C++ football engine performance after PR #33

The baseline is `Mainn` at `debade6f448dc8cad41c24307f5edd952888d38b`, after the PR #33 merge at `47242ed`. Measurements use Python 3.12.14 and GCC 14.2.0 on an AMD EPYC 9V74 Cloud VM. The VM exposes three logical CPUs with a cgroup quota of two CPU equivalents. The native library was warm and compiled with the repository's default flags except where stated.

## Workloads and method

`tools/checks/passages.py` uses the existing authoritative bounded-match entry point with connected body geometry enabled. It times five seed-1 single-action scenarios and a seed-1 kickoff sequence capped at three actions. The timed interval includes all work in `engine.match`, including initialization inside that call, forecasts, planner decisions, native simulation and Python output construction. Fixture and season construction, native compilation and output hashing are outside the passage timer. The batch wall clock includes fixture and season construction, hashing and process dispatch. Replay hashes cover the whole returned match result, including ball and player states, actions, incidents, contacts, restarts and stop reasons.

The native profile sampled instruction pointers from a userspace CPU timer and resolved the engine's symbols with GNU `addr2line`. Python's `cProfile` supplied call counts and inclusive timings through the Python entry point, including time inside native calls. The profile figures are diagnostic and were excluded from the benchmark. Symbol samples attribute time to the code executing at the sample and include math-library work in a separate bucket. Hardware cache-miss counts were unavailable.

## Passage timings

CPU seconds per seed-1 passage. The baseline and final columns use three warm measurements per scene. The steering-only column uses one full-matrix run. The first two columns differ by the steering change, and the last two differ by the tackle cull. The same three carry-heavy scenes also ran twice per intermediate build in interleaved order to check the tackle gain.

| Passage | Physical clock advanced (s) | Mainn (CPU s) | Steering only (CPU s) | Final (CPU s) | Speedup |
| --- | ---: | ---: | ---: | ---: | ---: |
| Deep build-up | 18.34 | 13.39 | 7.51 | 5.85 | 2.29× |
| Midfield possession | 6.99 | 10.16 | 5.80 | 4.13 | 2.46× |
| High press | 19.54 | 2.22 | 2.29 | 2.12 | 1.05× |
| Attacking third | 6.52 | 9.09 | 5.76 | 4.51 | 2.02× |
| Box possession | 5.84 | 8.15 | 5.14 | 4.09 | 1.99× |
| Kickoff | 24.15 | 22.17 | 13.48 | 9.99 | 2.22× |
| **Total** | **81.38** | **65.18** | **39.97** | **30.69** | **2.12×** |

The six passages used 53% less CPU time. The steering change cut the matrix by 39% and tackle culling cut the remaining time by 23%. The additional interleaved carry-heavy runs confirmed the tackle speedup at 18.06 to 15.09 CPU seconds for the three scenes together. Seed 1 high press chose a pass and showed little change. The other timed scenarios exercised carrying.

The 22-player spread tick cost stayed around 2.1–2.2 ms. The pair and crowd probes stayed around 1.2–1.4 ms with identical final-state hashes. The retained code speeds passage planning and tackle evidence, which the synthetic tick probes do not include.

Four additional full-body seed-0 passages matched complete replay hashes and took 47.49 CPU seconds on the baseline and 20.67 seconds on the final build. These covered high press, midfield possession, box possession and kickoff.

## Findings in cost order

1. **Steering forecast.** `runs_into` took 9.395 of 29.131 profiled seconds across midfield, attacking third and high press. It returned every predicted player to Python, constructed the posed body parts, and called back into native geometry per part. The query now sends trajectory samples once and returns the existing yes/no result. It uses the same movement grid, neutral poses and clearance formula. The original Python comparison handles near-tangent samples where floating-point rounding could matter.
2. **Swept challenge contact.** Referee evidence took 7.470 profiled seconds, including 6.347 seconds in narrow-phase `parts_meet`. A swept box encloses each interpolated part, including taper and the existing contact threshold. Disjoint boxes skip the expensive closest-point queries and the temporary collider records they construct. Candidate order, the swept solver and the rules for recording an incident are preserved.
3. **Shared clock and row conversion.** After the first two changes, calls through `Scene.ask` accounted for 3.916 of 14.013 profiled seconds. Python player row decoding accounted for 2.670 inclusive seconds across shared ticks and player predictions. Gait and pose construction, movement steps, limb solving and trig dominate the sampled native engine work. The post-change profile also spends 2.119 seconds evaluating carrying touches and 1.633 seconds tracing live passes. These figures have nested call paths and should not be added.
4. **Forecasts and geometry still used by planning.** The 2,130 calls to construct the Python-facing ball paths accounted for 0.096 profiled seconds. Materializing the sampled ball positions cost 0.283 seconds. Route alternatives, solo receptions and live receptions use different inputs, contacts or roles. A shared cache would need to distinguish these cases and the observer's replay behavior.

The separate native samples went from 72.7% to 52.7% in Python's executable, 15.4% to 29.4% in the engine library, and 8.2% to 14.1% in libm. These are shares of a shorter workload. The first two changes reduced total Python-profile function calls from 44.4 million to 17.0 million on the same three passages. Swept challenge takes 0.725 profiled seconds after culling, and steering forecast contact takes 0.811. These changes avoid work in Python and C++ using the existing geometry and clocks.

## Trials that stayed out of the engine

- **Allocation and cache locality.** A player row occupies 4,952 bytes, a posed body 7,704 bytes, and a sweep's inline fields 35,840 bytes on this build. Twenty-two sweep records alone take about 770 KiB before their event arrays. The steering change keeps its intermediate player rows and posed bodies in native memory, avoiding their Python copies. Reusing the body's scratch arrays inside the press gave inconsistent end-to-end gains. Six interleaved tick repetitions per build measured 2.45 to 2.52 ms for spread, 1.59 to 1.69 ms for pairs, and 1.26 to 1.37 ms for a crowd. The trial was reverted.
- **Row decoding.** An exact-byte cache for the awareness portion of a player row avoided repeated decoding but the paired midfield and high-press runs had mixed results. The four two-passage CPU totals were 6.50, 6.07, 7.03 and 7.40 seconds, with the cache in the middle two runs. This trial was dropped.
- **Compiler and SIMD.** GCC's existing `-O3` and LTO already optimize the scalar implementation. A host-specific `-march=native -ffp-contract=off` build on the scratch-reuse revision produced the same tick and passage hashes. Spread and pair medians changed from 2.39 and 1.63 ms to 2.36 and 1.60 ms. The crowd changed from 1.30 to 1.45 ms. The default flags remain in use. Short, conditional solves and libm calls dominate the sampled geometry work.

## CPU scaling and 90-minute estimates

The same six independent passages ran under the normal optimized engine. The table measures batch completion including process dispatch. Every worker count returned identical replay hashes.

| Workers | Batch wall (s) | Passage CPU total (s) | Throughput vs one worker |
| ---: | ---: | ---: | ---: |
| 1 | 31.10 | 30.33 | 1.00× |
| 2 | 16.30 | 29.14 | 1.91× |
| 3 | 16.42 | 30.54 | 1.89× |

Two workers nearly fill the VM's CPU quota. The third adds no measured throughput. These workers run independent passages. Within a passage, ticks depend on their predecessors and contact resolution can update both players. An OpenMP trial parallelized independent pose and mass setup before contact resolution, with errors collected before entering the ordered solver. In four runs per thread count, the median wall for the spread probe including warm-up was 1.57, 1.73 and 2.24 seconds at one, two and three threads. Pairs measured 0.47, 0.49 and 0.71 seconds. The crowd measured 0.41, 0.39 and 0.63 seconds. All tick hashes matched. The small crowd gain did not cover the spread and pair costs, so the native tick remains serial.

The measured one-worker batch advanced 81.38 seconds on the physical passage clocks, including recovery and restart movement where present. Extending that cost linearly to 5,400 seconds gives about **33.5 CPU minutes**. Perfect four-core division would give **8.4 minutes** under the same passage mix. As a separate workload, extending the 22-player spread probe at about 2.1 ms per 240 Hz tick gives **45 CPU minutes**, or **11.2 minutes** with perfect four-core division. The spread probe measures movement and contact through the shared tick. Both estimates depend on the workload mix and parallelism of a future continuous match. The four-core 10-minute target and 5-minute stretch target remain unverified. The measured runs use the existing bounded passages and tick scenes.

## Physical validation

- The six timed passages produced identical complete result hashes at each retained step. The 17 existing replay checks also matched, including the two statistical matches, the bounded passages and connected-body movement scenes.
- An additional differential check matched all 600 steering forecasts against the original loop in both body modes, including 222 predicted contacts. An exact tangency probe took the strict-comparison fallback in both body modes. A 1,200-case swept tackle comparison matched exactly, including all 343 contacts.
- `baseline.py check` produced identical text on both revisions. All 1,300 ball cases and 2,199 tick cases met the existing limits. The shared-clock check's maximum error against the older reference was 0.0416 mm and 0.0718 km/h. The inherited forecast miss remains 0.1011 km/h against 0.1 km/h. Eight longer movement samples show the recorded reference drift and pass its existing drift comparison.
- A 219-test focused run during the audit had 212 passes, two expected failures and five assertion failures. All five were reproduced on `Mainn` with the same values. The failing cases cover one standing-start carry and four body-contact benchmarks. On the final retained build, the 44 shared-clock, touch and tackle tests had 43 passes and the same standing-start carry failure. All checks used the existing limits.

## Reproducing the measurements

From a built checkout:

```sh
PYTHONHASHSEED=0 taskset -c 0 python3 tools/checks/passages.py --repeat 3
PYTHONHASHSEED=0 python3 tools/checks/passages.py --repeat 2 --workers 2
PYTHONHASHSEED=0 python3 tools/checks/passages.py --profile /path/to/passage.pstats midfield_possession attacking_third high_press
python3 tools/checks/baseline.py check
```

To run the timing tool against an earlier worktree, copy the script to that worktree's `tools/checks/`. Use the same `PYTHONHASHSEED` and Python version when comparing hashes. The native 240 Hz tick probes use `tools/checks/cost.py` with its reference normalization disabled for raw CPU measurements, 300 timed ticks per run and the existing scene warm-ups.

## Match report storage and memory optimisation

Following the Tier A tooling optimisations in PR #72, a real-match storage audit on `Mainn` (`c0cf981`) found:

- `action_events` was a 100% duplicate of `pass_events`, `shot_events`, and `dribble_events` (**51.0%** of `indent=2` / **49.2%** of compact JSON on Match 0).
- `pass_events[i].contact_shadow` accounted for **2.79 MB compact** (**88.6%** of `pass_events`, across 535/583 passes) and is only read inside `settle_shot` before `report()` returns.
- `json.dumps(s, indent=2)` in `main.py` added **+111%** formatting overhead over compact JSON.

### Implemented changes

- Removed duplicated `action_events` from `match/reporting.py` and added `stats.spadl.action_events(report)` to derive the exact same time-ordered view on demand (preserving legacy inline `action_events` when present).
- Added stdlib `gzip` sidecar offloading (`extract_diagnostics`, `attach_diagnostics`, `save_diagnostics`, `load_diagnostics`, `compact_report`, `save_game`, `load_game`) in `league.py` with atomic writes, extract-after-write safety, explicit errors for missing/mismatched sidecars, and lossless legacy-save migration.
- Updated `main.py` to persist compact JSON with sidecar diagnostics and skip rewriting the save file on read-only commands (`table`, `stats`).
- Kept `pass_events[i].physics` and `physics_shadow` inline for existing consumers and tests. No physics, locomotion, attributes, or gameplay behaviour changed.

### Measured results (5 real matches, Round 1 fixtures 0–4, identical seeds)

| Metric | Before (`c0cf981`) | After (`perf/match-report-storage`) | Change |
|---|---:|---:|---:|
| Mean single match size | 13.55 MB (`indent=2`) / 6.43 MB (compact) | 0.52 MB (hot, compact) | −96.2% / −92.0% |
| Single match, no `action_events` only | 6.43 MB (compact) | 3.27 MB (compact) | −49.1% |
| 5-match save size (main JSON) | 77.55 MB (`indent=2`) / 32.58 MB (compact) | 3.02 MB (compact) | −96.1% (25.7×) / −90.7% (10.8×) |
| 5-match sidecar diagnostics (`.json.gz`, lossless) | — (inline) | 2.05 MB | ~0.41 MB/match |
| 5-match combined disk size | 77.55 MB / 32.58 MB | 5.07 MB | −93.5% (15.3×) / −84.4% (6.4×) |
| Serialization (`dump`) | 24.460 s | 0.714 s | 34.3× faster |
| Loading (`load`) | 3.866 s | 0.379 s | 10.2× faster |
| Peak memory during simulation (`tracemalloc`) | 61.73 MB | 41.34 MB | −33.0% |
| Peak memory during `dump` | 368.50 MB | 6.05 MB | −98.4% (60.9× lower) |
| Peak memory during `load` | 368.50 MB (carried from dump) | 12.35 MB (standalone) | — |
| Simulation time (5 matches) | 417.281 s | 416.567 s | Unchanged |

Exact league table, scores, and `player_totals` SHA-256 hash matched between baseline and after runs.

### Full-season estimates (380 matches, linear extrapolation from 5 measured matches)

- Before (`indent=2`): ~5.86 GB; Before (compact): ~2.44 GB.
- After (main save only): ~196 MB; After (main save + all 380 gzipped sidecars): ~352 MB.

### PR #48 compatibility

Draft PR #48 (`stats/analytics.py:attach_analytics`) reads `report['action_events']`. After this PR merges, update that lookup to `stats.spadl.action_events(report)`.

### Deferred Tier B optimisations

These remain intentionally deferred so development stays focused on the physical foundations roadmap:

- Offloading `pass_events[i].physics` (~119 KB/match compact) once `test_ball_flight.py` reads diagnostics through the sidecar helper.
- Caching or batching `shadow_movement` / `plan_pursuit` work during full-match statistical simulations (dominated the ~417 s 5-match runtime).
- Optional binary/columnar storage format if full-season diagnostic archives ever exceed practical disk limits.

