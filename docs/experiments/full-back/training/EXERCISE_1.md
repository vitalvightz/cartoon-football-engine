# Exercise 1. Unopposed build-up

The home team starts with a centre-back on the ball, attacking right. The left-back starts just ahead of him and outside the centre-back pairing. The left winger starts inside. Look for a passing angle the centre-back can use, enough depth to stay connected to the ball, and a change of support as the ball moves. Holding an already useful position, stepping wider and advancing with the play are all credible depending on the situation. Watch whether the full-back offers again after passing and whether he leaves a usable outlet behind an advancing teammate.

Repeat with the winger starting wide and with the far centre-back starting on the ball. All players decide and move freely after the initial setup. In the winger-wide run, watch for separation in both depth and width and the option to support behind the winger. With the ball on the far side, watch whether the full-back remains connected as a potential switch or recycling outlet. No required movement, pass, distance or touch count. Watch each 5.3-second live passage, preceded by a labelled one-second setup view, before interpreting the recorded choices.

The practice pitch requires at least one opposing outfielder for restarts. Start that player in the far corner with the existing counter plan and remove the other away players at time zero. Verify that the remaining opponent neither touches the ball nor comes within 20 m of the ball or the observed full-back. He remains in the scene and can affect forecasts. This is unopposed build-up in the working area.

Fourth start moves the left-back from y48 to y40, a narrower position just inside his centre-back. All four starts use seed 89001, balanced 4-3-3 at level and keeping 75, normal sight, attack toward x105 and left flank toward y68. Slot 1 is the left-back, 2 and 3 the centre-backs, 8 the left winger. The video highlights the left-back in yellow. A dotted line shows the latest chosen target. Player dots show actual positions. Coordinates are metres.

## What the player did

| Start | Full-back's choices and movement | Ball |
|---|---|---|
| Open flank | Holds (25, 48) while the centre-back carries. Shortly after release he aims for (30, 48). Ends at (28.2, 48.3). | Centre-back carries from x19 to x32 and plays a lofted ball toward the striker at 2.98 s. The initial short diagonal outlet remains available. |
| Winger already wide | Holds deeper and inside the winger. After release he chooses a short forward diagonal and ends at (28.1, 49.2). | Centre-back carries and plays another lofted ball toward the striker at 2.69 s. |
| Far centre-back starts with ball | Holds through the pass to the far-side midfielder. Starts moving upfield at 2.09 s after that midfielder releases the ball. Ends at (31.1, 48.9). | Ground pass into midfield, then a lofted ball from the midfielder at 1.86 s. |
| Full-back starts narrow | Holds for the first thought, briefly moves to contest the released ball, then changes to forward and outward support. Ends at (41.2, 44.3). | The centre-back plays a ground ball forward at 0.29 s. The full-back never takes control. |

At the first thought in the narrow start, the closest-scoring outward move aimed at (23.55, 44.78). It had a lower position cost than staying (.01416 vs .01741) and almost the same gain (.01242 vs .01248). Its effort cost (.00327) left the two raw scores only .00006 apart, with hold slightly ahead. This is a genuine choice by the brain. The clip gives the narrow player one decision before the ball leaves. There is no isolated evidence to justify changing the running cost or width valuation. The same player later advances when the picture changes. In the three other starts, his initial position already offers depth or width. The practice clips show no reception by the full-back.

The short diagonal outlet and staying available behind the wide winger look credible. Proactively giving width early enough to receive from a centre-back remains unverified. Compare the narrow start to the professional player who starts moving as the centre-back has the ball and then receives. The passes in our clips often bypass the full-back quickly, so the choice to hold and the carrier's choice to play past him both need to be visible when judging the exercise. Exercise 1 is at the recording review checkpoint.

## Professional clips

Two four-second player-tracking replays with one second of earlier play, selected from the previously used German learning matches. Spell 7 at sample 5 shows the fitted left-back holding a wide position during build-up, moving 1.11 m in total displacement. Spell 10 at sample 5 shows him moving 7.63 m outward and receiving. Both start with a same-side fitted centre-back in possession. These are examples of two plausible responses. Opponents are present, slot roles are fitted from tracking, and the view is a reconstruction of recorded positions.

Tracking source: Manuel Bassek, Robert Rein, Hendrik Weber and Daniel Memmert, *An integrated dataset of spatiotemporal and event data in elite soccer*, CC BY 4.0. Cropped to two passages, oriented to attack right and rendered as dots with the full-back highlighted. [Source data](https://doi.org/10.6084/m9.figshare.28196177) · [Licence](https://creativecommons.org/licenses/by/4.0/)

## Recordings and reproduction

[Practice pitch video](exercise-1.mp4) · [Professional reference video](professional-reference.mp4) · [Decisions](decisions.csv) · [Ball events](events.csv)

Run from the repository root. The HTML generated by the first command is a self-contained interactive replay with the native practice-pitch viewer and inspector. The CSV coordinates at each recorded thought use the nearest playback frame. A target slot of −1 means the option did not name a teammate. The videos require Matplotlib and FFmpeg.

```sh
export PYTHONPATH=.
python3 docs/experiments/full-back/training/build_up.py /tmp/full-back-training
python3 docs/experiments/full-back/training/record.py /tmp/full-back-training/exercise-1.mp4
python3 docs/experiments/full-back/training/record.py /tmp/full-back-training/professional-reference.mp4 --german /path/to/german
```

Practice runtime checkpoint `db20d47`. Nine focused existing tests passed across GoesByTheBallWithoutIt, OffersHimself, ChangedWhileItRuns and DecisionVariability. Each run verified the distant opponent's closest approach and lack of involvement in ball events. The files change the training harness and documentation only. The ordinary-match and cumulative CPU gates apply to a future runtime candidate. Protected data stayed locked.

[Additional Exercise 1 variations and recordings](FOLLOW_UP.md)

[Review of all eight recordings and parallel variations](REVIEW.md)
