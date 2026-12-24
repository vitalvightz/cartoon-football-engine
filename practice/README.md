# The practice pitch

A small, fast football pitch for testing **how players think**, away from the game's engine. Nothing here changes the game, and the game
imports nothing from here. The design it tests is `docs/PLAYER_INTELLIGENCE_2_TEAM.md`; what came out is in `RESULTS.md`.

```
python3 -m practice.experiments                 # every layer 2 experiment: some minutes
python3 -m practice.experiments shape runs      # just these
python3 -m unittest practice.test_practice      # seconds
python3 practice/bodies.py                      # do the circles run like the detailed body?
```

To watch a run: `lab.page('out.html',[('Title','What to look for',lab.names(),lab.names(),lab.play(lab.side(),lab.side(plan='counter'),60,seed=1))])`,
then open the page. Tap a player to see what he chose, what else he weighed and why.

## What is where

| File | Holds |
|---|---|
| `mind/` | **The brain, in C++.** `mind.hpp` what he knows and wants, `guess.*` what happens next, `worth.*` how good a moment is, `think.cpp` choosing |
| `look.cpp` | The only place the real pitch turns into what one player believes |
| `world.cpp`, `body.cpp` | The simple pitch: legs, ball, touches, tackles, rules |
| `lab.py` | Builds it, puts the game's own clubs on it, measures, makes the page (`watch.html`) |
| `experiments.py` | What each experiment expects, and running it |

## Moving the brain to the detailed bodies

`mind/` includes nothing but itself. It gets a `Picture` (what he believes), a `Self` (what he feels of his own body) and his team's plan. It
gives back one `Option`: go there, win it, pass to him, carry it, shoot. It never sets a position, a speed or an outcome. So the full engine
needs its own `look.cpp` and its own way of carrying an `Option` out, not a second brain. **That is the design. It has not been done yet.**

## The same as the game

Clubs, ratings, formations and positions; how attributes become pace, acceleration, turning and tiredness; running, braking and turning
(`movement/stepping.py`); the ball in the air and on the grass; how far passes and shots stray. The tests run the legs and ball beside the game's.

## Simplified, so don't judge it here

- **Bodies are circles.** The detailed body needs about 24 s of computing for one second of 22 players, so it can't be used for hundreds of runs. Given
  the same orders the circles stay about 1 m from it (3.4 m at worst) but get about 7 to 27% quicker, so everyone here reacts a bit too well.
- **Tackles go by odds,** as do first touches and saves. No fouls, headers, shielding or falling.
- **No spin or wind.** After several bounces the ball ends up to 1.9 m short over 4 s.
- **Restarts are plain.** Throw-ins are taken like kicks. After a goal everyone is put back at once.
- Players can't block each other's view.
- The same seed gives the same game on the same machine, not always on another.
