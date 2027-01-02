# Which calculation favours pursuit?

Baseline 5bca69b, practice pitch. Two different explanations emerged.
The four decisions are selected examples, not four independent matches.

## One reversal comes from omitting the same recovery from other runs

In `practice/mind/think.cpp::without_it`, ordinary running considers our
recovery if p > .12 and their recovery if p < .88. Pursuit used .05
and .95. In 502 at 54.5917 player 13 gives his side 8.9567% with or
without him and predicts the same teammate recovers. Only pursuit
includes the value of that teammate's possession. That adds **.00502279**
to gain on an identical sprint. There is no change in effort or coverage
price at the displayed precision. Its lead of .000584 over the best
offered run becomes a deficit of .004439. Repeating the chooser with
the same draws and commitment changes the decision to ordinary movement.

The existing individual first-touch estimate separately discounts
positional cost through `lose_out`. It depends on both races. The discount
is .000021 and .000018 for the outfield pair and below .000001 for the
other two. Removing it alone reverses none of these raw rankings.

The candidate reuses the movement scenes and their existing coverage
when a teammate is at least as early and joining does not change team
odds. Exact equality compares outputs from the same race model. An
observer who changes the odds, even from behind by contesting the
opponent's meeting point, keeps the original separate forecast.
Individual first-touch pricing, perception, claims and choice remain intact.

## Most of the outfield advantage is defensive

Higher values are preferred. Place is the assigned tactical destination.
Hold aims at the current location. Cover samples a point five metres
goal-side of the teammate's forecast recovery, taking the better of
run and sprint. This is a diagnostic proxy for covering failure. No
explicit second-ball probability was measured. Only place and best
offered go are guaranteed to have competed with pursuit.

| Seed / world player | Pursue | Cover | Place | Hold | Best offered go | Pursue with shared scenes |
|---|---:|---:|---:|---:|---:|---:|
|503 / 8|-.01649|-.02213|-.02996|-.03850|-.02425|-.01649|
|503 / 6|-.02976|-.03514|-.03719|-.05078|-.03388|-.02976|
|502 / 17|-.00145|-.00505|-.00386|-.02265|-.00360|-.00145|
|502 / 13|-.00636|-.00691|-.00695|-.01036|-.00694|-.01138|

For 503, compare an ordinary sprint to the pursuit target against
the best offered ordinary run. `imagine` moves the observer within
the opposing possession scene, recalculating the opponent's options
and pressure. The reduction in weighted opponent value contributes
+.007866 and +.005864 respectively. Own possession contributes +.001083
and +.000787. Higher positional debt costs .001578 and .000597.
Effort saves .000375 for 8 and costs .001948 for 6. Thus the defensive
forecast can pay for the overlap even with the race held constant.
This is an aggregate opponent-value effect. It does not establish that
pressure alone, or the omission of any specific runner, caused it.

Both best offered movements used .60 pace. A sprint to those same
destinations scores -.03473 and -.02988. That almost closes the gap
for 6 but worsens 8's effort cost. Gear refinement happens after
selection. Neither changing the search nor penalising a second runner
is justified by these examples alone.

## Controls and limits

The [shadow probe](scores.patch) re-scores the original pursuit path,
including targets beyond the ordinary movement clamp, before choosing
on copies. It never feeds the result back into play. Over 112 seconds
it found 1,089 eligible choices. Only decisions where a teammate was
at least as early, odds were unchanged and pursuit was offered qualify.
This comparison targets scoring consistency, not match performance.

| Probability | Eligible | Pursuits before → after | Changed choices |
|---|---:|---:|---|
| (.05, .12] |38|3 → 0|3 left pursuit|
| [.88, .95) |49|1 → 2|1 joined pursuit|
| Other |1,002|37 → 37|0|

The added pursuit at 48.8583 (p=.90875) gained .008407 when the
low-probability opposing scene was dropped consistently. This could
be harmful. Outside these bands one score also moved by -.001608
at 9.45 (p=.77175) without changing choice. Reusing a scene and
rebuilding it did not give identical values there. Cause unresolved.
Only these two passages were sampled, so these counts are not estimates
of match-wide rates or statistical improvements.

[Fresh candidate runs](live.txt) have four ordinary movements at the
sample times. The trajectories already diverged, and players continued
to close distance. Only one of the four original choices flipped in the
controlled comparison. Collective defending remains open for review.

## Reproduce

Run from the candidate root. Use a disposable baseline checkout for
the diagnostic patch. The first replay must pass its overlap checks.

```sh
D=docs/experiments/pursuit
base=$(mktemp -d)
git worktree add --detach "$base" 5bca69b
git -C "$base" apply "$PWD/$D/scores.patch"
PYTHONPATH="$base" python "$D/run.py" --baseline 2> "$base/events.txt"
python "$D/summarize.py" < "$base/events.txt"
PYTHONPATH=. python "$D/run.py"
```

[Recorded scores](scores.txt) use team-local IDs (502 IDs 6 and 2
correspond to 17 and 13). Each movement lists target x/y, pace,
weighted own and signed opposing values, price, effort and worth.
Win replaces the two conditional values with probability and total gain.
Shared lists gain, undiscounted price, final price, effort, worth and
the new decision. Same uses the ordinary target clamp. FastGo changes
only the speed of bestGo. Worker output order may differ.

## Validation, 2 January 2027

The new shared_recovery_value regression failed the equal-gain assertion
on 5bca69b and passed on the candidate. It compares identical paths in
both pruning bands and the middle. The practice suite passed 65/65.
The fixed interleaved benchmark (`python -m practice.compare 4859ec6 . --cost --all`,
96 × 25 seconds per version) measured 102.1% cumulative thinking time,
under 110% (164.5 vs 167.9 seconds per simulated 90 minutes).
This is a scoring correction on a review branch. No 320-pair performance
study, independent acceptance or professional realism claim.
