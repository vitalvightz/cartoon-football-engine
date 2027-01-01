# What the professional full-backs do differently

[Watch the matched replays](matched-support.mp4). Teal follows the professional, gold follows our full-back. Every clip starts before the centre-back receives. The ball and the other 21 player tracks are the same for both paths. Only our full-back decides and moves freely in the replay. Opponents cannot react to him, so this comparison assesses positioning and timing. It cannot establish the pass the centre-back would choose with our full-back in the scene. Positions and fitted roles come from the [German learning data and licence](EXERCISE_1.md#professional-clips).

| Passage | Professional | Our full-back |
|---|---|---|
| 67 • keeper plays to CB | Moves wider during the pass, then goes up about 10 m with the carry. Ends about 8 m ahead of the centre-back and outside him. | Starts to widen but drops during the pass. Advances about 1 m during the same carry and ends 6 m behind the centre-back. |
| 75 • midfielder plays back, CB carries diagonally toward the flank | Moves 6 m wider before reception. As the centre-back carries toward him, he moves up another 13 m and wider by 8 m. Keeps a forward angle outside the carrier. | Barely widens before the reception, then drifts back by 1 m during the carry. Ends about 10 m behind the centre-back, close to the carrier's lateral line. |
| 1176 • full-back starts deeper | Follows the carry in depth and widens gradually. Ends about 8 m behind as a separate outlet. | Advances sooner, then covers less ground during the carry. Ends about 9 m behind and has still provided a similar deep option. This is a timing difference with a plausible final position. |
| 1039 • full-back has just played to CB | Holds a wide recycling position while the centre-back carries away. | Also holds a deeper outlet and gives up another 4 m of depth relative to the professional. There is no clear reason in this clip to demand an advance. |

Distances during the carry use the recorded possession window, capped at the end of the clip. In 1039 the replay starts just after the full-back releases the ball. The other clips begin with the earlier ball holder. Span is six or seven seconds per clip.

**The missing behaviour is the second movement.** Even when he starts to offer a position, our player often stops updating the angle as the carrier moves into a different lane. In 75 the professional responds twice, first during the incoming pass, then again during the diagonal carry. Our player has the second decision available. At 4.49 s, the best forward-and-outward candidate slightly beats his existing target in raw worth, yet the recorded choice keeps the old target. At the next inspected thought at 5.89 s, the best adjustment scores below the hold again. That is evidence of a brief advantage lost to commitment, followed by weak valuation of the later move. The reference position was moving in the right direction. It gives a narrower problem to diagnose than increasing width or lowering all running costs.

No runtime change. The earlier walking alternative stays reverted. Exercise 1 remains open.

Reproduce from the repo root with `PYTHONPATH=. python3 docs/experiments/full-back/training/matched_support.py /tmp/matched-support.mp4 /path/to/german`.
