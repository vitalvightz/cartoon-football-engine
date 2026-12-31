# Centre-back capability 1 — anticipating the next dangerous receiver
**Recommendation: retain as a validated incremental judgement capability, pending independent review.** Do not present it as proven professional-level match performance. No further tuning or second capability authorised. Frozen Mainn `cba74e879ce848cac0d775c4c27f6b7ae6fead67`; same current practice source as #154. [Pre-registered criteria](EXPECTATIONS.md). The changed source/test blobs were verified against the experimental branch.

## What was implemented
The existing CB judges the current holder, possible passes, cover and the cost of leaving his position. The specification's Section 7 identifies the missing explicit next-held opponent scene; previously A was retained because the current mechanism already discriminates pass danger. This is incremental implementation of that documented additional understanding, not a claim that A was broken.

Reuse the goalkeeper's existing one plausible next shooter, scored from perceived pass options, uncertainty, flight time and competing shots/carries/passes. Replace only a confidence-weighted fraction of the 1.6s defensive scene for movement evaluation, retain the 0.9s current-holder scene and all ordinary hold-up, role/effort and choice calculations. The explicit alternative also uses the accepted bounded goalkeeper recovery model, rather than resetting him to default. No new weights, thresholds, movement options, role IDs, central controller or physical execution. The shared brain has no role enum, so the same contextual judgement applies to other defenders as well; whole-team normal matches and regressions matter. Other hypothetical keeper scenes, GK A–D and own-side anticipation are unchanged. Relative option value is not a calibrated receiver-choice probability; the current forecast remains an alternative, and the same conditional weight is held while comparing movements. That is a limitation: the first passing opportunity could itself change as a defender moves. Do not extend the prediction system on that basis alone.

## Causal controls
48 original A starts (3 geometries × open/screened × mirror × 4 seeds), 16 tracked closures. All 48 original observed positions/ages/uncertainty/current risk/current holder/ball, candidate identities, positional prices and movement effort exactly preserved. Existing native keeper blend test extended to outfield observer, and next-receiver keeper forecast bounded recovery verified. All 48 candidate starts activated; mean future confidence:
| Geometry | Open | Screened |
|---|---:|---:|
| Angled pass inward | .3169 | .2452 |
| Central runner | .2049 | .0536 |
| Wide cutback | .1529 | .0414 |

43/48 first selected option indices stayed; five changed. Mean absolute option gain difference .00693 model goal-value units, not observed xG. At 2.4s tracked closure mean confidence open→closed was .1110→.0870 and .1178→.0408; intermediate values need not move monotonically because perceptions and player positions change. No direct-holder threat, costs or option changes in identical initial states. Existing native linearity check confirms exactly zero added influence with zero confidence and smooth blending otherwise; current holding/delay unchanged. [Compact evidence](CAUSAL_LEARNING.json.gz).

## Ordinary match gate
320 baseline and 320 candidate 120s ordinary imperfect-sight games (seeds 8950001–8950320, balanced 4-3-3, all ratings and keeping 75), 640 simulated minutes per version; live proxy excluding first 15s, stationary balls and out-of-play 512.60→514.77 minutes. 63/320 whole frame arrays equal; other pairs enter different future situations, not automatically worse decisions. Counts aggregate both teams; no conclusion about win rate. 2,000 paired game-block bootstrap intervals; rates compare linked events, not independent frames.

| Measure | Baseline | Candidate | Difference 95% interval |
|---|---:|---:|---:|
| Shots | 606 | 594 | −0.166 to +0.091/game |
| Goals | 100 | 89 | −0.094 to +0.031/game |
| Pass retention | 5264/7004 (75.16%) | 5251/6968 (75.36%) | −0.81 to +1.30 pp |
| Progress per retained pass | 4.97m | 5.15m | −0.14 to +0.48m |
| Threatening ground deliveries attempted | 371 | 366 | −0.138 to +0.109/game |
| Threatening deliveries retained | 245/371 (66.04%) | 242/366 (66.12%) | −4.90 to +5.36 pp |
| Shot within 5s of complete threatening reception | 132/231 (57.14%) | 126/228 (55.26%) | −9.19 to +5.04 pp |
| Open nearby dangerous outlet routes | 1629/3718 (43.81%) | 1672/3712 (45.04%) | −0.65 to +2.93 pp |
| Goal-side CBs per dangerous sample (0–2) | 1.134 | 1.149 | −.024 to +.058 |
| Tackles | 242 | 239 | −.106 to +.084/game |
| Offsides | 24 | 18 | −.047 to +.009/game |
| Clearances | 219 | 210 | −.113 to +.050/game |

Threatening pass = ground kick to a teammate, launched within 45m of opponent goal, aim within 30m and travel <=22m, a descriptive filter, not a brain threshold. First linked control/team within 5s; exclude incomplete five-second shot follow-up (14 each). Multiple receptions can precede the same shot; count episodes, not distinct shots. Existing `real.open_way` proxy for possible ground routes (4–20m, receiver within 30m), sampled every fifth eligible 5Hz frame; approximate lane availability, not guaranteed success. Goal-side count is not a marking-quality metric. No interval excludes zero. The increased open-route point estimate is an explicit trade-off to monitor, not hidden; no compelling deterioration or demonstrated match-performance improvement. [Per-seed results](SUMMARY.json.gz).

Two exact normal-match replay examples, original frames/events verified:
- Seed 8950143 (CB 2, 24.183s): same perceived holder 16 and all observed positions, alternate 21 confidence .2253. Baseline chooses sprint to (7.93,33.21), candidate selects jog (9.61,31.83). The resulting candidate path differs near the carrier; baseline shoots at 25.08s and keeper saves; candidate carrier loses ball at 26.18s. Final threat-shot episodes 1→0. Not evidence the CB alone prevented the shot.
- Seed 8950003 (CB 13, 57.092s): same observation, alternate 20 confidence .0657, chooses a nearby but wider/slightly higher endpoint versus baseline. Both direct attacking shots at 59.47s and goals at 59.95s; later sequences diverge and threat-shot episodes 2→5 across the game. Do not attribute three later episodes to one decision. Previous loose-ball thought exact. [Paths](LIVE_PATHS.png), [trace](LIVE_TRACE.json.gz).

## Professional learning replays
Use existing `practice.replay.attacks/defend` on exact seven previously authorised German learning matches. 64 eligible real short ground transfer clips with 21 tracked men and ball imposed, one central defensive slot (2 or 3) replaced; deterministic same seeds and start. This is position-assigned tracking, not verified professional role labels. Among 65 actual pre-transfer held-carrier queries where the observer correctly perceived that carrier, future receiver selected 51 times; 36/51 matched actual later receiver (15 different but plausible model-ranked alternatives; not calibrated prediction accuracy). 18/64 first captured thoughts activate, partly because bootstrap may perceive a loose ball. Paths changed >1cm in 3/64; mean CB-receiver distance at arrival real/base/candidate 15.32/15.25/15.33m; goal-side 84.4%/73.4%/73.4%; path deviation from real 3.100→3.060m. Modest mixed evidence; not an optimum target or a counterfactual real match outcome.

Inspected three changed paths: 8955005 initially anticipates correct alternative, later swaps to another and changes the path away from the actual receiver; 8955015 tiny path difference, initial perception loose; 8955016 anticipates a different receiver and retreats earlier, trajectory nearer the observed professional but not proof of a better decision. [Visual comparison](LEARNING_PATHS.png). Qualitatively consistent with existing FIFA front-foot CB guidance and pro anticipation research in the specification; actual professional balance of current pressure and future protection remains unresolved.

## Regressions, cost and disposition
65/65 practice regressions passed (674.266s) plus independent targeted native check; accepted GK A–D, CB B, variability, covariance, support, cover and physical rules retained. Detailed engine unchanged; no deep physics/reserved data opened. Full interleaved `practice.compare --cost --all`: same 96×25s seeds 91001–91096, no other workloads, fixed reference 4859ec6. Reference 187.05s/90min (0.662ms/thought, 2.379 thoughts/s/player), Mainn 196.71s (105.16%, .773ms, 2.142), candidate 199.53s (106.67%, .783ms, 2.145). Increment +1.51 cumulative percentage points in the same session; 3.33 points remain. [Gate](CPU.json), [regressions](REGRESSIONS.log). 

Implementation passes the bounded causal, regression and computing checks; paired ordinary and real evidence is mixed/inconclusive, with no compelling match deterioration. Recommend retaining it as a general judgement capability only after independent review, not as evidence of professional-level CB match performance. Do not merge, start another capability, or tune the weight without approval.

Reproduction: Freeze the three exact runtime trees; run the archived scripts from the appropriate checkout with `PYTHONPATH=.` and `GERMAN_LEARNING_FOLDER` pointing only at the seven learning matches. Use `matches.py base/candidate`, `controls.py`, `learning.py base/candidate`, `learning_notes.py base/candidate`, `analyze.py`, `live_trace.py base/candidate`, `cpu.py REFERENCE BASE CANDIDATE`. Compact evidence avoids duplicating raw tracking arrays. Exact criteria and scenario IDs make full outputs reproducible.
