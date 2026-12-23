# Batch 4B validation — physical carry and action continuity

**Validated source:** fetched `origin/universal-ball-physics` at `723500f6d23f8364de226b59c8c4f983602ea081` (Batch 4B). Work was performed in a separate `batch-4b-validation` worktree; the Batch 4C branch was not checked out or changed.

## Result

The mixed-action handovers were deterministic and the shared frame/clock tests passed. A confirmed physical continuity defect was fixed in `physics_clock.trace_ground_duel`: when an incoming frame already had a carrier, a foot contact by that same holder could be labeled passive and clear ownership before the next intentional touch. While a controlled start is active, the holder’s passive foot contact is now passed through the existing `ground_receive` response. The existing moving-reach check still decides whether possession continues; this does not grant control by probability or position reset.

The change is intentionally narrow. Broad uncongested carry performance is still unresolved: in the constructed two-second matrix, the corrected branch retains the ball at the trace endpoint in 9/36 uncontested trials. These diagnostic endpoints do not include the later loose-ball recovery that `engine.execute_ground` performs in the bounded mixed-action path, and there is no matched real-world carrying dataset here. Batch 4B is therefore **not sufficiently validated to promote continuous physical carrying as match authority or to close Batch 4B’s carry gate**. Batch 4C’s research and code-mapping work may proceed on its separate branch, but should keep this carry limitation visible and must not depend on the synthetic rates as targets.

## Reproduction and tests

Run from the repository root:

```powershell
python -m unittest -v test_ball_state
python benchmark_batch4b.py --speed-trials
python benchmark_batch4b.py --sequence-trials
python benchmark_batch4b_validation.py --out benchmark_batch4b_carry_after_full.json
python benchmark_legacy_30_batch4b.py
python -m py_compile physics_clock.py engine.py benchmark_batch4b.py benchmark_batch4b_validation.py benchmark_legacy_30_batch4b.py test_ball_state.py
```

- Full suite after the fix: **197 tests passed**, 111.583 s. This includes `test_controlled_running_carrier_keeps_foot_contact_as_control`, multi-action frame/clock/roster continuity, restart continuation and same-seed replay.
- The mixed-action replay test ran the same `physical_scenario='midfield_possession'`, seed 0, twice and matched all actions and the final `PhysicalFrame`. It also checked frame-to-frame ball/player state, clock continuity, roster and displacement bounds.
- Post-fix bounded sequence probes (`benchmark_batch4b.py --sequence-trials`) include two kickoff runs and one deep-build-up run. The kickoff runs continue from pass to carry and then pass; the deep-build-up run contains carry, dribble, pass and shot actions, including a physical possession change. Raw events and clocks are in `benchmark_batch4b_sequence_trials.jsonl`.
- `git diff --check` passed before commit. Python compilation passed.

## Carry and dribble scenarios

`benchmark_batch4b.py --speed-trials` reproduces the six earlier controlled traces. They use initial carrier speeds 0, 3 and 6 m/s and defender gaps 1 and 8 m. Each trace has a 480-tick (2 s) bound, begins with carrier control, and uses a standing/contain defender technique according to the benchmark. “Loose” means no current controller at the trace endpoint, not a final match turnover.

| Start speed | Defender gap | Endpoint before fix | Defender tackle contacts | Carrier dribble touches | Controlled time | Interpretation |
| ---: | ---: | --- | ---: | ---: | ---: | --- |
| 0 m/s | 1 m | Defender | 2 | 4 | 0.550 s | Actual tackle contact and defender control: effective defending in this case. |
| 0 m/s | 8 m | Loose | 0 | 3 | 0.604 s | No tackle; ball-control/trace endpoint. |
| 3 m/s | 1 m | Loose | 0 | 5 | 0.237 s | Passive contacts only; no completed physical tackle. |
| 3 m/s | 8 m | Loose | 0 | 1 | 0.237 s | No tackle; ball-control/trace endpoint. |
| 6 m/s | 1 m | Loose | 0 | 0 | 0.075 s | Passive contacts only; no completed physical tackle. |
| 6 m/s | 8 m | Loose | 0 | 1 | 0.342 s | No tackle; ball-control/trace endpoint. |

Thus only one of the five loose endpoints involved successful defender control. Four had no tackle contact, and all three 8 m cases had no tackle contact. The original result was not evidence that defenders won five duels. In the reproduced traces, the current holder’s foot contacted the ball around 0.056–0.066 s; before the fix those contacts were recorded with `action=None` and immediately cleared the existing owner. At a stationary, 1 m case, for example, the passive response changed ball velocity from `(0, 0, 0)` to about `(0.47, 0, 0.071)` m/s before an intentional touch. The fix classifies this already-controlled holder-foot contact through the existing ground-reception response and then tests sustained reach.

`benchmark_batch4b_validation.py` adds a paired, deterministic matrix with 36 scenarios per pressure condition: 3 starting speeds (0/3/6 m/s) × 3 route angles (0/90/180°) × 2 synthetic attribute profiles (55 and 90) × 2 target lengths (4 m carry, 8 m dribble). The defender begins 30 m away in the uncontested condition, or 2 m away with standing-tackle intent in the contested condition. The raw paired results are in `benchmark_batch4b_carry_after_full.json`. A `legacy_passive_holder` branch in the script restores the previous contact classification for the same starting states; the comparison is diagnostic only.

| Two-second trace endpoint | Previous passive classification | Fixed holder-foot classification |
| --- | ---: | ---: |
| Uncontested: carrier controls | 2/36 | 9/36 |
| Uncontested: loose | 34/36 | 27/36 |
| Contested: defender controls | 5/36 | 12/36 |
| Contested: loose | 31/36 | 24/36 |
| Trials with at least one actual tackle contact, contested | 26/36 | 30/36 |
| Mean carrier-controlled time, uncontested | 0.167 s | 0.652 s |
| Mean carrier-controlled time, contested | 0.107 s | 0.387 s |

The more persistent initial control gives defenders more time to make an actual tackle, which accounts for the rise in defender-control endpoints in the contested runs. The remaining loose endpoints mostly reflect the bounded trace ending without a controller; they do not justify raising completion or tackle success by tuning. They need longer recovery-window validation and representative carrying evidence before any authority change.

## Legacy regression

The canonical run used the first 30 league fixtures, with `random.Random(seed)` for seeds 0–29:

- **30 matches, 25,628 passes, 21,767 completed, 84.93%**; runtime 98.171 s.
- Canonical result SHA-256: `891063d4fa757a7dfaa191da695b2939b43ce2f4402443b1f833d6008abc8776`.
- The same harness on the pre-Batch-4B base commit `4133fd2` produced the same pass counts, completion and canonical hash. The opt-in physical fix therefore did not alter these legacy matches.
- Earlier project notes report 21,264/24,435 (87.02%). That figure is not reproduced by this documented fixture/seed protocol. Since the pre-Batch-4B base and latest branch match exactly under the same protocol, this is a historical benchmark-definition/sample mismatch, not a Batch 4B regression. The old number should not be presented as the result of this 30-match run without the original harness.

Raw per-match summaries and hash are in `benchmark_legacy_30_batch4b.json`; the pre-Batch-4B baseline summary is in `benchmark_legacy_30_pre_batch4b.json`.

## Limitations

- The isolated matrix is deliberately constructed and has synthetic attribute profiles; its small samples are diagnostics, not real-world completion or duel benchmarks.
- The 2 s trace endpoint is not the final result of the bounded mixed-action path, which can continue into loose-ball recovery. Validate that recovery separately across varied starts and seeds before treating loose endpoints as turnovers.
- Normal 90-minute matches still use legacy-authoritative action and duel outcomes. The mixed physical path remains bounded/opt-in.
- The previously published 87.02% regression reference is not comparable until its original fixture/seed harness is recovered.
- No production changes were made to shooting, passing selection or tactical action choice.
