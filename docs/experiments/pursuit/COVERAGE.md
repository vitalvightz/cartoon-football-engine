# Collective defensive valuation — diagnostic only

Separate investigation on the original 5bca69b replay. No runtime change.
Player 8 at 51.433 s and player 6 at 51.450 s in seed 503 both thought
the ball was free while player 17 had it. These are the two original
thoughts, before the valuation candidate can change the match trajectory.

## Where the brain already accounts for teammates

* In practice/mind/think.cpp, moment projects coasting and one likely
  closer. Places::left_open charges each space or mark by distance to
  the closest covering player, including the observer. A teammate moving
  up can leave a gap. Own-role cost remains separate.
* In practice/mind/worth.cpp, Moment::hurried and loses multiply escape
  factors, so closing against pressure already in the picture usually
  buys less. Moment::weigh combines individual blocking chances, uses
  the closest arrival for contested lofted balls and the tightest room.
* In think.cpp, imagine changes the observer's run inside this picture.
  The positional cost discount uses his individual hold on the carrier.
  It does not check the incremental hold beyond teammates' efforts.
  Each observer has a different forecast. Neither reads the other's
  private decision. This is partial coordination, with no proof of
  a general double reward.

## Replay on identical information except for the other runner

For each observer, compare the pursuit path scored as ordinary movement
at full pace against the best original go option, re-ranked for each
condition. Change only the **other** runner in the opposing possession
scenes, rebuilding both expected threat and conditional coverage. Keep
race odds, own possession scenes, alternative paths and effort fixed.
Use ordinary legs from the observer's estimate of the other player.
The sprint is to the observer's forecast meeting point. The shape run
is to the teammate's nominal defensive station at .60 pace. No probe
enters the chooser. Positive margins favour sprinting.

| Other player's projected movement | Player 8 margin | Player 6 margin |
|---|---:|---:|
| Original forecast | .007746 | .004106 |
| Run toward shape | .008120 | .004047 |
| Join from observer's estimate | .003948 | .004046 |
| Join from 8's recent self estimate | — | .000752 |
| Same path, zero future position uncertainty | — | −.002798 |

For 8, explicitly projecting 6 joining nearly halves the advantage.
For 6, simply projecting 8 joining barely matters. Player 6 places 8
at (50.37, 31.19), about 15 m from 8's own (35.36, 33.35) two simulation
ticks earlier. The 0.217 s age is time since the stored picture's timestamp,
not proof of a fresh visual observation. The estimate includes drift and
a possible pull toward nominal shape. The cause of its error is unresolved.

Substituting 8's recent position and velocity while retaining 6's
uncertainty shrinks the margin by 82%. The extra positional cost of the
sprint relative to the best alternative rises from .000597 to .004195.
Only the deliberately extreme zero-uncertainty control flips the sign.
This is a sensitivity check, not a proposed information source or a
claim of improved play. The best alternative can change across rows.
Removing the individual hold discount alone leaves the original sprint
ahead for both players (margins .005979 and .004302).

These tests do not measure actual harm to receivers or whether the
combined press was good football. Before changing shared coverage,
trace why 6 placed 8 so far away, then repeat on distinct episodes with
and without a useful second presser. No pursuit cap or extra penalty.

## Reproduce

In this branch, apply only the diagnostic patch to a clean tree.

```sh
D=docs/experiments/pursuit
git apply "$D/coverage.patch"
PYTHONPATH=.:"$D" python -c 'from run import check; check(503,85,65,51.5,(8,6),17)' 2> /tmp/coverage.txt
git apply -R "$D/coverage.patch"
diff "$D/coverage.txt" /tmp/coverage.txt
```

[Trace](coverage.txt) modes 0–4 correspond to the table rows. Read
records show observer, teammate, estimated x/y, age and observer x/y.
Forecast rows give observer, mode, horizon, projected teammate x/y,
individual pressure (1 minus rush) and conditional cover present.
Value rows give observer, mode, action, gain, positional cost, effort,
worth and price relief from the observer's own hold.
