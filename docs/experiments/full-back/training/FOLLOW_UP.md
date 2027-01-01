# Exercise 1 follow-up

[Watch the 29-second practice video](follow-up.mp4) · [Four stills](follow-up-stills.png) · [Both players' choices](follow-up-decisions.csv) · [Ball events](follow-up-events.csv) · [Full-back's first on-ball options](reception-options.csv)

The gold ring marks full-back #1. The first line below the pitch reports his latest choice and target. The second line reports centre-back #2's choice and the latest ball event. Positions come from the practice pitch. Dotted lines are targets. Home attacks right and the left flank is at the top. The away player stays outside the exercise area as in the original drill. Each clip starts with a labelled one-second setup view, then runs continuously from the start of play. The live segments last 6.1, 6.1, 7.1 and 5.4 seconds. The setup view is outside those timings.

| Situation | What the players did |
|---|---|
| Centre-back keeps possession longer | The centre-back carried and kept the ball until 5.28 s, compared with 0.29 s in the earlier narrow start. The full-back had time to change his position and held (25, 46) throughout. The centre-back carried ahead of him and played a ground pass to the attacking midfielder. Holding preserved a deeper outlet. This clip shows no proactive move to increase width. |
| Centre-back opens toward the flank | Same setup and seed, with only the centre-back's initial body angle changed from straight ahead to 45° towards the flank. The full-back chose the same holding position until the ball was released. The centre-back turned into his forward carry and again released toward the attacking midfielder at 5.28 s. This isolates a starting body-angle cue. A completed turn and carry towards the flank during live possession would be a different observation. |
| Full-back receives | The centre-back chose a forward ground ball. The midfielder reached it and played a pass aimed at the winger. The full-back went to meet the travelling ball and took control at 4.18 s. At 4.19 s he chose to carry forward into open space and continued forward. The clip follows the ball for 2.9 seconds after reception, then stops before the distant opponent enters the exercise area. His first thought also considered a playable forward pass to midfielder #5 with nearly the same raw value (.05218 vs .05278). This is one example of choosing between carrying and releasing. |
| Centre-back carries forward | The centre-back started at (17, 36) and released from (31.30, 35.64) at 2.98 s. The full-back started wide at (29, 60), immediately chose (26.64, 55.59), and followed that target during the carry. He shortened the lateral passing distance and became a deeper support option. Once the ball went forward he set a higher target. His initial adjustment began before the carry developed, so this shows how the support position changed relative to the ball, with limited evidence of a fresh response during the carry. |

The longer-possession case combines secure possession with forward carrying. It does not isolate a stationary hold. The natural reception was selected from a small set of plausible starting layouts after the earlier starts bypassed the full-back. Keep the reception as a coaching example. It gives no estimate of how often he would receive and is not evidence that the centre-back deliberately found him. The original [professional reference clips](professional-reference.mp4) show holding and widening to receive. The professional passages include live opposition.

Both longer-possession clips use seed 89024, chosen from the existing setup because both centre-backs naturally held the ball for more than four seconds. The other two use the earlier seed 89001. No forced pass, timed player instruction, runtime edit or physical change. The initial orientation uses the existing replay setup function. Exercise 1 remains at review.

From the repo root:

```sh
PYTHONPATH=. python3 docs/experiments/full-back/training/follow_up.py /tmp/full-back-follow-up
```

The command produces the MP4, CSVs and a self-contained HTML replay. Select a clip and click a player to inspect the choice.
