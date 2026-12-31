# Does the keeper trade angle against reaction time?

**Keep A–D unchanged.** The shot evaluator often prefers more time over a smaller angle on close releases. In the medium-depth discrepancy the evaluator often has all the reach it permits already. We have no evidence that changing its time weight, the depth reference or the price of leaving it would improve the next decision. The gap in preparation for a different threat remains open.

## Starting evidence and test

Runtime Mainn cba74e8, evidence 93201c9. [Reference study](REFERENCE_RESULTS.md), [purpose and motion](PURPOSE_RESULTS.md), [rejected WAIT](wait/WAIT_RESULTS.md). No WAIT patch or previous reference intervention applied. The 320 ordinary imperfect-sight games (8920001–8920320, 120 s, 4-3-3, level and keeping 75, 513.98 live minutes) gave 903 matched medium situations, 6.43 vs 4.72 m. The 192 with five or more goal-side defenders differed by 2.67 m. The earlier covered movement comparison was 1.70 vs 0.87 m/s. Neither headcount nor motion identifies a controlled lane or set feet.

Reuse the [research register](PURPOSE_RESULTS.md). FIFA's Lloris and Earps sequences distinguish containment from a beaten defender. [Direct EPL 1v1s](https://pubmed.ncbi.nlm.nih.gov/26652039/) caution against sacrificing useful early closure. [Valkanidis et al.](https://doi.org/10.1371/journal.pone.0243287) found delayed movement with a VR free-kick wall. This supports asking about sight, without transferring wall delays to open play. A useful correction would show a keeper ready for a plausible release or second attacker without conceding a previously reachable interception. It would need repeated wrong choices against successful controls under comparable information.

All 609 archived releases after 15 s include 86 linked goals, 216 saves/catches and 307 other outcomes. Just ten originate at x 20–35 m (two saves, eight other). Only three there meet the higher count description, all other. The endpoint stops at the first qualifying event within three seconds. No save-rate claim.

## Separating time from geometry

In practice/mind/worth.cpp, shot_at tries four aims. Each defender attenuates the same ray multiplicatively. The keeper gets 1 m plus up to 1.6 m from six metres per second after 0.24 s, with flight estimated along the ray at 24 m/s. Thus the slope is zero below 5.76 m and above 12.16 m of projected travel. At the short end the base reach remains. Moment::worth admits shots above .01 and combines them with other opportunities. This is a fitted chance estimate, not a save simulator.

[Offline probe](flight.py) copies the actual function at build time and varies only the keeper coordinate used for time. KK uses the practice pose throughout. D moves back parallel to the ball–goal-centre ray to the recorded depth, retaining offset from that ray. KD gives K the flight time of D separately for each aim. KK minus KD is the time cost. KD minus DD measures geometry at fixed time. R uses the full recorded pose. First letter sets geometry, second sets time. Best aim can change. This decomposition depends on order. Positive differences favour the deeper pose for the keeper. No position is imposed on a player.

* **Natural releases.** [Local check](reaction_summary.py) uses actual origin and last pre-release keeper, no outfield blockers, .75 finishing, zero hurry. A 1 cm numerical step back along that same direction leaves 605 above .01 at both endpoints. In 402 the extra time reduces shot value by over 1e-6. In 361 it reverses an angle benefit of over 1e-6 into a net disadvantage of over 1e-6 (59.7%, 95% game bootstrap 56.0–63.5%, 284 games). Includes 42/86 goals and 121/215 saves. At 5 cm, 364/605. This measures local sensitivity, neither feasible movement nor a predicted save. Selection on actual shots also excludes deterrence.
* **Professional controls.** Rebuilt all 168 original four-second learning replays with the [original selector](replays.py), seven public Bundesliga games [Figshare](https://doi.org/10.6084/m9.figshare.28196177), CC BY 4.0. One replacement keeper, 21 recorded players. In the 64 defensive clips starting below 35 m, use the existing context_values eligible frames at 1, 2 and 3 s, current ball x, common practice hurry. All 153 KK checks agree with production shot within 1e-6. [Rows](FLIGHT.csv) use sorted file index from zero. Only six games contribute to the further-forward comparisons. Repeated frames share game blocks. Intervals below resample games 5,000 times, descriptive only.
* **20–35 m.** K farther forward in 69/76 frames (34 clips). Time alone changed no best value above 1e-6. Geometry favoured K in 46 and D in two. Mean KK−DD −.00826 [−.01224, −.00407], versus −.00938 without outfield blocks. In 27 both fall below or at the admission threshold. Full lateral adjustment changes the comparison to 36 favouring K and 12 R. No evidence of a general time penalty here.
* **Below 20 m.** K farther forward in 57/77 frames. Only three have measurable time cost and none reverses the geometry preference. At seed 8930008, 3 s, x 12.52, depths 5.93 vs 3.29, the deeper clock reduces .05880 to .02784, but moving the geometry back raises it to .09544. Full poses give 38 favouring K and 19 R, mean −.00102 [−.00277, +.00059]. These are mostly developing attacks. Their distribution differs from actual simulated releases.

The original 1.70 vs .87 m/s subset is defined by **starting band**, unlike the current x cuts above. All 153 archived poses, ball locations and practice shot values reproduce within 1e-6. In those specific 44 observations from 23 clips, K was further out 42 times. Neither the D nor R clock changed KK above 1e-6 in any of the 44. Removing all outfield shot blockers changed KK in 28. In 29 the original two direct shots were both omitted. Changing time within the same saturated region cannot distinguish those poses. The static omission does not imply the keeper also omitted a shot in his moving forecast.

## What changed an actual decision?

[Trace](reaction.py) the last thought strictly before each medium release and the first ten remaining goals paired without replacement to the closest remaining save by release x,y. Match release time, origin and pre-release keeper to archive. This is a purposive contrast, not a rate estimate. [Decision probe](decision_clock.py) uses the original match history and a temporary C++ inspector build in the same process. Only while valuing defending moves in imagine, (1) give every keeper alternative flight time from the current keeper instead of its forecast pose, preserving its blocking geometry, or (2) suppress outfield shot blocking, retaining pressure, teammates, races and forecast. Neither changes successor selection or the reference. Re-evaluate the original chooser including noise and persistence. The zero-mode rebuild matched all choices, targets, kinds, paces, price and effort. Largest gain drift 2.99e-8 or less. Original library trace exact.

| Group of ten | Relative gains change with frozen time | Choice changes | Relative gains change without blocks | Choice changes |
|---|---:|---:|---:|---:|
| Medium releases | 8 | 0 | 9 | 2 |
| Other goals | 7 | 0 | 7 | 0 |
| Paired saves | 6 | 0 | 4 | 1 |

The median time from the last decision to release was .267 s in medium cases, .108 s in the ten goals and .333 s in paired saves. The perceived holder matched the eventual shooter 7, 7 and 9 times respectively. Only 1, 2 and 2 targets were ahead of current keeper depth. Selection on the last thought makes short intervals inevitable. These observations cannot establish when the keeper first moved forward or whether earlier commitment was wrong.

Count a relative change if the range of option gain differences exceeds 1e-6. Forecast movement options can reach a different part of the time curve than a static snapshot. A choice that survives the ablation can still depend on anticipating a shot. The test isolates one channel, not all effects of time.

* 8920016, goal 18.167 s. At 18.008 the keeper saw shooter 16, ball (11.86,30.23). From x 4.87 he predicted the carrier at x 9.52 then 7.73 at .9 and 1.6 s, with a .201 late weight for 21. He chose (7.13,35.93) over (3.32,36.23). Gain −.11598 vs −.14565 beat a **higher** place price .01096 vs .00256. Frozen time widened the gain advantage from .02967 to .03092. The reference resisted the advance. Only .158 s remained to release, so the late forecast is a poor substitute for the actual shot in this instance.
* 8920149, paired save 61.033 s. At 60.700 the ball looked similar (11.92,30.00) with holder 20. Carrier x forecast 9.48 then 7.36, no successor. Starting much higher (11.12), he aimed back to x 6.15, gain −.08456 versus −.13161 at x 8.94. Both probes preserved this. Opposite movement converges on similar late protection. Different starting states preclude inferring that changing the first keeper's depth would have saved it.
* 8920219 at 110.308, the keeper stayed at x 3.73 with blocks. Without them he aimed at 4.31. In 8920316 at 62.600 he persisted at 4.47 with blocks and moved to 3.95 without. In 8920318 at 38.608 (save), he persisted toward 1.28 with blocks and chose 2.00 without. This is complementary valuation in both directions, with no evidence of an always-advance response.
* 8920138 at 106.508 is the one obvious forward target in the ten medium examples. He believed teammate 5 held the ball, opponent 20 shot .225 s later. Holding x 4.51 offered greater gain but cost .02299 in place price against .00994 for moving to 8.25. Neither shot intervention changed it. Investigate possession transitions if recurrent. Do not recast that thought as a deliberate decision to narrow a shot.

## Dependencies and decision

* **Responsibility.** In think.cpp, belongs calls keeps_goal using expected ball and possession. Places::costs for keeper prices distance only. But opponent movement, pressure, possible blocks and available passes enter the imagined gain. The earlier rejected forecast substitution and the present bidirectional controls give no cause to add a second coverage reward.
* **Visibility.** look.cpp clips angular visibility by intervening bodies, with a visibility floor for the nearby ball, and increases observation error. shot_at does not project sight from each proposed pose. World::dive uses kick time independently of first visible cue. A block and a screen can coexist. No measured open-play screen delay is available here.
* **Repositioning.** Way integrates braking and travel, weigh charges changing velocity. C blends one plausible new shooter into the later scene. It does not price a full second movement from each future stance after a sideways pass. The earlier 16 coarse receiver comparisons favour the real ray for the subsequent receiver (1.26 vs 2.18 m error), with insufficient matched support for correcting C. D addresses exposure after losses separately.
* **Behind the line.** meets and the loose-ball win option compare first arrival with opponents and teammates and discount leaving when the keeper likely wins. No selected decision chose win. This shot-conditioned sample cannot test successful prevention before release. Retain genuine sweeps and breached-line controls.
* **Body boundary.** practice/world.cpp uses actual ball travel, 0.23 s reaction, height, random reach and keeping-dependent extension. At 75/99, nominal dive extension caps after about .613 s from the kick versus .507 in shot_at. The dive gate also requires a nearby qualifying trajectory within 12 m keeper depth. Ordinary contact uses contact_reach separately. The C++ practice dive never asks for planted feet, push direction or screen-dependent onset. The distinct native/physics/keeper.cpp body is outside this loop. Equating the fitted chance curve to the approximate dive would change attacker, C and D economics without validating human reach. Physical limitations prevent a readiness or delayed-sight conclusion, not this valuation test.

Reopen for repeated pre-release cases where an available alternative protects the remaining lane or cutback, matched for visibility, control and credible sweep, and isolate whether the two prediction horizons miss an earlier shot. To validate readiness requires a measured cue-to-movement and set/moving reach model by direction and height linked to the practice save outcome. No physical development resumed.

[65 of 65 practice regressions passed](REACTION_TESTS.log), including the compiled choice checks. Practice, native and tests match Mainn. No runtime candidate or revert. Under TESTING_STANDARD steps 5–7 no unchanged-vs-unchanged 320 pairs or CPU rerun. The next justified correction still requires a fresh paired 320 outside discovery and WAIT, same-session cumulative CPU ≤110% of 4859ec6, matched learning replays and A–D regressions. No claim of match improvement or fresh CPU measurement. No protected data accessed.

## Reproduce from repository root

Use the seven public 01 and 03 XML files per practice/README.md, normalized to 01_DFL-MAT-*.xml and 03_DFL-MAT-*.xml, checked against Figshare MD5. Convert with practice/convert.py into the german directory below. Keep raw tracking outside Git.

```sh
export PYTHONPATH=. GK_EVIDENCE_OUT=/tmp/gk GERMAN_LEARNING_FOLDER=/tmp/german
D=docs/experiments/goalkeeper-match
python "$D/replays.py"
python "$D/flight.py" > /tmp/flight.csv
python "$D/reaction.py" > /tmp/decisions.jsonl
python "$D/decision_clock.py" > /tmp/clocks.jsonl
diff "$D/FLIGHT.csv" /tmp/flight.csv
gzip -dc "$D/DECISIONS.jsonl.gz" | diff - /tmp/decisions.jsonl
gzip -dc "$D/CLOCKS.jsonl.gz" | diff - /tmp/clocks.jsonl
python "$D/reaction_summary.py"
python -m unittest practice.test_practice
```

DECISIONS options are x, y, gain, price, effort, worth, felt, kind, pace. CLOCKS rows align one to one, each with frozen clock, no outfield blocks and control in that order, each containing chosen index and vector of gains. The inspector assumes identical lab ABI and compiler. Run single process. The summary reads committed evidence.
