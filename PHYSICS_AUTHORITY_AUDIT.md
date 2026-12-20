# 1.18b.7e — authority migration audit

Baseline: 7a47afbee47e7bae2c81e60dbe8aff5a7a2e3bf9. Scope: engine.py match state writers and physical execution entry points. Legacy mode remains default until both player and ball authority can switch together.

| Writer / entry point | Classification | Migration |
|---|---|---|
| Initial BallState (25) | Initialization | Retain |
| reset_ball_state / locate / ball_path (45–59) | Mixed restart and legacy teleport | Restrict resets to initialization/restarts; replace open-play displacements with physical actions |
| record_pass (172), aerial reception (703), runner reception (926) | Reception teleport | Resolve actual contact and control |
| read_pass, goal_line_deflection, intercept, clear_danger (315–339) | Preselected defensive contact | Resolve chronological contact before awarding outcome |
| Restart placement (502–506) | Legitimate restart | Retain under restart gate |
| movement_positions (529,535,549,809,819,901,974,981) | Legacy tactical/positional writes | Keep as intent inputs only, not physical coordinates |
| physical_players (273,292,546) | Physics advancement, intent update, initialization | Retain; ensure synchronized advancement and legal reset |
| Short pass launch and trace (686–687) | Physical flight, legacy origin/receiver | Connect shared clock and actual player contacts |
| Clearance and cross traces (360,1015,1024) | Physical flight, legacy outcomes | Same shared execution path |
| Shot block/contact (1002,1144) | Legacy contact placement | Actual chronological contact |
| shot_shadow (1131) | Independent physical prediction | Connect actual execution |
| Keeper catch/parry and woodwork (1178–1204) | Legacy contact placement/rebound | Physical contact response; provisional classification until later specialist models |

Line references refer to baseline, not future edits. This is an engine entry-point audit, not a proof that every downstream writer is covered.

## Acceptance

- One opt-in authority switch for both ball and player state, not independent half-switches.
- Tactics supply intent; physics supplies actual position, contact and boundary; match rules classify outcomes.
- Retain legitimate restart/substitution placement. No open-play teleportation.
- Preserve the legacy benchmark for comparison, not as a target for tuning physics.
- Integrate and test short passes, then other actions; do not enable partial authority in ordinary matches.
- Remove superseded outcome rolls only after their replacements are operational.
- Record unresolved contact/control limitations explicitly.

## 7e.3e — controlled reception milestone

- Timed foot sweeps execute on the shared clock; player intent cannot itself award possession.
- Deliberate contact uses a provisional rating-to-cushioning coefficient. Swing speed is bounded by the existing movement capability and approach speed; neither mapping is calibrated against first-touch data.
- Control is established only for a settled ground ball at the actual receiving foot, with the player stationary and no competing foot overlap. Moving and aerial control are not yet modelled.
- A settled loose ball can produce delayed pursuit, a subsequent physical touch and a control outcome. Shadow mode nominates the nearest player per team; the physical trace, not that nomination, determines the first touch.
- The live match remains on legacy authority. Shadow passes are still gated by legacy preselection; mass-bound disagreement and trace horizons remain unresolved rather than assigning a winner.
