# Cartoon football engine

A football simulation: a season of matches, with players and ball that move by physics.

```
python3 main.py --help                                          # play a season
python3 -m unittest discover -s tests -t .                      # every test
python3 -m unittest tests.test_keeper                           # one topic
python3 tools/viz/draw.py strip SCENE OUT.png                   # draw a movement
python3 tools/checks/same.py record BEFORE.json                 # before a change that should alter nothing ...
python3 tools/checks/same.py compare BEFORE.json                # ... and after it
```

## Where things are

| Folder or file | What it holds |
|---|---|
| `match/` | Playing a match. `play()` in `match/__init__.py` is the order of events; each step is a method in the file named after its topic. |
| `physics/` | Players and ball together, tick by tick: contacts, tackles, the keeper, control and carrying. |
| `movement/` | One player: running, jumping, balancing, falling. `PhysicalPlayer` is in `player.py`, its topics in `player_*.py`. |
| `body/` | The body's shape and gait: bones, arms, legs, feet, hands. |
| `ball/` | The ball: flight, ground, strikes, contacts, shots. |
| `engine.py` | Front door: `new`, `fixtures`, `match`. |
| `league.py`, `main.py` | The season, and the command line. |
| `players.py`, `attributes.py`, `squads.py`, `ratings.py` | Players, what their attributes mean, selection and substitutions, match ratings. `ATTRIBUTES.md` is made from `attributes.py`. |
| `tactics.py`, `passing.py`, `defending.py`, `duels.py`, `discipline.py` | Rules the match uses for each. |
| `tests/` | Named by topic, like the code. Ratings, tolerances and benchmarks follow `docs/TESTING_STANDARD.md`. |
| `tools/`, `benchmarks/` | Drawings and checks; comparisons with real football. Results are in `benchmarks/results/`. |
| `practice/` | A separate small pitch for testing how players think, with simple bodies. Not part of the game. See its `README.md`. |
| `docs/` | Plans and audits in use. `docs/history/` holds finished batches, `docs/experiments/` patches that were tried. |

Each package's `__init__.py` lists its files in a line each. In `body`, `ball`, `movement` and `physics` a file uses only those listed above it, and the packages build on each other in this order: `body` → `movement` → `ball` → `physics` → `match`. A few functions in `movement` and `passing.py` still reach forward into `physics`, importing it inside the function.

## Where to look when something is wrong

| What you see | Start in |
|---|---|
| A step, knee or foot looks wrong | `body/gait.py`, then `body/stance.py` or `body/swing.py` |
| Arms or hands look wrong | `body/arms.py`, `body/hands.py`; holding and barring: `physics/arms.py` |
| A start, stop or cut is too quick, too slow, or not where its feet push | `movement/player_footing.py` (`_pushed_off`), then `placement` in `body/stride.py` and `plan_push` in `body/gait.py` |
| A player falls too easily, or not at all | `movement/player_balance.py`, `movement/player_footing.py` |
| A fall, slide or getting up looks wrong | `movement/player_falls.py`, `movement/dive.py` |
| A jump or header looks wrong | `movement/player_jumps.py`, `movement/jump.py`, `physics/dives.py` |
| A player runs into someone, or swerves oddly | `movement/player_awareness.py` (`goes_round`, `avoids`) |
| Bodies, goalposts or a player's own limbs pass through each other | `physics/solid.py`; measure with `tools/checks/solid.py` |
| Pushes too hard or too soft, bodies fly apart | `physics/contacts.py`, `physics/constants.py` |
| The ball flies, bounces or rolls wrongly | `ball/air.py`, `ball/ground.py`, `ball/strikes.py` |
| A touch or dribble goes wrong | `physics/carry.py`, `physics/steering.py`, `physics/sole.py` |
| A save goes wrong | `physics/keeper.py`; in the statistical match: `match/shooting.py` |
| Too many or too few shots, goals or crosses | `match/chances.py`, `match/crossing.py`, `match/shooting.py` |
| Fouls and cards | `match/referee.py`, `discipline.py` |
| Substitutions, formations, pressing | `match/management.py`, `tactics.py` |
| Wrong restart, or the wrong side gets the ball | `match/restarts.py`, `match/possession.py` |

## Good to know

- `match()` plays the statistical match. The bounded physical runs (`physical_pass_limit=`) are in `match/bounded.py`.
- What the steps of a match share is in `match/state.py`, grouped by how long it lasts: `self.dice`, `self.record` and `self.shadow` for the whole match, `self.attack` for one attack, and a `chain`, `shot` or `run` handed from step to step. Teams, tactics and positions start in `match/setup.py`.
- An attack, chain, shot or run is made afresh each time and has no defaults. An `AttributeError` on one means a step read something no step had set yet.
- `self.attacking` and `self.defending` are side numbers: 0 home, 1 away.
- The longest physical functions are a short list of named steps on a small class: `GaitTick` (`body/gait.py`), `Press` (`physics/contacts.py`), `GroundDuel` (`physics/duel.py`), `CarryTouch` (`physics/carry.py`).
- With the connected body on, a player means to go somewhere (`wants`) and only its planted feet take it there: no harder than they reach, grip and its joints bear, and not at all in the air. Its feet are set for that push before it comes.
- To replace a function in a test, use `tests.swap.swap(package, name=new)`: files import names from each other, so setting it on the package alone does nothing.
- Reports in `docs/` written before 23 December 2026 use the old names: `body.py`, `ball.py`, `movement.py` are now the folders, `physics_clock.py` is `physics/`, and `test_body.py` and `test_ball_state.py` are split by topic in `tests/`.


## Optional analytical match reports

The existing match xG, xA, ratings, form and outcomes remain unchanged. Set both
`FOOTBALL_XG_COMMAND` (a JSON array of executable and arguments) and
`FOOTBALL_XT_GRID` (path to a separately obtained 8-row × 12-column xT grid) once
in the shell that runs the engine. Full matches then automatically attach
`analytics` after play. Bounded physics runs never invoke analytics. The xG worker
uses the existing isolated Soccer xG environment; no old ML dependencies enter
this engine's Python environment.

Example, from the repository root, **if** `soccer-xg-ready` is the installed
legacy Docker image and `/tmp/xt_grid.json` is your supplied grid:

```bash
export FOOTBALL_XG_COMMAND="[\"docker\",\"run\",\"--rm\",\"-i\",\"-v\",\"$PWD:/engine:ro\",\"-e\",\"PYTHONPATH=/engine\",\"soccer-xg-ready\",\"python\",\"-m\",\"stats.xg_worker\"]" FOOTBALL_XT_GRID=/tmp/xt_grid.json
python3 main.py --save season.json next
python3 main.py --save season.json analytics
```

The subprocess protocol is one match JSON on stdin and the existing
`predict_report` output on stdout. If the worker exits, times out, or returns
invalid data, the game report records an explicit analytics error instead of
inventing values. A `complete` report means all recorded shots were predicted,
no eligible xT event was skipped, and all recorded eligible pass-to-shot links
were usable; it does not mean the underlying event feed is complete. `partial`
reports include the available sums and their coverage. Season totals separate
model/grid combinations and count matches with unavailable or partial data.
Historical matches without events cannot be retroactively scored. The xT grid
is not redistributed; the basic Soccer xG and set-piece estimates retain their
existing model limitations.

Experimental player ratings are 0–100 percentiles against earlier complete
reports in the same natural-position group and model/grid combination. They
require 30 minutes played and 30 eligible prior appearances in that position.
Outfield players have equal-weight shooting, creation/progression and defending
components; keepers use save percentage, distribution and discipline/errors
(save percentage is not PSxG and no grade is issued without a recorded save or
goal conceded). Match ratings and season means are analytical only; weights and
thresholds are provisional, not validated player-quality measurements. No rating
is invented from missing data or insufficient comparisons.
