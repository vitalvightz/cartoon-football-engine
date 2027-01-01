# Coach-first coordinated defensive depth — current experiment

Base Mainn 41ba003 (PR #163) has the exact accepted #159 runtime. User authorised continuing #162 after rejecting its depth-only patch. Keep #161/#163 coaching and shared-system validation, protected data lock, paused body work. **Candidate frozen after coaching; not accepted or merged.**

## What the player is learning
The exact recording cost decomposition shows the static central shape vacancy is weighted 4.11 of ten nominal shares at x6.1m, y34.3. In the original same-state thought, shallow target x14.06 was tactically better and cheaper to run to than x1.27, but its price was 2.573 vs .705 goals per 100, almost all shared nominal/personal vacancy; actual opponent marking contribution zero. [Exact components](SAME_STATE_COSTS.json). Shape matters, but only as a responsibility the player can restore in time; do not infer that a teammate has already taken it over or force a straight line.

Rejected five broader or unbounded hypotheses: [teammate delay credit](REJECTED_REGROUP.md), [uniform nominal weight](REJECTED_EQUAL.md), [route-access with repeat teammate credit](REJECTED_ACCESS_WITH_COVER.md), [access without cover credit](REJECTED_ACCESS_ONLY.md), [unbounded own-arrival](REJECTED_ARRIVAL_UNBOUNDED.md). The last exposed a negative-price reward from an otherwise plausible correction. Preserve existing negative rewards for genuine shared coverage; an ability to return can only relieve a positive cost, never create or increase a negative price.

**Frozen candidate:** only deepest manager-defined outfield group, during perceived opponent control, can evaluate whether the observer can recover his own nominal formation duty before an existing credible attack route can exploit it. Existing Moment's ball endpoints and arrival, current/future holder weighting, Why/Way candidate positions and directions, soon, out_by and likely. No extra option, new time or distance parameter, shape reference shift, teammate handover assignment, changed marking/shot/interception risk or physics. Other nominal slots remain unchanged. Price relaxation is bounded by its positive value. The long-term question is general formation valuation; do not extend to other positions without separate evidence.

## Coaching gate
Seven live versions (base + six candidates) × 280 six-second starts; three versions × 256 unseen matched six-second starts; 2,728 total live starts. 48 single/unit tracked user or existing adverse passages per base/unbounded/final (144 executions). Reconstructed captures reset memory; exact original diagnostic separately retains history. Selected replays inspected; no protected data.

| Lesson, combined 64 matched starts/family | Initial chosen target/pace unchanged | no outfielder goal-side samples base→final | opponent shots | goals |
|---|---:|---:|---:|---:|
| Teammate covers carrier | 35 | 31→41 | 46→43 | 5→3 |
| Covered runner | 37 | 56→47 | 47→50 | 5→6 |
| Free runner | 63 | 40→43 | 46→49 | 4→5 |
| Unsupported carrier | 63 | 83→91 | 50→50 | 4→5 |
| Legitimate retreat | 64 | 8→13 | 25→28 | 1→0 |
| Last-man | 64 | 6→6 | 66→65 | 25→25 |
| Keeper displaced | 63 | 72→65 | 56→54 | 8→12 |
| Ball moving away | 53 | 0→2 | 7→6 | 0→1 |

These are scenario exposure tags, not independent match outcomes or imposed targets. Many later sequences diverge despite identical first choices; keep adverse cases visible. Free runner k41 in the unbounded version selected tactical gain −.107 vs −.042 because of negative price relief, which the bounded version avoids; unseen free-runner goals 2→7 unbounded, 2→3 bounded. Last-man and full retreat first decisions all 64 preserved. In adverse covered34/unsupported37/38 later attacker trajectories stay unprotected longer despite same initial decisions; no claim all decisions superior. Keeper-displaced aggregate goals remain a concern despite fewer exposure and shots; validate in actual ordinary matches. [All compact per-start outcomes](COACHING_METRICS.json.gz), scripts and exact starts (generated learning and test paths reproduce).

**Identical actual original recording:** 16.091667s, same perception, risk, future holder weight, raw gains and effort. Original selected x1.274m, price .705; frozen bounded correction selects existing x14.773m, gain −2.313, price .138, effort .198. At 18.1s actual CB depths 11.76/6.27/15.53→11.49/14.77/14.97 in the diagnostic-only same-state fork. [Video](wonder-girl-same-state.mp4). No production gates specific to this frame. In six-second tracked original clip (same 21, real recorded ball), mean 4s coached CB depth 9.93→17.33m; full unit 9.31→16.41m. It stays between carrier and goal rather than retreating to keeper. [Unit path](arrival-bounded-shadow.png). Last-man visual retained. Long clip 4s full unit x22.41→24.63; not automatically better. The earlier adverse clips #8970171, #8970070, #8970108 have small/conditional changes; no forced uniform line.

**Fresh professional learning:** exactly seven allowed German matches, 90 four-second matched situations (20 runner, six ball-away, 64 near-goal), one player vs tracked 21 and whole defending unit vs tracked opposition/ball. 56/90 single paths change >1cm. Runner actual retreat −12.728m, base single −9.580→−10.094; whole −10.802→−10.121; average unit deepest gap 2.832→2.364, gap>3m 6/20→8/20. Near goal real selected retreat −5.011, base single −4.152→−4.435, whole −4.222→−4.471, mean unit deepest gap 1.747→1.710, >3m 12/64→15/64. Ball-away mixed: whole measured +5.703→+4.394 vs real +5.658; small sample. These replays diagnose genuine decision movement, not counterfactual defensive outcomes. Original under-retreat sometimes improves; not proof of professional performance.

**Gate decision:** the actual lesson transfers in identity-controlled and unit exercises, last-man decisions preserved, and native test verifies only positive role price relief with original actual marking and keeper prices. The held-out cases remain mixed, so proceed to *validation*, not acceptance, using fresh 320 paired ordinary matches seeds 8990001–8990320, full practice suite and fixed cumulative compute gate. Do not tune the frozen implementation to match stats. Revert if meaningful regression appears. No reserved data, physics or new position development.
