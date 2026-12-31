# Goalkeeper contextual reference — 320-match bounded investigation

31 December 2026. User approved the [contextual discovery](CONTEXT_RESULTS.md) and one additional investigation, not runtime implementation. Freeze Mainn `cba74e8` (#158 binding match-first standard); its only changes since the previous baseline `79c06ca` are AGENTS.md and TESTING_STANDARD.md. Verified all 36 practice C++/Python source/test blobs exact on current Mainn. [Plan and acceptance gate](REFERENCE_PLAN.md). No body, protected-data, distribution or runtime changes. Last accepted cumulative CPU 103.4% of `4859ec6` (110% limit).

**Disposition: retain existing reference.** The match problem is real, but the cheapest defensible forecast reuse makes a limited contextual distinction already reflected in immediate danger judgement; neither that nor line/receiver-based alternatives establishes a necessary correction to the ordinary protection prior. Do not mark positioning performance solved. Await independent review of this disposition, then keep distribution separate.

## 1. Expanded normal play: 320 games, no candidate

64 equivalent preserved games plus 256 freshly generated games, seeds 8920001–8920320, identical balanced 4-3-3, level/keeping 75, ordinary sight, 120 seconds. All 320 files have 1,200 frames to 119.9s. 640 simulated minutes before exclusions and 513.98 live minutes by existing last-touch/live-moving filter after first 15s. Same seven German professional learning games, 368.76 live minutes; no reserved/spare files. Existing sample definition: both sides, one-second snapshots, all 22 present, low ball, controlled opponent or own outfielder confirmed current/recent by existing carrier proxy. 25,302 practice and 11,480 real contexts. Match cells use ball-x depth, lateral band, goal-side defender count, approach and phase; require at least five real samples per cell. Bootstrap whole games, 500 resamples, descriptive learning-data intervals (not protected validation or claims of independent frames).

| Opponent possession, ball x from defended goal | Practice eligible / matched | Real eligible | Keeper x practice / real | Ray offset practice / real |
|---|---:|---:|---:|---:|
| 0–12m | 450 / 66 | 187 | 1.85 / 2.11 | .78 / 1.38 |
| 12–20m | 858 / 177 | 294 | 3.77 / 2.76 | .61 / .84 |
| 20–35m | 1,113 / 903 | 803 | 6.43 / 4.72 | .57 / .79 |
| 35–50m | 1,244 / 1,201 | 1,063 | 10.69 / 9.62 | .83 / 1.83 |
| 50–70m | 3,308 / 3,177 | 1,890 | 15.20 / 14.27 | .86 / 2.24 |
| 70m+ | 5,678 / 5,669 | 1,503 | 21.58 / 20.11 | .91 / 2.35 |

20–35m discrepancy +1.71m, match-block 95% descriptive interval +1.29 to +1.96m: repeats the prior 64-game +1.81m result, not a handful of seeds. 1,113 snapshots from 598 contiguous sampled spells across 288 practice games (real 803, 466 spells, seven games). 35–50m +1.07m [+0.42,+1.57]. Own possession far less consistent depth difference (35–50m +.09m, 50–70m -.44m, 70m+ +.69m); ball-ray alignment remains noticeably tighter. Sparse common support near goal forbids aggregate rushing conclusions.

**Context matters:** further split original cells by actual deepest outfielder, nearest defender or cover (each separate, not all simultaneously), unchanged five-real minimum.

| 20–35m context | Matched practice | Keeper x practice / real | Gap |
|---|---:|---:|---:|
| Deepest defender <10m | 11 | 5.76 / 2.74 | +3.02 (sparse) |
| Deepest defender 10–20m | 521 | 6.02 / 3.63 | +2.39 [2.13,2.78] |
| Deepest defender ≥20m | 261 | 7.29 / 6.05 | +1.24 [.73,2.03] |
| 0–1 goal-side defenders | 8 | 7.38 / 7.90 | -.52 (sparse) |
| 2–4 goal-side defenders | 703 | 6.51 / 5.04 | +1.47 |
| 5+ goal-side defenders | 192 | 6.10 / 3.43 | +2.67 [2.23,3.00] |
| Closest defender <3m | 405 | 6.24 / 4.32 | +1.92 |
| Closest defender 3–6m | 339 | 6.35 / 4.96 | +1.39 |

The discrepancy is especially pronounced with established protection, not just a keeper confronting an isolated attacker. Do not treat these as independent causal effects: actual lines/pressure/cover/ball angle reflect developing play and team tactics. A real keeper may preserve central protection against a transfer, while the isolated-attacker keeper may advance to reduce shooting angle.

The original conditional line-pair check (same-ball movement ≤2m over consecutive settled one-second contexts, line movement >1m) now has 22 practice retreats (mean line -3.61m, keeper -1.08m) versus 11 real (-2.35m, keeper -1.34m); one advance each. This remains sparse, noncausal and not a calibrated line-following rule. An obvious no-parameter upper bound that keeps the reference behind the deepest actual defender would activate in only 7/1,113 practice snapshots and 0/803 real snapshots (using static ball prior proxy); it cannot explain the broad discrepancy and can wrongly discourage sweeping.

Full [matched results](REFERENCE_MATCHES.json), including exclusions and intervals. Original simulated matches retained; no second full batch or changes merely to produce averages.

## 2. Developing threat in ordinary play

New retrospective measurement on the same medium-depth contexts: first distinct controlled opponent outfielder within 1.6s, controller remains for the next instant, no intervening last-touch side change or live interruption, received ball low and within existing radial shot range 38m. Current controller and later receiver come from `real.carrier` with its existing between-touch proxy. This measures observed future geometry, not what a keeper could know with certainty, not a pass/shot label. 44/803 real vs 31/1,113 practice snapshots; 4 vs 1 cross-side destinations. Detailed match cells including current and future context provide **zero** matched practice observations at the five-real threshold. No claim of validated next-receiver behaviour.

Post-primary **exploratory sensitivity**: exclude the sparse cross-side events, coarsen to current lateral band and next ball-x <20/≥20m. 16 matched practice out of 30 against 40 real observations. Keeper at original instant lies .59m from current ball ray vs .85m real but 2.18m from the eventual receiver's ray vs 1.26m real. Difference in future-ray offset +.93m, block interval [.34,1.50], coarse descriptive only. The real keeper may better balance existing and developing threat; current-ball alignment also mechanically reduces future-ray offset when goalkeeper stands deeper. This does not prove better anticipation, a specific desired position or a faulty C confidence. Actual next passes often remain too rare within the validated horizon to compare like for like. [Counts and sensitivity](REFERENCE_RECEIVERS.json), [observations](REFERENCE_RECEIVERS.csv).

Existing professional research (FIFA F2/F5 transition and line connection, F3 space defence; Murphy 2025 next-shooter anticipation; Shafizadeh 2016 1v1 time-to-contact) supports context and trade-offs, not a specific coefficient or automatically retreating when defenders retreat. Refer to verified sources in [goalkeeper research](../../GOALKEEPER_INTELLIGENCE.md). The same real tracking was used to derive the prior, so not independent acceptance.

## 3. Architectural investigation and exact cheap diagnostic

Re-read current AGENTS/TESTING standard, positional map/roadmap, physical authority limits, `practice/mind/{think,worth,sight,guess}` and public replay/World bridge, previous #140, #152 A–D, #154 and refused defensive cover (#141) and position-cost proposals. Body and continuous physical authority remain paused. Current maps and related tests distinguish current goal protection, credible future shooter, loose-ball interception and loss-exposure value. #154 alters other defenders' perceived recovering keeper (not the keeper's own reference). D uses `keeps_goal` as the implicit usual keeper in a fitted exposure ratio; changing that generic function globally would silently change D and opponents' believed keeper location. Preserve it.

**Candidate tested offline:** `belongs` forms reference from perceived ball + carrier inertial movement at 1.5s. `without_it::gets_to` already predicts same opponent from position/velocity and available protection (`in_his_way` times uncertainty, combined across defenders); with no cover the carrier may progress towards goal. At 1.6s the existing late `Moment` has the actual forecast point. The smallest possible reuse would pass that point to **the unchanged** `keeps_goal` for the defending keeper's own reference; no new score, parameter, second forecast or additional runtime danger. It can distinguish an exposed approaching attacker from one delayed by a screen. Isolate true cover contribution versus other differences between old and late forecast (ball position vs holder, .1s horizon difference) by also evaluating identical 1.6s inertial forecast without the existing `comes_on` term. This is a read-only diagnostic, not a candidate build or a new control mechanism.

Capture exact existing `Mind.place_x/y`, `Notes.next_x/y`, actual controller, perceived and predicted holder, C successor/weight. Reuse prior 32 real-track 20–35m starts and unchanged 28 valid controlled line-depth starts (eight invalid retained as excluded). Exact existing reference reproduced within .002m; exact late prediction re-derived from its existing calculation within .002m on eligible thoughts. All 96 requested captures match the prior actual holder/perceived holder/future ID/weight; 57 correct controlled-opponent thoughts, including 22 from discrepant paths. Only correct controlled-opponent, no restart/in-hands and matching predicted holder enter this comparison.

| Exact thoughts | Mean full reference displacement | Largest displacement | Mean cover-only displacement | Mean full x change |
|---|---:|---:|---:|---:|
| All correct controlled opponent (57) | .223m | .744m | .174m | -.104m |
| Discrepant paths (22) | .291m | .744m | .211m | -.174m |
| Near-match paths (12) | .187m | .328m | .168m | -.051m |

Cover-only change is goalwards in all 57 eligible thoughts (maximum .388m), because unimpeded attack can progress towards goal. Full forecast may instead shift forward (12/57); not an automatic rule. It is meaningful anticipation in its existing role, but the match discrepancy is greatest with **more** established cover, not unimpeded approach. This reuse adds almost no response to line/cover in two of three real-derived pairs, and the exact maximum possible extra carrier travel is `.55 × 1.6² = 1.408m`, passed through the shallow existing depth curve. It cannot explain metre-scale differing reference behavior or justify changing it just to move closer to real.

| Real-derived control, 4 starts per valid cell | Original ref x | Forecast anchor x: original line → deeper line | Uncovered fraction: original → deeper |
|---|---:|---:|---:|
| 156 (line 18.13→15.13) | 5.681 | 5.561→5.561 | .313→.313 |
| 251 (26.09→23.09) | 5.870 | 5.721→5.479 | .208→.873 |
| 590 (15.58→12.58) | 5.368 | 5.462→5.462 | .447→.447 |

In 251 the shifted defenders no longer delay the carrier as effectively; the existing forecast advances the opponent's perceived threat and reference moves .24m toward goal. That's a defensible conditional response, not proof of a better choice. 590 higher-line valid case similarly remains 5.463; the original price is invariant in every pair. All retained read-only, same actual starts and normal perception. [Exact observations](REFERENCE_PROBE.csv.gz). The previous static comparison found replacement direct-shot protection lower in 15/33 discrepancy snapshots vs real six, next receiver often favoured real; total existing value favoured replacement 27/33. Together the data argues for context, **not** a blanket deeper keeper.

**Why not the other two plausible shortcuts?**
- A correction based on perceived line depth (or team-shape/height dials) alone cannot tell a good high line from a misplaced defender, would automatically follow a collective mistake, and makes positioning look numerically realistic without demonstrated threat protection. The line-bound diagnostic above rarely applies. There is no existing relationship measuring the keeper's appropriate protection distance conditional on line and likely passing route. Defensive collective line timing remains unfinished. An actual reachable behind-line ball is already judged by existing race and movement, so do not duplicate those calculations.
- `C` already chooses at most one perceived plausible short receiver, then blends the actual late defensive values in proportion to existing confidence. `keeps_goal` is an ordinary future-protection prior and `Places::costs` is not an immediate danger value. Reusing C's weight again to pull the price/anchor toward the same receiver would count one anticipated transfer in both specific danger and a prior; currently relative option-value confidence is not a calibrated chance of ordinary future position. A future shot outside the horizon, cross or physical recovery may be genuinely missing, but there is no demonstrated recurring wrong decision on such a receiver in actual matched shots. The expanded coarse comparison cannot establish which defender's cover makes a different positioning reference useful. `D` exposure ratio should not be copied into defense (direct current/future shot already explicitly valued). Do not add an extra danger system, new score, weighting or arbitrary threshold.

## 4. Decision and acceptance criteria if reopened

Keep current reference for now; this is not saying the keeper performs realistically in every situation. The evidence supports a **missing context-sensitive ordinary protection prior**, but no quantitatively or causally defensible calculation with existing inputs for it. The existing cover-aware forecast gives a small meaningful distinction already represented in threat valuation and does not resolve the observed stronger-cover case. Stop rather than perfect the role or tune to 4.72m. Preserve intelligent advancement, loose-ball win, immediate shot and next-shot protection and A–D. Distribution and existing receiver evidence remain separate. Physical interception/catch/parry/recovery and line coordination need their own authorised stages.

Before any later runtime proposal, require a repeatable actual episode where an available alternative better protects the relevant future threat **given evidence available before release**, while prior/price defeats that improvement and the option is physically reachable; establish that existing C/shot/race/cover doesn't already account for it, and that a proposed contextual prior has a distinct purpose. State expected changes before code; use same actual learned scenario paired with genuinely covered/exposed, false cover (defender mispositioned or moving away), available/blocked/abandoned next receiver, current shooter more dangerous and attainable interception/return controls. Candidate should improve the relative judgement where the causal fault exists without degrading justified advance or changing own-possession reference/D, C's anticipation or A/B by construction; movement need not change. Reject if improvement is only closer real depth/ray or if intervening information unavailable to player.

Then fresh 320 paired 120s baseline/candidate seeds outside 8920001–8920320, identical conditions and ordinary sight. Compare matched episodes rather than raw averages: actual shots/goal exposure after advancing/retreat, loose-ball interventions/recovery and defensive spacing, existing distribution retention (regression only), team possession, transitions/pass support/counterpress, opportunities that were already correctly judged. Preserve comparable actual real replay starts, learning only; use whole-match uncertainty, do not retain changes that make other contexts worse just to alter keeper path. Run 65/65 existing practice and relevant original A–D and #154 controls, relevant CI (no new failures), fixed cumulative `practice.compare ... --cost --all` <=110% of 4859ec6 in same session. No runtime changed here, so no redundant CPU or regression compute gate. All prior validated results remain in force.

### Reproduction
From repo root using the original saved evidence folder and **only** exact learning directory per [original instructions](RESULTS.md):
```sh
export PYTHONPATH=.
export GK_EVIDENCE_OUT=/absolute/path/to/original/evidence
export GERMAN_LEARNING_FOLDER=/absolute/path/to/german
D=docs/experiments/goalkeeper-match
python "$D/expand_matches.py"
python "$D/reference_matches.py"
python "$D/reference_receivers.py"
python "$D/reference_probe.py"
python "$D/reference_probe_table.py"
```
Original 64 files reused if present; expand runner only adds missing seeds. Tables and compact exact observations stored alongside evidence. Full 320 frame/position files regenerated, not committed as large duplicates.


User accepted rejection of the proposed positioning correction; underlying issue remains open. [Final research-led purpose audit](PURPOSE_RESULTS.md) follows with professional coaching, original scientific research and reused actual match motion/shot evidence, no runtime change.
