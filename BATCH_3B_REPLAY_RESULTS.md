# Batch 3B replay results (partial diagnostic)

Source audit: `BATCH_3B_FAILURE_AUDIT.md`, based on the Batch 3A baseline at `ee015e9e9072f62ade158c380eace4045bf32959`. Replayed each affected scenario/seed with the same seed, formation, possession phase, and four-pass cap. Captured actual first contact, contact chain, terminal control, physical endpoint and launch velocity from the engine's returned pass events.

## Eight failed passes

| Scenario / seed / pass ordinal | Predicted lane margin | First contact | Later contact / terminal | Classification |
|---|---:|---|---|---|
| Deep / 1 / 3 | +5.784 m | Peppa Pig/Emily Elephant, foot, 2.728 s | Same player controlled | Opponent interception |
| Deep / 2 / 4 | +4.666 m | Peppa Pig/Suzy Sheep, foot, 2.953 s | Same player controlled | Opponent interception |
| Midfield / 0 / 1 | +0.371 m | Peppa Pig/Mummy Pig, foot, 1.676 s | Same player controlled | Opponent interception |
| Midfield / 2 / 2 | +5.722 m | Peppa Pig/Pedro Pony, foot, 2.453 s | Same player controlled | Opponent interception |
| Attack / 0 / 2 | +0.500 m | Peppa Pig/Peppa, foot, 0.612 s | Horrid Henry/Aerobic Al controlled at 3.033 s | Opponent touch before teammate control; completion rule rejects it |
| Attack / 0 / 3 | +4.719 m | Touchline at 5.659 s; no player contact | No holder; y=68.11 m | Out of bounds |
| Attack / 1 / 2 | +6.509 m | Peppa Pig/Pedro Pony, foot, 2.199 s | Same player controlled | Opponent interception |
| Attack / 2 / 1 | +0.177 m | Peppa Pig/Danny Dog, foot, 3.487 s | Same player controlled | Opponent interception |

The six direct opponent controls are genuine interceptions in the simulated contact model. The seventh failed pass has an opponent touch followed by an attacking teammate's recovery; the pass completion rule deliberately disallows completion after any opponent touch. The final failure reaches the touchline without a player contact. Thus positive lane margins are not false completion labels: the lane forecast is a coarse nominal forecast and does not guarantee the later player trajectory, touch chain, or boundary outcome.

## Root-cause status

Replay evidence supports model limitations in the lane forecast (four flight samples and nominal pursuit assumptions) as a reason it can pass a candidate that is intercepted. It does not establish a defect in launch calibration, receiving control, or defender motion. The touchline failure is not a reception error. No production change is justified by these eight cases, and no completion or pressure threshold was changed.

## Not completed in this diagnostic commit

The requested isolated counterfactual comparison of alternative forward candidates has not yet been run. This replay also did not expand the seed sample or establish a holdout result. The replayed events above are mechanism evidence for the eight original failures only; they do not validate a fix or support new aggregate completion claims. Keep production behavior unchanged until candidate counterfactuals and expanded train/holdout runs are recorded.

## Validation

No production source or tests changed in this commit. Batch 3A's full unit suite (192 passed) and 30-match legacy regression (87.02%) remain the latest code validation. They were not rerun because this commit contains only this report.
