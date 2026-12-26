# C++ Migration Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use superpowers:executing-plans to work through a phase task by task. Steps use checkbox (`- [ ]`) syntax.

**Status:** phases 1 through 7 and the phase 9 cleanup are complete. Phase 8 measured and checked the supported engine workloads. The 90-minute full-body benchmark is blocked as recorded below. The reference is `8507d9d` (`python-baseline`) with the contact correction under phase 6d.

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

| Check | What it compares | Limit (fixed 24 December 2026, before any C++ was compared) |
|---|---|---|
| **One step** | One tick from the same starting state, over thousands of recorded states | 0.1 mm, 0.1 km/h |
| **One movement** | A second of running, turning, stopping or ball flight with no contact | 1 cm, 0.1 km/h |
| **Outcomes** | Who falls, wins the ball or fouls, and how fast bodies move, over many seeds of each scene | Each figure within three standard errors of Python's (`allowed` in `tools/checks/baseline.py`), and no more than two of the 205 outside it: Python against itself has one |

As well:
- the research benchmarks in `docs/TESTING_STANDARD.md` pass with their ratings and tolerances unchanged;
- movements are watched side by side with `tools/viz/draw.py`, judged from the broadcast camera.

A tick is 1/240 s, so 0.1 mm every tick is already 2.4 cm a second: small enough to catch a wrong formula, loose enough to allow single-precision numbers, which are only good to about 0.008 mm at the far end of the pitch. 1 cm matches the contact overlap already accepted.

**Never widen a limit to pass.** If one looks wrong, stop and take it to the user with the evidence.

## Phases 1 to 4: before any C++

**Phase 2: done (24 December 2026)**

Full-body matches stopped with an error for six reasons. Each is fixed and has a test:

1. An order that came into force within a tick was asked for from the tick's start ("Invalid reaction step or active intent").
2. A chest or thigh control was taken for a kick.
3. A foot lifting exactly on its beat was to land at that same moment (division by zero).
4. A look ahead that ends standing still after a knock had no landing time.
5. Going round people looked up a player the plan leaves out.
6. A player fell while reaching for the ball.

All five passages now finish on seeds 0 and 1, in 4.7 to 11.4 CPU minutes for the seven timed on this commit (`tools/checks/baseline.py passages SEED`). `box_possession`, `attacking_third` and `deep_build_up` on seed 0 finished before the sixth fix, which only touches a path that used to stop.

`test_contacts` was run in full: 65 tests, 4 failures. `test_gait`: 43 tests, 1 failure (a shuffling foot at 74.0 km/h against 72, the same on `Mainn`). All five are among the ten the user accepted for now with PR #28: those five, and B1, B2, B3, B7 and B8, under "Open failures" in `docs/TESTING_STANDARD.md`.

**Phase 4**
- [x] **The same random numbers for both engines.** Each player carries a seed (`luck`) from the match, its name and the time it came on; every fall and jump draws from it with SplitMix64 (`utils.mix`) and moves it on. Before, a fall was seeded from the player's exact position, so a rounding difference would have drawn a different fall. Over 20 varied starts of five falling scenes, old against new: the same share of players fall in each, and time on the ground is within 0.02 s; none of 45 figures is over two standard errors apart.
- [x] **Turning from a standing start**, fixed before recording. Forecasts, which do not know how hard the feet press, let a player turn past the way it meant to go: 10 m took up to 1.1 s too long in most directions. The limit the full body already had now always holds. It changed 109 of the 400 recorded forecasts, and none of the 2,199 ticks or 64 movements.
- [x] **Recorded** in `tests/data/` by `tools/checks/baseline.py`: 400 forecasts, 2,199 single ticks, 64 one-second movements, and what became of the players in 22 scenes over two sets of 12 starts (A and B). Played again, the Python gives back every tick and movement exactly.
- [x] **Contact cost.** Three runs each, median ms per tick, before the biomechanics merge (`efe8e3b`), after it (`8e3ee68`) and at the baseline: 22 apart 52.7, 66.1, 51.9; three pairs 36.6, 69.7, 60.2; crowd of eight 19.2, 41.1, 34.7. So contact still costs 1.65 to 1.8 times what it did. Left for the C++ version (6d), where that code is replaced.
- [x] **Tests.** `test_match`: its two restart tests relied on seeds that no longer led to restarts, and its replay test held every player to 28.8 km/h whatever their own top speed; all three pass again with the same checks. Turning properly makes the keeper cross faster, so one benchmark now misses (B8 sideways, "Open failures" in the standard). `test_touches`: the carry from standing at skill 55 fails as before; ball control is paused.

Of the audit's Python savings, repeated stride sums are remembered and objects copied faster (17-26% less time apart, 14-16% in contact, movement identical). Building each body once is left to the C++.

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
- **`plan_pursuit` and `pursue_loose_ball` (`physics/reach.py`) are not worth improving:** the player intelligence design, made in another thread, replaces them in phase 10. If the engine still needs them, move them as simply as possible.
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
| **Compiler** | `-O3`, link-time optimisation, and relaxed rounding where the checks still pass. Missing values are NaN, so `-ffinite-math-only` stays off. Checked against plain `-O2` each time | From phase 5 |
| **SIMD** | Several forecasts, or many body-part distances, worked out at once. Good for repeated sums on arrays; poor for the stride, which is full of decisions | 5 for forecasts, 6d for collisions |
| **Threads** | What-ifs side by side, since none affects another, and separate matches on separate cores. Results are gathered in a fixed order, so the same seed still plays the same | 7 |

- **Not threaded:** contact, because each push depends on the one before; and probably players within a tick, because handing out the work may cost more than it saves. Measure before deciding.
- **Single precision** only where a profile shows it helps. Clock time stays a whole number of ticks.

**Profile after every phase**, and write down: the time per scene, the five most expensive functions, how often Python and C++ cross, and what to do next. If a phase shows the 10-minute target is out of reach, say so then, with the reason.

## Layout

- `native/` holds the C++, in folders named like the Python: `native/movement/stepping.cpp`, `native/body/gait.cpp`.
- `native/__init__.py` builds one library on first use, named from a checksum of its source. Without a compiler it stops and says what to install.
- Functions Python calls are `extern "C"`. No C++ exception crosses into Python: a function returns an error code, and Python raises the same `ValueError` as today.
- **The reference is commit `8507d9d` and the recorded data**, not a second copy of the old Python in the tree.
- Python reads the state through a view, so tests and drawings still see `player.position`.

## Phase 5: done (24 December 2026)

Forecasts, and the step they share with a running player, are `native/movement/stepping.cpp` (274 lines with its header); `movement/stepping.py` went from 375 lines to 243. `native/__init__.py` builds the library.

**Speed.** One forecast (305 ticks on average): 2,396 µs in Python, 51 in C++, 47 times faster. Every row of it: 2,427 and 90. When a target is reached: 1,475 and 33. One step called by itself: 8.0 and 3.8, most of it the way in and out of Python.

**But a full-body passage is hardly quicker.** Forecasts were 3% of one (13.5 of 475 CPU s) and are now 1% (3.2 of 371; the passage also ended sooner). The audit's 27-37% was of planning without the full body. Sampled in `midfield_possession`, seed 1, the time is now in:

| | Share |
|---|---|
| Building bodies (`body_zones`), wherever it is asked for | 61% |
| Players pressing on each other (much of it building bodies) | 49% |
| The stride (`step_gait`) | 19% |
| Working out shots, passes and carries before choosing (contains the above) | 35% |

**So left out:** sending many forecasts at once, SIMD and remembering repeated ones. Nothing worth saving is left there. Also no copy of the old Python for tests.

**Accuracy.**

- From Python's own state at every tick: 15,360 full-body ticks, 2,199 recorded ones and 1,300 from a passage differ by less than 0.000001 mm; 107,552 forecast steps by at most 0.03 mm and 0.04 km/h. The limit is 0.1 mm and 0.1 km/h.
- Left to run alone, 1 of 400 forecasts (0.101 km/h) and 7 of 64 one-second movements are over the limit, by up to 91 mm. Python started a billionth of a metre away puts 11 of the 64 over, by up to 97 mm. These movements hang on a hair, so rounding alone parts them. **The limits stand as they were.** The user's rule for such cases (24 December): over the limit passes only if every single step from Python's own state is inside the one-tick limit, the drift is no more than Python's own when it starts a billionth of a metre to one side, and nobody falls or ends up elsewhere for it. `baseline.py check` applies it (`tests/data/baseline_own_drift.json` holds Python's own drift) and still lists every movement over.
- A passage can end differently for the same reason. Python with noise the size of rounding on `midfield_possession`, seed 1, ends at 27.1 s, 27.1 s or 18.9 s; plain Python 27.1, C++ 16.6.
- Outcomes over 12 starts of six scenes (`slip_cut`, `lone_stop`, `lone_cut90`, `bump_run`, `shield_run_in`, `knock_getup`): 0 of 45 figures over the limit.

`test_prediction_work_bound` counted calls to a Python function that no longer runs. It protects the same thing: one step for each 1/240 s, and over 10,000 steps refused. Memory checks: clean.

## What phase 6a found (24 December 2026)

The stride is `native/body/`; `body/` went from about 3,900 lines to 2,460, and the C++ is 1,880. Python keeps the measured numbers, with their sources, and thin questions.

**What is no longer worked out again.** Everything that hangs on speed, heading, height, style and lean is worked out once a moment (`Moment`), where the Python looked it up about 200 times a tick; the boot's roll uses one sine and cosine for nine pitches; and a stride already stepped from exactly the same state is remembered. That last one saves 63% of them: every option a passer weighs plays the same players on through the same ticks.

**Speed.** One tick of a stride: 496 µs in Python, 17 in C++, 3 remembered. A foot's place 61 and 2.5, what a leg can push 41 and 2.6. Very small questions cost about 1 µs more than before, for the way in and out of Python, until 6c.

**Accuracy.** 15,360 ticks from Python's own state: none over the limit (the first try had 3, at 0.15 km/h, see below). 1,300 ticks of a passage: at most 0.014 km/h. Left alone for a second, 8 of 64 movements are over, by up to 91 mm and 0.51 km/h; Python against itself 11, by up to 97 mm.

**Two places where rounding decided something.**

- *Mine.* A body able to keep its speed was handed that speed back one last digit lower, and was slowed to it. Fixed.
- *Python's too.* A leg pushes 30% harder when it slows the body. Pushing square across its way it does neither, but there rounding decided: 773 of 2,419 pushes in two runs, 118 with the bonus. In C++ square across is not slowing. The Python reference is left as it is.

With both gone, eight starts a billionth to a ten-millionth of a metre apart end the same in C++, where they part in Python.

**Tests.** The five written down before fail as they did, by the same amounts. New: `test_planted_feet_roll_without_sliding`, 1.30 mm in one tick against 1.2; Python itself gives 0.64 to 1.30 when its start is nudged. The user agreed to raise that limit to 1.5 mm on 24 December, after phase 6b.

## What phase 6b found (24 December 2026)

Bodies are built in `native/body/` (trunk, arms, hands, boots, shape) and `native/physics/` (`zones.cpp`, `falling.cpp`). `body/` with `physics/zones.py` and `falling.py` went from 3,050 lines to 2,040, for 1,250 of C++. The Python that built bodies is deleted.

**Measured before moving it.** Building bodies took 75% of a passage's time, at 1.3 to 1.4 ms each. About 112 parts were made for the 37 a body has, and 32 to 45% of the bodies were exact repeats of one just built.

**What is no longer done.** A body is built once for each state: everything that says where it is goes to C++ as one row of numbers, and that row is also what the finished body is remembered by. So a body that a tick, a push or a correction has moved is always a new one, and one that has not is never built twice. No part is made only to be replaced, and a leg is solved a second time only if its boot tips.

| | Before (6a) | After |
|---|---|---|
| A new body | 1,300 µs | 46 µs: C++ 4.5, packing 11, making 37 Python objects 23 |
| The same body again | 1,300 µs | 3.4 µs |
| Bodies' share of a passage | 75% | 14% |

**Looks and wrists only.** About 60% of the new bodies differ from the player's last one only in gaze or wrists. Keeping their legs was tried: 2% faster in a crowd, 4% in contact. In C++ a whole body costs 4.5 µs, so all it saves is Python objects, which go in 6d. Not kept.

**Accuracy.**

- 7,280 recorded bodies (running, jumping, falling, sliding, saving): at most 0.0003 mm from the Python's.
- 1 of 2,199 single ticks is over the limit, by position only: 3.9 mm in `shield_run_in`. Every one of the 1,188 bodies in that tick agrees to 0.00001 mm. The step that keeps bodies out of each other sits on a knife edge there: moved by a ten-billionth of a millimetre, Python's own answer changes by 4.9 mm in the middle case and up to 112; C++ by 4.9 and 115. The limit stands.
- Left alone for a second, 8 of 64 movements are over, by up to 91 mm and 0.51 km/h, no more than Python's own drift. 1 of 400 forecasts is over, as before.
- Outcomes over 12 starts, all 22 scenes: 0 of 205 figures over the limit.
- Memory checks: clean.

**Tests.** 185 run, 178 pass. The seven that fail are the known ones: five from before (contact and shuffling), the planted foot of 6a (its limit has since been raised to 1.5 mm, with the user's yes), and the carry from standing at skill 55 (ball control, paused). The held player's miss is .922 m in this engine and .915 in Python; started a billionth of a metre to one side, both give either. Tests that called the inner Python functions now measure the finished body. A number that is not a number is refused, as before.

**Where the time goes now** (`midfield_possession`): players against players 54%, of which arms, hands and wrists are the largest part; a player's own tick 30%; building bodies 14%; asking the stride small questions 13%, nearly all of it on the way in and out of Python. 6c and 6d take these.

**For phase 9:** `variants.py` in `tools/body_audit/` stopped working before the migration, and with it `vd`, `cycles`, `matrix`, `motion` and `cause`. They compared old ways of placing a leg. Delete them.

## What phase 6c found (24 December 2026)

A player's own tick is in `native/movement/` (`player`, `balance`, `footing`, `jumps`, `falls`, `strides`): running, bracing, setting a foot, jumping, falling, getting up. `movement/` with `body/` and `physics/zones.py` went from 4,370 lines of Python to 3,317, for 1,133 of C++. Five Python files are gone; `movement/player_row.py` is new and turns a player into the row of numbers C++ takes, and back.

**What is no longer done.**

- A whole tick is one call. It used to be up to a dozen small questions, each packed and unpacked on its own.
- Several moments ahead of the same player are one call too, each going on from the last.
- The same row asks for a player's tick and for its body, so it is packed once.
- A tick already worked out for the same player in the same state is not worked out again. Planning asks for many.
- The shadow report's `metrics` are deleted: nothing read them.

| One tick of one player | Before (6b) | After |
|---|---|---|
| With a stride | 92 µs | 22 µs: C++ 3.5, the rest packing it and making the new Python player |
| Without (the match default) | 6.5 µs | 6.0 µs |

**Whole engine, side by side with 6b.** 22 players apart 25% faster, pairs in contact 19%, a crowd 11%. `midfield_possession` played for 27 s takes 85 CPU seconds against 98. Matches without the full body: 5.5 s against 5.1, 7% slower, for players now handed over whole; it goes when the loop moves in 7b.

**Accuracy.**

- 1 of 2,199 single ticks is over, the same knife edge as in 6b (`shield_run_in`, 4.9 mm; Python's own answer moves by 4.9 when nudged). Nothing else.
- Left alone for a second, 8 of 64 movements are over, by up to 91 mm and 0.51 km/h: as in 6b, and no more than Python's own drift. 1 of 400 forecasts is over (0.1011 km/h).
- Outcomes over 12 starts, all 22 scenes: 0 of 205 figures over the limit, on the finished code.
- Both passages match 6b's to 0.1 mm for 18,000 to 23,000 ticks, until one choice hangs on the last digits. From there they end elsewhere. So do 6b's own: moved by a billionth of a metre at that tick, `midfield_possession` ends anywhere from 14.6 to 27.1 s in 6b and 17.1 to 27.1 in 6c.
- Memory checks: clean. They need the C++ library loaded first as well, or the checker stops at any error raised on purpose; the README's command does that now.

**Tests.** 185 run, 179 pass. The six that fail are known: five from before (contact and shuffling), and the carry from standing at skill 55 (ball control, paused).

**Where the time goes now** (`midfield_possession`): players against players 54%, of which wrists alone 19 and pushes 21; making Python body parts 12%; a player's own tick 9%, was 30; weighing a body 7%; the ball against bodies 16%. 6d takes all but the last.

## What phase 6d found (24 December 2026)

Players against players is in `native/physics/` (`press.hpp`, `contacts`, `solid`, `arms`, `hands`), with what a player sees and avoids in `native/movement/awareness.cpp` and how heavy and hard a body is in `native/body/shape.cpp`. `body/`, `movement/` and `physics/` went from 6,800 lines of Python to 5,200, for 1,700 more of C++. `physics/arms.py`, `physics/hands.py`, `physics/solid.py` and `movement/player_awareness.py` are gone; their measured numbers are in `physics/constants.py`.

**What is no longer done.** One call presses everybody. It used to go in and out of Python for every body, wrist and pair, and make 37 Python objects a body each time. Bodies are posed once a press and again only when something moved them.

| Side by side with 6c, CPU ms a tick, medians of 3 | Before (6c) | After | |
|---|---|---|---|
| Three pairs leaning on each other | 7.0 | 0.54 | 13 times faster |
| A crowd of 8 | 8.2 | 0.62 | 13 times |
| 22 players apart, full body | 8.8 | 1.4 | 6 times |
| 22 players apart, no full body | 0.18 | 0.20 | nothing in it |
| A tick of `deep_build_up`, ball and planning included | 2.0 | 0.58 | 3.5 times |
| A match without the full body, s | 3.4 | 3.0 | within the noise |

**A fault in the Python, found by the comparison.** `Moves.limit` in `physics/solid.py` compared a three-number place with a two-number one, so each time a push reached its limit the list of moves grew by one and every later move landed in the wrong slot. C++ does what was meant. Reference: `8507d9d` with `zip(self.gone[:2],go)` in that line. Only 5 of the 2,199 recorded ticks change; those five were recorded again.

**Accuracy**, against that reference.

- 0 of 2,199 single ticks over: at most 0.04 mm and 0.07 km/h. Of 3,418 pressed players, 2 differ at all, by millionths.
- Left alone for a second, 8 of 64 movements over, by up to 91 mm and 0.51 km/h, as in 6b and 6c and no more than Python's own drift. 1 of 400 forecasts over (0.1011 km/h).
- Outcomes over 12 starts, all 22 scenes: 0 of 205 over.
- Pushes the same to the last figure printed; drawings the same but for 0.04% of the pixels.
- Memory checks: clean. Tests that build the library take 1 to 3 minutes each with the checks on.
- Passages end elsewhere than 6c's: the fault above is gone, and a choice may hang on the last digits.

**Tests.** 185 run, 179 pass; the six that fail are those of 6c.

**One limit changed, with the user's yes (24 December 2026):** `test_a_shoulder_bump_staggers_the_lighter_player_more` allows 1 trip in its 16 bumps; it allowed none. Two players run shoulder to shoulder at 26 km/h, 65 kg and 90. The lighter one's left shin presses 4.2 cm into the other's thigh, deep enough to stop a leg (`CAUGHT`, 3 cm); .05 s later, balance gone, it falls. The Python engine did not trip there only because of the fault above: once the push between them reached its limit, later moves went into the wrong slots and the two were pushed apart to .5 m instead of staying at .35. With the fault corrected Python trips at the same tick (the 6c tree), or there and in one more bump (`8507d9d`). The test counts a fall only if a leg was really stopped by the other's and balance went after it; any other fall, or a second one, still fails, and the lighter player must still stagger more. No other limit was touched.

**Where the time goes now** (`midfield_possession`): turning players into numbers and back 24%, finding what the ball touches 34% (`ball/motion`, `ball/contact`, `physics/touch`), making Python body parts 13%. All of it goes when the ball and the loop move.

## What phase 7a found (24 December 2026)

The ball is in `native/ball/`: `ground`, `contact`, `bounds`, `motion`, `delivery`. `ball/` went from 1,740 lines of Python to 1,240, for 610 of C++. What is left in Python is the measured numbers, the checks on what is asked, and whatever draws luck (strikes, aiming errors, the keeper of the statistical match).

**What is no longer done.** A forecast, a flight to its landing and an aim are one call each. The ball's step used to ask Python which players it might touch, up to eight times a tick; now everyone near enough is found once, before it.

| Side by side with 6d | Before | After | |
|---|---|---|---|
| Forecast of a rolling ball, 2 s | 9.1 ms | 0.15 ms | 60 times faster |
| Flight to its landing | 12.5 ms | 0.24 ms | 52 times |
| Aiming a cross | 18.7 ms | 0.46 ms | 40 times |
| Two contacts at once (a sole on a ball on the turf) | 8.2 ms | 0.04 ms | 200 times |
| One tick of the ball, with going in and out of Python | 28 µs | 15 µs | twice |
| 22 players apart, full body, ms a tick | 2.15 | 1.81 | 16% |
| `midfield_possession`, CPU s for each second played | 3.4 (84 for 24.5) | 2.9 (81 for 28.2) | 16% |
| A match without the full body, s | 5.3 to 6.4 | 2.0 to 2.7 | twice as fast or better |

(This computer is slower than the one 6d was timed on: compare only side by side.)

**Accuracy**, against the Python reference. New recording `balls`: 400 balls left alone for 2 s over all sorts of turf, wind and ball, 400 meeting bodies, 400 touched by up to five things at once, 100 aimed. 0 of 1,300 over; not one is out by a ten-thousandth of a millimetre. Ticks, seconds and forecasts as in 6d. Memory checks: clean.

**Deleted, not moved:** `find_interception` (only its own tests used it; `earliest_reach` does the work), `contact_velocity`, and the wake's phase argument, which nobody gave.

**Tests.** The ball, feet, touches, keeper, tackles, contacts, shared clock, body shape and match topics run: 5 known failures, no others.

## Phase 7b

The shared tick and follow-ball loops moved in `05cb9a6`. The remaining jump, dive, limb, receiving, pursuit and keeper planners now run in C++. The keeper weighs the same hand plans, jump and dive. Pursuit keeps the same candidate rules, course samples, team selection and receiver clearance. Python still supplies the existing cues and touch errors. A loose-ball recovery hands over the players once and gets back the first touch or end of the chase.

A dive now asks how high each body part is after rotation using its fixed distance along the dive direction. It searches at the old tick intervals and refines the first landing with the same 24 bisections. The swing planner reuses the standing-body geometry and tests the same three poses. Receiving still previews a single player before the real contested trace, uses the same two rebounds to find the give, and applies the same four passes at placing a connected foot. The planners leave the match RNG and the live players’ luck unchanged. Forecasts can advance copies of players. The connected body is off by default.

Median CPU time per call on the same Cloud machine, in milliseconds, with the connected body on. Exact-input caching for the native jump and keeper measurements was cleared between calls. This times one of each planner's inputs, so the ratios describe these examples.

| Planner | `05cb9a6` | Native | Speedup |
|---|---:|---:|---:|
| Jump take-off | 0.1170 | 0.0271 | 4.3× |
| Dive landing | 20.230 | 0.0288 | 702× |
| Limb swing | 0.415 | 0.0068 | 61× |
| Receiving | 3.826 | 2.934 | 1.3× |
| Four-player pursuit | 18.918 | 8.963 | 2.1× |
| Keeper | 183.384 | 0.762 | 241× |

The planner outputs in those examples agreed to within `1e-12` on their numeric fields, with the same commands, selected players and luck. The small speedup for receiving reflects the shared tick it already used before the move. Pass selection, carries, tackles and match flow retain their Python decisions.

Seed 1 of `deep_build_up` finishes at the 27.13 s recovery horizon with the native planners. The starting branch played to the 47.13 s action limit. Replacing only the new pursuit with the starting pursuit reproduces the longer passage. On the same inputs, the first measured difference in the affected pursuit is about 28 picoseconds in a foot contact. Moving the resting ball a billionth of a metre either way in x before that recovery on `05cb9a6` reproduces the 27.13 s stop. This is a sensitive contact sequence. It is not evidence that the final outcomes of individual passages are invariant.

CI on `05cb9a6` was already red. The local run reproduced six assertion failures recorded below and eight binding errors. Push, fall and arm helpers wrote their output but returned no status, which Python read as a random error code. Their bindings now return a status. The smoke check also used the retired `contact_velocity` helper and now checks a rebound through `player_contact_response`.

The recorded checks found 0 of 1,300 balls and 0 of 2,199 single ticks outside their limits. The largest single-tick differences were 0.0416 mm and 0.0718 km/h. The one forecast over by 0.0011 km/h and the eight one-second movements outside the raw limits are present at the starting commit. The movement drift check accepts all eight. One header, one receiving touch and one hook slide rendered with identical images against `8507d9d` with the contact correction.


## Phase 8 whole-engine validation (26 December 2026)

The reference is `8507d9d` with the one-line correction in phase 6d. The ball and single-tick results match the phase 7b report above. The eight isolated movements have the same drift as `05cb9a6` and pass the existing drift check. The recorded outcome comparison has 0 of 205 figures outside the limits over 12 starts of 22 scenes. The header, receiving touch and hook slide rendered identically to the corrected reference. The 150 planner and shared-clock tests ran under AddressSanitizer and UndefinedBehaviorSanitizer, with six expected failures and no sanitizer findings.

`baseline.py check` continues to return 1 for the inherited forecast miss. On that forecast (index 236), C++ was within 0.038 mm over the whole run and reached the target at the same time. Starting each tick from the Python state gives a maximum difference under `4e-15` km/h. When Python itself starts a billionth of a metre and of a metre per second lower, its speed differs by 0.1148 km/h, more than the native miss of 0.1011 km/h. Both end stopped at the same place. The command still reports the raw miss against 0.1 km/h. No threshold or drift rule was changed.

The phase 7b CI run completed 525 tests. Six assertions failed in the same tests as `05cb9a6`. The eight local errors from the old push, fall and arm bindings are gone. The CI runner also lacked NumPy for one hand-style test that already imported it at `05cb9a6`. It now computes the same population standard deviations with the standard library, with assertions intact. The phase 8 CI rerun had the six known assertion failures, eight expected failures and zero errors. The detailed smoke and the recorded ground-pass kinematics comparison passed.

| Bounded connected-body passage, seed 1 | CPU seconds at `05cb9a6` | CPU seconds after 7b | Seconds played after 7b |
|---|---:|---:|---:|
| Midfield possession | 13 | 12 | 27.12 |
| Deep build-up | 14 | 13 | 27.13 |
| Box possession | 13 | 12 | 26.40 |
| Attacking third | 12 | 11 | 12.13 |
| High press | 3 | 2 | 28.66 |

The four passages with the same ending use about 37 CPU seconds against 41, based on whole-second readings. Deep build-up ends earlier, as explained under 7b, so its CPU times compare different lengths of play. A spread of 22 measured 1.89 to 1.85 normalized ms per tick. The first normalized timings of three pairs and a crowd of eight were noisy. An interleaved retest pinned to the same core, with 14 raw timings on each build, gave 1.225 to 1.145 ms per tick for the pairs and 1.43 to 1.40 for the crowd. All three scenes had identical final-state hashes.

The profile of midfield possession showed the most time in shared-clock calls, building Python body-part objects, finding the nearest point on a bone, evaluating surface clearance, and creating the corresponding contact points. Swept player contact for tackle evidence is still a major Python caller. The shared scene calls fell from 1,091 to 1,067, and Python body-part materializations from 19,185 to 17,990. The six planners' single-call speeds are in the table under 7b. No SIMD or new threads were added in this phase.

**90-minute benchmark blocked.** The 90-minute entry point runs the statistical match. The connected-body, authoritative entry point in `match/bounded.py` stops if it cannot recover a holder. Starting at kickoff with a one-million-action limit on one pinned core reached a recovery horizon after two actions and 29.24 seconds played. This took 11.94 seconds elapsed and 11.91 CPU seconds, or 99.8% of one core. The statistical match finished in 1.36 seconds on the same core. The Cloud machine exposes three logical CPUs and has a quota of two CPUs. There is no measured full-body 90-minute runtime on one or four cores, and the ten-minute target remains unverified. Continuing authoritatively through these stops would require match-flow decisions beyond the migration. The connected body remains off by default.

### Migration self-review

| Decision | Risk and what was checked |
|---|---|
| Keep one engine in C++ behind the existing Python API at 240 Hz | Binary row layouts and status returns must agree. Targeted sanitizer runs cover the new calls. Push, fall and arm bindings now return the statuses Python expects. |
| Keep double precision and preserve seed and cue order | Tiny differences can shift a later contact. All recorded single ticks meet the limit. The isolated movement drift and one changed passage are accounted for above. |
| Reuse exact player rows and build bodies once per state | Cache keys must include the pose and intent. Exact-state caches cap at 1,024 entries. The fixed player and part order keeps ties repeatable. A player's awareness still has room for 24 others. |
| Retain the documented contact and stride corrections | The baseline includes the `Moves.limit` correction. A square sideways push receives no braking bonus. An unreachable limb is bounded by the native solver, with the old check for a body without a stride. The two historically approved limit changes are listed under 6d. |
| Check the ball's possible contacts once per tick | Culling must enclose all contacts the ball can reach after a bounce. The ball check covers 1,300 recorded cases. The uncalled `find_interception` and `contact_velocity` were removed in 7a. |
| Take a whole action forecast in a native call | Preserve action legality, first-contact order, the selected receiver, and observation of individual previews. The shared-clock tests cover the combined pursuit and live trace, including the observer. |
| Keep match intelligence and statistical reporting in Python | Contact, running, catching and pursuit use the existing mechanics. The bounded full-body run still has its original stop conditions. Match flow, decision redesign and the remaining Python action selection are deferred. |
| Skip SIMD and in-match threading for this work | The planner savings were available by removing repeated calls and objects. Parallel play could change contact order or add synchronization cost. There is no valid four-core measurement here. |


## Phase 9 cleanup (26 December 2026)

The build reads the checked-in `native/constants.hpp`. All 356 definitions have the same binary values as the former generator produced. The original Python modules retain the measurement sources and the values still needed by Python code. A calibration change to a value used in both languages needs to be reflected in both callers.

The Python stride timing and spring queries now use the same C++ functions as the live engine. Standing contact zones use the native pose layout for their centres and radii. Python still builds the public collider records, including the timed movement of a caller-supplied limb path. The engine's Python-facing states and read-only views remain available for tests, tools and the match code. The six old body-variant scripts were removed and their historical report points to the revision that can run them.

The before-and-after replay check matched all 17 runs exactly. It includes two matches, five mixed-action passages, a pass-only passage and nine connected-body movement scenes. The 198 focused tests had six expected failures. All 12 native build, row and cache tests passed. The ball, forecast, tick and movement check produced exactly the phase 8 report, and 0 of 205 outcome figures fell outside the recorded limits. A separate comparison of 120 standing and swept layouts found a maximum difference below `5e-16` m. Midfield possession and attacking third finished at the same clock times in the paired run, using 11 and 10 CPU seconds before cleanup and 12 and 10 after, rounded to the nearest second. The 90-minute full-body benchmark remains blocked as described under phase 8.

The five saved ticks corrected in 6d came from four scenes. We reran all 12 starts of those scenes against `8507d9d` with that correction. All 40 outcome figures met the existing limits. The two statistical replays matched `05cb9a6` exactly. Final CI ran 525 tests and reported the six known assertion failures, eight expected failures and zero errors. The detailed smoke and ground-pass checks passed. [Engine CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/51894908188) · [Ground-pass CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/51894908209)

On the final build, the pinned-core kickoff probe again stopped after two actions at 29.24 seconds played. It took 11.41 seconds elapsed and 11.40 CPU seconds, or 99.9% of one core. A plain `-O2` build produced the same accuracy report and took 1.93 ms per tick for 22 spread-out players, compared with 1.95 ms for the default build. Both are medians of five raw CPU timings. The build flags stayed the same.


## Running the checks

**Running things.**

```
python3 -m unittest tests.test_contacts                          # one topic; the slow ones (contacts, gait, arms_hands, jumps, styles) go faster
                                                                 # as one process a test, four at a time (xargs -P4)
python3 tools/checks/baseline.py check                           # balls, ticks, seconds and forecasts: 3 s
python3 tools/checks/baseline.py outcomes A OUT.json SCENE       # a scene a process, four at a time: 22 scenes in 40 s; join the files, then compare
python3 tools/checks/cost.py spread 22                           # run it in turn in this tree and in one of the commit before (git worktree)
```

Outcomes to compare with come from the reference: a worktree of `8507d9d` with the one-line fix under phase 6d. The Python engine takes far longer than this one, so record what a phase needs once.

**Tests that fail, all known.** `test_contacts`: held player (.914, wants under .904), shove (298 N), overpowered shielder (.692), leaning (.409, wants over .420). `test_gait`: shuffle (20.6 m/s, wants under 20). `test_touches`: the carry from standing at skill 55 (ball control, paused). Any other is new.

**How Python and C++ meet.**

- A player crosses as a row of numbers (`movement/player_row.py`, `native/movement/player.hpp`); NaN means "not given". `!NaN` is false in C++: ask `given(x)`.
- `library()` builds on first use. C++ reads its physical constants from `native/constants.hpp`. Python retains the measurement sources.
- Answers to the same question about the same row are remembered, so a tick or a body is never worked out twice.
- `physics.last_pushes`, `physics.contacts.heedless`, `SKIN_GRIP` and `CLOTH_GRIP` are how tests and scenes look in and change things.

**Decided on the way**, to be told to the user at the end with what each costs if wrong:

- Repeated ticks and bodies are remembered by their exact numbers, 1,024 at a time; ticks only for players with a stride. Reusing parts of a body when only eyes or wrists move was tried and not kept: too little gained.
- Handling several forecasts at once (SIMD) and remembering them was skipped: a whole forecast became 47 times cheaper without.
- A leg that pushes exactly sideways no longer gets the 30% bonus by the luck of rounding.
- `solve_limb` no longer raises when a limb cannot reach; the check for bodies without a stride stays in Python.
- A player keeps at most 24 others in mind; above that C++ forgets the oldest.
- Where Python went through a set in no fixed order, C++ goes through players in theirs.
- Tests of inner Python functions now ask small C++ questions of the same name, or measure the finished body.
- The one-tick limit was left alone when one tick on a knife edge was over (6b, 6c); since 6d none is.
- `find_interception` and `contact_velocity` were deleted, not moved: only their own tests used them (7a).
- Whoever the ball might touch is looked for once a tick, in a box it cannot leave, and not again after each bounce (7a).
- The planted-foot limit in the tests went from 1.2 to 1.5 mm, and the shoulder-bump test allows one trip in 16, both with the user's yes.

## Phases 6 to 9

- **Each lettered part of 6 and 7** is its own branch and passes the one-step and one-movement checks, the tests for its topic and a run with memory checks on. A scene over 10% slower means stopping to say what that buys.
- **Random numbers** come from the shared generator of phase 4, so the same fall can be compared in both engines. Draws made outside a tick, such as a strike's error, are made in Python and passed to both.
- **Tests that look inside.** `physics.last_pushes` says what pushed whom in the last press; tests and drawings used to watch `PhysicalPlayer.pushed`. Values that tests change (`SKIN_GRIP`, `CLOTH_GRIP`) are arguments. Scenes that want a player to ignore a hit or not step aside say so in `physics.contacts.heedless`. When the loop moves (7b) all three have to go on working.
- **Phase 8** repeats every check on the whole engine, with the relevant tests, and re-measures the audit's scenes. The 30-match benchmark is not used.
- **Phase 9** deletes what is left of the replaced Python, and the generated header, whose constants become ordinary C++. Commit `8507d9d` keeps the old engine if it is ever needed. Already broken before the migration, and to be deleted too: `tools/body_audit/variants.py` and the scripts beside it that import it.

## What to expect

**A full-body match, today: about 25 hours on one core.** Passages cost 16.7 to 17.4 CPU seconds for each second played, with contact and decisions. Ten minutes on four cores is 2,400 CPU seconds, so everything together has to become about 40 times cheaper, *and* the four cores have to be kept busy. Forecasts became 47 times cheaper once a whole one was a single call, so the target is within reach but not shown: contact and planning are more tangled than forecasts. **After 6b:** 3.7 and 5.4 CPU seconds for each second played, or about 7 hours a match on one core. **After 6c:** 3.1 where the same 27 s are played, or about 5 hours. **After 6d:** 1.0 over the two passages (51 CPU seconds for 51 played; 0.6 in one, 1.9 in the other), or about 1.5 hours a match on one core, not yet spread over four. **Estimate:** 10 to 30 minutes a match after phase 7.

Hardly any of it shows before phase 7, when the loop itself moves: until then each player and tick still goes in and out of Python.

**Time left, estimate:** phases 7 to 9 only; 8 to 16 hours of working time was the estimate for all of 6 to 9. Phase 5 took little over an hour, most of it running checks.

## Side by side

Two can work at once if they share no files. Each records its own checks first and merges before the other builds on it.

| Track | What | Files |
|---|---|---|
| A | 6a, 6b, 6c, 6d in order: each uses the one before | `body/`, `movement/`, `physics/`, `ball/contact.py`, `native/body/`, `native/movement/`, `native/physics/` |
| B | 7a, the ball in the air and on the ground | `ball/air.py`, `ball/ground.py`, `ball/strikes.py`, `native/ball/`, and its own recording in `tests/data/` |

Before phase 9 the tracks shared only the list of constants in `native/__init__.py`. Phase 7b used both tracks.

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
| 4 (baseline) | 24 Dec 2026 | `8507d9d` | 51.9 | 60.2 | 682 + 644 (`deep_build_up` and `midfield_possession`, seed 1) | 0 | 0 | 1 of 205 (A against B) |
| 5 | 24 Dec 2026 | phase 5 | 55.6 (Python the same day 56.0) | 61.8 (61.5) | 419 + 276, against 496 + 460 side by side; they end at other moments | 0 | 7 of 64, 1 of 400 forecasts: see phase 5 | 0 of 45, six scenes |
| 6a | 24 Dec 2026 | phase 6a | 32.8 (phase 5 the same day 52.2) | 48.7 (60.4) | 348 + 350, measured while tests ran alongside | 0 | 8 of 64, 1 of 400 forecasts: see phase 6a | not run: the movement is phase 5's; six scenes again after 6b |
| 6b | 24 Dec 2026 | phase 6b | 10.1 (6a the same day 31.4) | 16.5 (39.9) | 151 + 102, against 314 + 324 side by side; they end at 28.0 and 27.1 s, against 27.1 and 27.1 | 1, on a knife edge: see phase 6b | 8 of 64, 1 of 400 forecasts | 0 of 205, all scenes |
| 6c | 24 Dec 2026 | phase 6c | 7.8 (6b the same day 10.6), at 120 ticks | 6.7 (8.3), three pairs | 64 + 31, against 150 + 101 side by side; they end at 18.1 and 12.0 s, against 28.0 and 27.1, so not comparable: see phase 6c | 1, the same knife edge | 8 of 64, 1 of 400 forecasts | 0 of 205 |
| 6d | 24 Dec 2026 | phase 6d | 1.4 (6c the same day 8.8), at 120 ticks | 0.54 (7.0), three pairs | 29 + 21, against 28 + 54 side by side; they play 15.4 and 35.9 s, against 2.9 and 9.0: see phase 6d | 0 | 8 of 64, 1 of 400 forecasts | 0 of 205 |
| 7a | 24 Dec 2026 | phase 7a | 1.81 (6d the same day 2.15), at 60 ticks | not run: no ball in it | one passage: 81 for 28.2 s played, against 84 for 24.5 | 0, and 0 of 1,300 balls | 8 of 64, 1 of 400 forecasts | after 7b |
