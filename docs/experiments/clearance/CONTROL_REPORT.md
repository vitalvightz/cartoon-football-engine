# Contact, control and second-ball experiment

User approved a bounded clearance-only correction after the #142 shot audit. Reviewed #120, #121, #122, brain map 7.1–8.5, body plan, roadmap, practice-vs-engine boundary, actual reception and interception implementation and prior regressions. #120 already makes a reachable free ball important to its likely receiver (gaze .67→.85); #121 explicitly rejects penalties for full stretch or body orientation (3,427 human touches; with 297 simulated cut-outs recovery gap disappeared), and finds pressure-touch retention judgement broadly valid; #122 permits defenders to close during ball travel against their other positional responsibilities. No changes to these systems. A near contact with a hard, unannounced targetless kick was instead converted immediately into held possession in `space_ball`. `World::touches` separately checks reaction/extension, relative speed, control and deflection. The brain sees generic 65-rated opponents/teammates as in ORDINARY, never hidden exact attributes. See [expectations](CONTROL_EXPECTATIONS.md).

## Independent arrival diagnosis

[Exact 230042 release trace](arrival-042.log): forecast at 18.5917s mate local (27.715,37.453), moving (.229,.591); ball (25.783,37.275); predicted contact .10s after imagined release. Actual kick 18.8000: ball (78.784,30.233), velocity (-13.556,1.419), stationary teammate (77.243,30.911). At 18.9000 the sampled gap is .572m; initial flight passed beside him, before reaction (.23s in physical execution); passive reach .25m, not full .9m. Thus this is a reach/preparation fault distinct from failing an actual first touch. On the actual frozen release geometry native independent test gives original 0.1s leg contact versus no such contact (9s sentinel); actual direct body contact still possible at 0.1s. No generic live `meets` caller changed: only hypothetical space kick and its conditional rebound use NOTICE and existing gradually extending ground reach. Swept closest approach avoids skipping a potential contact between samples.

## Experimental correction

Share exact physical control/reach and deflection arithmetic unchanged in execution. Brain's conditional control estimate uses perceived relative speed and preparation with the existing `likely/out_by`, ordinary ability, and same touch law. For a failed first touch use the existing deflection speed/angle distribution's mean velocity and marginal spread, existing ball path and arrival race, including the existing repeat-contact delay. No extra random draw, fitted penalty, new uncertainty system, threshold, ratings or private intentions. One possible rebound only; a second contact remains an approximation of recovery. The two sides' conditional values compete using the original `then/lost` value functions. Original opponent body-obstruction path unchanged. Shared execution formulas independently compared with the original exact arithmetic in native control. This is not a new full deflection simulation or an accepted clinical model of first-touch probability.

**Frozen comparisons, same perception and destination** (old vs control+recovery only vs combined with notice-aware reach):
- 230016: 99.59% original contact-as-control; direct control conditional .288, recovery conditional .618, total .725 with control-only. Combined projected first useful contact is later/different mate, recovery .613. Actual early deflection remains possible; the model does not prove it would be predicted exactly.
- 230042: .947 original; control-only .944, showing touch quality alone cannot repair a missed contact. Combined first mate changes from local 6 at .250s to local 3 at 1.150s, estimated eventual recovery .676. Exact physical case originally missed nearby teammate.
- 230048: .994 original; direct control .635 after reaction-aware arrival; final recovery still .994 because the single mean rebound trajectory gives the original mate a large head start. This remains overoptimistic in the actual adverse case; a conditional contact/control distinction is not itself a calibrated second-ball forecast. No parameter tuning or extra directional samples; do not claim a complete fix.
- Successful example 230005 at 24.6s: .997 original → .872 control-only → .832 combined, teammate did collect. Other prepared success 230013 preserved credible judgement. No guaranteed successes or forced movement.

[Original frozen](control-frozen-old.log), [conditional control only](control-frozen-only.log), [combined](control-frozen-combined.log). To reproduce: apply CONTROL_CAPTURE.patch with git apply --unidiff-zero in disposable original #142 checkout, run probe_clearances.py and probe_other_clearances.py (same previous traces). Capture writes local binary Moment/Self/way/now records only on inspected thoughts. Build control_frozen_eval.cc against each checkout's practice library using the same compiler flags as DecisionVariability. For control-only comparison, in disposable corrected source call the old default `meets(...,at)` in the main hypothetical release loop; recovery still uses the new contact distinction. No binary snapshots committed.

## Gates in progress
All 40 original controlled starts offer clearances and choose ordinary actions with same action-kind counts; wide trapped later kick into space 5/8 as before. Direct blocker still lowers route value. Near second-ball mate still improves relative value, safe outlet preferred. Pressured incoming reception first-time 12/14→11/14, targeted space 12→8; open first-time 3/16→4/16, space 1→0. No frequency target. 96 original replay starts: 5s retention 85→83/96 vs previous #142 (Mainn 83), pressed 37→35/48, open 48/48 both; direct pressed-control failure 1→1, dangerous dispossessions 4→3, dangerous losses 10→9; space releases 21→9. Match/regression/CPU underway. No tuning.

## Completed paired match and replay results
No rerun or retuning of Mainn or prior #142; identical recorded seeds/starts and original measurement tool. Candidate [exact results](CONTROL_RESULTS.json); comparison [prior raw results](REFRESH_RESULTS.json).

| Metric (48 paired 90s practice games) | Mainn | Prior #142 | Contact/control candidate |
|---|---:|---:|---:|
| Controls / pressed acquisitions | 670 /162 | 695 /163 | 667 /176 |
| Direct pressured control failure (no intervening kick) | 9/161 | 10/161 | 8/168 |
| Team loss after pressed control | 18/161 | 21/161 | 15/168 |
| Dangerous losses | 18 | 24 | 17 |
| Dangerous dispossessions | 10 | 6 | 4 |
| Loss-following-shot episodes | 13/137 | 21/149 | 9/133 |
| Safe control retention | 137/204 | 139/219 | 126/197 |
| First-time kicks | 36 | 35 | 35 |
| Named passes / targetless space kicks | 746 /0 | 720 /52 | 721 /31 |

Loss-following-shot rate 9.49%→14.09%→6.77%; paired 10,000 whole-seed bootstrap (same seed 142, descriptive not independent population claim): candidate vs prior −7.33pp [−12.67,−1.56], vs Mainn −2.72pp [−8.87,+3.09]. 15 paired matches lower, four higher, 29 unchanged vs prior. Dangerous dispossessions vs Mainn −.125/match [−.250,−.021]. Direct failed-control rate and safe retention intervals overlap zero; safe retention rate 67.16%→63.47%→63.96% (candidate vs Mainn −3.20pp [−11.09,+4.56]). We do not claim these changes are caused solely by individual corrected kicks. 96 starts retained 5s 83/85/83: two improvements of old #142 no longer happen; no worsening from original Mainn. Fewer loss-following shots in this sample are encouraging, not approval by statistic. Third arrival and first touch arithmetic controls pass; residual mean-rebound overconfidence remains. Full regression and computing gate pending.

Local full practice regressions: **65/65** in 320.642s, unchanged BB1/J8 thresholds. Native contact/reaction controls, covariance, keyed decision reference, skill, and reaffirmation passed. [Sandbox CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52983697791) passed. Full computing gate and detailed unit CI pending.

Full computing gate (96 × 25s interleaved per version, no competing experiment):
```
4859ec6      0.598 ms a thought, 2.38 thoughts/s/player, 169.1 s/90 min, 100.0% of first
607b357      0.644 ms a thought, 2.15 thoughts/s/player, 164.7 s/90 min, 97.4% of first
.            0.663 ms a thought, 2.15 thoughts/s/player, 169.3 s/90 min, 100.1% of first
```
**100.1%** against 110%, +2.7pp relative to refreshed Mainn 97.4%. [Engine CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52983698015): all thirteen non-unit jobs passed; unit run 697 tests, the exact same 16 failure/error IDs as Mainn #146 (eight failures, eight errors, seven expected failures). No new CI failure. The final documentation/evidence checkpoint does not change tested runtime.

**User accepted 31 Dec:** retain the experimentally validated reach/control/conditional loose-recovery distinction on #142, not as a calibrated complete clearance solution and not because the shot count happened to improve. Specific third pre-reaction reach fault corrected, direct control estimates respond sensibly, safe controls not forced away, old capabilities and CPU retained. One rebound case remains overconfident and successful examples also have lower estimates; exact human second-ball expectations are not established. No further speculative directional sampling, first-touch penalties, thresholds or tuning. Preserve the opportunity to refine only if new evidence establishes a specific error. User approved merge and return to the positional-role/set-piece roadmap. Keep remaining rebound uncertainty documented rather than perfecting clearance in isolation; detailed body and generic decision/commitment systems unchanged.
