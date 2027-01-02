# Where the practice pitch differs from the game

So the two can be brought together later. **Real players decide which side is right, not the game.** Add a line whenever a change here makes one more difference.
The game is `match/`, `movement/`, `physics/` and `ball/`. Nothing in it has been changed.

## Different on purpose: the pitch is nearer to real players

| What | Practice pitch | Game | Real | To bring them together |
|---|---|---|---|---|
| **How hard he starts** (`fresh` in `world.cpp`; `capacity` in `match/players.py`) | 5.3 m/s² at 50, 5.8 at 65, 6.1 at 75, 6.5 at 90 | 4.7, 5.8, 6.5, 7.1 | 10 m: 1.87 s at 50, 1.75 at 65, 1.63 at 90. The pitch: 1.84, 1.73, 1.61; with the game's: 1.92, 1.73, 1.55 | Same formula in `capacity`, then the sprint benchmarks B1 and B2 again |
| **What decides stopping and turning** | Agility and balance | Acceleration, almost alone | Quick starters don't turn better; levels differ more in turning than in sprinting | Move `brake` and `lateral_accel` off `a0` in `capacity`; then B3, B7, B8 and the slide and shove tests, which all feel it |
| **How hard he stops** | 4.8 m/s² at 50 | 4.0 (circle), 3.7 (detailed body) | 4.87 ± .70 | As above. The detailed body has its own limits as well: [historical open failures](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/PHYSICAL_BENCHMARK_HISTORY.md#open-failures) |
| **Reaction time** (`REACTS` in `world.cpp`; `cue` in `match/players.py`) | .23 s for everybody | .18 to .38 s by anticipation and decisions | Elite and sub-elite players don't differ in it (Huijgen 2015, 10.1371/journal.pone.0144580); .23 is what a 75 had, not a measurement | Take both ratings out of `cue`; anticipation then has to act by reading the play |
| **When the next touch comes** (`TOUCHES` in `think.cpp`) | .14 s on average, fitted to this pitch | Worked out from real steps | | Measure it again on the game's own dribbling |
| **What he believes** | Eyes, memory, doubt: `mind/`, `look.cpp` | An older, simpler picture | | The game needs its own `look.cpp` and a way to carry an `Option` out |
| **Playing it while running the wrong way** (`kick` in `world.cpp`) | He must lose that speed first, at 3.2 m/s² | Not compared yet | 211 real men with the ball: 3.2 m/s² | Compare with the game's own kicks |

## The same in both

The law of running, braking and turning (only the numbers above differ), top speed, turning the body, backwards and sideways shares, tiredness, the ball in the air and rolling, and how far passes and shots stray.
`SameLawsAsTheGame` in `practice/test_practice.py` runs legs and ball side by side, and still passes.

## Different because the pitch is simple

| What | Practice pitch | Game |
|---|---|---|
| Body | A circle | A whole body: feet, weight, balance, contact |
| Tackles, first touches, saves | A race of feet and some luck; after deciding to lunge, execution delay cannot be negative (step 4, provisional) | Worked out from contact |
| Headers, shielding, fouls, falling | None | Yes |
| Ball | Backspin on lofted balls only, by the game's own law (5 turns a second, struck at 26°: then real flight times from 16 to 51 m fit within about .1 s, .12 at worst); no other spin, no wind; skids at 6.2 m/s² before it rolls, set from real passes | Side spin, wind; a rolling ball goes about 2 m too far after 1.6 s against real ones; look at the skid when the two are joined |
| Balls over the top | .25 to .31 come off; the same balls in real matches .46. How our men run onto a ball is too simple | Not measured |

## Off in both

- The first 5 m from a standing start is about .08 s slow at 65.
- The 505 turn is slow, though within the spread: 2.44 s at 65, real 2.31 ± .15.
- Stopping and turning above 65 have no study behind them.
