# Batch 4B — touch mechanics: contact exclusion, touch revalidation, touch strength, control

**Baseline:** `d738ce5` (PR #2 head, "Validate Batch 4B physical carrying continuity"). Luna's possession-classification fix is preserved: the holder's first foot contact in a controlled start is still resolved through `ground_receive`. PR #2 stays unmerged. Batch 4C was not started.

**Later work on this branch:** see `BATCH_4B_CONTINUITY.md` for the audit, carrier steering, braking/turning touches, the collision fix, the cushioning decision and the honest state of Batch 4B.

**Evidence base:** the Batch 4B ball-control and touch-biomechanics research package (DeepSeek). It is used for model structure and as validation anchors only. Nothing is tuned to its values, and no success probabilities, touch frequencies or possession guarantees were introduced.

## Confirmed defects and root causes

Traced tick by tick in the unopposed matrix that produced the earlier 9/36 result.

1. **Contact exclusion allowed penetration.** After a contact, the whole player was excluded until no body zone overlapped the ball. A foot still closing on the ball (an accelerating carrier, or a receiver hit by more than its cushion could absorb) passed straight through it, with no contact resolved. In receptions, an overhit ball "escaped" by travelling through the receiver.
2. **Committed touches were never revalidated.** A touch planned from a ball forecast stayed committed after a contact changed the ball. In the stationary carry, the planned touch could never fire, and the carrier later regained control with no contact at all.
3. **Touch strength was unrelated to the intended ball velocity.** Dribble-touch swing speed was `top*(.4+.6q)` whatever the carrier's speed. Post-touch ball speeds were 3–9 m/s for carriers at 0–6 m/s, including backward kicks when the foot had already passed the ball.
4. **Ownership could be restored by proximity.** Retention was checked against the *last* contact forever, so a ball that left reach and came back (because the carrier ran onto it) restored control with no new touch. On the baseline, 22 of 27 uncontested control regains had no deliberate carrier contact between loss and regain (counted over the first 12 recorded contacts per trial).

Problems found while fixing these:

5. **Reaction-delay asymmetry.** In a controlled start the carrier's run began immediately, but their first touch waited for the full reaction delay, so the body walked into the ball first. Reaction delay models a response to an external change; a holder executing their own carry isn't reacting to anything.
6. **Small non-bouncing hops counted as lost control.** `retains_reach` rejected any nonzero vertical velocity. A carrying touch from the low foot sphere gives a millimetre-scale hop that the engine's own ground model absorbs (restitution 0 below 0.8 m/s landing speed).
7. **Single-segment limb sweeps couldn't deliver a gentle push.** Contact speed was fixed at 2 × gap / duration, so a foot 8 cm from position couldn't push at 0.45 m/s within any feasible duration.
8. **Pre-existing chord-interpolation edge case** in `ball.step_ball_with_contacts`. A player contact during a hop that launches and lands within one tick could place the ball centre about 1e-5 m below the pitch. This was exposed once item 1 allowed later contacts.

## Changes (`physics_clock.py`, `ball.py`)

| Item | Change | Reuses |
|---|---|---|
| 1 Exclusion | `overlapping` releases an excluded player only for contacts resolved *inside the current trace*, and only when a touching zone closes faster than the existing 0.1 mm release tolerance per tick. The closing test (`closing_speed`) uses exactly `contact_impulse`'s contact-point slip, spin included, so "released" means "the solver will apply an impulse". `hold` stops any player being re-resolved in zero time. Caller exclusions (a kicker at launch) keep the original rule. | existing tolerance, contact solver |
| 1 Repeated impulses | `consume_deliberate`: one deliberate impulse per limb command (measured contact ≈ 10 ms). Later contacts from a used command are passive collisions (existing restitution and friction, no control label). | — |
| 2 Revalidation | A committed touch that hasn't started is dropped if any contact occurred after it was planned (between contacts, the forecast is deterministic). A limb already in motion is never cancelled, so nothing teleports. | — |
| 3 Strength | `plan_carry_touch`: the desired outgoing ball velocity is the carrier's own predicted route pace one nominal limb duration after contact. The required surface closing speed comes from inverting the `contact_impulse` normal response (`touch_closing_speed`). Swing = required closing − the neutral foot's predicted normal velocity (finite-differenced, so body turning is included), capped by the existing swing budget; any shortfall is residual. The impulse direction is the required change in ball velocity, so lateral drift is corrected by the same touch. No touch is planned if the ball already moves at least that fast along the route (carrying touches don't brake), if no foot is on the far side of the ball, or if positioning would strike the ball early. | contact solver, effective-mass ranges, swing budget, movement prediction |
| 3 Limb path | `positioned_sweep`: three equally timed `LimbSweep` segments (position just outside the ball, push through the existing 1.5 cm planned overlap at the required speed, return). The existing per-segment speed bound and anatomical reach validation apply. | `LimbSweep` waypoints, `standing_contact_zones` |
| 4 Control | In `trace_ground_duel`, control rests on the deliberate contact that established it. Losing reach clears it, so proximity can never restore control; only a new deliberate contact can. A passive rebound off the controller's own body doesn't erase it, matching the existing `trace_contact_response` rule. Another player's contact always does. | `moving_retention` |
| 5 Delay | While the carrier holds the ball, their run and touch start together; reaction delay applies once control is lost. | — |
| 6 Hops | `ground_playable`: on the ground, or a hop whose landing speed is below the existing ground rest cutoff (now named `ball.GROUND_REST_SPEED`). | ground model |
| 8 Chord | A terminal contact position is clamped to the pitch surface (error ≤ g·dt²/8). | — |

The tackle (`tackle_contact`) and reception (`ground_receive`) touch models are **unchanged**.

## Reproduction

```
python -m unittest -v test_ball_state
python benchmark_batch4b_touch.py --out benchmark_batch4b_touch_after.json
python benchmark_batch4b_validation.py
python benchmark_legacy_30_batch4b.py
```

`benchmark_batch4b_touch.py` only uses APIs that exist at `d738ce5`, so the same script produced the paired `benchmark_batch4b_touch_before.json` (baseline) and `benchmark_batch4b_touch_after.json`.

## Results

**Regression:** 205 tests pass (197 existing + 8 new), with 1 documented expected failure. **30-match legacy:** 25,628 passes, 21,767 completed (84.93%), canonical SHA-256 `61cce085…`, identical to the clean baseline on the same platform. The legacy match path is unaffected. (Luna's documented `891063d4…` came from a different platform; pass counts are identical.)

### Carrying (2 s traces; carry = 4 m, dribble = 8 m routes)

Carry and dribble use identical mechanics and differ only in route length, i.e. in when the early stop can fire, so the 36 trials per mode are about 18 independent start conditions. The endpoint is a snapshot, so controlled fraction is reported alongside it.

| Uncontested | Baseline | Patch |
|---|---|---|
| Straight 0°: carrier at endpoint | 6/12 | 6/12 |
| Straight 0°: mean controlled fraction | 0.51 | **0.70** |
| Straight 0°: deliberate touches per trial | 0.5 | **3.6** |
| Straight 0°: median max ball separation | 1.28 m | **0.69 m** |
| Turns 90°/180°: carrier at endpoint | 3/24 | 0/24 |
| Turns: endpoints reached via a proximity-only regain | **3/3** | 0 |
| Control regains without a deliberate contact | 22/27 | **0/0** |

All three baseline turn "successes" were proximity regains (control restored with no touch), so the turn drop removes false control rather than breaking real carrying. On the baseline, 3 m/s straight "carries" held control with **zero** touches: the ball just rolled alongside.

Straight-carry touch behaviour from 0/3 m/s starts, both profiles. These are indicators, not targets:

| | Baseline | Patch | Research anchor |
|---|---|---|---|
| Touches per second | 0.5 | 3.95 (2.7–4.8) | U13 dribble test 2.3–3.0 contacts/s; adult possession 2 touches / 1.1 s |
| Inter-touch interval | — | 0.18 s median, lengthening as speed rises | no adult continuous-carry cadence exists |
| Mean ball–carrier distance | 0.34 m | 0.47 m | no adult carrying mean exists |

Cadence comes out of geometry and friction (no frequency rule). It is above the youth anchor, mostly because these 2 s traces are dominated by acceleration from 0–3 m/s, where touch intervals are shortest.

| Contested (defender 2 m, standing tackle) | Baseline | Patch |
|---|---|---|
| Endpoint carrier / defender / loose | 0 / 12 / 24 | 0 / 14 / 22 |
| Trials with a real tackle contact | 30 | 30 |
| Median max ball separation | 2.78 m | **1.10 m** |

### Receptions (`ground_receive`, unchanged model)

Ground speed immediately after the first deliberate touch, stationary receiver:

| Incoming | q 0.5 | q 0.8 | q 0.95 | Anchor |
|---|---|---|---|---|
| 4.25 m/s | 0.00 | 0.00 | 0.00 | ~1.4–1.5 m/s |
| 11 m/s | 3.93 | 0.33 | 0.00 | 3.39 ± 0.29 (less-skilled), 1.63 ± 0.33 (skilled) |

Identical before and after. What changed: at 11 m/s and q 0.5, the ball previously **passed through** the stationary receiver and the receiver running at 4 m/s. It now re-strikes the foot passively and rebounds on the incoming side. No reception in the grid passes through any more.

### Passive deflections (no planned action)

Off-centre balls (feet line) are identical before and after. A ball fired dead centre between both feet (gap 0.196 m < ball diameter 0.22 m) now produces 63–83 passive contacts at 4–8 m/s, and at 8 and 15 m/s still squeezes through, as it did silently before. See limitations.

## Test changes (each justified in-line)

- `test_harder_pass_can_escape_same_control_action` → `test_harder_pass_overloads_cushion_and_rebounds_without_passing_through`. The old "escape" was the ball passing through the foot (defect 1). It now asserts the re-strike and no pass-through. Whether the rebound is retained is left to the existing retention model.
- `test_corner_goal_kick_and_kickoff_resume_on_persistent_clock`: the overhit 35 m/s ball now deflects off a player's legs instead of passing through, so the exact restart sequence changed. The invariants (deterministic replay, each restart resumed by its taker later on the same clock, frame/clock consistency) are still asserted.
- `test_near_defender_can_make_actual_tackle_and_leg_contact`: the carrier now pushes the ball ahead instead of running through it, so the gap at which a poke also reaches the leg moved from 51 m to 50.8 m. All original assertions hold there.
- `test_controlled_running_carrier_keeps_foot_contact_as_control`: marked `expectedFailure` (limitation 1). The handover `ground_receive` it is named for still occurs.
- New `TouchMechanicsTests` (8 tests), including the solver-inversion identity, release and grazing rules, one impulse per command, revalidation, no-touch-when-outpaced, straight carry with repeated touches, and "proximity never restores control". The last two fail on `d738ce5`.

## Remaining limitations

1. **No braking or redirecting carrying touch.** Stopping or turning a ball already moving away (sole drag-back, hook, cushioned stop) needs the foot in front of the ball. Single-path limb sweeps can't reach there without passing through it, so 6 m/s starts toward a 4 m target and every moving-ball turn lose the ball. This is the main reason uncontested endpoints remain low.
2. **Turning body sweeps the foot through the ball.** (Corrected in `BATCH_4B_CONTINUITY.md`: `turn_rate=None` is not an unbounded turn rate. `movement.yaw_rate_limit` gives a finite, speed-dependent limit of 360°/s below 1 m/s, 270°/s below 4 m/s and 180°/s above.) The real cause was the release rule judging a yawing foot by a rotation-free snapshot, fixed in step 3 there.
3. **Run intent ignores the ball.** The carrier accelerates toward the route target regardless of the ball, so near top speed the body closes on it and some contacts are passive pushes (labelled passive, not control). There is no stride regulation.
4. **The reception cushion is too generous.** The `12 m/s × quality` model cancels medium-speed balls to 0 m/s, against measured residuals of about 1.4–1.6 m/s. It should become a desired-residual-plus-feasibility model, but no evidence maps quality to a desired residual, and changing it would shift pass completion. Not done here.
5. **Two-sided pinch.** A ball wedged between both feet chatters (impulse-only solver, no simultaneous constraints) and can squeeze through. This is pre-existing, now visible instead of hidden by exclusion.
6. Constructed synthetic scenarios only, with a 2 s horizon. There is still no matched real carrying dataset, and the per-match physical path is still bounded/opt-in.
