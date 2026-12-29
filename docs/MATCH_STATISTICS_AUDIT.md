# Match statistics: recording accuracy audit, 29 December 2026

**Scope:** audited Mainn at `fefbc78` (#106). This is event-accounting verification, not calibration against real football. See [master roadmap](MASTER_ROADMAP.md) for status and sequencing. Reviewed the hybrid match and reports, existing bounded physics and tests, #49 (xT), #55/#57 (rating/xG reporting), #58/#59/#69 (physical authority), #92/#94 (rules), #100 (ratings), and #106 (practice only). The Phase 2 pause, body work and player brain remain unchanged.

## Origin and remaining evidence

| Statistic | Where it originates | What is reliable and what is not |
|---|---|---|
| Pass attempt, completion, direction and progression | `BuildUp.strike_physical_pass`, `Passes.record_pass`, `Bounded.take_action`; other builds/restarts/chances use legacy recipient probabilities. | A converted build-up pass has actual ordered contacts, committed endpoint and holder. Bounded and full-match physical-pass records now use the same existing bounded convention: another teammate controls it without an opponent touch. Keep aimed recipient separate from actual holder; an opponent deflection/recovery isn't a clean completion even if the team retains possession. Direction/length is intended target; progressive distance is physical endpoint where available. Ordinary pass totals exclude crosses and throw-ins, retain other restarts (tagged). Legacy attempts/completions are faithful to recorded model decisions, not necessarily real executed strikes. Some failed legacy passes omit end coordinates; never fabricate them. |
| Tackles and defensive actions | `duels.ground_duel`, `Match.ground_duel`, `defending.intervention`, `pass_contact_intent/classify_pass_contact` | A duel records both actors, exactly one winner under the current convention; tackle attempts include misses/fouls, `tackles_total` counts contact outcomes won/lost, `tackles` won. Recovery player is recorded when the model provides one. Physical pass interceptions depend on existing active movement intent and contacts, not a second success roll, but intent thresholds and post-deflection recovery remain provisional; legacy reads/intercepts/clearances and tackle success use probabilistic outcomes. The count of interceptions is not evidence that every interception is realistic. |
| Recoveries and possession losses | `shadow_execution`/committed frame, `stats.xt.physical_possession_value`; legacy `intercept`, `recover_deflection`, tactical turnover notes | Bounded confirmed holder/team changes allow factual end-of-action possession value, distinguishing retained loose/deflected balls and unresolved ones. Source restart and resulting boundary/restart are now separate; don't award open-play xT for a kick-off or other restart. Full-match tactical turnover notes are not a complete possession ledger; legacy deflections can assign a side without confirmed controller. No comprehensive per-player recovery/loss ledger yet. |
| Shots, blocks, saves, goals, xG | `Shooting.size_up_shot/strike_shot/settle_shot`, `shadow_execution`, `judge_save`, `Restarts.physical_path` | Converted shots commit physical terminal and contact history; first outfield defender met gets block, not a later collector. Save candidate uses unopposed goal trajectory and actual keeper first contact/outcome. xG is the existing trained location/body-part model (fixed penalty and free-kick estimates), not physical ground truth; single-sample player/team xG reconciles. The earlier wide/over zero was partly a reporting bug: the physical terminal is `goal_line` rather than `wide/over`. Reuse existing shot-flight classification, preserving blocked/saved precedence. A legal whole-ball exit in the shooting side's own net now goes through the existing goal accounting once. Deflection own-goal/scorer distinctions at the *opponent's* goal, post/woodwork labels, goal-line blocks and attribution after multiple touches still require a reliable full contact/strike history; don't infer them from a shadow or a last touch alone. |
| Assists, key passes, IDs | `size_up_shot/settle_shot`, pass-to-shot index, `stats.assisted_xg` and report PlayerRank mapping | Legacy creator credit and key-pass/assist distinction follow the model's selected delivery, not proof of a physical assist. Record canonical shot, recipient, scorer, assist and physical last-touch IDs, keeping old display names. Explicit links prefer IDs over names when available; historical name-only reports retain fallback. New save/block IDs identify actual actor. Model xG and xA/ratings weights are untouched. |
| Dribbles, aerials and other runs | `BuildUp.try_take_on`, `Chances.beat_marker/make_through_run`, `duels.aerial_duel`, `Crossing.cross_ball` | Legacy dribble events and completion counts agree with selected outcomes, not evidence of continuous dribble success. Aerials count both duel participants and one winner; a referee-awarded aerial foul records a duel but not a physical contact attempt. Crosses count separately, not normal passes. An aerial foul after an actual traced cross now retains the attempted, incomplete cross event and end point without changing restart or holder. Legacy high-ball interruption can still lack a pass event and precise contact endpoint; defer until a reliable launch and aerial chronology. Tactical run/mark/containment labels are modeled actions. |
| Possession, minutes, distance | `Record.possessions`, `Possession.start_attack/give_ball_to`, `Management.tire_players`, bounded frame clock | Report possession is the proportion of attack starts after restart-side reassignment, **not** time with the ball. Label basis and denominators explicitly. Minutes are coarse minute increments and distance covered is not a continuous match metric. Do not integrate distances over formation resets or infer player possession from the ball's proximity. Need uninterrupted shared clock, actual controller/loose/inactive intervals, substitutions/dismissals and actual trajectories. |
| Fouls, cards, offsides, restarts | `Referee.challenge_foul`, `discipline.caution_player/dismiss`, `Passes.offside`, `Possession.restart_play`, bounded factual first touch and restarts (#92/#94) | Counters/legacy event decisions and factual bounded rule outcomes are distinct. Legacy called offsides now explicitly tag the failed pass with offender ID; not a new offside decision. Counted fouls/cards and restarts agree where checked. The general historical event list still uses name strings and minute labels; unseen foul intent, actual contact, referee judgement and timed/complete roster lifecycle cannot be validated as facts yet. |
| Individual/team and report consistency | `Reporting.report`, canonical event lists, `stats.spadl.action_events`/storage tests | Team totals sum the player report counters. Pass subtype/ordinary/geometric completion totals are reconciled once from canonical events for the exported report. Distinct live management/legacy rating inputs are deliberately preserved until their own review; see evidence below. Action orders are unique in tested report, storage reconstructs the sorted view without duplicating records. No absolute claim that every legacy event is represented, or that reports from all seeds are complete. |

## Evidence: three paired matches, not a distribution benchmark

Detailed seed 0 example, existing first fixture, `engine.fixtures()[0][0]`, `engine.new()`, `random.Random(0)` (Omnitrix vs Titans). Baseline was captured before the changes. Independent reconciliation used each event and committed holder/touches, not a numerical football target.

| Recording check | Before | After |
|---|---:|---:|
| Physical build-up pass records | 536 | 536 |
| Clean same-team controls mislabeled incomplete | 22 | 0 |
| Completed labels despite opposing touch (retention, not clean completion) | 14 | 0 |
| Total ordinary passes / completed | 568 / 340 | 568 / 348 |
| Physical shots labeled mishit on opponent goal-line exit | 5 | 0 |
| Shot outcome counts (goal, blocked, mishit, over, wide) | 1, 1, 8, 0, 0 | 1, 1, 3, 4, 1 |
| Canonical pass recipient IDs / shot actor IDs | 0 / 0 | 589 / 10 |
| Passes with explicit legacy offside offender | 0 | 6 (six offsides counted) |
| Score / xG / possession proxy | 0–1 / .08–.50 / 52–48 | identical |

Same **physical pass and shot diagnostics, ball paths**, dribble/tackle/aerial/defensive/restart/movement and general event lists, final ball, score, xG and legacy ratings. The first attempt to correct live pass counters instead produced a different substitution at minute 73 and a 0–0 result because management reads match ratings. That is why the final patch reconciles the exported report from the canonical pass ledger while keeping old live management/legacy rating inputs (and their historical form updates) intact. Ratings are not re-calibrated. Goal-against accounting changes scoring only when an actual committed goal was previously omitted; controlled scenario verifies it, not a gameplay or physics change.

Existing other reconciliations on the unchanged match: 31 dribble attempts/14 successful, 59 ground duel events (118 participant counts), 53 tackle attempts/18 contacts/13 won, one aerial duel, 158 interception events (same recorded player totals, not proof of realistic frequency), four cross attempts, ten fouls/two yellows/no reds, one goal/assist, 10 shot events/no saves. xG summed exactly to .0782557819 and .5046364963 before display rounding. All 630 pass/dribble/shot order IDs unique; 11 failed passes still lack an endpoint and no completed passes lack endpoints. No missing-distance estimate or changes to real-world means.

### Additional fixture/seed verification

At the user's request, compare two further existing fixtures, `engine.fixtures()[0][seed % 5]`, each on a new identical season with `random.Random(seed)` (seeds 1 and 2). No tuning, no repeated stochastic sweeps. Run the existing strengthened report test against each captured result; additionally reconcile goal and assist actor IDs, per-player crosses and cross completions, fouls/yellow/red events, restart counts, and recompute every shot's xG from the recorded coordinates, side and technique. All three reports passed those comparisons.

| Seed / fixture | Score unchanged | Physical passes | Wrong failed / complete before → after | All ordinary passes / completed before → after | Wide/over correction |
|---|---|---:|---:|---:|---:|
| 0 Omnitrix–Titans | 0–1 | 536 | 22 / 14 → 0 / 0 | 568 / 340 → 348 | 5 |
| 1 Horrid Henry–Peppa Pig | 0–0 | 560 | 16 / 4 → 0 / 0 | 572 / 315 → 327 | 1 |
| 2 Bikini Bottom–Cul-de-sac | 4–0 | 481 | 21 / 9 → 0 / 0 | 507 / 257 → 269 | 2 |
| **Total** | **3/3 identical** | **1,577** | **59 / 27 → 0 / 0** | **1,647 / 912 → 944** | **8** |

All 3/3 paired runs have identical physical pass/shot diagnostics and ball paths (before removing only new event metadata), tactical/defensive/duel/dribble/movement/restart records, general events, final score, xG, possession proxy, final ball and legacy ratings. Additional cross-checks cover 1,739 pass event rows, 26 shots including three saves/five goals, 74 dribbles, 156 tackle/ground-duel records, eight aerial-duel records, 560 defensive actions, 22 crosses, 32 fouls, six yellows, 11 called offsides and 142 restart records. No red cards arose naturally; use the existing controlled dismissal/second-yellow test. No naturally interrupted crosses or own-net shot goals occurred; controlled scenario coverage is separate. The remaining incomplete pass rows without endpoints were 11, 6 and 18 respectively; no coordinates invented. This is strong evidence for the examined event paths, not all possible matches.

## Validation and limits

- Existing `tests.test_ball_control.MovingPassDecisionTests` fixture exercises intended/direct alternate teammate, deflection, opponent, same-player and unresolved contact outcomes; records actual recipient and source clock separately without overwriting live legacy completion.
- Existing `tests.test_match.ShotBlockTests` now checks over/wide, first block, confirmed keeper save, and one legal goal crossing in the shooting team's own net; `CrossRecordingTests` checks a known traced cross interrupted by an aerial foul with no extra state change. Canonical-ID and restart-exclusion tests cover old report fallback, distinct same-name players and both source and resulting restarts.
- 47 affected targeted tests passed in 4.44 s (pass, shot, restart, bounded actual scenarios, ground/aerial stats, analytics, serialization and season storage); 19 targeted follow-up checks passed in .041 s (including save, source restart, factual sanction). 14 additional isolated report, shot-flight and test-isolation checks passed in .90 s. Existing `test_match_event_consistency` extended and passed on the final paired match (45.36 s, report/event/player totals and score/xG, unique action order, possession denominator, physical completion). Two additional paired seeds also passed the same report assertions and direct reconciliation. No performance claim from these unmatched wall times; no season/full distribution benchmark.
- Remaining dependencies: Phase 2 reliable carrier/foot contact and release, unique ordered contact/control history, no fake reset/possession skip, and actual clock plus complete physical match. Only then replace legacy attack-count possession, distance/travel, minutes, tackle/duel and recovery statistics, missing pass endpoints, scorer/assist/woodwork/deflection and restart/event attribution. Later independently validate model xG accuracy and rating/real-match distributions; those are not recording tests. Do not resume physical development, change the brain or tune statistical frequencies from this audit.

## Independent follow-up to PR #107

The sample uses the open PR’s `stats/recording-audit` production code at `bb0f3914d749aa975d4f72d950743e8564bb26b6`, compared with `fefbc7820612b60d413803fbb5fe5ae9910c7516`. The follow-up branch incorporates the PR’s subsequent test-only commit `4042a0a`, which supplies contact metadata in the forced-boundary test. The sample uses 100 fresh statistical match seeds, 107000–107099, with fixture index `37 * (seed - 107000) % fixture_count` in the flattened league schedule. Each fixture starts from a fresh standard season with its own teams, formations, and individual abilities. This is a software behaviour check against match evidence. For a spectator, the action, restart and score should play identically while the report should credit the sanctioned or acting player. Check identifiers and integer counts exactly, compare xG at absolute tolerance `1e-9` for accumulated fields, and use the report’s existing two-decimal rounding for team xG.

### Comparison method

Capture source calls and participants for full-match pass recording, shot settlement, attack starts and minute increments. Reconcile their rows against per-player counters and team sums. For converted passes and shots, derive the expected result from the committed mid-mass holder, ordered touches, terminal and restart. Cross-check physical defensive actions against first-contact actors, goal rows against legal goal crossings, and completed actions against the xT grid. Recompute xG from the original shot coordinates, view direction, body part and restart class. For legacy actions, reconcile model outcomes and available coordinates against their ledgers. The existing bounded completion convention treats an opponent-touched ball recovered by the original team as retention.

Event identifiers are checked for duplicates and missing order numbers. Actor names are checked against canonical IDs where both are recorded. The report aggregates different comparisons per event, so the comparison-error rate has a different denominator from the event count. One error may affect more than one check. Coordinates at a legacy boundary are compared with absolute tolerance `1e-9` metres to distinguish sub-picometre rounding residuals from exit recording errors.

### Independently reproduced recording defects

| Controlled case | Origin and erroneous report at `bb0f391` | Follow-up |
|---|---|---|
| Same player cautioned twice with the same reason in the same minute and a different player receives a straight red | The discipline producer appended two yellow events and one dismissal. PlayerRank suppressed both yellows when it found a matching second-yellow dismissal. One missing first booking among two caution observations (50%); the second yellow and straight red remained distinct. | Only the immediately preceding caution paired with the dismissal is represented as a second yellow. The first remains a booking. Regression goes through the actual caution and dismissal producers. |
| A penalty is awarded for one defender’s foul, then another defender is the shot marker | For one penalty, the report omitted the offender’s credit and assigned it to the marker (one attribution error, 100%). The foul and the restart award identify the offender before penalty execution. | Capture the offender when a penalty award is accepted and reconcile the exported counter from those awards. The existing live penalty counter still supplies historical ratings and substitution decisions. |

In a paired replay of seed 107008 (Elmore–Land of Ooo), the foul and accepted penalty came from Death. The original report charged Finn. The follow-up charged Death. The full report was otherwise identical after excluding the corrected penalty counter and the derived PlayerRank fields, including the 3–0 score, physical diagnostics, other events and legacy player ratings. Two further fresh replays, seeds 107000 and 107001, matched their recorded game reports outside derived PlayerRank fields.

Two independent pre-PR/PR pairs (107000 and 107001) preserved pass and shot contact traces, final ball, scores, xG, possession proxy, tactical data, disciplinary and restart ledgers, and legacy ratings. PR #107 corrected 29 of 502 and 37 of 507 physical pass completion labels in those pairs, and changed one mishit label to over and one to wide.

Separate native ball traces in both directions produced a wide exit, an over exit and an own-net goal (two of each). Each wide or over exit left the score at 0–0 and awarded a goal kick. Each legal own-net crossing credited one own goal and awarded a kickoff to the side conceding. Targeted tests also exercised first-contact shot blocks, keeper saves, an interrupted cross retaining its attempt, same-name canonical pass-to-shot linkage, restart exclusions in xT, and bounded first-touch offside.

### Results from 100 additional matches

The run completed 100 distinct fixtures across all 20 clubs. The reports used eight formations (3-4-1-2, 3-5-2, 4-1-4-1, 4-2-3-1, 4-2-4, 4-3-3, 4-4-2 and 4-5-1). Starting squad overall abilities ranged from 35 to 97. The PR build supplied the sampled reports. The table excludes the separately replayed penalty-offender check. Percentages describe the listed comparisons within this sample.

| Category | Records examined | Comparisons | Mismatches | Rate |
|---|---:|---:|---:|---:|
| Action sequences | 59,017 ordered actions | 59,117 | 0 | 0.000% |
| Pass attempts, identity and attribution | 56,066 pass rows | 112,232 | 0 | 0.000% |
| Physical build-up passes | 50,033 committed passes | 300,198 | 0 | 0.000% |
| Legacy-model passes | 6,033 pass rows | 6,033 | 0 | 0.000% |
| Pass totals, technique and geometry | 56,066 pass rows | 110,593 | 0 | 0.000% |
| Crosses | 1,244 crosses | 3,056 | 0 | 0.000% |
| Shots and outcomes | 955 shots | 8,538 | 0 | 0.000% |
| Keeper saves, xG faced, goals allowed and clean sheets | 211 saves, 955 shots | 1,063 | 0 | 0.000% |
| Goal and assist attribution | 263 goals, 172 assists | 2,286 | 0 | 0.000% |
| Pass-to-shot links and expected goals | 690 links, 955 shots | 3,195 | 0 | 0.000% |
| Expected threat | 31,930 grid-valued actions | 3,135 | 0 | 0.000% |
| Dribbles | 1,996 dribbles | 7,566 | 0 | 0.000% |
| Ground duels and tackles | 5,211 duel records | 16,176 | 0 | 0.000% |
| Aerial duels | 336 duel records | 2,041 | 0 | 0.000% |
| Defensive actions | 18,832 records | 23,879 | 0 | 0.000% |
| Runs and substitutions | 761 runs, 798 substitutions | 5,287 | 0 | 0.000% |
| Fouls and sanctions | 1,304 fouls, 360 cautions, 7 dismissals | 6,664 | 0 | 0.000% |
| Offsides | 253 calls | 670 | 0 | 0.000% |
| Restarts and ball paths | 5,546 restarts, 5,488 paths | 12,790 | 0 | 0.000% |
| Attack-start possession | 31,564 starts | 200 | 0 | 0.000% |
| Team and zone rollups | 200 teams in match reports | 21,505 | 0 | 0.000% |
| Penalty offender, independent event replay | 1 accepted foul penalty | 1 | 1 before, 0 after | 100% before, 0% after |

- The committed physical pass oracle found **0 wrong completion labels in 50,033 passes**. Using the old intended-recipient rule on those same traces would give 2,010 false failures and 857 false completions (2,867/50,033, 5.730%). The two paired pre-PR runs above independently establish the actual before/after difference.
- The 955 shots contained 249 goals, 211 saves, 136 blocks, 87 over, 71 wide, and 201 recorded mishits. Their reported outcomes and available attribution matched the committed evidence under the current definitions. The diagnostics included 43 goal-frame impact observations. A frame impact can precede another outcome and the full-match report has no separately authoritative woodwork statistic.
- Nine interrupted crosses retained an incomplete row. Fourteen goals came from the boundary-handling path. No natural shot entered the shooter’s own net. All seven naturally observed dismissals came from second cautions. The controlled traces and discipline examples above cover the own-net shot and straight red.
- Of 56,066 pass rows, 1,248 had no endpoint (2.226%), all incomplete. The xT grid excluded 16 otherwise eligible moves with missing or out-of-pitch coordinates. The observed model totals and the partial movement and possession evidence do not establish continuous distance, possession duration or the physical accuracy of legacy outcomes.
- The independent penalty replay, the two same-fixture follow-up replays, and inspection of the reporting-only changes found no differences in the measured play, scores or live ratings. The patch changes penalty and caution attribution in the exported fields. PR #107’s own-net goal handling intentionally registers an already committed legal crossing in the controlled scenario.
- Validation included 49 targeted PR-head checks on the original production revision, 17 focused regression checks for the follow-up, five additional controlled/rules checks, and the updated PR’s one boundary-dispatch test with five forced cases. These runs overlap. The test results supplement the event comparisons.

### Evidence boundaries

The full-match report records an attack-start share and coarse minute increments. Continuous possession time, player distance, timed substitutions and stoppage durations need a continuous shared clock and a complete record of control and active players. Legacy dribbles, duels, high balls, foul decisions and some recoveries are model outcomes, with incomplete contact, strike and recovery evidence. An interrupted legacy goalkeeper launch can lack a pass row without an authoritative launch to reconstruct it. Deflection and woodwork attribution, assists following multiple contacts, and physical offside outside the bounded rule path require the existing contact-history and rule gates. Model xG and xT are estimates. The audit checks their inputs and recording. See the master roadmap for current coverage and status.


Internal chance attempts and completions cover selected progression decisions. Their ledger is incomplete when a foul interrupts the action. Defensive contest zones reconcile in aggregate with the opposition’s attack zones, but the report does not identify every contest actor in an independent event row. Deliberate or unseen fouls, dives, and aggregate misconduct have model counters and partial incident evidence. They lack a complete independent ledger for player-level error rates. The match does not emit a continuous loose-ball duel feed or a comprehensive per-player recovery or possession-loss count. Keeper-specific separation of shot goals and own goals across multiple keepers also needs a complete goal-attribution history.

### Own-net reporting follow-up

A shot that ends in the shooting side’s net is reported as an own goal when the last touch was by that side, otherwise as a goal against. The report removes the former mishit, off-target and missed-chance counts; the shot attempt and xG remain. The existing internal counters and legacy rating/form are deliberately unchanged. Seven targeted shot tests passed, including controlled cases for either last-touch team.
