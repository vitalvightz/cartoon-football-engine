# Adjusting support as the ball moves

The earlier review accepted shadow play too readily. Reopen Exercise 1. The narrow long hold lasts until the centre-back has carried about 26 m. Replay the eight recorded starts, the existing matched widths and depths, and the receive/carry/pass sequence. Compare the path before release with the professional hold and widening reference.

Test one omission first. Small destinations in the movement search start at jog pace. Walking is ordinarily tried only at the winning destination. When staying wins, a walk to a useful new angle cannot win at the alternatives priced as jogs. Compare the strongest nearby jog with the same destination at the existing walk pace before the choice, keeping the original uncertainty spread. Keep it only if the player adjusts *before* the carrier releases, holds when the outlet stays useful, and preserves the carry/pass sequence and existing regressions. Stay within the fixed CPU ceiling. No change to the value of width, shape or running.

## The play before the receiver gets it

[Watch the complete lead-ins](build-up-lead-in.mp4). The first two clips begin in open play with the keeper, then go through a midfielder before the centre-back gets it. Live decisions throughout. The centre-back takes his first touch at 5.21 s in the carry clip and at 5.62 s in the return-pass clip. The clips run 6.9 and 6.5 s respectively. In the carry clip the centre-back takes the ball about 5 m forward before releasing. The full-back makes little forward progress and is about 17 m behind at release. In the return-pass clip the centre-back plays back into midfield within 0.28 s. Holding behind that quick exchange gives him a nearby outlet if it comes back.

The three professional clips begin with an earlier holder about 2.4–2.8 s before the centre-back receives. German learning spells 67, 1176 and 1039 show respectively a full-back moving up during the carry, one following from deeper and creating separation outside, and one who gives the centre-back the ball and stays wide. They have live opponents and fitted role labels. They show football decisions to compare, with different spacing and opposition. See [tracking source and licence](EXERCISE_1.md#professional-clips).

## Why the prolonged hold persists

In seed 89024 of the earlier exercise the full-back stays at (25,46). Between his thoughts at 0.09 and 4.89 s, the centre-back advances from x19 to x41 and the full-back's reference moves from (26.63,56.07) to (43.48,56.72). The teammate's carry is visible and the formation reference moves with it. The winger and same-side midfielder also advance, so the full-back has to assess where a new angle will add something alongside those options. The full-back at x25 is an increasingly remote recycling option. Calling that hold satisfactory because the lane initially exists misses the change in the play.

At 2.89 s the best forward-and-outward move aims at (28,50). Relative to holding it changes imagined attacking gain by −.00013, reduces position cost by .00233 and adds .00327 of movement cost. The total favours holding by .00106. At 3.99 s the forward-and-outward move only just loses on raw value. The previous hold persists. At 4.89 s a small move edges ahead in raw value, yet the chooser still holds. The centre-back releases at 5.28 s. At five inspected checkpoints the full-back wasn't a named pass in the centre-back's short list of fully evaluated options. Forward receivers and carrying dominated those choices. That short list does not show whether the full-back was initially spotted or whether his lane was physically open.

`without_it` already projects the carrier's motion and considers one plausible next holder. `belongs` updates the reference and `Places` considers occupancy by teammates. `Moment::worth` rewards useful, distinct routes and discounts ones near stronger routes. There is therefore an existing mechanism to react to the advancing carrier. In the long hold it assigns too little marginal gain to the local adjustment to justify the estimated cost. Separating route value, formation responsibility and the cost of getting there still matters. These clips give no basis for dropping positional costs or adding a width reward.

## Result of the walking alternative

Tested the [archived patch](walk-alternative.patch) on the same 18 short parallel starts. [Candidate observations](walk-alternative-starts.csv) and [baseline observations](review-starts.csv). In the long-carry case it made the full-back start walking wider, but the centre-back then released at 1.98 s rather than 5.28 s. In the deep start that already widened successfully, release also fell from 4.09 s to 1.98 s. The candidate therefore did not demonstrate continuing support during a long carry. In the representative carry-and-pass case the full-back still found the striker but the pass clock changed from 3.50 to 2.50 s. Reverted. The original carry-and-pass runtime is preserved exactly. Neither a full regression run nor the CPU gate was needed to reject this candidate during training. Both gates remain required for a retained runtime change.

**Exercise 1 remains open.** The remaining football question is whether the full-back can keep being playable without duplicating the winger or midfielder as an opportunity develops and lasts. Exercise 2 is paused.

To reproduce the lead-in reel from the repo root with the seven existing converted German learning matches:

```sh
PYTHONPATH=. python3 docs/experiments/full-back/training/lead_in.py /tmp/build-up-lead-in.mp4 /path/to/german
```

[Matched professional versus practice support](MATCHED_SUPPORT.md) compares the same carry and players from before receipt.
