# Tactical intelligence audit — PR #8 reconciled with the physical mechanics

Branch: `claude/inspiring-dijkstra-awft8f`, built on PR #8 head `032f303`
(`fix-aerial-pass-preference`, base `batch-4c-research-audit`). PR #8 is **not**
merged; this branch replaces its decision layer and keeps its physics.

`universal-ball-physics` (`d738ce5`) diverged from the PR #8 base at `723500f`
and adds one physics change: the controlled first touch in `trace_ground_duel`.
`batch-4c-research-audit` already contains it (`controlled_start`), so there was
no newer physics to merge. The rest of that branch is benchmark artefacts and
deletions of legacy files. The stopped continuous-control work is untouched.

Principle applied throughout: intelligence *reads* physics and writes
*intentions*; outcomes come only from the 240 Hz integrator. No success
probability is drawn anywhere in the decision layer.

## 1. What changed and why

| Problem | Status before | What it is now |
|---|---|---|
| D. Interception risk | **Confirmed.** `lane_margin` sampled 4 points with its own model of acceleration and reach. The aerial path had a second copy. Neither used body zones, jumps or the movement integrator. | `physics_clock.earliest_reach`, taken out of `plan_pursuit` (behaviour unchanged), is the one reach search. `passing.contest` races the intended player's earliest legal touch against every opponent's earliest touch on the forecast `BallPath`. The margin is in seconds. |
| E. Aerial reception | **Confirmed.** Feasibility was a 0.5–2.6 m height band; receiving clearance was the *minimum clearance over the whole flight*. | A delivery exists only if the receiver's executable movement, including a jump, reaches the path with a foot, thigh, chest or head (first bounce included). Whether the ball is then *kept* is answered by the real receiving chain (`plan_receiving_control` → `trace_live_pass` → `trace_contact_response`) run solo — see §3.1. |
| C. Two decision systems | **Confirmed.** `select_receiver` ranked routes and collapsed deliveries to one per receiver; `ground_intention` then compared that pass against 3 carry routes with a different value. | One softmax over every pass route (receiver × ground/chip/switch) and every carry route. `select_receiver` keeps its legacy-only role. |
| B. Inconsistent comparison | **Confirmed.** A carry was valued with a sigmoid of `room−1` m at a 0.5 s step; a pass with flight clearance at the destination. | A carry is raced with the same `contest`: the ball travels with the carrier along their own predicted arrival, opponents use the same reach search, and every route is valued at its actual contact point and time. |
| H. Three forward routes | **Confirmed.** | 8 directions relative to facing, including backward and lateral escape. |
| A. Dribble classification | **Confirmed** (`space < reach` called almost everything a dribble: 291 of 479 actions). | A take-on is the *intent* to run the ball across the nearest opponent's body (route corridor < 1 m). The outcome comes from physics: `beaten` / `not_beaten` (end positions projected on the route) / possession lost. |
| F. Positional value | **Confirmed** (hand-made proxy). | Karun Singh's open 12×8 xT grid, bilinearly interpolated. A static prior: reachability is decided by the live contest. |
| G. Turnover danger | **Confirmed** (counted teammates behind the point). | Opponent xT at the loss point × logistic of (opponents goal-side − own players goal-side). Still provisional. |
| Sustained pressure | **Confirmed cause.** In mixed mode no defender pressed: the pressing selection lived only in pass-only `assess_physical_possession`. | Extracted as `press_targets` and reused during carries *and* during passes (pressers run at the intended receiver while the ball travels). The `press` team instruction now acts in mixed mode. |
| Misleading pass labels | **Confirmed.** Direction and `forward` were derived from the realised end point and length, so a long backward ball was logged as forward. | Direction, length and progression are measured to the aimed target; `technique` is the actual delivery (ground/chipped/switch). |

The value of a route has the expected-possession-value form (Fernández et al.):

```
V = safety·(xT(point) + room·max(0, Δ xT onward)) − (1−safety)·risk·xT_opp(point)·exposure − xT(origin)
safety = P(win race | perceived margin) · control
```

* `win`: logistic of the perceived time margin, scale 0.25 s (the cue resolution of
  the pursuit search; finer margins are not resolved).
* `control`: 1 if the solo receiving chain ends `controlled`, else `1 − vision`
  (a perceptive passer avoids a pass the body cannot kill). Evaluated lazily: only
  for routes whose softmax weight could reach 1 % of the best.
* `room`: logistic of (time for the closing opponent to arrive − receiver's cue).
* Choice: softmax with temperature `0.5·(1.5 − decision)·std(values)`, so it
  behaves the same in every pitch zone.

### Attribute roles (no double counting)

| Attribute | Mechanism |
|---|---|
| vision (× composure under pressure) | How much danger on a contested route, and how much of an uncontrollable reception, is recognised. Perception only. |
| decision | Choice sharpness (softmax temperature); keeps its reaction-cue role. |
| passing / long_passing / technique | Passer's anticipated execution error, converted to time gained by opponents. Physical launch error unchanged. |
| first_touch / technique (receiver) | Physical reception only (the receiving chain); no longer a hand-made decision proxy. |
| dribbling | Carry touch length (`2 + dribbling/25` m). |
| shot_power | Maximum strike speed; decides whether a delivery exists. Now physical (§3.3). |
| jumping_reach | Jump speed in the reach search (shared with pursuit). |
| football intelligence (off_the_ball/positioning/decision) | How strongly a supporter weighs a spatial opportunity against the run it costs (§3.4). |
| directness (team) | Risk weight on turnover cost. |
| press (team) | Number of pressers during carries and passes. |

Removed from decisions: the `awareness` average and the Steiner proximity/space
rank terms (odds ratios used as coefficients). They duplicated what the physical
contest now measures.

## 2. Deleted or replaced provisional code

* `physical_aerial_options` and its height band: deleted.
* PR #8's `arrivals`/`aerial_targets` plumbing, `route_probability`,
  `route_geometry`, `choose_route`, `action_value`, `ground_value`: deleted.
* `duels.ground_intention` → `duels.carry_routes`.
* The `tactical_value` hook in `select_receiver`: reverted.
* Fixed support slots in `movement.py`: replaced by `support_targets`.
* `test_engine_separation.py`: deleted; its one live test moved to `test_ball_state`.
* `lane_margin` / `physical_pass_options` remain only for pass-only mode
  (`physical_mixed_actions=False`), unchanged from the base.

## 3. Changes after the first comparison

### 3.1 Reception: the decision now asks the physics (commit `18bbf5b`)

Run B (first unified decision) chose 99 chips in 470 actions and 36 were
miscontrolled. Root cause, from the logged candidates: **99 of the 115 chosen
chip routes had an infinite margin** — no opponent could reach the flight at all
— and many were still miscontrolled with 5–27 m of space. The danger model was
right; the *control* proxy (ball speed relative to the body vs first touch) did
not match the physical reception model, so chips looked free. The fix deletes the
proxy and runs the real solo receiving chain for the routes that matter. Chips
fell to 23 with 47.8 % intended reception (B 28.3 %), and pass miscontrols fell
from 39 to 5.

### 3.2 Pressing isolation (runs C and D)

Run C is B with `press_targets` removed from carries. High-press nearest-defender
distance by action was 1.58 / 2.82 / 5.49 m vs B's 1.60 / 2.34 / 5.25 m:
**carry pressing barely mattered**, because pressing only acted while the ball
was being carried. D adds pressing during passes. At the next decision D's
nearest-defender distance is *larger* (2.78 / 4.77 / 5.47 m), which looks like
less pressure but is not: the closing distance of opponents **at the predicted
reception** of high-press pass candidates fell from 8.37 m (B, n = 1500) to
4.85 m (D, n = 1540), and for the selected passes from 6.11 m to 4.77 m. Pressers
do close every reception. The later nearest-defender distance rises because
completed passes now reach receivers who carry or pass away from the press
(intended receptions 51.5 % → 72.8 %), i.e. it is a selection/outcome effect, not
an absence of pressure. Nearest-defender distance at the next decision is
therefore a poor pressure metric and is not used as a target.

### 3.3 shot_power (commit `9046b5c`)

PR #6 set `shot_power = ovr`, so a cerebral playmaker struck as hard as a power
forward. The pre-PR formula (`.6·finish + .4·strength`) mixed technical execution
into a physical speed. Striking speed is a physical capacity (leg strength and
the speed of the swinging limb; jumping reach is the available proxy for lower-
limb power), so `shot_power = .5·strength + .3·pace + .2·jumping_reach` (+10 for
the `power` trait). Accuracy stays with finishing/technique through launch error.
`ball.strike_velocity` now calls `striking_speed(shot_power)` instead of a copied
formula. Examples: Grey Matter 29 (ovr 86), Flying Dutchman 63, Starfire 99.

### 3.4 Support opportunities (commit `a4e6bf1`)

Fixed slots are replaced by `support_targets`: candidate points on rings at 7,
13 and 20 m × 12 angles, each scored by lane clearance, free space and xT gain;
a supporter's score is `intelligence · value − run_cost`, assigned greedily with
≥ 6 m spacing. It reuses `pitch_value` and the existing movement intents; it is
not a new positioning system. Measured effect (§4): better possession play in midfield and the
attacking third, but a high-press regression through a decision blind spot.

### 3.5 Legacy reference (commit `ad37ffd`)

PR #6 edited `engine_legacy.py` and removed the parity check, so "legacy" no
longer meant anything. It is restored to `46bac37` with one shim (`shot_power`
→ `legacy_shot_power`, drawn from the same random stream).
`test_legacy_frozen.py` runs 3 matches at HEAD and in a checkout of `46bac37`
and requires identical JSON: it passes. The detailed engine is not forced to
reproduce legacy outcomes.

### 3.6 Speed (commits `8b5b4c8`, `18bbf5b`)

* `earliest_reach(bounded=True)` skips samples a player provably cannot reach
  (distance > min(kinematic bound, top-speed bound) + 1.5 m). 600 random cases:
  0 first-touch mismatches.
* Opponents in `contest` are sorted by distance and the horizon shrinks once one
  can touch.
* The receiving chain runs only for routes within 1 % softmax weight of the best.
* Profile: 101 s → 66 s; one seed's sequence 68 s → 34 s.
* 60 Hz decision prediction was measured (−17 % runtime) but changed outcomes, so
  it was **not adopted**. Authoritative physics stays at 240 Hz.

### 3.7 Two-tier CI (commit `d43bf5f`)

* Every push: `unit-tests` (compile, unittest, physics smoke), `legacy-frozen`
  (renamed from the misleading parity job; worktree of `46bac37`) and
  `detailed-smoke` (one seed, 4 actions per scenario). Measured on `d43bf5f`:
  67 s, 22 s and 31 s in parallel.
* Pull requests and manual dispatch: `benchmark`, 5 scenarios × 6 seeds × 8
  actions in 10 parallel jobs, invariants asserted, outcome taxonomy summarised
  in the job summary. It replaces the single 480-action job.

## 4. Controlled comparison

All runs: the same 5 scenarios × 12 seeds × 8-action budget, same fixtures and
seeds, same machine (`bench/run.py`). Success means intended reception (pass),
retention (carry), retention or `beaten` (take-on). "Kept" adds any teammate.

* **A** = PR #8 (`032f303`)
* **B** = unified decision with the speed-ratio control proxy (`c576a94`)
* **C** = B without pressing during carries (isolation run)
* **D** = receiving chain + pressing during passes + speedups (`18bbf5b`)
* **F** = D + pass labels + physical shot_power (`ad37ffd`, isolation run)
* **E** = final branch head (`d43bf5f`: F + support opportunities)

| | A | B | C | D | F | E |
|---|---|---|---|---|---|---|
| actions | 479 | 470 | 464 | 474 | 476 | 469 |
| passes / carries / take-ons / shots | 92 / 70 / 291 / 26 | 262 / 159 / 26 / 23 | 254 / 164 / 17 / 29 | 268 / 162 / 18 / 26 | 271 / 169 / 12 / 24 | 250 / 165 / 18 / 36 |
| pass intended / kept | 57.6 / 68.5 % | 51.5 / 67.6 % | 55.1 / 69.7 % | 72.8 / 83.6 % | 70.5 / 82.7 % | 68.8 / 80.8 % |
| pass miscontrolled | 10 | 39 | 36 | 5 | 8 | 5 |
| ground pass intended (n) | 72.1 % (61) | 69.8 % (149) | 72.0 % (150) | 75.0 % (240) | 74.9 % (239) | 72.4 % (228) |
| chip intended (n) | 32.1 % (28) | 28.3 % (99) | 32.6 % (89) | 47.8 % (23) | 39.3 % (28) | 41.2 % (17) |
| long pass intended (n) | 53.8 % (13) | 44.3 % (70) | 47.2 % (53) | 56.9 % (58) | 50.0 % (58) | 45.8 % (48) |
| carry retained | 84.3 % | 71.1 % | 70.7 % | 77.8 % | 74.0 % | 72.7 % |
| take-on success | 60.5 %* | 46.2 % | 52.9 % | 27.8 % | 33.3 % | 33.3 % |
| shots out of play | 21 / 26 | 20 / 23 | 27 / 29 | 24 / 26 | 21 / 24 | 27 / 36 |
| high-press pass intended (n) | – | – | – | 75.9 % (58) | 75.9 % (58) | 51.0 % (49) |
| passes blocked ≤ 0.35 s after the strike | 12 | 33 | – | 18 | 19 | 27 |
| high-press nearest defender a1/a2/a3 (m) | 1.74 / 1.58 / 3.98 | 1.60 / 2.34 / 5.25 | 1.58 / 2.82 / 5.49 | 2.78 / 4.77 / 5.47 | 2.84 / 4.55 / 5.27 | 4.29 / 4.27 / 4.76 |
| handling-review stops | 1 | 5 | 8 | 3 | 4 | 3 |
| sequence seconds mean / max | 32 / 45 | 44 / 55 | 48 / 78 | 41 / 56 | 47 / 68 | 43 / 60 |

\* A's "dribbles" are any action with `space < reach`, mostly plain carries, so
its rate is not comparable with take-ons.

### Why the decisions and outcomes changed

* **A → B: the action mix.** The 291 "dribbles" were a classification artefact.
  Once carries and take-ons are separated by intent, and passes compete on the
  same value scale, players pass about three times as often (92 → 262) and take
  on rarely (26). Ground-pass reliability was unchanged (72 → 70 %): the extra
  passes were not riskier on the ground.
* **B's regression: chips.** Pass success *fell* (57.6 → 51.5 %) because chips
  were over-chosen with an invalid control proxy (§3.1), not because of danger
  estimation.
* **B → D: the fix.** Asking the physical receiving chain removes 76 chips from
  the choice set, cuts miscontrols from 39 to 5, and raises intended reception to
  72.8 %. Interceptions stay about the same (36 → 38), so the gain is entirely in
  reception, as the diagnosis predicted. Long passes stay common (58) but 47 of them are
  now driven along the ground, and they complete more often (44 → 57 %).
* **Carries.** A → B retention fell (84 → 71 %) because B both chooses carries
  into contested space (the 8-direction set) and has defenders pressing carries.
  D recovers to 78 %: with receptions reliable, fewer carries are forced escapes.
* **Take-ons.** Rare and mostly lost: in D, 18 take-ons gave 4 `beaten`,
  1 `not_beaten`, 12 intercepted and 1 out of play. With uniform physical limits
  (§5) an attacker cannot be quicker than a defender, so a take-on can only
  succeed by angle and timing. The low rate is an honest physical result, not a
  tuning target.
* **D → F (labels, shot_power): no measurable behaviour change.** Every
  difference is within the noise of 60 sequences (pass intended 72.8 → 70.5 %,
  high-press passes identical at 75.9 %). Labels are logging only; the new
  striking power changes which long deliveries exist for weak strikers, but not
  enough to show at this sample size.
* **F → E (support opportunities): mixed, and one real regression.** In
  midfield possession and the attacking third, intended passes rose (71 → 77 %,
  70 → 79 %) and shots rose from 24 to 36, because supporters now move into open,
  more valuable space instead of fixed offsets. In **high press, intended passes
  fell from 75.9 % to 51.0 %** (44/58 → 25/49, about 2.6 standard errors), with
  interceptions rising from 4 to 14.
* **Cause of the high-press regression: a decision blind spot, exposed by the
  new support.** In 6 of those 14 interceptions an opponent touched the ball
  0.1–0.27 s after the strike: a presser next to the passer blocked it, once with
  an arm. The decision had predicted a lead of 1.1–1.25 s for each. The reach
  search (`earliest_reach`) samples from 0.25 s and only after the player's
  reaction cue: it models *deliberate* touches, so a body already standing in the
  line of the ball is invisible to the decision, while the physics sweep
  correctly registers the contact. This exists in every run (18 such blocks in D,
  19 in F, 33 in B) and rises to 27 in E. My first explanation, that the new
  support leaves a pressed carrier with fewer short outlets, was **refuted** by
  §6: with the blind spot fixed, old and new support offer the same outlets.

## 5. Remaining limitations and regressions

1. **Uniform physical limits.** `shadow_limits` (8 m/s, 4 m/s² accel, 6 brake,
   4 lateral, 3 back) apply to every player in passes, carries and all decision
   predictions. Pace, acceleration and agility do not individualise movement.
   This is the largest gap in attribute expression and the most likely cause of
   the low take-on rate. It changes outcomes everywhere and needs its own study.
2. **Shots.** Selection still uses the `distance < finish/6` rule, and nearly all
   shots end out of play in every run. Shooting should enter the same route
   valuation (xG in place of xT at goal) with a physically aimed target.
3. **Turnover exposure** is a goal-side count. It should be the existing reach
   search applied to the loss point (the counter race), limited to 2–3 bodies.
4. **Deliberate-search resolution.** Passive obstruction is now recognised
   (§6). The deliberate reach search still samples every 0.25 s, so a touch
   between its first and second sample can be missed: about 5 early touches per
   run at 0.23–0.27 s. Finer early sampling in `earliest_reach` would close this,
   at a cost in `contest`, the decision's largest expense.
5. **Runtime.** A detailed sequence takes 41–62 s vs 32 s on PR #8. The
   obstruction check adds a release trace per pass route (≈ +20 %); run-to-run
   variation on this machine is large (±10–20 %, more when other work shares the CPUs),
   because the decision now evaluates ~22 physical routes per choice instead of a handful.
   The receiving-chain check is lazy; the next cost is the per-opponent reach
   search in `contest`.
6. **`closing` semantics** changed between B and D (pressers now run at the
   receiver during the flight), so B/D closing values are comparable only as the
   pressure *at reception*, as used in §3.2.
7. `benchmark_batch4b.py` patches the removed `ground_intention`. It is a
   historical artefact and is not run in CI.
8. Sample size: 60 sequences per run. Differences of a few percentage points
   (e.g. ground-pass 72 vs 75 %) are within noise; the chip, miscontrol,
   action-mix and high-press changes are not.
9. **Possession after a block** uses the mid-mass contact response only; the
   min/max mass branches the physics also evaluates are not raced.

## 6. Passive obstruction, support outlets and choice sampling

### 6.1 Passive obstruction (commits `ed98b6a`, `66441ff`)

The release-clearance trace from `physical_pass_options` is extracted as
`release_contact` and reused, not duplicated: the launched ball is traced
against the bodies near it on their *current* motion, with their real body
zones, momentum and the actual launch. Two kinds of touch are now distinct:

* **Passive obstruction**: a contact before the body's first deliberate reach
  sample (its reaction cue rounded up to the 0.25 s search step). Nobody reacts;
  the ball meets a body already in its line.
* **Deliberate interception**: everything later, raced by `contest` with
  perception (cue), movement and reach as before.

A block is **not** scored as a loss. The physical contact response
(`trace_contact_response`, mid mass) deflects the ball, a further passive touch
settles it outright, and otherwise the same reach race over the next 4 s decides
which side gets there first. The route is then valued at that point with no time
to act (`closing = 0`). A teammate in the line is handled the same way.

The first run (G) exposed a bug: when the passing side could not reach the
deflection the margin was −∞, the vision term added +∞, and the NaN was clamped
to +30, so a lost route looked like a certain win (13 of 20 obstructed passes
chosen). Unreached sides now arrive at the race horizon, and the vision term is
written as the equivalent scaling of a losing margin.

### 6.2 Do the new support positions give a pressed carrier outlets?

Measured from each decision's own candidate set, with a pressed carrier meaning
the nearest defender is under 3 m, and an outlet meaning a teammate under 15 m
with a lead over 0.25 s and no obstruction. F2 is G2 with the support commit
reverse-applied: old fixed slots, same obstruction fix.

| | F2: old slots | G2: new support | H2: G2 + support during carries |
|---|---|---|---|
| short open outlets when pressed | 1.28 | 1.26 | 1.31 |
| pressed decisions with none | 22 % | 20 % | 22 % |
| pass intended | 68.0 % | 73.1 % | 70.6 % |
| ground pass intended | 73.1 % | 78.5 % | 76.2 % |
| high-press pass intended (n) | 70.0 % (50) | 63.0 % (54) | 55.6 % (54) |
| other scenarios, pass intended | 65–73 % | 73–78 % | 69–78 % |
| carry retained | 73.4 % | 73.1 % | 68.6 % |

* Outlets are the same with either system. The new support is better in four
  of five scenarios; its high-press gap (7 points) is about one standard error.
  It is kept.
* Support only forms while a pass travels: during carries teammates return to
  shape. Reusing `physical_support` during carries (H2) did not add outlets,
  because a carry lasts too short a time for supporters to reach new space. It
  was measured and **not adopted**.
* About a fifth of pressed decisions have no short open outlet under either
  system. That is the shape of the opposing press against these squads, not a
  support defect this data can attribute.

### 6.3 Choice sampling (commit `8fdc05b`)

The shared `choose` helper floors every weight at 0.01. With about 25 routes
that put roughly 6 % of pass choices on routes rated below 1 %, on top of a
temperature that already scales with `decision`. The detailed decision now
samples its own softmax weights (G3); legacy and pass-only paths are unchanged.

| | E | G | G2 | G3 (head) |
|---|---|---|---|---|
| change | – | + obstruction | + NaN fix | + no floor |
| passes / carries / take-ons / shots | 250 / 165 / 18 / 36 | 253 / 170 / 19 / 34 | 253 / 171 / 17 / 35 | 234 / 185 / 19 / 38 |
| pass intended / kept | 68.8 / 80.8 % | 68.0 / 77.9 % | 73.1 / 84.2 % | 72.2 / 83.8 % |
| passes intercepted | 40 | 48 | 32 | 32 |
| ground pass intended | 72.4 % | 71.5 % | 78.5 % | 75.7 % |
| chips (intended) | 17 (41 %) | 22 (36 %) | 21 (29 %) | 9 (11 %) |
| high-press pass intended | 51.0 % | 54.0 % | 63.0 % | 68.6 % |
| opponent touch ≤ 0.35 s after strike | 27 | 27 | 20 | 17 |
| carry retained | 72.7 % | 71.2 % | 73.1 % | 74.6 % |
| sequence seconds mean | 43 | 51 | 51 | 62 |

From E to the head, high-press passing recovers from 51 % to 69 % (D/F: 76 %),
and early blocks fall from 27 to 17. Chips are now rare and still mostly fail;
too few remain (9) to diagnose their reception further.


## 7. Individual physical limits (V2 physical attribute contract)

Every V2 formula now drives the shared integrator, for prediction and live play alike:
each `PhysicalPlayer` carries `capacity` (movement) and `leap` (jumping), which
override the shared limits wherever a body moves or a reach bound is pruned.

* Speeds: forward, sideways and backward from pace and agility.
* Acceleration falloff `a0·(1−(v/v_fwd)²)`, γ = 2 by sweep. Sprint splits must be
  compared protocol for protocol:
  * Standing start 0.5 m behind the first gate (clock at the gate): rating 75 /
    85 / 90 give 10 m in 1.68 / 1.59 / 1.56 s and 30 m in 4.00 / 3.74 / 3.62 s.
  * First movement (dead start): Haugen et al. add 0.5 s to their start-pad times
    for this; Norwegian national-team men average 2.01 s (10 m) / 4.39 s (30 m).
    The model's rating 75 gives 2.01 / 4.34 s, matching "75 = average professional".
  * The contract's 1.60–1.66 / 3.78–3.90 s (source not identified) corresponds to
    rating ~82–86 on the 0.5 m protocol, so rating 90 runs 0.04–0.10 s (10 m) and
    0.16–0.28 s (30 m) faster. Both distances point to the same rating, so the curve
    shape (γ) is consistent; the open question is the rating anchor for "elite",
    to settle before freezing V2.
  * γ ≥ 2.5 is faster still; linear falloff is too slow at these a0 values.
* Lateral acceleration `a_lat` governs direction changes (curving at speed is limited
  by sideways force), separately from body yaw.
* Body yaw: `turn_base/(1+(1.9−0.5·balance)·(v/v_fwd)^1.35)`; replaces the uniform
  provisional 360/270/180 °/s for equipped players.
* One sustained braking capacity, as frozen.
* Jumps: maximum height at take-off, scaled by approach speed (best at 40 % of top
  speed), horizontal momentum kept, individual recovery. The goalkeeper dive keeps
  its own mechanics.
* Reaction from anticipation and decisions; stability from strength and balance in
  the ground duel's existing resistance term.
* Fatigue applied once per capability. Depletion reuses the per-minute match fitness.
  Transient load is time above 70 % of own top speed between action commits,
  saturating at ~36 s (about six maximal efforts) and recovering with a 45 s time
  constant (phosphocreatine resynthesis).
* Conditioning does not exist as an attribute; stamina stands in for it in jump
  recovery only.

Not changed: limb sweep speeds still use the shared 8 m/s (a separate limb-speed model
is future work), and the goalkeeper's dive.

Contract note: the §12 reference table disagrees with the §4–§7 formulas in several
cells (e.g. sideways 99: 7.09 vs 6.54; braking 99: 4.68 vs 5.04; forward 40: 6.30 vs
6.16), apparently from an earlier forward-speed formula. The formulas are implemented.
No benchmark was run for this change, by request.
