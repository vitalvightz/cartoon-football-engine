# Batch 4B: architectural audit of continuous ball control

Scope: the whole carrying cycle in `trace_ground_duel` (physics_clock.py) as of
commit 5b8db9d plus the tackle-test change. Evidence comes from:
- the code;
- the 26-scenario continuity suite (`tools/batch4b/cont.py`);
- tick traces (`tools/batch4b/trace1.py`);
- six failed patches (v1–v6, summarised in section 4);
- the 30-match runner.

Labels used throughout:
- **[C]** confirmed by code reading or measurement.
- **[H]** hypothesis, not yet tested.

## 1. The cycle as it exists

Each physics tick (240 Hz) the carrier loop runs these steps:

1. **Tactical intention.** The caller passes one fixed `target` for the whole
   trace. There is no notion of what happens after it: stop, keep running,
   pass, or shield. [C]
2. **Movement.**
   - The run is `follow_ball`: a body station that keeps a foot half a leg
     reach behind the ball's forecast position 0.2 s ahead, passed through
     at the ball's forecast velocity. [C]
   - The movement model (accel, brake, top, turn rate) is honoured. [C]
   - Orientation always faces the ball or the aim. There is no notion of an
     open or closed body shape for the next action. [C]
3. **Ball prediction.**
   - `forecast_ball` (swept) and the new closed-form `ground_rest` both come
     from one ground model. [C]
   - Contacts other than the planned touch are not predicted. [C]
4. **Touch planning.** `plan_carry_touch` evaluates a single next touch:
   - The contact is at the start of a 3-segment push, at most 0.2 s ahead. [C]
   - The wanted ball velocity comes from `carry_velocity`: toward the ball
     goal, at the body's predicted speed 0.2 s ahead, capped so that the free
     roll ends at the goal, and raised to a body braking floor. [C]
   - The foot must be on the far side of the change; otherwise a placement is
     returned. [C]
5. **Commitment.**
   - A planned stroke is not replanned until its `end_at`, except when a
     contact happens first. [C]
   - The run during the stroke is the run at planning time. [C]
6. **Physics.**
   - Swept contacts go into the joint PGS solver, and exclusion/release rules
     apply. [C]
   - Prescribed limbs are kinematic: they move whatever the contact. [C]
7. **Possession.** `Possession` is granted by deliberate contact plus reach,
   and lost when the ball leaves reach. [C]

## 2. Root causes (not symptoms)

### R1. Planning horizon is one touch, but control is a multi-touch plan. [C]

- The planner answers "what single touch now?". It never asks:
  - "where must the ball be when my next stride lands?";
  - "can I still stop it at the end?".
- Consequences, every one of them observed:
  - Touch pace ratchets with body speed: 0.9 → 1.2 → 1.6 → 2.5 m/s in
    carry_4m.
  - The final touch has to be a free decelerating roll. Without a brake,
    ball speed must stay at or below `launch(remaining distance)`. That makes
    the carry slow, and it is the only cause of the remaining test-1 failure:
    1.14 m short of the 1 m arrival radius at 2 s.
  - Raising pace to the run's intended peak loses the ball on the first touch
    (0/20 gates, measured), because no later touch is planned to recover it.
- A footballer plans the touch sequence against the stride sequence:
  push–run–push, and a final cushioning or sole touch planned two strides
  ahead. Our architecture has no representation of "the next touch after
  this one".

### R2. No braking contact is executable. [C]

- Three braking mechanisms exist, and all three are disabled or unsafe:

  | Brake | Status |
  |---|---|
  | Far-side inside-foot placement | Now suppressed whenever the run would meet the ball (`runs_into`). In practice that is almost always when the ball is ahead. |
  | Sole | Penetrates a ball supported by the pitch: 40–167 mm measured. |
  | Cushioning | Parked. |

- **Turns at speed** (turn_90 at 1–2 m/s, both turn_180) and **stop_4m** all
  need a brake or redirection from in front. Every one of those suite
  failures falls into this class.
- **So the sole is a fundamental blocker, but not the only one.** Without R1,
  a working brake would still be used reactively, as a correction, rather
  than planned as the final touch.

### R3. Prescribed limb kinematics ignore contact constraints. [C]

- Limb sweeps (`LimbSweep`) are kinematic paths relative to the body.
- The solver resolves velocities only. A limb that keeps descending into a
  ball resting on the pitch keeps creating overlap every tick. The joint
  solver can only push the ball, and the pitch forbids that.
- Positional penetration is therefore unbounded for any sustained contact:
  - the sole (57 mm);
  - a foot pressing a resting ball (20–30 mm before the half-reach trailing);
  - the two-player pinch (20–35 mm).
- **This is the mechanical root of B.** What's needed is a limb whose
  prescribed path is clipped by contact: the limb stops at the contact
  surface once the ball can't move away. The velocity solver alone cannot do
  this.

### R4. Intention and physics share one clock, with no lookahead of consequences. [C]

- The run, the touch and the exclusion each predict the future separately:
  - the run uses `forecast_ball` at 0.2 s;
  - the touch uses its own forecast and `advance` calls;
  - `runs_into` uses a third forecast.
- They agree only by construction (same models), not by sharing one predicted
  future. This duplication caused a whole class of bugs:
  - the follow run and the stroke disagreeing (v2/v3);
  - pending-intent promotion (fixed).

### R5. Tactical layer too thin for realistic carrying. [C]

- A single point target with an implicit stop means:
  - gates (reach and keep going) and stops use the same intention;
  - nothing distinguishes "carry into space at pace" from "settle the ball".
- This makes the 2-second gates partly test a stopping intention.
- Defensive pressure does not change touch length or body shielding: the
  defender only enters as a contact. [C]

## 3. Duplications and conflicts

| Item | Where | Status |
|---|---|---|
| Leg ground reach `sqrt(r^2-(r-R)^2)` | `carry_velocity`, `rolls_to`, `follow_ball` | Duplicated; one helper should own it. [C] |
| Roll-to-rest | `ground_rest` (new), `ground_launch_speed` inverse | `ground_launch_speed` assumes a non-spinning, sliding ball; it is wrong for a rolling ball. [C] |
| Run during a stroke | `follow_ball` at planning versus the loop's per-tick run | Conflict caused 120–167 mm overlap with the sole. [C] |
| Possession by reach | Possession tracker versus the touch planner's own reach | Independent definitions. [H: may disagree at about 0.45 m] |
| `SOLE_STROKES`, the disabled run-response branch | physics_clock | Dead code at present; delete or re-enable in B. [C] |

## 4. What the failed patches taught us

| Patch | Idea | Result | Lesson |
|---|---|---|---|
| v1 track-ball | The run follows the ball | 5/20 gates, 15 timeouts | The sole's cost and feasibility dominate. |
| v2 brake floor and run-response | The body must be able to stop behind the ball | 2/20 gates, 138 mm overlap | Changing the run mid-stroke breaks prescribed limbs (R3, R4). |
| v3 no sole | Isolate the sole | 11/20 gates, 31 mm overlap | The sole caused most overlap and timeouts (R3). |
| Settle to rest | Let the ball's roll be the brake | stops 0→4/6 | The decision is correct; the run caught a slowing ball (R1). |
| Trail one touch ahead | Foot 15 mm behind the ball | 13/20 gates, but by sustained push at 6–8 m/s | The run alone must not touch the ball. |
| v6 sole on overshoot | Re-enable the sole as the brake | Worse; 57 mm | Confirms R3 plus a wrong ball goal. |

## 5. Do the tests represent football?

- Stop scenarios (stop at the target with the ball at the feet) are
  realistic. [C]
- 2-second gates: carry_8m from standing in 2 s requires about 4 m/s average.
  - That is realistic for skill 90, but not for every player.
  - The gate should be read per ability and per start speed, not as
    universal (agreed with the user).
- The single-gap tackle sample was geometry-specific. It is now checked over
  the gap range already used by the range test. The tackle at 51 m is still
  asserted.
- **Missing tests:**
  - touch-length variation under pressure;
  - shielding;
  - pass and shot as the next action;
  - carries at an angle to the run.

## 6. Football research (from general literature; not re-verified in this session) [H]

- Elite dribblers touch roughly every 2–4 strides at sprint. They use shorter
  touches and more contacts when pressed or near a stop.
- Stopping and turning at speed are done with the sole or the outside/inside
  foot *in front of* the ball, planned one stride early, together with body
  deceleration that begins before the touch.

These support R1 and R2: the final brake is a planned touch, not a
correction. Before quoting specific figures, they should be checked against
sources such as Carling et al. on match demands and the dribbling-kinematics
literature.

## 7. Why the carrier is not authoritative in the 30-match benchmark [C]

- `engine.match(..., shadow_movement=False, shadow_contacts=False)` are the
  defaults.
- `benchmark_legacy_30_batch4b.py` calls `engine.match` without the flags. So
  `trace_ground_duel` never runs, and the result hash is unchanged by design.
- **How to validate match impact:**
  1. Run the same 30 matches with `shadow_movement=True, shadow_contacts=True`.
     The engine's diagnostic outputs from the shadow duels (`contact_shadow`
     on tackle events) then report how often the physical duel agrees with
     the legacy outcome:
     - possession retained;
     - tackle won;
     - foul.
  2. Make the physical duel authoritative only behind a flag, and compare
     distributions:
     - possession changes;
     - fouls;
     - goals;
     - pass completion against the legacy baseline and real-data ranges.
     Do this only once the continuity suite is green.

## 8. Prioritised plan

1. **B1, contact-clipped limb paths (R3).**
   - In the swept-limb evaluation, once a limb zone is in contact with a ball
     that the joint solve cannot move away (ball supported by the pitch, or
     by another body), the limb's further path along the contact normal is
     clipped.
   - Reuse the existing contact normal and solver result. Add no new solver.
   - Validate with the standing sole tests, a moving sole brake, and the
     pinch probe.
   - This fixes the sole penetration and the two-player pinch.
2. **B2, a planned final touch (R1 + R2).**
   - Extend `carry_velocity` and `plan_carry_touch` to look one touch ahead.
   - When the remaining distance is less than the carrier's stopping distance
     plus one touch interval, plan the brake (sole or front foot) as the
     *next* touch, and start body deceleration now.
   - Before that point, touch at the body-followable pace without the
     stop-at-goal cap.
   - This fixes test 1, carry pace, stop_4m and turns, and remains a small
     change to existing functions.
3. **Consolidate shared predictions (R4).**
   - One per-tick prediction (ball forecast plus carrier run) used by the
     run, the touch and `runs_into`.
   - One reach helper.
   - Delete `SOLE_STROKES` indirection and the disabled branch.
4. **Intention vocabulary (R5).**
   - The target carries an end state: `stop` or `pass-through` at a speed.
   - Gates use pass-through, stops use stop.
   - This is a minimal addition to the existing `arrive` parameter.
5. **Pressure-aware touch length.** Use defender time-to-ball to shorten
   touches. Do this after 1–4.
6. **Match-level validation.** Shadow-mode 30-match run, then a flagged
   authoritative run, as in section 7.

An architectural rewrite is not indicated. Every root cause maps to an
existing function that is missing either one look-ahead step (R1, R2) or one
constraint (R3).
