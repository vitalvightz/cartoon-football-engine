# Contextual goalkeeper positioning — causal investigation
31 December 2026 · frozen Mainn `79c06ca`, match branch `1bd23fd`. User accepted the match-first findings, authorised positioning investigation only, and requires independent review before any runtime edit. [Plan](CONTEXT_PLAN.md), [original match evidence](RESULTS.md), [Claude method](METHODOLOGY.md). Verified all 36 practice source/test blobs against the remote branch. No production change, no protected data, no new CPU cost; last accepted 103.4% of fixed `4859ec6` (110% ceiling).

## What actually differs in matches

Reused 64 saved ordinary games and seven German learning matches. Within the original 20–35m ball-x group, subdivide the original matched cells (ball lateral band, cover count, approach, phase) by deepest outfielder's actual distance from goal (keeper excluded); require at least five real observations in the more specific cell. No new tuning or fitted runtime coefficients. These are descriptive learning data, not independent samples or causal effects.

| Deepest outfielder x | Practice matched / real unique observations | Keeper x practice / real | Difference from generic ball-only reference, practice / real |
|---|---:|---:|---:|
| <10m | 4 / 15 | 5.70 / 2.66 | +0.18 / -1.39 |
| 10–20m | 92 / 368 | 6.16 / 3.59 | +1.31 / -1.07 |
| ≥20m | 51 / 135 | 7.45 / 6.12 | +1.67 / +0.55 |

The middle and high line strata have support: depth varies with the line even when ball band, cover count and phase match. Low line 4 is too sparse for a strong conclusion. Matched difference persists at 2–4 goal-side defenders (128 practice, +1.65m) and 5+ (35, +2.43m); first defender within 3m (73, +2.02m) and 3–6m (64, +1.72m); central ball (85, +2.04m), medium angle (36, +1.92m), wide (43, +1.26m). See [all bins](CONTEXT_MATCHED.csv). The strata overlap and repeated frames are correlated. The ball-x group is not a radial range, and the more specific matched samples differ from the initial 164 contexts. A separate same-ball settled consecutive-second check (ball moves ≤2m, line changes >1m) has only 12 real and one practice pair: real line retreats 2.35m/keeper 1.34m (11); practice one line retreats 4.82m/keeper .18m. Insufficient independent variation to infer a causal line law.

Existing research: goalkeeper positioning in transition and connection with defender line (FIFA F2/F5 in [goalkeeper research](../../GOALKEEPER_INTELLIGENCE.md)) supports tactical context, not a universal depth. Shafizadeh (2016) 1v1 time-to-contact supports evaluating real approach and cover; Murphy (2025) supports anticipation of receivers; neither validates the engine's static numerical value or a particular positioning rule.

## Real replays: same facts, different keeper

All 32 original 20–35m starts, plus all 32 original 0–20m comparison starts. At fixed 1,2,3s timestamps, include a recorded outfield opponent controller and ball height ≤1m: 82/96 medium snapshots, 71/96 close snapshots. Only keeper position is swapped between actual replacement and recorded keeper; identical 21 players, causal previous-frame velocities, ball and controller. Keeper velocity zero in both static evaluations, same C++ `Moment::imagine/weigh/worth` and `shot`, neutral uncertainty (exact tracking), balanced base Taste (loss 1, waits .05), not the keeper's imperfect actual forecast. Neither position is treated as optimal. C eligibility/ranking is a **static approximation** (same time/shot-range criteria and values but no .15s extrapolated scene, no uncertainty discount). A second shot is conditional at the same selected pass endpoint, with other players fixed, not what actually happened. The original real players cannot react to the replacement even in the actual tracked replay.

Lower opponent value means better protection *under the existing model*, epsilon 1e-6. Counts are repeated snapshots, not independent matches.

| Group | Direct shot lower: replacement / real / tie | Total opponent worth lower: replacement / real / tie | Eligible selected short receiver: count; conditional shot lower replacement / real |
|---|---:|---:|---:|
| 0–20m (71) | 53 / 18 / 0 | 56 / 15 / 0 | 39; 14 / 25 |
| 20–35m (82) | 43 / 15 / 24 | 63 / 17 / 2 | 51; 30 / 21 |
| 14 discrepant 20–35m paths (>3m further out at 4s; 33 snapshots) | 15 / 6 / 12 | 27 / 5 / 1 | 18; 7 / 11 |
| Six near-match paths (15 snapshots) | 8 / 2 / 5 | 9 / 6 / 0 | 7; 4 / 3 |

Every one of the 153 snapshots has exactly the same `good[HERE]` when only goalkeeper position changes. In the 33 discrepancy snapshots the explicit current shot is ≤.01 for both positions 19 times; direct shot is not included in `Moment::worth` in those cases. On 18 eligible short-receiver snapshots, 11 favour the recorded keeper for a conditional next shot, including six where replacement has better direct shot protection. Nine of those 11 nevertheless have lower overall static opponent worth at the replacement position. Four have neither current shot included. This identifies **different threats**, not a proof the second is superior overall. Candidate selection agreed between both positions on all eligible snapshots; no calibration of confidence or observed pass probability.

Observed [time-labelled actual tracked paths](CONTEXT_PATHS.png) illustrate why one direction is not a fix:
- Spell 156, 3s: wide ball (28.6,5.2), replacement (6.0,27.9), real (3.2,32.8), 6 goal-side defenders; both immediate shots 0 (radial range >38m). Conditional short receiver at (28.6,15.3) has shot value .02840 vs .00944, but total static worth .013321 vs .013334. A reason for keeping central **may** exist; it is not proof that receiver will get it.
- Spell 469, 3s: replacement (9.9,30.4) vs real (4.5,32.9); both direct (.02851 vs .02126) and selected next-shot estimates (.17284 vs .13275) favour the real position, yet static worth .03472 vs .03615 favours replacement. Earlier actual tracked thoughts at 2 and 3s already chose an aim within 1.53m of the actual real future location — movement history and effort matter; no new missing option proved.
- Spell 521, 3s: own replacement (6.7,33.2) vs real (0.4,34.0); direct shot protection is **better** in replacement (.01854 vs .02595). Do not reward standing on the goal line.
- Screen diagnostic: in 24 discrepancy snapshots where a goal-side outfielder projects onto the ball-to-goal ray within 2m, move only that closest screen to far opposite touchline in the offline model (not an admissible actual match option). Both keepers' direct shot threat rises in 17/24, total opponent worth rises 24/24. The original model recognises the defender's protection; this perturbation also changes pass lanes/pressure, so not an isolated measured causal effect of one screen.

## Actual keeper thoughts (normal imperfect sight)

Reuse previous six tracked notes and extend the same captured-thought tool to all 32 starts, three requested observation times each: 96 actual thoughts. 57 have correct controlled opponent-holder identification (22 in discrepancy cases). For each choose the closest *already offered same-kind* aim to real keeper's later location; not the real player's intention, and not necessarily physically reachable at the comparison time. 19/22 discrepancy thoughts have distinct closer available aim (difference >.1m). In those 19, closer aim has better raw gain 3 times, better net raw value once. Chosen positional-price saving exceeds absolute gain difference 16/19. Across all 22 means (chosen vs closer candidate) raw +.01191, gain +.00086, price saving +.00737, effort saving +.00368. Ball error .40m, other-player error 1.86m; 12/22 actual next-holder weights active. Previously perfect sight partly reduced residual but did not remove it, and pre-A–D all 30 paths were identical. Perception is not demonstrated to be the primary problem.

Three closer options the brain itself valued more *before costs*:
| Spell/time | Gain advantage of closer aim | Added positional price | Added effort |
|---|---:|---:|---:|
| 156 / 3.1s | .00008 | .00154 | .00327 |
| 251 / 2.2s | .00139 | .00887 | .00327 |
| 590 / 3.2s | .00086 | .00265 | .00327 |

Only the gain is a protection valuation; the costs exist to account for later attacks and effort. These are not proven wrong net choices. The actual candidate and selected targets are in the note table. C is already active in the first two, not the third. Across the recorded correct-holder thoughts at ≤2.4s only two clips have a distinct actual opponent controller within the next 1.6s (both low ball/in shot range; neither C matches the eventual controller; neither is in the discrepancy group). Too small to validate anticipation accuracy or blame C. No hindsight/private receiver input was used.

## Match-derived controlled line test

Freeze the actual ball, keeper and other players from 156/3s, 251/2s and 590/3s; translate four deepest defenders 3m towards goal or 3m away, preserve spacing; same start/seed and normal sight, static start; first thought only. Reject starts with <.8m player separation or out-of-field. 36 attempted, 28 valid (both advanced variants for 156/251 invalid; don't replace after seeing result). For all 12 valid baseline vs deeper-line pairs the exact recorded `Thought.place_x/y` and option price differences are unchanged. Goal-side counts stay 6, 4, 8. Actual net ranking responds through gain; mean deep-minus-advance gain for 156 -0.000110→+0.000001, 251 -0.000032→+0.000613, 590 -0.000073→+0.000059. The corresponding positional-price difference remains -.002942,+.005066,-.004928; unchanged choices per seed for lower vs original line. At 590 the valid higher line also leaves reference invariant but changes gain to -.000168 and future confidence .0940→.1411. This directly verifies **the price ignores the line; threat/cover valuation does not**. Changing line is not an isolated real causal action; this is a bounded diagnostic to separate the existing calculations.

## Causal architecture and recommendation

- `belongs` (think.cpp) uses short predicted ball position/possession and returns `keeps_goal` for GK before applying any team shape/height. That prior is a radial depth formula fitted to seven matches. It has no context for actual defensive line or distribution of future threats. `Places::costs(keeper)` bypasses shared lane/position cover and measures only distance from the prior. `without_it::weigh` charges it over the two reachable Way positions, `strict` multiplies by 2.5 for GK, plus genuine acceleration/turning/effort. It is intended to preserve ordinary future protection, not current threat; the dominance is structural, not a missing movement option or random selector.
- Current threat is already evaluated through `Moment::move/worth`: opponent's pressure, route interception, possession worth, outfield cover and direct shot. Keeper is deliberately excluded from `behind/holds` (not an outfield defender) and `having_it` embeds an average keeper. As a result pass/carry endpoint value does not change for geometric goal protection alone; actual keeper affects routes and pressure. `shot` only evaluates current holder (38m radial range, >.01 worth inclusion, simplified fixed-height angle). C adds a continuous blend for at most one credible ground-pass receiver within 1.6s; no long cross/multi-player or beyond-horizon recovery. D's relative `keeper_exposure` is restricted to own prospective possession losses and already compares actual keeper to implicit normal keeper. None should be duplicated. Exact perceived recovery fix for other defenders (#154) stays separate; no use of other defenders' private duties.
- **Confirmed missing contextual positional prior**, not proven universally faulty depth; direct shot valuation often supports the replacement. Distinguish two possibilities: predicted ordinary protective position may need line/coverage context (actual matched observations and exact controlled invariance), while specific future receiving danger may need a better valuation than assumed average keeper (conditional endpoint differences, not yet observed recurrent harmful actual next pass). The first is a stronger architecture lead than broader anticipation expansion. Evidence is not sufficient to derive a safe coefficient or conclude goal-line positioning is better. Do not lower `strict`, tune running cost, remove the price, force depth, add another danger score or widen C merely to make statistics match.
- If independent review authorises a single runtime experiment, first require explicit hypothesis and acceptance: refine the existing **reference only**, use already perceived line/shape and goal protection (not blindly following a misplaced defender, no independent team brain or new cost); derive the candidate from existing shared geometry and verified learning relationships, not depth targets. It must make contextual distinctions when cover convincingly changes, preserve advantageous advance and early interception, keep true direct/successor threat judgments and D support intact, and prove benefit on actual matched scenes rather than simply closer to real path. No defensible formula is selected by this investigation; if none can be derived without arbitrary weights, leave runtime unchanged. An alternative to reconsider only after observed recurring harmful future receivers is replace the implicit average keeper component in existing endpoint `having_it` via D's relative exposure; explicitly avoid counting direct/C shots twice and verify cost. This report does **not** recommend implementing that second mechanism now.
- Preserve 38% vs36% historical behind-line claim as regression anchor; do not use it as target. Body/physical save/catch/parry, height, true cross release and recovery remain deferred; tactical roles, line coordination, instructions and specialist identities confound the depth comparison. No protected validation or runtime benchmarks repeated because no executable code changed. Distribution remains separate, with all prior receiving-coordination evidence unchanged. Await review before implementation or distribution.

### Reproduction
From repo root, use the original [reproduction steps](RESULTS.md) to populate GK_EVIDENCE_OUT with the original saved games, POSITION.csv, REPLAYS.json, TRACKED_NOTES.json from the exact seven learning matches; then run:
```sh
export PYTHONPATH=.
export GK_EVIDENCE_OUT=/absolute/path/to/original/evidence
export GERMAN_LEARNING_FOLDER=/absolute/path/to/german
D=docs/experiments/goalkeeper-match
python "$D/context_values.py"
python "$D/context_notes.py"
python "$D/context_line.py"
python "$D/context_summary.py"
python "$D/context_plot.py"
```
Only original replays/notes needed for the first three; no extra games. Compressed [conditional values](CONTEXT_VALUES.csv.gz), [actual notes](CONTEXT_NOTES.csv.gz), [line controls](CONTEXT_LINE.csv.gz) and [matched strata](CONTEXT_MATCHED.csv) retain the compact per-observation evidence. `gzip -dc` to inspect the CSVs; full diagnostic JSON generated locally. Scripts run only from evidence tooling; C++ wrapper calls existing compiled implementation, not a replacement runtime.


**Approved contextual findings; follow-up complete.** The [320-match bounded reference investigation](REFERENCE_RESULTS.md) tests the existing cover-aware prediction offline and recommends retaining the reference rather than forcing depth. Await independent disposition; no runtime change.
