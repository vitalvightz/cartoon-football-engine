# The practice pitch

A small, fast football pitch for testing **how players think**, away from the game's engine. Nothing here changes the game, and the game
imports nothing from here. The design it tests is `docs/PLAYER_INTELLIGENCE_2_TEAM.md`; what came out is in `RESULTS.md`.

**The sandbox:** https://vitalvightz.github.io/cartoon-football-engine/ (once Pages is on, see below). Drag players and the ball, change ratings, tiredness, formations and
tactics, run it, step through it, tap a player to see why. It runs the C++ in this folder inside the page; there is no second simulation. The bottom line says which commit it is.

- **Change it while it runs.** Pause, then move anyone, take him off or bring him back, give him the ball, or change ratings, tiredness, formation or tactics, and carry on. "Changes count: from this moment" keeps everything
  else as it was; "from the start" runs the whole thing again. Each change is listed with its time, can be removed, and is saved with the set-up. Nobody is told about a change: players find out by looking (that a man has gone, everyone knows).
- **Look into a mind.** Paused, tap a player: who he takes in, who is in view but missed, hidden or only remembered, how sure he is of each (the size of the dashed circle) and how far out he really is, what matters to him, where he expects people to be, which opponents worry him, and every option with its score. The C++ goes back to its last kept state,
  thinks the same thought again and writes down what it used (`Notes` in `mind.hpp`). Nothing is worked out for the display alone, and a normal run writes nothing down.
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
python3 -m practice.replay FOLDER               # real passes and real attacks played back on our pitch: under two minutes
```

To watch a run: `lab.page('out.html',[('Title','What to look for',lab.names(),lab.names(),lab.play(lab.side(),lab.side(plan='counter'),60,seed=1))])`,
then open the page. Tap a player to see what he chose, what else he weighed and why.

## What is where

| File | Holds |
|---|---|
| `mind/` | **The brain, in C++.** `mind.hpp` what he knows and wants, `guess.*` what happens next, `worth.*` how good a moment is, `sight.*` what eyes and memory can do, `think.cpp` choosing |
| `look.cpp` | The only place the real pitch turns into what one player believes |
| `world.cpp`, `body.cpp` | The simple pitch: legs, ball, touches, tackles, rules |
| `lab.py` | Builds it, puts the game's own clubs on it, measures, makes the pages (`watch.html`) |
| `real.py`, `real.json` | The same questions asked of real matches and of the pitch. Bassek and others 2025, doi 10.1038/s41597-025-04505-y, CC BY 4.0. Only the averages are kept here |
| `replay.py` | One thing at a time: real passes struck again on our pitch (do they come off, what did he expect?), and real attackers with the real ball against our defenders |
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
How hard he starts, stops and turns is set against real players instead (P1 to P6 in `docs/TESTING_STANDARD.md`). Every difference is listed in `docs/PRACTICE_VS_ENGINE.md`.

## The real matches

`real.json` holds averages only. The matches themselves (2.6 GB, free from figshare, doi 10.6084/m9.figshare.28196177) are not in the repo. `convert.py RAW OUT` makes the small files (24 MB) that
`real.py OUT` reads. The scripts that fitted single numbers were one-off work and would have to be written again.

## Simplified, so don't judge it here

- **Bodies are circles,** set against real players, not against the detailed body, which starts, stops and turns slower than real ones. The first 5 m and the
  505 turn are a little slow (`RESULTS.md`). The detailed body took about 11 to 15 s of computing for one second of 22 players when timed here, so it
  can't be used for hundreds of runs.
- **Tackles are a race of feet to the ball, with luck.** First touches and saves go by odds. The brain sees only what it can judge from where people are. No fouls, headers, shielding or falling.
- **No spin or wind.** After several bounces the ball ends up to 1.9 m short over 4 s.
- **Restarts are plain.** Throw-ins are taken like kicks. After a goal everyone is put back at once.
- A side keeps at least one man besides its keeper. If the keeper goes, nobody else goes in goal.
- The same seed gives the same game on the same machine, not always on another.
