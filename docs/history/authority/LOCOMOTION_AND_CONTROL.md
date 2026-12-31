# Locomotion And Control

Historical evidence migrated from [PHYSICS_AUTHORITY_AUDIT.md](../../PHYSICS_AUTHORITY_AUDIT.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PHYSICS_AUTHORITY_AUDIT.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

## Take-off model (jumps and dives)

- Height and distance are not separate formulas. The legs give one push at take-off (`movement.plan_takeoff`, `push_speed`): its vertical capacity comes from the rating (jumping reach, or goalkeeper diving), and a flatter push is faster, V·(1+0.3·cos elevation). From then on the centre of mass is a projectile: height, flight time and distance all follow from the take-off velocity.
- Jumps now keep horizontal momentum in the air, as dives already did; a new cue cannot steer a player who is airborne. Take-off velocity = the run-up kept by the take-off style + the push.
- One-foot and two-foot take-offs: standing, one foot gives about .77 of the two-foot vertical speed; with a run-up both reach about as high, and one foot keeps more of the run-up (.8 against .5). Header planning tries both and keeps whichever makes the earlier real contact. Keepers' catching jumps use two feet.
- Direction: forward and sideways pushes are equal; backward pushes are half as strong. Air speed never exceeds the player's top running speed.
- Keeper dives: the far leg pushes at 27° (low balls) to 49° (high balls) above horizontal, adding sideways speed at take-off; recovery lasts until ground braking stops the slide.
- Sources: Ibrahim et al. 2019 (keeper push 2.7 m/s sideways, 3.1 m/s up; low dives more horizontal); Wakai & Linthorne 2005 (take-off speed falls as the angle rises); J Appl Biomech 1996 and Tai et al. (one-foot versus two-foot jumps); unipodal against CMJ heights (20–21 cm against 34 cm). The constant 0.3 and the 27–49° range are fitted to those figures; the run-up gain (.08/.18 of V at 3 m/s), the kept shares and the backward share (.5) are estimates.
- Not yet modelled: a takeoff-foot preference per player, the free leg raising the take-off height on one-foot jumps, rotation for acrobatic actions (bicycle and scissor kicks), and arm swing adding to the jump.

## Curve running (body module, experimental)

- Inside-foot contact is longer than the outside foot's without any added rule: the turn places both feet outside the body, so the outside leg reaches its limit sooner. Measured in the model: +13% on a 12 m curve at 6 m/s and +4 to +8% on a 20 m curve at 7.7 m/s. Published values are +6 to +12% (Churchill et al. 2015; Chang & Kram 2007; Filter et al. 2020).
- A planted foot's "too far behind" check now measures along the direction of travel. Before, the sideways offset of a curve's wide-planted foot counted as contact used up, so feet lifted early.
- The trunk turns into a curve ahead of the hips, by the heading change of about 0.2 s (`TRUNK_LEAD`, an estimate), capped at 30°. That is about 5° on a 12 m curve at 6 m/s. The arms swing in the turned trunk's plane.
- Not changed: at full sprint the leg's reach caps the touchdown distance (ankle about 0.29 m ahead against 0.37 m measured), so steady sprint contact ends at hip extension, not on the stride rhythm.

## Direction speed caps and movement orientation

- Backward speed is capped at 70% of forward (`BACK_SPEED_SHARE`; Arata: 5.1 against 7.3 m/s; footballers 29% slower backward). Backward acceleration is half of forward (`BACK_ACCEL_SHARE`): handball players take 1.41-1.65 s for 5 m backward against 1.07-1.17 s forward. Simulated backward/forward time ratio: 1.41 over 5 m and 10 m. Sideways stays at `.5*top` (college basketball 5-5 shuffle times).
- An intent can name a point to watch (`PlayerIntent.watch`), such as the ball. The body then picks its heading each tick (`movement.travel_facing`). It keeps watching (backpedal or shuffle) unless turning the hips and running is faster by more than `MONITOR_MARGIN` (0.3 s, an estimate). With 8 m/s top speed and 4 m/s² acceleration, drops up to about 7 m are backpedalled and longer recoveries turn and run. The player faces the point again on arrival. The shadow match and off-ball players in ground duels use it; players no longer face the ball whatever direction they move.
- The pursuit planner also tries the moment the ball passes closest to a player, so a defender standing in the lane meets the ball there instead of relying on a coarse 0.25 s time grid.
- Turnover coverage in the bounded match scenarios (seeds 1-14): 5 of 14 with the old limits, 0 of 14 with only the 70% cap, 7 of 14 with the cap, the lower backward acceleration and the watch-based facing.

## Speed-dependent push-off (body module, experimental)

- Toe-off thigh extension rises with speed, 29°·(1-e^(-v/2.9 m/s)): 15.5-24.7° at 2.8-4.4 m/s (ISBS 2008), 28.7 ± 3.6° sprinting (Frontiers 2019). It bounds single support only. Walking's push-off ends at the other foot's heel strike, and the rhythm then ends contact, so walking is unchanged.
- A running foot alone on the turf also lifts once the stance leg, rolled onto the ball, can no longer reach as far behind it from the height the body's flight and bounce carry. The body no longer sinks to keep a foot down. A trailing swing foot is bounded by the full leg length (folding knee).
- Sprint touchdown: toe .24 ± .03 of stature ahead (Garden et al., ISBS 2022 footballers), ankle .123. The model gives .236-.245 at 8-9 m/s. Pelvis travel 5.0-5.9 cm at 8-9 m/s, 6-7 cm jogging. Slip 0 mm.
- Running contact is longer than before but 10-18% below published contact times. The toe-off positions agree with the segment-angle studies, which imply shorter contacts than the timing studies; not tuned to either.
- Known kink (kept for validation): starting from standing towards 8 m/s, the pelvis rises at up to 1.22 m/s in the first flight phases (about 5.7 m/s), against the 1.2 m/s bound of `test_starting_from_standing_has_no_pelvis_jolt`, and its vertical speed then halves in one tick. While both feet are in the air, a just-lifted foot's need fades over the first 30% of its swing and holds the pelvis down, until the running level takes over at a hard corner. The 30% release is kept; a shorter release (15%) passes the test but has no better justification, so it is not used. To revisit in final validation with a physically justified correction.

## Stopping without overshoot (movement model)

- `step_player_si` picked its desired speed from the continuous profile sqrt(arrival² + 2·brake·distance) at the start of a tick, but moves on the tick's average velocity, so the profile lagged a tick behind and a stopping player crossed the target at 0.4-0.6 m/s. It overshot by about 25 mm, reversed and settled about 0.3 s later. A full player flickered between rest and up to 0.28 m/s after first stopping.
- The desired end-of-tick speed v1 now solves the discrete balance: (v0 + v1)/2·dt + (v1² − arrival²)/(2·brake) = distance, with v0 the current closing speed. Overshoot is 0 mm at 3, 6 and 8 m/s, and the player stops once and stays at rest. No limit changed.

## Shuffle smoothness and trunk inertia (body module, experimental)

- Steady shuffles and backpedals have a smooth vertical path: at most 0.09 m/s change of pelvis vertical speed per tick, 2.7-3.3 cm travel.
- The trunk lean followed its target through a first-order lag, so a step in the push (the movement model brakes at full rate from one tick to the next) set the lean turning at full rate at once. The head's velocity jumped by about 2.1 m/s in one tick as a shuffle began braking. The lean now turns critically damped (`LEAN_STIFFNESS`, 63% of a change after `LEAN_TIME` as before), carried in `Gait.lean_rate`. The jump is gone and gait metrics are unchanged.
- Remaining: the arms are rate-limited without an acceleration limit, so an elbow that starts to straighten as a shuffle stops moves the hand by about 1.8 m/s in one tick. Not changed, since it would alter the validated arm swing.

## Crossover steps: investigated, deferred to Stage 3

Footballers use crossover steps in diagonal movement, defensive recovery, acceleration and shallow cuts (Premier League movement analysis). The body module never lets a foot cross the midline: `own_side` keeps each foot at least `STANCE_NARROWEST` (.04 of stature) on its own side when it lands, during its swing, in the steady gait and in the running level, and a planted foot lifts before the body's midline would pass it.

Not a low-risk change, because that rule is currently the only thing keeping the legs apart:
- No limb-against-limb contact is resolved. Leg separation is only asserted by a test (`test_shuffle_backpedal_and_diagonal_keep_the_feet_apart_and_smooth`).
- The swing is a placeholder straight blend from lift point to landing point (`foot_point`, "until the swing is driven by knee flexion (A4)"). A crossover swing would sweep straight through the stance shin, so it needs a swing path routed in front of or behind the planted leg.
- Choosing a crossover over a shuffle is a movement decision (readiness to reverse against ground covered). The existing turn-and-run choice (`travel_facing`) already covers longer recoveries by turning the hips.

The anatomy allows it: hip adduction to 30° (`HIP_ABDUCTION`) and hip rotation to 45° (`HIP_ROTATION`) are already in the joint solver. Stage 3 plan: leg-to-leg contact between the swing and stance leg zones (preventing penetration, not midline crossing), a knee-driven swing that routes around the stance leg, then lifting the midline rule for crossover steps while shuffles keep their stance. The balance cost should come from the resulting base of support, not a penalty.

## Ball control with locomotion enabled (retest, 2026-12-21)

The ball-control classes (TouchMechanics, SoleControl, StationaryRetention, JointContactSolver, PhysicalControl, ContinuousExecution; 48 tests) were run with `CONNECTED_LEG_GEOMETRY` off and on. The flag is off by default.

- Off: 46 pass. The 2 failures are the documented TouchMechanics carrier issues (standing-start carry, skill 55, and turn, skill 90).
- On, before the fix below: 41 errors. A moving carrier's pelvis drop exceeds the 12 mm boot sole, so the standing layout's foot sphere sat fractionally below the turf, and every limb sweep starting from it was rejected ("Limb outside reach or below pitch"). Fixed in `standing_contact_zones`: a body lowered below standing bends its knees, so its feet stay on the turf. This has no effect with the flag off.
- On, after the fix: 13 pass, 22 fail and 13 error. One cause underlies them: touch, carry, sole and receiving actions are still planned and swept from the standing leg layout, while with locomotion on the legs are posed by the gait. Receivers never reach a controlled state (10 passes), carries do not reach their target with the ball, touches are not planned, and limb probes penetrate the ball by more than 1 cm. Several tests also place the ball from the standing layout's foot, so their setup assumes flag-off geometry.

This is the football-action integration that Batch 4B resumes with, now that locomotion is in place: actions need to start from, and be bounded by, the gait-posed leg (hip, knee, planted foot). Not patched here, per the rule that football actions are not adjusted to compensate for the body.

## Stage 2 locomotion: final targeted validation (2026-12-21)

Body tests: 69 of 70 pass. Movement and match tests (player movement, arrival, rest, orientation, interception, pursuit, shared clock, frames, body contact, bounded match): 63 of 64 pass. The 30-match benchmark was not run.

| v (m/s) | contact (s) | rhythm (s) | pelvis travel (m) | knee (°) | slip |
|---|---|---|---|---|---|
| 1.0 | .840 | .841 | .048 | 10-35 | 0 mm |
| 1.4 | .613 | .613 | .046 | 10-24 | 0 mm |
| 2.0 | .429 | .429 | .050 | 10-16 | 0 mm |
| 2.5 | .286 | .343 | .026 | 19-32 | 0 mm |
| 3.0 | .222 | .286 | .068 | 25-42 | 0 mm |
| 3.5 | .192 | .245 | .067 | 25-41 | 0 mm |
| 4.5 | .150 | .191 | .064 | 25-39 | 0 mm |
| 6.0 | .123 | .143 | .057 | 25-45 | 0 mm |
| 8.0 | .098 | .107 | .050 | 25-50 | 0 mm |
| 9.0 | .090 | .095 | .059 | 25-52 | 0 mm |

Also validated: sprint toe touchdown .236-.245 of stature (measured .24 ± .03); stopping with 0 mm overshoot and no rest flicker; shuffles and backpedals with no per-tick jumps of the trunk or head; inside-foot contact in a curve 9% longer than outside (measured 6-12%); swing feet below 2.5 times top speed, with no one-tick jumps.

### Pelvis start-up kink: root cause (deferred to Stage 4)

`test_starting_from_standing_has_no_pelvis_jolt` still fails at 1.22 m/s against 1.2. Investigation: after an anatomical toe-off at 1.387 s (+0.65 m/s upward, realistic), the pelvis's upward speed falls to +0.04 m/s and then rises to +1.23 m/s within five ticks with both feet in the air: about 60 m/s² of upward acceleration with nothing pushing. A ballistic body loses 0.04 m/s per tick. The swing-foot release is not the cause; the running level is. Its spring-mass bounce (Morin et al. 2005) is timed by the stride rhythm (`duty*period`), but since toe-off became anatomical, running contact ends 8-22% before the rhythm's contact (table above). The bounce keeps applying the stance push while the body is airborne, then switches to its flight arc late and from the wrong state.

Physically justified correction: time the spring-mass bounce from the feet, stance while a foot is actually planted and a ballistic arc from the actual toe-off height and vertical speed. That needs vertical centre-of-mass state on the body and changes vertical motion at every running speed, so it belongs with Stage 4 (momentum and energy validation). The 30% swing release is unchanged, and the test bound is not loosened.

### Default-config regression: restart test fixture

`BoundedPhysicalMatchTests.test_corner_goal_kick_and_kickoff_resume_on_persistent_clock` fails since the stopping fix (519b731). Its seed-8 scenario forces every launch to 35 m/s. With players no longer overshooting their targets, a teammate now controls each overhit ball 4-9 s after launch, once it has rolled and deflected, so no corner or throw-in occurs and the test has no restart to check. The braking fix is verified on its own (0 mm overshoot), so this is a scenario fixture outdated by the movement change. The seed and assertion are left unchanged pending a decision.

### Ball control with locomotion enabled: 35 outstanding integration issues

These run with `CONNECTED_LEG_GEOMETRY` on, which stays experimental and off by default. With it off, all but the 2 documented carrier tests pass.

**Confirmed locomotion-side issues (2):**
- `ContinuousExecutionTests.test_leg_contact_tackle_exists_over_a_range_of_gaps_not_one_distance`: ground contest exceeded its event budget. The attacker's and defender's gait feet pinch the ball between them, 137 passive contacts in 0.44 s. Gait foot placement takes no account of the ball (no step adjustment), and the two-foot pinch is a sustained contact. Stage 3 (sustained contact), then ball-aware foot placement in Batch 4B.
- `PhysicalControlTests.test_loose_ball_can_be_controlled_after_physical_recovery`: contact continuation exceeded its event budget. The ball comes to rest against a planted gait foot, and the resting contact is re-resolved in zero time. Stage 3 sustained contact.

**Outdated action planning, still built on the standing leg layout rather than the gait-posed legs (29):**
- Ground receiving: `StationaryRetentionTests.test_accurate_ground_passes_are_playable_from_stationary_receivers` (6, never controlled) and `PhysicalControlTests.test_ground_receiving_in_motion_and_overhit_limit` (7: 3 never controlled, 4 wrong controlled result).
- Carrying and dribbling: `test_straight_carry_is_repeated_deliberate_touches_with_retained_control` (2, carrier loses control), `test_standing_start_carry_and_turn_reach_the_target_with_the_ball` (2, target not reached), `test_a_carrying_touch_is_a_brief_collision_not_a_sustained_push` (1, 8 contact episodes against at most 3), `ContinuousExecutionTests.test_dribble_is_repeated_touches_not_ball_attachment` (1, no touches).
- `test_turning_carrier_never_sweeps_a_limb_through_the_ball` (3): a limb sinks 2.8-3.3 cm into the ball against a 1 cm bound. The sweep paths are planned from the standing layout; whether the gait leg or the sweep penetrates is to be confirmed when actions start from the body state.
- Retention and control decisions: `test_stationary_receiver_can_retain_a_slow_moving_ball_after_touch`, `test_moving_control_requires_sustained_reach_and_compatible_speed` (retention not ended by an opponent's contact), `test_loose_ball_pursuit_starts_after_cue_and_resolves_earliest_contact` (no control), `test_near_defender_can_make_actual_tackle_and_leg_contact` (no tackle contact).
- Sole control: `test_sole_braking_from_above_leaves_only_a_friction_limited_residual` (2) and `test_sole_drags_a_resting_ball_backwards` (1, no control).

**Test fixtures that assume flag-off geometry (4):**
- `test_closing_limb_after_resolved_contact_is_released_not_passed_through`, `test_grazing_closing_below_release_tolerance_is_not_released` and `test_unstarted_touch_is_revalidated_after_a_contact` place the ball at a 5 mm overlap with the standing layout's foot of a gait-less runner. With the flag on, the boots raise the body 12 mm, so the planned overlap no longer exists.
- `test_foot_sweep_activates_inside_shared_tick`: its sweep timing (more than 1 ms in) assumes the standing-layout limb position.

None of these is fixed by changing locomotion or anatomy. They are to be resolved in Batch 4B by starting every action from the actual body state, after Stage 3 (physical resistance, including sustained contact) and Stage 4 (physical validation).
