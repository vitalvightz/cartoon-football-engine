# The practice pitch

A small, fast football pitch for testing **how players think**, away from the game's engine. Nothing here changes the game, and the game
imports nothing from here. The design it tests is `docs/PLAYER_INTELLIGENCE_2_TEAM.md`; what came out is in `RESULTS.md`.

**The sandbox:** https://vitalvightz.github.io/cartoon-football-engine/ (once Pages is on, see below). Drag players and the ball, change ratings, tiredness, formations and
tactics, run it, step through it, tap a player to see why. It runs the C++ in this folder inside the page; there is no second simulation. The bottom line says which commit it is.

- **Change it while it runs.** Pause, then move anyone, take him off or bring him back, give him the ball, or change ratings, tiredness, formation or tactics, and carry on. "Changes count: from this moment" keeps everything
  else as it was; "from the start" runs the whole thing again. Each change is listed with its time, can be removed, and is saved with the set-up. Nobody is told about a change: players find out by looking (that a man has gone, everyone knows).
- **Look into a mind.** Paused, tap a player: who he takes in, who is in view but missed, hidden or only remembered, how sure he is of each (the size of the dashed circle) and how far out he really is, what matters to him, where he expects people to be, which opponents worry him, and every option with its score. The C++ goes back to its last kept state,
  thinks the same thought again and writes down what it used (`Notes` in `mind.hpp`). Nothing is worked out for the display alone, and a normal run writes nothing down.
- **Mobile brain inspector.** Tap a player to pause and open his recorded thought. Choices shows the selected action and its alternatives (expand for every option); Show target highlights an alternative without changing play. Vision, Next moves, Threats and Memory separate observations, forecasts, perceived danger and viewer-only errors. Future-holder influence is a calculation weight, not a probability. All figures use existing C++ notes and replay frames; no new brain calculations or saved-set-up keys.
- On your own machine: `python3 -m practice.play`, then http://localhost:8000. Restart it after changing the code.
- `.github/workflows/sandbox.yml` rebuilds the link whenever the main branch changes. A failed test or build leaves the last working page up. Switched on once, at Settings > Pages > Source > GitHub Actions.
- Saved set-ups live in the visitor's browser and keep only what was changed, so they run on the newest brain. **Don't rename the keys** `pitch-setups` and `pitch-now`; `valid` in `watch.html` fills in anything new.

```
python3 -m practice.experiments                 # every layer 2 experiment: some minutes
python3 -m practice.experiments shape runs      # just these
python3 -m unittest practice.test_practice      # seconds
python3 -m practice.bodies                      # do the circles run like real players? `detailed` adds the game's body
python3 -m practice.compare c0cf981 .           # is this brain nearer to real football than that one? --all and --cost too
python3 -m practice.real                        # the pitch beside seven real matches: about a minute
python3 -m practice.real FOLDER                 # other real matches beside those seven, with the lowest and highest match
python3 -m practice.replay FOLDER               # real passes and real attacks played back on our pitch: under two minutes
```

To watch a run: `lab.page('out.html',[('Title','What to look for',lab.names(),lab.names(),lab.play(lab.side(),lab.side(plan='counter'),60,seed=1))])`,
then open the page. Tap a player to see what he chose, what else he weighed and why.

## Fast parallel 2D experiments

Follow the repository [full-passage evidence protocol](../docs/FULL_PASSAGE_ANALYSIS.md): select complete contextual passages, preserve raw/reproducible evidence and synchronise successive thoughts with actual play. Short isolated diagnostics remain useful, not a substitute for normal-play evidence.

**The default batch runner already exists:** [`lab.many(jobs)`](lab.py) (`#30`, [original PR](https://github.com/vitalvightz/cartoon-football-engine/pull/30)) maps `(function, arg1, ...)` jobs onto a `ProcessPoolExecutor`. It runs the same C++ brain as the browser without a browser, and returns results in input order. `compare.py`, `real.py`, `replay.py` and existing tests already use it. Each process has its own native library state (including the global brain weights); do not substitute threads or parallelise dependent ticks.

- For routine batches use `lab.Run(..., keeps=False).go(seconds)` or `lab.play(...)` (which already sets `keeps=False`). This skips retained rewind states and full explanation work introduced for the inspector; regular frames, thoughts and events still exist. `told()` copies these records to Python; read them only if needed and reduce to compact serialisable results inside the worker. `silent=True` is **not** a performance setting: it disables teammate calls, changing football behaviour.
- For a selected replay use `keeps=True` (default), the same seed/start/changes, `r.inside(who,t)` for a real thought, and `lab.page(...)` or the existing viewer for recordings. `go(t)` advances to absolute simulated time `t`. Check diagnostic/plain-run decision and outcome parity if using instrumentation.
- Reproduce source-backed coaching starts (or explicitly labelled isolated calculation diagnostics) with `lab.start`, `lab.side`, `lab.change` and existing replay helpers; use context-defined live simulation including relevant lead-in and resolution (short exercises are diagnostic); label static setup separately, varying the actual football situation as well as seeds. See [positional coaching](../docs/POSITIONAL_COACHING.md#fast-varied-2d-scenario-batches-default-training-workload). Keep ordinary-match transfer and risk-based validation.
- Warm `lab.lib()` once before dispatch; it caches the compiled C++ by source hash. Use one batch rather than repeatedly creating worker pools; `many` uses the executor's default worker count (no `workers=` argument). Avoid multiple agents or nested pools saturating the same machine. Routine worker/timing reports are unnecessary; measure only when performance is unusually slow or when checking a speed claim. Prefer existing tooling over a new runner.

Optional throughput diagnostic (use only when investigating a slowdown or making a speed claim; run as an importable Python script from the repository root; repeated kick-offs are **not** a coaching evidence suite):

```python
from time import perf_counter
from practice import lab

def trial(seed):
    a = lab.side(level=75, formation='4-3-3')
    r = lab.Run(a, a, seed=seed, keeps=False).go(5)
    return seed, r.c.thoughts, r.c.events  # compact result, no recording/export

if __name__ == '__main__':
    lab.lib()  # warm the compiled library when investigating performance
    t = perf_counter()
    results = lab.many([(trial, seed) for seed in range(1, 101)])
    print(len(results), 'starts in', perf_counter() - t, 'wall seconds')
```

For comparison, `python3 -m practice.compare BASE . --all` runs 120 two-minute matches per version on matched seeds (not the separate 320-match gate); `practice.replay` runs learning-match situations in parallel. For the fixed brain CPU gate use `python3 -m practice.compare 4859ec6 . --cost --all` **without competing workloads**: the two versions deliberately take turns on the same machine. [#117](https://github.com/vitalvightz/cartoon-football-engine/pull/117) reduced cumulative thinking cost from 111.1% to 99.5% at that checkpoint, preserving all 64 tested match traces and 52 tests. [#129](https://github.com/vitalvightz/cartoon-football-engine/pull/129) already used 1,203 eight-second defensive runs and 4,411 attacking moments. These are historical results, not today's throughput or latest CPU measurement.

## What is where

| File | Holds |
|---|---|
| `mind/` | **The brain, in C++.** `mind.hpp` what he knows and wants, `guess.*` what happens next, `worth.*` how good a moment is, `sight.*` what eyes and memory can do, `think.cpp` choosing |
| `look.cpp` | The only place the real pitch turns into what one player believes |
| `world.cpp`, `body.cpp` | The simple pitch: legs, ball, touches, tackles, rules |
| `lab.py` | Builds it, puts the game's own clubs on it, measures, makes the pages (`watch.html`) |
| `real.py`, `real.json` | The same questions asked of real matches and of the pitch. Bassek and others 2025, doi 10.1038/s41597-025-04505-y, CC BY 4.0. Only the averages are kept here |
| `matches.json` | Which of the newer real matches are for learning, which are kept unseen, and every time those were opened |
| `replay.py` | One thing at a time: real passes struck again on our pitch (do they come off, what did he expect?), and real attackers with the real ball against our defenders (`closing`: do they close down, cover, hold and mark?; `line`: does the back line stand and move like the real one, and who stays back in our own matches?), or against one of ours among ten real mates (`alone`); with the ball, one of ours as a real man's mate (`offering`), and all 22 ours from the moment a real man gets it (`onball`) |
| `compare.py` | Any two versions of the brain, by commit, on the same seeds beside real football; and what they cost |
| `play.py` | Runs the sandbox here, or builds it as one file (`build`). Permanent changes: managers in `PLANS` (`lab.py`), the brain's weights in `mind/mind.hpp`. The C++ rebuilds itself |
| `experiments.py` | What each experiment expects, and running it |

From Python: `lab.play(..., changes=[lab.change(5,'off',14)])`, or `r=lab.Run(home,away,seed).go(10)`, then `r.edit([...]).go(20)` and `r.inside(who,t)`. Players 0 to 10 are home, 11 to 21 away.

## Asking the brain what it thinks of a moment

`lab.moment(ours, theirs, holder)` gives what a moment is worth to the side with the ball, and the chance it soon loses it. Move one man and ask again, to see whether
the brain sees the point of a run, a block or a cover. `python3 -m practice.experiments defending` compares the defending with real matches.

## Moving the brain to the detailed bodies

`mind/` includes nothing but itself. It gets a `Picture` (what he believes), a `Self` (what he feels of his own body) and his team's plan. It
gives back one `Option`: go there, win it, pass to him, carry it, shoot. It never sets a position, a speed or an outcome. So the full engine
needs its own `look.cpp` and its own way of carrying an `Option` out, not a second brain. **That is the design. It has not been done yet.**

## The same as the game

Clubs, ratings, formations and positions; how pace, turning the body and tiredness come from ratings; the law of running, braking and turning
(`movement/stepping.py`); the ball in the air and on the grass; how far passes and shots stray. The tests run the legs and ball beside the game's.
How hard he starts, stops and turns is set against real players instead ([P1 to P6](../docs/BENCHMARKS.md#the-practice-pitchs-legs)). Every difference is listed in `docs/PRACTICE_VS_ENGINE.md`.

## The real matches

None of the matches are in the repo, only averages (`real.json`) and the list (`matches.json`).

| Set | What | Use |
|---|---|---|
| The seven | Bundesliga 1 and 2, 2022/23, filmed by fixed cameras. 2.6 GB, figshare, doi 10.6084/m9.figshare.28196177, CC BY 4.0 | As before: every check so far. The brain was tuned beside all seven, so they can't show whether it only fits them |
| `learn` | 7 A-League matches 2024/25, 6 clubs | Look, tune, try things out |
| `reserved` | 9 A-League matches, 7 other clubs | **Kept unseen**: only the last check of a finished step |
| `spare` | 4 matches between those two groups of clubs | Untouched, for when `reserved` is used up |

The A-League matches are [SkillCorner open data](https://github.com/SkillCorner/opendata) (MIT licence, credit SkillCorner). The sets were fixed before anything was measured.

```
python3 -I practice/convert.py RAW OUT                      # the seven, after downloading them: 24 MB
python3 -I practice/convert.py skillcorner OUT              # downloads the 20 itself (1.8 GB, keeps 57 MB), a minute or two
python3 -m practice.real OUT/learn                          # or practice.replay OUT/learn
REAL_OPEN="step 3, commit abc1234" python3 -m practice.real OUT/reserved
```

**The rule for `reserved`.** Only for meaningful checkpoints, never for routine development: open it once a step is finished on the other matches, on the code that would be merged, with what you expect written down first. The lock writes each opening into `matches.json`; commit that.
Report what comes out, good or bad. If something is then changed because of it, those matches are no longer unseen: move them to `learn` and use `spare` next.

**Estimated positions are not measurements.** The A-League matches are filmed from the television picture. A man off the screen gets a position SkillCorner worked out, not one anybody saw. `seen` in the files says which is which. On the 7 `learn` matches, in play:

| Outfield players, by distance from the ball | Really tracked | Share of all positions |
|---|---|---|
| under 5 m | .96 | .08 |
| 5 to 10 m | .94 | .11 |
| 10 to 20 m | .87 | .28 |
| 20 to 30 m | .63 | .25 |
| 30 to 45 m | .36 | .23 |
| over 45 m | .20 | .05 |

All outfield players .67, keepers .19. So:

- **Good evidence:** what happens within about 20 m of the ball.
- **Weak evidence:** whole-team width and length, the back line, how a side slides, distance run, how far men run on, and counting men goal side. `practice.real` puts `~` before these when such matches are shown. They can raise a question, never settle one or decide whether a step passes. For those, the seven Bundesliga matches, with everyone tracked, count for more.
- **Never fit how men move or where they stand on estimated positions:** that would copy SkillCorner's guess, not football. Use only men with `seen` true. `real.strays` doesn't look at `seen`, so don't use it on these matches.
- Tracked isn't perfect either: SkillCorner puts its own naming of players at about 97% right and advises smoothing speeds. Replays have no positions and count as not in play, so be careful with counts by the hour too.

On `learn`, a side without the ball is 30 m long, not 33, and there are 24 forward carries over 10 m, not 29. The league or the filming could cause either. One match can differ from the next by more than that, so look at the lowest and highest too.

The scripts that fitted single numbers were one-off work and would have to be written again.

## Simplified, so don't judge it here

- **Bodies are circles,** set against real players, not against the detailed body, which starts, stops and turns slower than real ones. The first 5 m and the
  505 turn are a little slow (`RESULTS.md`). The detailed body took about 11 to 15 s of computing for one second of 22 players when timed here, so it
  can't be used for hundreds of runs.
- **Tackles are a race of feet to the ball, with luck.** A ball on the ground is taken down by odds, and so are saves. A ball above the knee meets thigh, chest or head and comes off it as in the detailed engine; nobody jumps or aims a header yet. The brain sees only what it can judge from where people are. No fouls, headers, shielding or falling.
- **No spin or wind.** After several bounces the ball ends up to 1.9 m short over 4 s.
- **Restarts are plain.** Throw-ins are taken like kicks. After a goal everyone is put back at once.
- A side keeps at least one man besides its keeper. If the keeper goes, nobody else goes in goal.
- The same seed gives the same game on the same machine, not always on another.
