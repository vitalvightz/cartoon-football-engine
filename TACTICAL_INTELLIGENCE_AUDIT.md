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
  19 in F, 33 in B) and rises to 27 in E. The likely link with support is that
  supporters now form around the receiver rather than the passer, so the carrier
  under press is left with fewer short outlets away from the presser. That link is
  a hypothesis; the blind spot itself is measured.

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
4. **Passive blocking is invisible to the decision (regression in high press).**
   `contest` races only deliberate touches; a body already in the ball's line in
   the first ~0.25 s (opponent or teammate) is found only by physics. Fix: in
   `contest`, sweep the early path against each nearby body's current motion
   (the clear check `trace_live_pass` already performs at release) and treat a
   hit as margin ≤ 0. This is the first thing to do next; it needs one more
   controlled run to confirm it restores high-press reliability.
5. **Runtime.** A detailed sequence takes 41–47 s vs 32 s on PR #8 (≈ +30–45 %;
   run-to-run variation on this machine is about ±10 %),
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
