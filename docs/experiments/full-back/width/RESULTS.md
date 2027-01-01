# Professional full-back A • indirect width

**Revert the pressure discount. Retain the existing team valuation.** The [pre-registered](EXPECTATIONS.md) primary test failed. The open question is whether a defender would actually shift responsibility, especially for a stationary wide player. Stop for independent review before B. Frozen Mainn cba74e8 predates the concurrent #159 defensive forecast. Neither arm includes it. No result about their interaction.

## What the player knows

A wide player can draw cover off a teammate even when the next pass goes elsewhere. A defender able to get to the ball may prefer to press. A useful position depends on which routes become playable. See the [full-back evidence](../../../FULL_BACK_INTELLIGENCE.md), [#130](../../../history/testing/TEAM_SHAPE.md#attacking-width-and-spatial-intelligence-practice-pitch-21-24-83), [#139](../../../history/testing/RUNNER_COVER_AND_COMBINATIONS.md) and [#156](../RESULTS.md). In particular #130 measured 40.9 vs 47.2 m overall and 43.9 vs 54.3 settled. Cheaper positioning did not justify retention. #156 found conditional direct value and cover costs. Neither establishes a missing reward for width.

In practice/mind/think.cpp, without_it builds from uncertain observations, projects motion and closing in moment, and compares reachable Way paths at .9 and 1.6 s. For a target over 2 m away, imagine moves the nearest outfielder within 14 m of the projected starting point by a distance-fitted share of the player's deviation. Moment::move and worth (worth.cpp) recalculate defensive effects on other passes, carries, shots and loss, discounting redundant routes. This also applies in the possible later attacking holder scene (#140). The mates diagnostic removes the runner after the response. It is not a bonus. The live defender makes his own choices. These are different from the imagined movement.

Thus indirect value exists. But the fitted share depends on distance alone. It does not test whether the runner is playable or the defender has another job. No extra displacement is predicted just for holding width. The [only change](response.patch) multiplied the share by the same defender's existing non-pressure factor rush for an unprotected holder. No new sight, option, weights, movement order, manager, Places, turnover cover, cost, effort, revision, body or physical changes. The factor estimates access to the ball, not intent. The existing fit already averages over pressing situations. Discounting twice could distort it.

## Controlled comparison

[Base](base.control) and [candidate](candidate.control) exercise the actual attacking imagination in mirrored #139 geometry, moving only the holder and ball from (60,30) to (64,34) before reflection. Same runner and marker. Compare follow on vs off **within** each scene. With no following the answers match exactly. The independent reconstruction uses the same temporary Undo path as the chooser.

| Carrier | No follow | Base follow | Candidate follow | Mates only off / base / candidate |
|---|---:|---:|---:|---|
| Farther | .016305 | .019503 | .019409 | .016174 / .019397 / .019303 |
| Close | .007789 | .012784 | .006619 | .007505 / .012511 / .006259 |

The candidate keeps 96.5% and 21.6% of displacement respectively. With the farther holder even removing the runner after pulling the defender leaves more value than the entire no-follow scene. With the closer holder a smaller shift actually hurts. This sign change is not proof of better prediction. Model values are not observed probabilities. The far case also changed slightly.

## Ordinary play

320 pairs, no seed exclusions, 640 scheduled minutes each. 515.76 / 514.82 live minutes after excluding the first 15 s, ball speed below .05 m/s and unassigned sides. At 5 Hz require all nine samples live, unchanged outfield carrier, FB starting on his own flank and moving outward at least 1 m, nearby opponent per protocol. 3,839 / 3,824 qualifying carrier windows before FB filters. Count each side's qualifying full-backs separately. The runner and carrier are excluded from real.offers. This 4–20 m ground outlet proxy cannot measure long switches or guarantee onside reception. Central means within 10 m of the centre axis. [All rows](paired.txt) give sums, means, paired difference and twice the seed SE.

| Measure | Base | Candidate | Difference per match ± 2 SE |
|---|---:|---:|---:|
| Episodes | 1571 | 1616 | +.141 ± .380 |
| Net other outlets | −81 | −34 | +.147 ± .378 |
| Central subset | −138 | −112 | +.081 ± .300 |
| Outward defender travel, signed m | 213.62 | 417.89 | +.638 ± .976 |
| Net other outlets under pressure | 2 in 78 | 11 in 86 | +.028 ± .080 |
| Width, mean m | 41.059 | 40.924 | −.134 ± .162 |
| Attacking third time, mean s | 20.404 | 20.489 | +.086 ± .864 |
| Shots | 644 | 641 | −.009 ± .169 |
| Direct side changes | 2911 | 2944 | +.103 ± .413 |
| Own third exposed within 3 s | 712 | 708 | −.013 ± .219 |
| Mean FB distance, m | 290.67 | 294.52 | +3.85 ± 4.90 |

Direct changes start live with 3 s remaining, skipping loose or dead intervening frames as turnover starts. Exposure means the opponent has the ball in the old side's third during that interval. Shots and distance use full games. Net per episode −.052 vs −.021. None of these differences resolves beyond sampling noise. No demonstrated protection or retention gain. Distance is an effort proxy. Different choices change which episodes qualify.

[Candidate paths](paths.png) show first qualifying gain and loss with >1 m outward defender travel, then first pressure example. Attack right, rings identify FB and nearest opponent, green lines mark other outlets. At 8960002 73.6–75.2 s a second outlet opens upfield of the wide runner while the defender also advances. At 8960005 48–49.6 s the carrier moves toward the flank and loses an outlet despite a similar defender shift. At 8960006 43.2–44.8 s the marker ends alongside the FB. One route remains but the central outlet disappears. Movement together does not establish who caused the change.

## Professional comparison

Seven German learning games only (Bassek et al., [data](https://doi.org/10.6084/m9.figshare.28196177), CC BY 4.0). The same screen within 2,253 complete-lineup possession segments (296.97 min, 2–14 s, fitted slots, grid restarted each segment) gives 1,300 carrier windows, 500 episodes, net zero other outlets, −9 central, 654.47 m signed defender travel (1.31 m/episode vs .14 / .26 simulated). Only 16 pressure examples, net −2. Descriptive, different possession selection, no causal attribution or frequency target. Real defenders moved farther with the runner on average. This does not isolate tracking from team shifts.

Replayed #156's six selected 3 s starts with the other 21 and ball imposed. Outward metres in spell order 745, 1039, 67, 270, 301, 1028 were +4.89, +.47, +2.23, +1.09, +1.41, +1.02 in reality. Both arms gave +.70, −5.27, −2.19, +.83, −4.53, −6.34. All sampled paths identical across arms despite trace differences in 67 and 270. These imposed paths cannot show a responsive opponent. No reserved or spare data.

## Verification

Interleaved cumulative thinking time was 103.79% base and 103.69% candidate relative to 4859ec6 ([96 starts](CPU.log)). Both pass 110%. No speed advantage inferred.

Both practice.test_practice suites passed 65/65 including native chooser, defensive coverage, keeper, perception and replay checks. No runtime retained. Revisit response only with evidence separating a marker following a credible threat from shifting with the ball or pressing it. Do not repeat this discount or relax positional prices.

### Reproduction

Use separate trees at cba74e8, one with response.patch applied. From the evidence directory set PYTHONPATH to each tree in turn. Use b for baseline and c for candidate. Run matches.py with an empty output directory per arm. Run score.py with both folders in order and view.py with the candidate folder. Compressed b/c scores and episodes retain the per-seed data and episode indices. Run learning.py with the seven converted files in a german directory and ../replay_width.py from the original tree with the same directory. The compressed replay logs contain the paths and trace samples. The learning CSV uses the episode columns with spell ID instead of seed and side normalised to 0.

For controls use the practice.test_practice DecisionVariability build flags and include the selected practice directory. For example from the evidence directory

```sh
lib=$(python -c 'from practice import lab; print(lab.lib()._name)')
g++ -std=c++17 -O3 -ffast-math -fno-associative-math -march=x86-64-v3 -I"$PYTHONPATH/practice" control.cc "$lib" -o /tmp/width-check
/tmp/width-check
python -m unittest practice.test_practice
```

For CPU copy the [#159 runner](https://github.com/vitalvightz/cartoon-football-engine/blob/e2609cf/docs/experiments/centre-back/professional/cpu.py) outside the trees and supply reference, base and candidate directories in that order. Alternate order over 91001–91096, 25 s each, same practice.compare timed processes.
