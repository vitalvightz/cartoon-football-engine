# Tactical intelligence audit — PR #8 reconciled with the physical mechanics

Branch: `claude/inspiring-dijkstra-awft8f`, built on PR #8 head `032f303`
(`fix-aerial-pass-preference`, base `batch-4c-research-audit`).

`universal-ball-physics` (`d738ce5`) diverged from the PR #8 base at `723500f`
and adds one physics change: the controlled first touch in `trace_ground_duel`.
`batch-4c-research-audit` already contains it (`controlled_start`), so there was
no newer physics to merge. The rest of that branch is benchmark artefacts and
deletions of legacy files.

## 1. What changed and why

| Problem | Status before | What it is now |
|---|---|---|
| D. Interception risk | **Confirmed.** `lane_margin` sampled 4 points with its own model of acceleration and reach. The aerial path had a second copy of it. Neither used body zones, jumps or the movement integrator. | `physics_clock.earliest_reach`, taken out of `plan_pursuit` (behaviour unchanged), is the one reach search. `passing.contest` races the intended player's earliest legal touch against every opponent's earliest touch on the forecast `BallPath`. The margin is in seconds. |
| E. Aerial reception | **Confirmed.** Feasibility was a 0.5–2.6 m height band. Receiving clearance was the *minimum clearance over the whole flight*. | A delivery is feasible only if the receiver's executable movement, including a jump, reaches the path with a foot, thigh, chest or head. The path includes the first bounce. Danger in flight (`margin`) and pressure at the reception (`closing`: where opponents' own pursuit intents leave them at the touch) are separate values. |
| C. Two decision systems | **Confirmed.** `select_receiver` ranked routes, collapsed the deliveries to one per receiver, and `ground_intention` then compared that one pass against 3 carry routes using a different value. | One softmax runs over every pass route (receiver × ground/chip/switch) and every carry route. `select_receiver` keeps its legacy-only role. |
| B. Inconsistent action comparison | **Confirmed.** A carry was valued with a sigmoid of `room-1` m at a 0.5 s step position. A pass was valued with flight clearance at the destination. | A carry is raced with the same `contest`. The ball travels with the carrier along their own predicted arrival, and opponents use the same reach search. Every route is valued at its actual contact point and time. |
| H. Three forward routes | **Confirmed.** | 8 directions relative to facing, including backward and lateral escape. Each costs one `player_arrival_time` plus a short reach search. |
| A. Dribble classification | **Confirmed** (`space<reach`). | A take-on is the *intent* to run the ball across the nearest opponent's body (route corridor < 1 m). The outcome comes from physics: `beaten` / `not_beaten` / possession lost. |
| F. Positional value | **Confirmed** (a hand-made proxy). | Karun Singh's open 12×8 xT grid, bilinearly interpolated. It is a static prior: whether a location is reachable is decided by the live contest. |
| G. Turnover danger | **Confirmed** (counted teammates behind the point). | Opponent xT at the loss point × a logistic of (opponents goal-side − own players goal-side). This is still provisional: it ignores momentum and recovery speed. |
| Sustained pressure | **Confirmed cause.** In mixed mode no defender pressed: `assess_physical_possession` (the pressing selection) runs only in pass-only mode, and during carries every non-dueling defender was sent to shape. | The pressing selection is extracted as `press_targets` and reused during carries. The `press` team instruction now acts in mixed mode. |

The value of a route has the expected-possession-value form (Fernández et al.):

```
V = safety·(xT(point) + room·max(0, Δ xT onward)) − (1−safety)·risk·xT_opp(point)·exposure − xT(origin)
safety = P(win race | perceived margin) · control
```

* `win`: a logistic of the perceived time margin. Its scale is 0.25 s, the 60-tick
  cue resolution of the pursuit search: margins finer than that are not resolved.
* `control`: the ball's speed relative to the receiving body, in running-speed
  units, against the receiver's first touch and technique, and doubled when a jump
  is needed. For a carry it uses the carrier's dribbling. Provisional.
* `room`: a logistic of (time for the closing opponent to arrive − the receiver's
  reaction cue).
* Choice: softmax with temperature `0.5·(1.5 − decision)·std(values)`. Because it
  scales with the candidates' own spread, it behaves the same in every pitch zone.

### Attribute roles (no double counting)

| Attribute | Mechanism |
|---|---|
| vision (× composure under pressure) | How much of the danger on a contested route is recognised (perceived margin only). |
| decision | Choice sharpness (softmax temperature). It also keeps its existing reaction-cue role. |
| passing / long_passing / technique | The passer's anticipated execution error, converted into time gained by opponents. Physical launch error is unchanged. |
| first_touch / technique (receiver) | Perceived control demand. Physical reception is unchanged. |
| dribbling | Carry touch length and carry control. |
| shot_power | The maximum strike speed: it decides whether a delivery exists at all. |
| jumping_reach | The jump speed used in the reach search (shared with pursuit). |
| directness (team) | Risk weight on turnover cost. |
| press (team) | The number of pressers during carries (newly active in mixed mode). |

Removed from decisions: the `awareness` average of decision, vision and
anticipation, and the Steiner proximity and space rank terms. They duplicated what
the physical contest now measures directly.

## 2. Deleted or replaced provisional code

* The `physical_aerial_options` margin sampler and its height band are deleted.
* PR #8's `arrivals`/`aerial_targets` plumbing, `route_probability`,
  `route_geometry`, `choose_route`, `action_value` and `ground_value` are deleted.
* `duels.ground_intention` is replaced by `duels.carry_routes`.
* The `tactical_value` hook in `select_receiver` is reverted.
* `lane_margin` and `physical_pass_options` remain only for the pass-only
  validation mode (`physical_mixed_actions=False`), unchanged from the base.

## 3. Measurement findings

* The local re-run of PR #8 reproduces CI exactly: 479 actions, with
  92/70/291/26 passes, carries, dribbles and shots.
* **"Pass accuracy" mixed failure causes.** Of the 28 PR #8 chips, 9 were
  *miscontrolled* (the receiver touched the ball and lost it), 5 intercepted and
  3 out of play. The chip problem was mostly a reception problem. A height band
  cannot detect that.
* **"Completed" ≠ intended reception.** The CI `completed` flag counts any
  teammate. The new outcome taxonomy separates `intended`, `teammate`,
  `miscontrolled`, `intercepted`, `opponent` (no touch recorded), `out_of_play`
  and `loose`.
* **The high-press setup was not sustained.** Mean nearest-defender distance by
  action index was 3.0 / 1.7 / 1.6 / 4.0 m in high press and 8.8 / 2.4 / 2.8 / 2.1 m
  in midfield possession. After the first action both scenarios converge, because
  nobody pressed in mixed mode (see the table above).
* **Physical limits are not individual.** `shadow_limits` (8 m/s, 4 m/s²) apply to
  every player in passes, carries and all decision predictions. Pace, acceleration
  and agility only affect `assess_physical_possession` (pass-only mode). This is the
  largest remaining gap in attribute expression. It is not changed here because it
  alters physical outcomes everywhere and needs its own controlled study.
* 21 of 26 shots ended out of play. Shot selection is still the
  `distance < finish/6` rule. It is out of scope here and flagged.

## 4. Controlled comparison

All runs use the same 5 scenarios × 12 seeds × 8-action budget and the same
fixtures and seeds (`bench/run.py`). A = PR #8, B = this branch, C = B without
`press_targets` during carries (it isolates the pressing change).

RESULTS_PLACEHOLDER

## 5. Remaining work (not done here, by priority)

1. Give individual physical limits (pace, acceleration, agility) to the shared
   integrator, so decision predictions and outcomes both see them.
2. Turnover danger: replace the goal-side count with the existing reach search
   applied to the loss point (the counter-attack race). Limit it to the 2–3
   nearest bodies to keep the cost bounded.
3. Calibrate the `control` demand against the measured first-touch envelopes
   (`first_touch_assessment` already records them).
4. Shot selection should enter the same route valuation (xG in place of xT at the
   goal).
5. The legacy `benchmark_batch4b.py` patches the removed `ground_intention`. It is
   a historical artefact and is not run in CI.
