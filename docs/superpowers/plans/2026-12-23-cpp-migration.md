# C++ Migration Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:executing-plans to work through a phase task by task. Steps use checkbox (`- [ ]`) syntax.

**Status:** approved by the user on 23 December 2026. **Do not start phase 5 until biomechanics is merged and the baseline is stable** (phases 1 to 4 done).

**Goal:** a simulation engine in C++, with Python as its testing, drawing and development interface, that keeps today's physical behaviour.

**Aim:** a native, optimised C++ engine, "not simply a translated Python engine".

**Approach:** redesign how each part calculates, not what it means. The user's words: "don't blindly translate 11,700 lines of Python into C++. Preserve the mechanics, simplify the implementation and optimise how calculations are performed."

**Evidence:** `docs/PERFORMANCE_AUDIT_2026-12-23.md`. **Tools:** C++17 (gcc, clang or Microsoft's compiler), called from Python through `ctypes`. No new dependencies.

## The order

| Phase | Task | Finished when |
|---|---|---|
| 1 | Finish and merge biomechanics | The live branch is in `Mainn` |
| 2 | Resolve full-body crashes and significant contact failures | Full-body passages finish, and the list below is cleared |
| 3 | Freeze feature development | The user calls it |
| 4 | Establish behaviour and performance baselines | Both are recorded and stable over two runs |
| 5 | Migrate expensive forecasting | Forecasts pass the checks below |
| 6 | Migrate movement, biomechanics and collision physics | Bodies move and collide in C++ |
| 7 | Migrate ball physics and the simulation loop | A whole tick runs without Python |
| 8 | Validate accuracy and benchmark performance | Every check passes on the whole engine |
| 9 | Remove redundant Python | No mechanic exists twice |
| 10 | Resume features in C++, starting with the decision-making redesign | |

## Rules

- **Behaviour, not digits.** Tiny rounding differences that change nothing physical or in play are fine. Do not spend time chasing them.
- **A difference must still be explained** if it is over the limits below. "Floating point" is a cause to show, not to assume.
- **Repeatable.** The same build with the same seed always plays the same. Without this, bugs cannot be reproduced.
- **Same detail, same 240 ticks a second, no artificial outcomes.**
- **Python is the frozen reference until phase 9.** The C++ engine never falls back to it, and it is not kept up to date.
- **Constants stay in Python until phase 9**, and the build turns them into a C++ header, so no number is typed twice.
- **Fixes go into C++ only.** Each is listed in this plan with the difference it makes, so the checks expect it. The Python changes only when its baseline is wrong enough that comparing against it means nothing; the affected baseline is then recorded again.
- **No mechanic changes hidden in a move.** A bug found is fixed in its own commit.
- **Precision never holds up speed or progress.** The limits below are there to catch mistakes, not to polish digits.
- **Decision-making is not migrated.** It stays in Python as it is until its planned redesign, which is written directly in C++.

## How we know behaviour is preserved

Two runs that differ in the last digit drift apart, because one contact slightly earlier changes what follows. So `same.py`, which wants identical results, stops being the test once C++ is in use. Three checks replace it.

| Check | What it compares | Limit (starting points, to be fixed in phase 4 before any C++ runs) |
|---|---|---|
| **One step** | One tick from the same starting state, over thousands of recorded states | 0.1 mm, 0.1 km/h |
| **One movement** | A second of running, turning, stopping or ball flight with no contact | 1 cm, 0.1 km/h |
| **Outcomes** | Who falls, wins the ball or fouls, and how fast bodies move, over many seeds of each scene | No further from Python than Python is from itself on another set of seeds |

As well:
- the research benchmarks in `docs/TESTING_STANDARD.md` pass with their ratings and tolerances unchanged;
- movements are watched side by side with `tools/viz/draw.py`, judged from the broadcast camera.

A tick is 1/240 s, so 0.1 mm every tick is already 2.4 cm a second: small enough to catch a wrong formula, loose enough to allow single-precision numbers, which are only good to about 0.008 mm at the far end of the pitch. 1 cm matches the contact overlap already accepted.

**Never widen a limit to pass.** If one looks wrong, stop and take it to the user with the evidence.

## Phases 1 to 4: before any C++

**Phase 2, known so far**
- [ ] `Invalid reaction step or active intent` stops every full-body match (`movement/player.py:127`; cause in the audit).
- [ ] Contact on the live branch costs 2.1 to 2.4 times `Mainn`: make it cheaper, or decide it is worth it.
- [ ] `test_limbs_tangled_in_a_pile_come_free_no_faster_than_limbs_move` fails on `Mainn`: a limb reaches 237 km/h against a limit of 126.
- [ ] `test_a_slide_seen_early_enough_is_stepped_out_of_the_way_of` fails on `Mainn`.
- [ ] Any other failure is fixed, or written down with why it is acceptable. The whole suite has not been run for this plan.

**Phase 4**
- [ ] **Give both engines the same random numbers.** Python seeds a fall from the player's exact position (`movement/player_falls.py`) and a jump's arms from its launch time (`body/arms.py`), so a rounding difference would draw a completely different fall. Before recording, seed them from the match, the player, and which fall or jump of theirs it is, with one small integer generator (SplitMix64) written the same way in both. A test pins its first ten draws. This changes individual falls once, on purpose; the outcome check confirms that the overall pattern stays.
- [ ] Record at least 2,000 single ticks (state before, state after) across running, stopping, turning, jumps, falls, slides, shielding, piles and ball contact. They go in `tests/data/`.
- [ ] Record outcomes for each scene over two separate sets of seeds, and fix the outcome limits from the difference between the two.
- [ ] Add full-body `midfield_possession` and `deep_build_up` passages. The ones in `same.py` run with the body module off.
- [ ] Record times with `tools/checks/cost.py` and fill in the first row of the results table.
- [ ] Tag the commit `python-baseline`.

The audit's two cheap Python savings are worth adding before the tag. They make every check in this plan quicker to run, and they already show the design the C++ should have.

## What moves

Lines of Python on the live branch (`68b9cbc`). This is what gets replaced, not how much C++ to expect.

| Phase | What | From | Lines, about |
|---|---|---|---|
| 5 | Movement forecasts | `movement/stepping.py` | 380 |
| 6a | The stride | `body/` except `anatomy`, `style`, `arms`, `hands`, `shape` | 2,860 |
| 6b | Building bodies | `body/`: `arms`, `hands`, `shape`; `physics/zones.py` | 1,090 |
| 6c | One player's tick | `movement/`: `player*`, `pose`, `jump`, `dive`, `hands` | 1,860 |
| 6d | Collisions | `physics/`: `contacts`, `solid`, `arms`, `hands`, `falling`, `dives` | 1,540 |
| 7a | Ball | `ball/` except `paths` and `__init__` | 1,650 |
| 7b | The simulation loop, and what players do with the ball | `physics/`: the rest except `constants`, `frame`, `settings` | 1,890 |
| 10 | Decisions and match flow, redesigned | `match/`, `passing`, `defending`, `duels`, `tactics` | 3,350 |

- **Body parts come early.** Collisions use the body-part shape in `ball/contact.py`, so that shape and its touching tests move in 6b, ahead of the rest of the ball.
- **7b includes the physical what-ifs** (`reach`, `duel`, `carry`, `tackles` and the like). They work out what is physically possible. Choosing between them is decision-making, and stays in Python until phase 10.
- **Staying in Python:** tests, tools, benchmarks, the season, squads, attributes, and what is worked out once per player before a match.

## What to do differently in C++

| Python today | C++ |
|---|---|
| Rebuilds bodies for every question: 3 times per player per tick on the live branch | Build once per tick, only the parts asked for, and share it |
| Works out stride timings about 200 times per player per tick, 99% of them repeats | Once per tick, kept with the player |
| About 73 object copies and 103 body parts checked per player per tick | Plain structs changed in place, checked once on the way in |
| 43-53% of forecasts repeat an earlier one | Work out each forecast once and share it |
| Poses the body a second time to find how fast parts move in contact | Work out speeds from the joints, if the one-step check agrees |
| Goes in and out of Python for each function | One call per tick, or per what-if |

Not worth doing yet: grouping players by area. It would save about 2% today. Measure again after phase 7.

## Built for speed

**Target:** a full 90 minutes, with contact and decisions, in **under 10 minutes** on a 4-core machine, and 5 as a stretch. That is about 0.46 ms a tick for everything. It is a goal, not a forecast: nothing measured yet shows it can be reached.

In the order they should pay off:

| | What it means here | When |
|---|---|---|
| **Eliminate redundant calculation** | The table above. The largest saving, and it helps everything after it | Every phase |
| **Fewer calls from Python** | One call for a whole forecast in phase 5, and for a whole what-if or run of ticks by phase 7. Python never sits inside the loop | From phase 5 |
| **Contiguous memory** | Players, gaits and body parts in fixed-size arrays, with no allocation during a tick. What is read every tick sits together; names, styles and history sit apart | Laid down in 5, used by all |
| **Compiler** | `-O3`, link-time optimisation, and relaxed rounding where the checks still pass. Missing values are flags, not NaN, so nothing blocks this. Checked against plain `-O2` each time | From phase 5 |
| **SIMD** | Several forecasts, or many body-part distances, worked out at once. Good for repeated sums on arrays; poor for the stride, which is full of decisions | 5 for forecasts, 6d for collisions |
| **Threads** | What-ifs side by side, since none affects another, and separate matches on separate cores. Results are gathered in a fixed order, so the same seed still plays the same | 7 |

- **Not threaded:** contact, because each push depends on the one before; and probably players within a tick, because handing out the work may cost more than it saves. Measure before deciding.
- **Single precision** only where a profile shows it helps. Clock time stays a whole number of ticks.

**Profile after every phase**, and write down: the time per scene, the five most expensive functions, how often Python and C++ cross, and what to do next. If a phase shows the 10-minute target is out of reach, say so then, with the reason.

## Layout

- `native/` holds the C++, in folders named like the Python: `native/movement/stepping.cpp`, `native/body/gait.cpp`.
- `native/build.py` builds one library on first use, named from a checksum of its source. Without a compiler it stops and says what to install.
- Functions Python calls are `extern "C"`. No C++ exception crosses into Python: a function returns an error code, and Python raises the same `ValueError` as today.
- Python reads the state through a view, so tests and drawings still see `player.position`.

## Phase 5 in detail

Forecasts are 27-37% of planning in the audit's two passages. On the old branch one second of forecast took 63 µs in C against 905 in Python. **Estimate:** planning 1.3 to 1.5 times faster.

### Task 1: the build

**Files:** create `native/build.py`, `tests/test_native.py`; modify `.gitignore`, `README.md`.
**Produces:** `native.build.library() -> ctypes.CDLL`, cached.

- [ ] Write `tests/test_native.py`:
  - `test_library_is_built_once`: two calls give the same object, and a second process builds nothing.
  - `test_changed_source_is_built_again`: a changed source gives a new file name.
  - `test_no_compiler_says_so`: with `CXX=/nowhere` and no earlier build, a `RuntimeError` containing `C++ compiler`.
  - `test_broken_source_shows_the_compiler_error`: the compiler's own text is in the message.
- [ ] Run `python3 -m unittest tests.test_native`; it fails because `native` does not exist.
- [ ] Write it. `utils.load_c` on `claude/eager-newton-vht8gu` shows the pattern: build in a temporary folder, then move into place. Flags `-std=c++17 -O3 -flto -shared -fPIC`. `NATIVE_CHECKS=1` adds `-g -fsanitize=address,undefined`.
- [ ] The tests pass. README says a C++ compiler is needed. Commit.

### Task 2: the forecast

**Files:** create `native/movement/stepping.hpp`, `native/movement/stepping.cpp`; modify `movement/stepping.py`, `tests/test_movement.py`.
**Produces:**
```cpp
struct Motion { double x, y, vx, vy, facing; };
struct Intent { double x, y, facing, ready_at, expected_at; double arrival[2], watch[2]; unsigned has; };  // has: which optional values are given
struct Limits { double top, accel, brake, turn_rate, side_speed, back_speed, lateral_accel, falloff, turn_slow, brake_taper, load, coast, stops; unsigned has; };
// One step, used by forecasts now and by the player's tick in phase 6. 0, or an error code.
int step(Motion&, const Intent& active, const Intent* pending, double time, double dt, const Limits&, bool& switched);
```
and, for Python, `forecast` (every row or only the last), `forecast_many` (a list of them in one call) and `arrival` (stops as soon as the target is reached).

Python's `step_reacting_player`, `step_player_si`, `travel_facing`, `_movement_samples`, `predict_player_movement` and `player_arrival_time` keep their names, arguments and results, and call these. Their old bodies move to `tests/reference/stepping.py`, which only tests use, and go in phase 9.

- [ ] Record 400 forecasts from Python with fixed seeds, at least 10 each of: a standing start, a flat-out reversal, passing through a target, a target already reached, a watched point, an intent becoming ready mid-tick, `load=0`, `stops` set, `brake_taper` set and unset, a touchline, refused input.
- [ ] Write `test_forecasts_match_the_baseline`: all 400 within the one-step and one-movement limits, with the same error messages. It passes on Python first.
- [ ] Write the C++. The old `stepping.c` is a guide to the mechanics, but lacks `stops`, and its tricks for matching Python's rounding are not needed.
- [ ] Remember repeated forecasts, so an identical question is answered once.
- [ ] Send the forecasts planning asks for together through `forecast_many`, and measure it with and without SIMD. Keep SIMD only if it is clearly faster.
- [ ] `test_prediction_work_bound` counts calls to a Python function that no longer runs. **Ask the user first**, then have it check that one second is 240 steps and over 10,000 steps is refused.
- [ ] Run `test_movement` and `test_native`, then `test_movement` with `NATIVE_CHECKS=1`, `LD_PRELOAD=$(c++ -print-file-name=libasan.so)` and `ASAN_OPTIONS=detect_leaks=0`.
- [ ] Run the outcome check on two passages, fill in the results table, commit.

**Then stop and report:** how long it took, the speed-up, and a first grounded estimate for phases 6 and 7. Their task lists are written then.

## Phases 6 to 9

- **Each lettered part of 6 and 7** is its own branch and passes the one-step and one-movement checks, the tests for its topic and a run with memory checks on. A scene over 10% slower means stopping to say what that buys.
- **Random numbers** come from the shared generator of phase 4, so the same fall can be compared in both engines. Draws made outside a tick, such as a strike's error, are made in Python and passed to both.
- **Tests that look inside.** `test_contacts` watches `PhysicalPlayer.pushed` and `_fall`; the tick returns a list of pushes and falls instead. Values that tests change (`PHYSICS_DT`, `SKIN_GRIP`, `CLOTH_GRIP`) become arguments.
- **Phase 8** repeats every check on the whole engine, with the relevant tests, and re-measures the audit's scenes. The 30-match benchmark is not used.
- **Phase 9** deletes the replaced Python, `tests/reference/` and the generated header, whose constants become ordinary C++. `python-baseline` keeps the old engine if it is ever needed.

## What to expect

Clock only, 22 players running, nobody touching. **All estimates.**

| After | 90 minutes | Based on |
|---|---|---|
| Today | 19 hours | today's measured cost per tick |
| The two Python savings | 10.5 hours | the cost per tick measured in a scratch copy |
| Phases 5 and 6 | in between | time is still lost going in and out of Python |
| Phase 7, if it were only translated | about 45 minutes | everything speeding up 14 times, as forecasts did in C |
| Phase 7, as designed here | not known yet | the target is under 10 minutes with contact and decisions |

The 45 minutes leaves out contact and planning. Planning matters most: the audit counted 14 to 34 simulated seconds per second played, so sharing and threading what-ifs decides whether the target is met. Phase 5 gives the first real evidence.

## Risks

| Risk | Answer |
|---|---|
| "Close enough" hides a real change | Limits fixed before any C++ runs, and never widened to pass |
| Simplifying drops a mechanic | One-step check on every kind of movement; drawings compared side by side |
| Two engines to maintain | Fixes go into C++ only; the Python is a frozen reference, deleted in phase 9 |
| Memory errors, which C++ may not report | A run with memory checks in every part |
| Harder for a new developer to debug | Same names and folders as the Python; tests and drawings stay in Python |
| The freeze drags on | A report after every part. The engine works after each one, so any is a safe place to stop |

## Results

| Phase | Date | Commit | `spread 22`, ms | `pairs 6`, ms | Two passages, s | One step | One movement | Outcomes |
|---|---|---|---|---|---|---|---|---|
| 4 (baseline) | | | | | | | | |
| 5 | | | | | | | | |
