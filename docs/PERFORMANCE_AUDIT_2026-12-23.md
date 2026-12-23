# Engine performance audit, 23 December 2026

An audit only: no engine code was changed. Everything tried was tried in scratch copies.
**Measured** means timed on this machine. **Estimate** means worked out from measurements, or judged.

## In short

- A tick of the clock with 22 full bodies running costs **52 ms** on `Mainn` (measured). Real time needs 4.2 ms.
- A 90-minute match would take about **19 hours** for the clock alone (estimate), and more with decisions on top.
- Small Python changes make that clock **1.5 to 1.8 times faster** with players apart and **1.1 to 1.3 times** in contact, with bit-identical movement (measured).
- For whole matches, planning costs more than playing. One 2-second passage simulated **69 seconds** of what-ifs (measured).
- The old C branch is fast with players apart but gains **nothing in contact**. It has also fallen behind the Python it copies, so it should not be merged as it is.
- Two things to know before the live biomechanics branch merges: contact there costs **2.1 to 2.4 times** more than on `Mainn`, and full-body matches stop with an error on both branches.

## Ranked opportunities

| # | What | Evidence | Speed-up | Difficulty | Risk |
|---|---|---|---|---|---|
| 1 | **Build each body once, and only when asked** (with cheaper copies and remembered stride timings) | `Mainn` builds a full body for every player every tick, 47% of a tick. Stride timings are recalculated about 200 times per player per tick, 99% of them exact repeats | **Measured:** 1.5-1.8x running, 1.1-1.3x contact | Low: 153 lines added, 71 removed, mostly imports (this also covers no. 2) | Low: 17 of 17 runs in `same.py` identical |
| 2 | **Remember forecasts and standing bodies** while planning | 43-53% of movement forecasts and 40-65% of standing bodies are exact repeats | **Measured with no. 1, body module off:** 1.7x and 1.1x on two passages | Low: two decorators | Low for play, but one test must change (below) |
| 3 | **Stop the live branch re-posing bodies in contact** (`keep_apart`, `physics/solid.py`) | 48% of a contact tick there. Bodies are built 3.0 times per player per tick, against 1.0 on `Mainn` | **Estimate:** up to 1.9x in contact on that branch | Medium | Medium: contact results must stay the same. For that branch's own session |
| 4 | **Share forecasts between decisions** instead of re-simulating | 14 to 34 seconds simulated per second played. 29-34% of single movement steps repeat an earlier one exactly | **Estimate:** 1.2-1.4x of planning from exact repeats alone | Medium | Medium |
| 5 | **Fresh, small C kernels** for body building, then the stride | After no. 1, body building is 54% of a tick and the stride 27%. C alone gave 2.7x on the old branch | **Estimate:** 2-3x of the clock | High | High: two copies of the same mechanics that can drift apart. Only once the mechanics settle |
| 6 | **Work out contact movement without a second posing** (`Press.motion`) | 11-19% of a contact tick | **Estimate:** up to 1.1-1.2x in contact | Medium | Medium: the body differs after the push |
| 7 | **Run separate matches on separate cores** | Matches share nothing while they run | **Estimate:** close to one match per core. No single match gets faster | Low | Low |
| 8 | **Group players by area** (spatial partitioning) | Checking who sees whom is about 2.5% of a `Mainn` tick, 17% on the C branch | **Estimate:** 1.02x now, up to 1.2x after no. 5 | Low | Low. Not worth it yet |

Suggested order: let the live branch merge, redo no. 1 and no. 2 on top of it, settle no. 3, and leave C until the mechanics stop moving.

Nos. 1 and 2 are saved together as `docs/experiments/ONE_BODY_BUILD_EXPERIMENT.patch`. It applies to `Mainn` (`efe8e3b`) but not to the live branch, where several files conflict, so there it has to be redone.

## Conditions

| | |
|---|---|
| `Mainn` | `efe8e3bb40cd2779dd4597db3594a41154390064` |
| Live biomechanics branch | `claude/gracious-fermat-aweenn`, `64944fd` |
| C branch, never merged | `claude/eager-newton-vht8gu`, `65c3150` |
| Machine | 4 virtual cores, Intel Xeon 2.30 GHz, 15 GB, Linux 6.18 |
| Python | CPython 3.13.18, one process per run |
| Clock | 240 ticks a second. 90 minutes = 1,296,000 ticks |

- Figures are processor time inside `advance_tick`, without drawing or set-up.
- This machine's speed drifts by up to 40%, so times are scaled by a fixed piece of work done in between.
- Single runs still differ by 10-15%. Before-and-after figures are medians of 2 or 3 alternating runs.
- The scenes are in `tools/checks/cost.py`: `spread` (running apart), `pairs` (leaning on each other), `crowd` (all going for one spot).

## Where the time goes

22 players apart, starting from standing, `Mainn` (measured; shares overlap because one function calls another):

| Part | Share of a tick |
|---|---|
| Building bodies (`body_zones`) | 47% |
| Moving players (`PhysicalPlayer.advance`), mostly the stride (`step_gait`, 32%) | 43% |
| Copying immutable objects (`replace`) | 15% |
| How high a runner's hips ride (`running_level`) | 13% |
| Ball | 0.1% |

In six leaning pairs, building bodies is 45%, pair contact 30% (`push_apart` 26%) and moving players 27%.

**Repeated work and objects**, per player per tick (measured):

| | Calls | Exact repeats |
|---|---|---|
| `gait_timing` | 218 | 99% |
| `ankle_height` | 210 | 99% |
| `_frame` | 180 | 99% |
| `_running` | 148 | 99% |
| `placement` | 20 | 85% |
| Body parts created and validated | 103 | |
| Object copies | 73 | |

**Collision checks** are not very redundant. `meeting`, which finds where two parts touch, is called about 400 times per player per tick in contact, but only about 1% of those repeat. The waste is in posing bodies, not in comparing them.

**Decisions** (body module off, one passage each, measured):

| Passage | Processor time | Played | Simulated to plan and play it | Choosing the action | Carrying it out |
|---|---|---|---|---|---|
| Midfield possession | 11.8 s | 2.0 s | 68.8 s | 54% | 44% |
| Deep build-up | 9.3 s | 2.8 s | 39.3 s | 43% | 56% |

Each passage worked out 34,000 to 36,000 movement forecasts.

## How cost scales

**Players** (`Mainn`, measured): close to a straight line, with no crowd penalty at 22.

| Players | 1 | 2 | 4 | 8 | 11 | 16 | 22 |
|---|---|---|---|---|---|---|---|
| ms a tick, from standing | 2.7 | 4.9 | 9.3 | 17.7 | 24.3 | 34.0 | 48.9 |

At running speed it is 28-30 ms for 11 and 52 ms for 22. Standing still costs 1.5 ms a player. With the body module off, 22 players cost 0.5-0.6 ms in all, about a hundredth.

**Contact** (measured, 6 pairs = 12 players, ms a player):

| | Apart | In contact |
|---|---|---|
| `Mainn` | 2.4-2.7 | 2.4-2.8 |
| Live branch | 2.4 | 5.5 |
| C branch | 0.36 | 3.0 |

Contact looks cheap on `Mainn` only because it already builds every body. Once the rest is fast, contact sets the cost: on the C branch a player in contact costs 8 times one who is not.

**Tick rate** (measured to describe it, not proposed): a tick costs the same at any rate, so cost follows the rate exactly.

| Ticks a second | 120 | 240 | 480 |
|---|---|---|---|
| 8 running, seconds of work per simulated second | 2.5 | 4.9 | 9.9 |
| 3 pairs in contact | 2.2 | 4.7 | 9.6 |

## Drawing is separate

The engine draws nothing while it simulates. The only viewer in the repository is `tools/viz/draw.py`: a search of all 30 branches found no sandbox viewer, so none was measured.

| Drawing | Simulating | Posing, drawing and saving |
|---|---|---|
| `strip lone_hands_textbook` | 2.1 s | 1.4 s |
| `solid slide` | 8.4 s | 14.3 s |
| `solid tackle_ball` | 5.2 s | 16.8 s |
| `solid shield_rear` | 13.5 s | 19.1 s |

With `solid`, 59-76% of the wait is the picture, not the engine. Use `strip` when it is enough.

## The C branch

`Mainn` has no C. The branch has four pieces: the stride step (`movement/stepping.c`), hip height (`body/rise.c`), hands (`body/hands.c`), and the arms of a player near nobody (`physics/zones.c`).

| Scene (ms a tick, measured) | C on | C off, same branch | `Mainn` |
|---|---|---|---|
| 11 running | 3.8 | 10.5 | 28-30 |
| 22 running | 7.8 | | 51.7 |
| 6 pairs in contact | 35.9 | 36.1 | 31.3 |
| Crowd of 8 | 13.3 | 16.2 | 18.9 |

- The C itself makes that branch 2.7 times faster with players apart. The rest of its lead over `Mainn` comes from doing less work in Python and from older, simpler mechanics. The branches move players differently, so this is not like for like.
- It does nothing for pair contact, because no contact work was ported.
- The Python that the C mirrors has changed since (91 lines added, 29 removed on `Mainn`; more on the live branch). A trial merge conflicts in 8 files with `Mainn` and 13 with the live branch.
- Its best idea needed no C: build only what is asked for. That is no. 1 above. Copied over directly it made `Mainn` slower, because newer balance code asks for every body's weight each tick. It needed two extra fixes: share one body per tick, and look ahead only when a standing player needs it.

## A full 90 minutes

No full-body 90-minute match exists to time, so **all of these are estimates**: a measured cost per tick times 1,296,000 ticks, on one core.

| 22 players running, nobody touching, no decisions | ms a tick | 90 minutes |
|---|---|---|
| `Mainn` | 52 | 19 hours |
| `Mainn` with nos. 1 and 2 | 29 | 10.5 hours |
| C branch | 7.8 | 2.8 hours |
| `Mainn`, body module off | 0.5-0.6 | 11-14 minutes |

- **Contact** adds to this. On the C branch, 2 players always in contact would make it about 4.7 hours, and 6 about 8.5.
- **Decisions** add more. With the body off, play cost 3.3 to 5.9 seconds of work per second played, or 5 to 9 hours a match. With nos. 1 and 2 that is 2.9 to 3.5 seconds, or 4.4 to 5.2 hours.
- **Both together** cost about 13.5 seconds of work per second played on the C branch, or about 20 hours. This rests on two passages only.
- **A realistic target** after nos. 1 to 6 is 2 to 4 hours for the clock, plus some hours of decisions. Watching a full-body match live is out of reach without far more native code.
- The statistical match, which does not use this clock, takes about 3 seconds.

## Tried and ruled out

| | Result (measured) |
|---|---|
| PyPy 3.11 | No faster than normal Python on this code, even after a minute's warm-up |
| Cython on the unchanged files | Same movement, 7-17% slower |
| Building arms alone only when both feet are off the ground | No clear gain |
| Merging the C branch as it is | Conflicts, and its C no longer matches the Python |
| Lowering the tick rate or the detail | Ruled out by the brief |

## Two findings for the biomechanics session

1. **Full-body matches stop with an error.** All five `Mainn` passages end in `Invalid reaction step or active intent`; the two tried on the live branch do too. `movement/player.py:127` takes the intention a player has at the *end* of a tick and asks what it would do from the *start*. When that intention only becomes ready in between, the check refuses it. On the C branch, which split off earlier, the three passages tried all finish.
2. **Contact cost.** On the live branch six pairs cost 65.5 ms against 31.3 on `Mainn`, and a crowd of eight 45.2 against 18.9. That is well over the agreed 10%, so it needs a decision before merging: what does it buy, and can `keep_apart` pose bodies less often?

## What was checked on the patch

- `tools/checks/same.py`: 17 of 17 runs identical to `Mainn`.
- `test_gait` (40 tests) and `test_body_shape` (36): all pass.
- `test_movement` (57): one fails because of no. 2. `test_prediction_work_bound` asks for the same forecast 22 times and expects 22 full calculations, and now only the first is calculated. That test would need rewording. With no. 1 alone it passes.
- `test_contacts` (54): two fail, and both **already fail on `Mainn`** with the same values: `test_a_slide_seen_early_enough_is_stepped_out_of_the_way_of`, and `test_limbs_tangled_in_a_pile_come_free_no_faster_than_limbs_move` (a limb reaches 237 km/h against a limit of 126).
- The whole test suite was not run.
- Limits: scenes, not matches; one machine; the planning figures come from one starting seed.
