# C Migration Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:executing-plans to work through a stage task by task. Steps use checkbox (`- [ ]`) syntax.

**Goal:** a simulation engine that runs in C, with Python as its testing, drawing and development interface, playing out exactly as the Python engine does today.

**Approach:** move one part at a time, prove it identical, and delete its Python in the same branch. The clock loop moves last of the physics, because only then does a tick run without going back to Python.

**Evidence:** `docs/PERFORMANCE_AUDIT_2026-12-23.md`. **Tools:** C11 with GNU extensions (gcc or clang), `ctypes`, Python 3.12 or later. No new dependencies.

Stage 1 is written out in full. Later stages have a scope, an order and a finish line. Each gets its own task list when it starts, because it depends on what the one before teaches.

## Rules for every stage

- **One version.** A function lives in C or in Python, never both. There is no Python fallback, so the engine needs its compiled part to run.
- **No behaviour changes.** Bugs found on the way are written down and fixed separately, before or after the move.
- **Same detail, same 240 ticks a second.**
- **Exact first.** C must match Python to the last bit on the machine that does the move. The arithmetic for that exists: `pymath.h` on `claude/eager-newton-vht8gu`, with `-ffp-contract=off -fno-builtin`.
- **A constant has one home:** Python while any Python reads it (the build passes it to C), then C.
- **C raises no less than Python.** Every case where Python raises `ValueError` still does, with the same message.
- **No slower.** A stage may gain little, but if a scene gets over 10% slower, stop and say what that buys.

### A stage is finished when

1. `tools/checks/same.py compare` finds every run identical to before.
2. The tests for that topic pass, apart from the failures listed in Stage 0.
3. A run with the compiler's memory checks on (`-fsanitize=address,undefined`) reports nothing. A mistake in C can corrupt memory quietly instead of raising an error.
4. The Python it replaces is gone.
5. `tools/checks/cost.py` before and after is written into the table at the end.

## What moves

Sizes are lines of Python on the live biomechanics branch (`68b9cbc`). About 12,100 are in the four physics packages and 2,800 in `match/`.

| Stage | What | Files | Lines, about |
|---|---|---|---|
| 0 | Get ready and freeze | none | |
| 1 | Build system and movement forecasts | `movement/stepping.py` | 380 |
| 2 | Ball | `ball/`: `air`, `ground`, `contact`, `controls`, `bounds`, `motion` | 1,260 |
| 3 | The stride | `body/` except `anatomy`, `style`, `arms`, `hands`, `shape` | 2,860 |
| 4 | Building bodies | `body/`: `arms`, `hands`, `shape`; `physics/zones.py` | 1,090 |
| 5 | One player's tick | `movement/`: `player*`, `pose`, `jump`, `dive`, `hands` | 1,860 |
| 6 | Contact and the clock | `physics/`: `contacts`, `solid`, `arms`, `hands`, `falling`, `dives`, `touch`, `tick` | 1,690 |
| 7 | Physical planning | `physics/`: `reach`, `possession`, `carry`, `sole`, `steering`, `sweeps`, `tackles`, `keeper`, `duel`; `ball/delivery` | 1,980 |
| 8 | Decisions and the match loop | `match/`, `passing`, `defending`, `duels`, `tactics` | 3,350 |

**Stays in Python:** tests, `tools/`, `benchmarks/`, `league.py`, `main.py`, squads, attributes, and what is worked out once per player before a match (`body/style.py`, `body/anatomy.py`, limb sizes).

**Small files not listed** (`ball/paths`, `strikes`, `shots`; `movement/support`, `traits`; `physics/constants`, `frame`, `settings`) stay until the last code that uses them moves, then go with it.

**Order.** Each stage uses only what an earlier one moved. Contact comes late because it depends on bodies and players, and is also the part still changing most: 230 changed lines in `contacts.py` and 311 new ones in `solid.py`.

## Stage 0: get ready

Nothing here is C. Stage 1 can start alongside it, since the live branch hardly touches `stepping.py`. **Stages 2 to 8 wait for all of it.**

- [ ] The biomechanics session fixes `Invalid reaction step or active intent`, which stops every full-body match (`movement/player.py:127`; cause in the audit).
- [ ] It settles the contact slowdown (2.1 to 2.4 times `Mainn`): make it cheaper, or decide it is worth it.
- [ ] That branch merges into `Mainn`.
- [ ] `same.py` gains two full-body passages, `midfield_possession` and `deep_build_up`. Today its passages all run with the body module off, so nothing compares a full-body match.
- [ ] The known failures are fixed, or written in `docs/TESTING_STANDARD.md` with why each is acceptable. At least two in `test_contacts` fail on `Mainn`: `test_a_slide_seen_early_enough_is_stepped_out_of_the_way_of` and `test_limbs_tangled_in_a_pile_come_free_no_faster_than_limbs_move`.
- [ ] The two Python savings from the audit are redone on the merged code: build each body once, and remember forecasts. The first shapes how Stage 4 is written.
- [ ] **The user calls the freeze.** From here only fixes and migration go into `Mainn`.

## Stage 1: build system and movement forecasts

Moves the calculation of where a player will be. It is 27-37% of planning in the audit's two passages. On the old branch a one-second forecast took 63 µs in C against 905 in Python. **Estimate:** planning 1.3 to 1.5 times faster.

Branch from `Mainn`. Start from `movement/stepping.c` and `pymath.h` on `claude/eager-newton-vht8gu`, not a blank file.

### Task 1: one compiled library

**Files:** create `native.py`, `pymath.h`, `tests/test_native.py`; modify `.gitignore`, `README.md`.

**Produces:** `native.library() -> ctypes.CDLL`, cached, built from every `.c` file in `body`, `movement`, `ball`, `physics` in that order. One library, not one per file as before, so C can call C.

- [ ] Write `test_native.py`:
  - `test_library_is_built_once`: two calls return the same object, and a second process builds nothing.
  - `test_changed_source_is_built_again`: a changed source gives a new file name.
  - `test_no_compiler_says_so`: with `CC=/nowhere` and an empty build folder, `RuntimeError` whose message contains `C compiler`.
  - `test_broken_source_shows_the_compiler_error`: the message contains the compiler's own text.
- [ ] Run `python3 -m unittest tests.test_native`; it fails with no module `native`.
- [ ] Write `native.py` from the old `utils.load_c`: same flags, constants passed as hex, name from a checksum of the text, built in a temporary folder and moved into place so two processes cannot clash. Build into `__pycache__/`. `NATIVE_CHECKS=1` adds `-g -fsanitize=address,undefined`.
- [ ] The tests pass. README gains a line: a C compiler is needed, and how to install one. Commit.

### Task 2: record what Python does

**Files:** create `tools/checks/record_steps.py`, `tests/data/steps.json`.

This keeps the Python answers after the Python is gone.

- [ ] Record 400 forecasts from fixed seeds, as hex floats: inputs, every row, and any error message. They must include at least 10 each of: a standing start, a flat-out reversal, passing through a target, a target already reached, a watched point, a pending intent becoming ready mid-tick, `load=0`, `stops` set, `brake_taper` set and unset, a touchline, and refused input.
- [ ] Run it twice; the two files are identical. Commit.

### Task 3: forecasts in C

**Files:** create `movement/stepping.c`; modify `movement/stepping.py`, `tests/test_movement.py`.

**Produces, in C:**
```c
/* Rows written, or a negative error code. every: 0 keeps only the last row. */
int movement_run(const double *in, int has_pending, int same, int steps, int every, double *out);
/* When it first comes within radius; NAN if never. Stops as soon as it does. */
int movement_arrival(const double *in, int has_pending, int same, int steps, const double *target, double radius, double *at);
```
**Unchanged in Python** (names, arguments, results): `step_reacting_player`, `step_player_si`, `travel_facing`, `_movement_samples`, `predict_player_movement`, `player_arrival_time`. They become thin calls into C.

- [ ] Write `test_steps_match_the_recorded_ones` in `test_movement.py`: every recorded case within 1e-9, and errors with the same message. Not bit for bit, as another machine's maths library may round differently. It passes on the Python version first.
- [ ] Update the old C for what has changed since: the `stops` argument of `step_player_si`, and `PlayerIntent.yields`, which matters only to whether two intents are equal and so stays in Python.
- [ ] Replace each "C refuses, let Python run it" with an error code that the caller turns into Python's `ValueError`.
- [ ] Compare all 400 recorded cases bit for bit with `python3 tools/checks/record_steps.py compare`; 400 of 400 the same.
- [ ] Delete the replaced Python: `_tapered_speed`, `_cover_time`, `direction_shares`, `step_coasting` and the bodies of the functions above. First check with `git grep` that nothing else calls them; a helper that is still used keeps its name and calls C.
- [ ] `test_prediction_work_bound` counts calls to a Python function that no longer runs. **Ask the user first**, then make it check that one second of forecast is 240 rows and that over 10,000 steps is refused.
- [ ] Run `test_movement`, `test_native` and `same.py compare`, then `test_movement` with `NATIVE_CHECKS=1`. (Python needs `LD_PRELOAD=$(cc -print-file-name=libasan.so)` and `ASAN_OPTIONS=detect_leaks=0` for that one.)
- [ ] Fill in the table at the end, update the README map, commit.

**Then stop and report:** the time the stage took, the speed-up, and a first honest estimate for the rest.

## Stages 2 to 8

**Stage 2, ball.** Flight, bounce, roll and contact with body parts. Random draws for strikes stay in Python and are passed in. `PHYSICS_DT` becomes an argument, because `test_ball_flight` changes it. Body parts become a C struct here, used by every later stage.

**Stage 3, the stride.** `Gait` and its two feet become structs. Move in the order `body/__init__.py` lists, with `gait.c` last. The old `rise.c` helps: `body/rise.py` is untouched on the live branch, but has changed since that C was written.

**Stage 4, building bodies.** The largest cost in the audit (47% of a tick). Build once a tick, and only what is asked for.

**Stage 5, one player's tick.** The player becomes a struct that stays in C. Python reads it through a view, so tests and drawings still see `player.position`.
- Falls and jump arms draw from Python's random generator, seeded by text. C asks Python for those few numbers through a callback, so play stays identical. Replacing it is a separate decision later.

**Stage 6, contact and the clock.** After this a whole tick runs in C, and the big gain arrives. `SKIN_GRIP` and `CLOTH_GRIP` become arguments, as `test_contacts` changes them.
- Tests that watch `PhysicalPlayer.pushed` and `_fall` read a list of pushes and falls that the tick returns instead.

**Stage 7, planning.** What-if runs then go from start to finish without Python. The audit counted 14 to 34 simulated seconds per second played, so this decides how long a match takes.

**Stage 8, decisions and the match loop.** Only after the perception redesign, which is paused. Moving it sooner means moving it twice.

## What to expect

Clock only, 22 players running, nobody touching. **All estimates**, except that today's cost per tick is measured.

| After | 90 minutes | Why |
|---|---|---|
| Today | 19 hours | measured per tick |
| Stage 0's two savings | 10.5 hours | measured per tick, in a scratch copy |
| Stages 1 to 5 | uneven gains | time is still lost going in and out of Python |
| Stage 6 | about 45 minutes | if all of it speeds up 14 times, as forecasts did |

Contact and planning come on top. Two things would change these numbers: a part that gains less than 14 times, and players spending longer in contact than expected.

## Risks

| Risk | Answer |
|---|---|
| Play changes without anyone noticing | `same.py` after every stage, with full-body matches added in Stage 0 |
| C falls behind Python, as on the old branch | One version, and the Python deleted in the same branch |
| Memory errors | The memory-check run in every stage |
| Harder to change and debug for a new developer | Small files named like the Python, the same names inside, drawings and tests unchanged |
| Other machines | A compiler is needed for now. Windows needs gcc or clang (MinGW), not Microsoft's compiler. A game release would ship it ready built |
| The freeze drags on | Report after every stage. Any stage is a safe place to stop, since the engine works after each one |

## Results

| Stage | Date | `Mainn` commit | `spread 22` before and after, ms | `pairs 6` before and after, ms | Planning, before and after, s | `same.py` |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
