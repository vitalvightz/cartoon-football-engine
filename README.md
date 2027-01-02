# Cartoon football engine

A football simulation: a season of matches, with players and ball that move by physics.

Start with [AGENTS.md](AGENTS.md) for development rules and the [master roadmap](docs/MASTER_ROADMAP.md#current-development-state) for current priorities. Use the [documentation directory](docs/README.md) for task-specific reading routes. This README is the map of the code and tools.

## Fast testing — use the existing tools

Choose the right engine before writing a new experiment. Independent simulations can run in parallel; ticks within one simulation remain ordered. Use headless batches and render only selected evidence.

| Task | Existing tool | Merged work |
|---|---|---|
| Player intelligence, short 2D coaching, ordinary seeded matches | [`practice.lab.many()`](practice/README.md#fast-parallel-2d-experiments), `practice.compare`, `practice.replay` | [#30](https://github.com/vitalvightz/cartoon-football-engine/pull/30), [#74](https://github.com/vitalvightz/cartoon-football-engine/pull/74), [#79](https://github.com/vitalvightz/cartoon-football-engine/pull/79), [#117](https://github.com/vitalvightz/cartoon-football-engine/pull/117) |
| Detailed physics scenarios, A/B, parallel parameter sweeps | [`tools/viz/lab.py`](docs/SANDBOX_GUIDE.md) (`list`, `schema`, `metrics`, `ab`, `sweep`); skips 3D geometry by default | [#70](https://github.com/vitalvightz/cartoon-football-engine/pull/70), [#71](https://github.com/vitalvightz/cartoon-football-engine/pull/71), [#72](https://github.com/vitalvightz/cartoon-football-engine/pull/72) |
| Detailed native physics invariants and passages | [`tools/checks`](tools/checks/README.md): `physics_properties --cases 4096 --jobs 4`, `passages.py --workers 2`; `benchmarks.benchmark_detailed run --workers N` | [#33](https://github.com/vitalvightz/cartoon-football-engine/pull/33), [#51](https://github.com/vitalvightz/cartoon-football-engine/pull/51), [#63](https://github.com/vitalvightz/cartoon-football-engine/pull/63) |
| Targeted test selection, exact-base comparison, first differing frame | [`tools/checks`](tools/checks/README.md): `affected.py`, `test_report.py`, `same.py`, benchmark compare | [#60](https://github.com/vitalvightz/cartoon-football-engine/pull/60), [#64](https://github.com/vitalvightz/cartoon-football-engine/pull/64), [#65](https://github.com/vitalvightz/cartoon-football-engine/pull/65) |
| Full match report I/O | `main.py next` prints compact summaries by default; `--full` opts into full reports; `league.py` keeps lossless compressed diagnostics | [#72](https://github.com/vitalvightz/cartoon-football-engine/pull/72), [#73](https://github.com/vitalvightz/cartoon-football-engine/pull/73) |

Historical measured detailed-engine results: [performance audit](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/POST_MIGRATION_PERFORMANCE_AUDIT.md) — 53% less CPU on six passages; 1.91× batch throughput on two workers versus one (third worker did not help under a two-CPU quota); report serialisation 34.3× faster, not faster gameplay. [#63](https://github.com/vitalvightz/cartoon-football-engine/pull/63) ran 4,096 native property cases in about 60 seconds. These are separate workloads, not a promised rate for today's 2D scenarios.

Full matches need the `xgboost` Python package, which scores each shot's chance (xG): `python3 -m pip install xgboost`. Without it they crash at the first shot from open play.

```
python3 main.py --help                                          # play a season
python3 -m unittest discover -s tests -t .                      # every test
python3 -m unittest tests.test_keeper                           # one topic
python3 tools/checks/same.py record BEFORE.json                 # before a change that should alter nothing ...
python3 tools/checks/same.py compare BEFORE.json                # ... and after it
```

For detailed sandbox experiments, see [SANDBOX_GUIDE.md](docs/SANDBOX_GUIDE.md). Additional drawing commands:

```
python3 tools/viz/draw.py strip|hands|feet SCENE OUT.png [step_s] [frames] [offset_s]  # small step = slow motion
python3 tools/viz/draw.py solid SCENE OUT.png               # five moments, side and top, pushes
python3 tools/viz/draw.py firm SCENE OUT.png [seconds_in]   # how hard the body is, all over
python3 tools/viz/draw.py overlap SCENE                     # deepest body overlap, cm
```

Scenes are the `SCN` entries in `tools/viz/scenes.py` (`lone*` = one player: use `strip`). Needs numpy, Pillow, DejaVu fonts and the connected body module.

## Where things are

| Folder or file | What it holds |
|---|---|
| `match/` | Playing a match. `play()` in `match/__init__.py` is the order of events; each step is a method in the file named after its topic. |
| `physics/` | Calls into the shared clock, with tackle, carry and duel rules. Jump, dive, limb, receiving, pursuit and keeper planners are in `native/physics/`. |
| `movement/` | One player: running, jumping, balancing, falling. `PhysicalPlayer` is in `player.py`; its own tick is C++, a file a topic in `native/movement/`. |
| `native/` | The C++, in folders and files named like the Python that calls it. Builds on first use and after source changes. The compiler reads physical constants from `native/constants.hpp`. On Ubuntu, install `g++`. |
| `body/` | The body's shape and gait, including Python queries into the native stride and spring model. |
| `ball/` | The ball: flight, ground, strikes, contacts, shots. What it does in a tick is C++, in `native/ball/`; the measured numbers, and the luck of a strike, are here. |
| `engine.py` | Front door: `new`, `fixtures`, `match`. |
| `league.py`, `main.py` | The season, and the command line. |
| `players.py`, `attributes.py`, `squads.py`, `ratings.py` | Players, what their attributes mean, selection and substitutions, match ratings. `ATTRIBUTES.md` is made from `attributes.py`. |
| `tactics.py`, `passing.py`, `defending.py`, `duels.py`, `discipline.py` | Rules the match uses for each. |
| `utils.py` | Small shared helpers. (`mix`, the random numbers falls and jumps draw from the seed each player carries, is in `native/maths.hpp`.) |
| `tests/` | Named by topic, like the code. Permanent rules: [testing standard](docs/TESTING_STANDARD.md). [Rating scales](docs/ATTRIBUTE_CALIBRATION.md) and [benchmark evidence](docs/BENCHMARKS.md) are separate; historical experiments are indexed in [research](docs/RESEARCH_INDEX.md). |
| `tools/`, `benchmarks/` | Drawings and checks; comparisons with real football. Results are in `benchmarks/results/`. |
| `practice/` | A separate small pitch for testing how players think, with simple bodies. Not part of the game. See its `README.md`. |
| `docs/` | Plans and audits in use. [Research archives](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/README.md) hold historical reports and checkpoints; [archived experiments](https://github.com/vitalvightz/cartoon-football-engine/tree/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/experiments) hold tried patches and diagnostics outside the active checkout. |

Each package's `__init__.py` lists its files in a line each. In `body`, `ball`, `movement` and `physics` a file uses only those listed above it, and the packages build on each other in this order: `body` → `movement` → `ball` → `physics` → `match`. A few functions in `movement` and `passing.py` still reach forward into `physics`, importing it inside the function.

## Where to look when something is wrong

| What you see | Start in |
|---|---|
| A step, knee or foot looks wrong | `native/body/gait.cpp` (one tick of it), then `stance.cpp`, `rise.cpp` or `landing.cpp` beside it; the measured numbers, and where they come from, are in the `body/` file of the topic |
| Arms or hands look wrong | `native/body/arms.cpp`, `native/body/hands.cpp`; the measured numbers are in `body/arms.py` and `body/hands.py`; holding, barring, hands up from a ball or a rival's limb: `native/physics/arms.cpp`; heads (also flinching from a ball or a rival's limb), wrists: `native/physics/hands.cpp` |
| A body part is in the wrong place, or joined on wrongly | `solid` in `native/physics/zones.cpp`: legs, then trunk and arms, then what a fall or slide does to them all |
| A start, stop or cut is too quick, too slow, or not where its feet push | `push_off` in `native/movement/footing.cpp`, then `Moment::Moment` in `native/body/stride.cpp` and `plan_push` in `native/body/gait.cpp` |
| A player runs, turns or stops wrongly, or is expected somewhere it can't get to | `native/movement/stepping.cpp`; what goes in and comes out is in `movement/stepping.py` |
| A player falls too easily, or not at all | `native/movement/balance.cpp`, `native/movement/footing.cpp`; the measured numbers are in `movement/traits.py` |
| A fall, slide or getting up looks wrong | `native/movement/falls.cpp`, `movement/dive.py`; how the body lies: `native/physics/falling.cpp` |
| A jump or header looks wrong | `native/movement/jumps.cpp` for the push and take-off, `native/physics/dives.cpp` for the jump cue |
| A player runs into someone, or swerves oddly | `native/movement/awareness.cpp` (`goes_round`, `avoids`) |
| Bodies, goalposts or a player's own limbs pass through each other | `native/physics/solid.cpp`; measure with `tools/checks/solid.py` |
| Pushes too hard or too soft, bodies fly apart | `native/physics/contacts.cpp`; the measured numbers are in `physics/constants.py` |
| The ball flies, bounces or rolls wrongly | `native/ball/motion.cpp` (flight, and a tick with all it meets), `native/ball/ground.cpp` (rolling, bouncing); the measured numbers are in `ball/air.py` and `ball/ground.py` |
| The ball leaves a boot, a body or a post wrongly | `ball/strikes.py`, `native/ball/contact.cpp`, `native/ball/bounds.cpp` |
| A pass, cross or shot is aimed wrongly | `native/ball/delivery.cpp`, `ball/delivery.py`, `ball/shots.py` |
| A receiving touch or chase goes wrong | `native/physics/receiving.cpp`, `native/physics/sweeps.cpp`, `native/physics/reach.cpp` |
| A dribble goes wrong | `physics/carry.py`, `physics/steering.py`, `physics/sole.py` |
| A save goes wrong | `native/physics/keeper.cpp` for the hand and dive plan, `match/shooting.py` for the statistical match |
| Too many or too few shots, goals or crosses | `match/chances.py`, `match/crossing.py`, `match/shooting.py` |
| Fouls and cards | `match/referee.py`, `discipline.py` |
| Substitutions, formations, pressing | `match/management.py`, `tactics.py` |
| Wrong restart, or the wrong side gets the ball | `match/restarts.py`, `match/possession.py` |

## Good to know

- `match()` plays a 90-minute statistical match. The physical match entry point (`physical_pass_limit=`) runs a bounded passage in `match/bounded.py`. The connected body is off by default. The bounded run can stop at a recovery horizon, so the migration benchmark covers passages. See [the validation results](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/superpowers/plans/2026-12-23-cpp-migration.md#phase-8-whole-engine-validation-26-december-2026).
- What the steps of a match share is in `match/state.py`, grouped by how long it lasts: `self.dice`, `self.record` and `self.shadow` for the whole match, `self.attack` for one attack, and a `chain`, `shot` or `run` handed from step to step. Teams, tactics and positions start in `match/setup.py`.
- An attack, chain, shot or run is made afresh each time and has no defaults. An `AttributeError` on one means a step read something no step had set yet.
- `self.attacking` and `self.defending` are side numbers: 0 home, 1 away.
- The longest physical functions are a short list of named steps on a small class: `Tick` (`native/body/gait.cpp`), `live` (`native/movement/player.cpp`), `Press` (`native/physics/contacts.cpp`), `GroundDuel` (`physics/duel.py`), `CarryTouch` (`physics/carry.py`).
- With the connected body on, a player means to go somewhere (`wants`) and only its planted feet take it there: no harder than they reach, grip and its joints bear, and not at all in the air. Its feet are set for that push before it comes.
- The stride crosses to C++ as a row of numbers in the order of `Gait`'s fields (`body/trunk.py`, `native/body/gait.hpp`): a new field goes in both. The same question asked again is answered from memory.
- A player crosses the same way, as a `Player` (`movement/player_row.py`, `native/movement/player.hpp`), and what a tick there changed of it comes back as a new `PhysicalPlayer`. A new field that matters to its tick or its body goes in both, and in `_changes` if a tick can change it.
- Its body is built from a `Person` (`native/physics/person.hpp`), all of a player that says where its body is. That is also the key to the bodies already built, so one that has moved is always built anew.
- To look for memory errors in the C++: `NATIVE_CHECKS=1 LD_PRELOAD="$(c++ -print-file-name=libasan.so) $(c++ -print-file-name=libstdc++.so)" ASAN_OPTIONS=detect_leaks=0 python3 -m unittest tests.test_movement`.
- To replace a function in a test, use `tests.swap.swap(package, name=new)`: files import names from each other, so setting it on the package alone does nothing.
- Reports in `docs/` written before 23 December 2026 use the old names: `body.py`, `ball.py`, `movement.py` are now the folders, `physics_clock.py` is `physics/`, and `test_body.py` and `test_ball_state.py` are split by topic in `tests/`.
