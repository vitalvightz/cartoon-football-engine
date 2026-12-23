# Tactical intelligence: paused state (2026-12-21)

Tactical development is paused. Work moves to the physical foundation, in four stages:
anatomy, locomotion, physical resistance and validation. It resumes against the
consolidated engine. Then the provisional calculations listed below are replaced by
authoritative physical mechanics wherever possible.

Architecture (unchanged): intelligence reads physics and writes intentions; physics
determines outcomes.

## Branch state

Branch `claude/inspiring-dijkstra-awft8f`, head `be208e6`, everything pushed. It is not
merged into main.

| Commit | Content |
|---|---|
| `518a640` | Speed-dependent braking (peak 1.3·a0, `brake_taper`) |
| `2631348` | Reach search samples the closest-approach time. Bodies that have not yet reacted stay passive before their cue. Dribble touch is sized from `exit_speed`. |
| `894e97f` | Reception pressure in route safety; the shot is a softmax option (`shot_value`); `contest` returns its rival; `position_at` clamp |
| `2f13cda` | Restart test reseeded 8→2. The old seed depended on a gap in the reach search; seed 8's invariants were checked and still hold. |
| `8138993` | Per-player limits in the decision; chips land at the receiver; `on_pitch` clamps the intended target only; zero-length cut windows skipped in `swept_bodies`; reception check repeated after downgrades |
| `73b4873` | The passer's own legs count as an obstruction |
| `be208e6` | Keepers join every ball (recovery, pursuit, `plan_keeper` on all actions); a team holds shape for restarts when the ball is leaving play |

## Last benchmark (30 sequences, scratch harness)

| Run | Passes to intended | Ground passes | Carries retained | Shots (goals) | Runtime per sequence |
|---|---|---|---|---|---|
| `894e97f` | 76.5 % | 81.1 % | 65.0 % | 11 (9) | 49 s |
| `be208e6` | 87.0 % | 93.2 % | 58.1 % | 11 (8) | 61 s |

Calibration: routes the decision rated at least 0.8 safe reached the receiver 94 % of the time.

## Provisional calculations to replace after stages 1–4

These are tactical-side approximations of things physics should decide:

1. **Reach prediction:** `earliest_reach` samples the run every 60 ticks plus the
   closest-approach time. It drives `contest`, `receivable`, `lane_margin` and
   pursuit selection. It should come from the locomotion stage's real movement capability.
2. **Reception pressure:** the `room` term in `route_value` is a sigmoid of the
   closing-time margin over 0.25 s.
3. **Shot value:**
   - fixed aim offsets (0.4, 1.8 and 3.2 m) and heights;
   - keeper reach estimated as `top·(flight − cue)`;
   - blockers judged through `lane_margin`.
4. **Carry duel:** `trace_ground_duel` uses a 2-second (480-tick) deadline, then
   `shadow_recovery`. This is kept until continuous ball control (Batch 4B) lands. Carries
   were not calibrated against it.
5. **Keeper hand plans (`plan_keeper`):**
   - the dive launches at `max(reaction + 0.20 s, contact − 0.35 s)`;
   - the dive's vertical speed comes from `gk_diving`;
   - sideways speed comes only from ordinary running acceleration before take-off.
6. **Delivery height:** crosses keep `min(1.6, …)` at arrival. Chips and switches land at
   the receiver.
7. **Strike spread:** `strike_error` sets execution spread from technique, placement,
   balance, composure and pressure.

## Unresolved issues

### Goalkeeping (investigated, not fixed)

Compared with published data:
- reaction 211 ± 25 ms in the lab and about 270 ms on match video;
- dive time about 1.0 s for 3.8 m;
- sideways push-off at the body's centre of mass of about 2.7 m/s;
- about 28 % of the goal out of reach on a penalty.

- **Reaction:** realistic (0.17–0.28 s).
- **Positioning:** keepers stand 5.6–7 m off the line, whatever the shooter does. On close
  shots the ball reaches the keeper's depth before any human reaction ends (as little as
  0.07 s).
- **Anticipation:** none. No movement starts from the shooter's cues.
- **Execution:** the dive has no sideways push-off, so the reach envelope is far too small:
  - a penalty-speed shot (11 m, 21 m/s) is saved only within about 0.5–1 m of the body;
  - hard shots from 11 m (28 m/s) never produce a dive, because the fixed 0.20 s gap
    after the reaction exceeds the flight time;
  - from 25 m (0.89 s) the reach is about 2 m, which is roughly plausible.
- **Logging:** `plan_keeper` can be called twice for one strike, which made earlier
  diagnostics overwrite their own log. This affects diagnostics only.

These belong to stage 1 (arm extension), stage 2 (push-off and weight transfer) and
stage 3. No provisional fix has been added.

### Carries
- Retention fell from 65.0 % to 58.1 % over the last four commits. Each step is within
  about 1.3 standard errors. Most losses come after the 2-second deadline, in the
  `shadow_recovery` artifact (22 of 31 losses). Goalkeeper involvement was checked:
  there was one case, a legitimate ground reception in his own box.

### Runtime
- Runtime per sequence rose about 25 % (49 → 61 s) when every player, keepers included,
  became a pursuit and recovery candidate in `shadow_execution`. Not yet profiled.

### Backlog (tactical, after resumption)
- Restart value in the decision: whether to let the ball run out or keep it in.
- Sliding and goal-line clearances as reach options. These need stage 3 contact physics.
- Real throw-ins.
- Anchoring the V2 elite rating.
- Full suite and CI on `8138993` and later commits. Only targeted tests were run; the full
  suite last passed at `2f13cda` (207 tests).
