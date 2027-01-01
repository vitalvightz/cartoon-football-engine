# Exercise 1 review

**Earlier assessment, superseded by the [carry and support review](ADJUSTING_SUPPORT.md).** The full-back can move early to offer an angle, hold a useful outlet and help play forward once he receives. The clips leave his response to a live press and his ability to draw a defender open. No specific misunderstanding warrants a brain change. Return for review before Exercise 2.

[Four representative recordings](review.mp4) · [Parallel starts](review-starts.csv) · [Original four clips](exercise-1.mp4) · [Four follow-up clips](follow-up.mp4) · [Professional references](professional-reference.mp4)

### What the eight clips show

- **Open flank and winger already wide.** A short diagonal is available in the open-flank start. With the winger wide, the full-back holds deeper and slightly inside. Both are useful starting positions. The subsequent lofted passes bypass him.
- **Far-side build-up and narrow start.** The full-back holds during the opposite-side pass into midfield and steps up after the midfielder plays forward. The narrow start gives him a single thought before release. The ball leaves at 0.29 s, so the subsequent widening shows support for the next phase.
- **Longer possession and open body angle.** In both, the centre-back advances and releases at 5.28 s. The full-back holds a deeper outlet. Starting the carrier facing more toward the flank does not create a separate wide carry or a need to run.
- **Reception and forward carry.** On receiving from a midfielder's pass intended for the winger, the full-back weighs a pass and carries into available space. In the other clip the centre-back advances, while the full-back moves slightly inward and behind to stay within passing distance.

The professional clips show a full-back holding width and, separately, widening early to receive. The latter is the clearest comparison for timing. Our first eight clips give firmer evidence about holding and reacting to the pass than they do about moving before release.

### Check before release

Eighteen 5.3-second starts through `lab.many` and the normal native practice runner. Three starting positions for the full-back, two for the winger, and three shared seeds. Four starts were excluded because the distant defender came within 20 m of the ball or full-back. No prescribed passes or movement. All examples begin with the centre-back on the ball and let the passage play out.

1. **Already available.** In seed 89024 the full-back holds at (25,46) as the centre-back advances and passes inside. He stays available behind the ball. There is no clear missed pass that calls for moving wider.
2. **Behind the centre-back.** In seed 89010 the full-back starts at (15,43), directly behind the ball. At his first thought he chooses a diagonal target toward the free flank. He has moved 4.46 m outward and 2.96 m forward by the centre-back's release at 4.09 s. He offers a new angle before the pass. The centre-back chooses a lofted pass to the striker. The native thought values the new position slightly higher for the team and also rates it as a better place to be. The position cost accounts for more of the preference.
3. **Winger already wide, same deep start.** The full-back chooses the same short diagonal underneath him. This offers a deeper option without occupying the winger's high wide position. The centre-back releases much earlier at 1.98 s. This pair does not establish that the winger caused the full-back to change his initial plan.
4. **Progresses on receiving.** With the full-back slightly inside the ball line, he reaches an unnamed ground pass at 0.82 s, carries toward the middle and plays forward to the striker. The striker takes control at 5.08 s. Here moving toward the touchline would have taken the full-back away from a ball he could reach.

The clear positive case is the player who changes the passing angle while the ball is still with the centre-back. The clear hold case is the player who already provides a short or deeper angle. The two professional clips and the shadow starts give examples of good timing; they do not establish how frequently to widen or when a defender would shut the lane. No runtime, ratings, physical work, regression thresholds or protected data changed.

Reproduce from the repo root with `PYTHONPATH=. python3 docs/experiments/full-back/training/review.py /tmp/fb-review`.
