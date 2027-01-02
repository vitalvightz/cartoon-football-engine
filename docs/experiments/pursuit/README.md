# Bounty 5 — two players chasing a held ball

Practice pitch at 919d72b. Selected examples from eight 300 s kick-off runs
(seeds 501–508, home/away levels 75/75, 65/85, 85/65, 85/85, 65/65,
80/75, 75/80, 70/75). Screened for loose-ball win decisions at least
15 m from the real ball during opposing possession outside restarts.
Distance is a reporting filter only. Players are identified by zero-based
world index, defending by phase. These are not verified back-line roles
or a reconstruction of the reported match.

## What happened

At 51.5 s in 503, players 8 and 6 both pursued while 17 had held the
ball since 50.542. From 51.5 to 51.9 their distances fell from 17.76 to
13.53 m and 14.71 to 11.46 m. At 51.933 player 8 recognised 17 and switched
to ordinary movement. In 502 the overlap against keeper 0 lasted only
about 0.067 s before 17 reconsidered. A still frame can overstate persistence.

| Seed / player | Time | Distance m | First arrival self / mate / opponent (s) | Claim counted | Team win without / with | Win minus best offered go | Win minus same run |
|---|---:|---:|---|---|---|---:|---:|
|503 / 8|51.433|18.46|1.679 / 1.033 / 1.076|yes|.5269 / .5269|.007767|.000021|
|503 / 6|51.450|15.10|1.720 / 1.051 / .766|no|.3047 / .3047|.004124|.000018|
|502 / 17|54.458|25.78|6.380 / 4.672 / 3.200|yes|.3337 / .3337|.002143|.000058|
|502 / 13|54.592|29.13|6.641 / 4.342 / 3.000|yes|.0896 / .0896|.000584|.005064|

## What the decisions establish

* In practice/mind/think.cpp, think widens proximity using ball and
  player uncertainty and can retain the previous holder. Relative speed
  still has a fixed cutoff. This trace does not isolate which observation
  caused each miss.
* In without_it, a credible claim suppresses the assumption that others
  will leave the ball to me when I rank myself first. All four already
  rank a teammate first. The claim therefore cannot affect that adjustment.
  The nearest test controls explicit screen and press options only.
  A claim need not be from the other player in the table.
* All four win options beat the offered movement alternatives on raw
  worth before noise or persistence. All paid positive coverage costs.
  Calling go at the win target and pace after choice holds the planned
  run constant. In 503 that run still beats the offered alternatives.
  The ordinary movement search lacks this exact option. Removing a
  pursuit premium alone would leave a strong incentive to converge.
* For 502 player 13 the same run falls below the best offered go.
  The .0896 forecast lies between the .05 win and .12 go thresholds
  for including a team possession scene. The win branch also discounts
  positional cost for individual success. The control measures their
  combined effect. It does not isolate either contribution or replay
  the later dynamic chase target in World::move.

[Follow-up scoring investigation and candidate](VALUATION.md) isolates scene inclusion, positional cost and the speed of alternatives.

## Reproduce

These instructions refer to baseline commit `5bca69b`. On the candidate, run `PYTHONPATH=. python docs/experiments/pursuit/run.py` to inspect the live windows without asserting the old choices.

From the repository root run the following in a clean checkout. The first
run checks the overlap without instrumentation. The optional patch prints
decision time, player, holder, metres, probabilities without and with,
three arrival times, claim flag, raw margin, possession start, same-run
margin and position price to stderr. The assertions describe this baseline
only. No production code uses world possession for the decision.

```sh
D=docs/experiments/pursuit
PYTHONPATH=. python "$D/run.py"
git apply --unidiff-zero "$D/trace.patch"
PYTHONPATH=. python "$D/run.py"
git apply --unidiff-zero -R "$D/trace.patch"
```
