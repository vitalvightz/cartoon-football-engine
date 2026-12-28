# Tests that already fail on `Mainn`

Kept apart from the brain's work, so old failures can't hide new ones. **None of these is accepted.** They belong to the game's body and ball work, not to the practice pitch.

**Counted 28 December 2026** from the `unit-tests` job on `Mainn` (`2cc7e82`): 598 tests run, 39 failures and 17 errors = **56**, in 45 different tests (one test can fail in several cases). PR #77 has exactly the same 56.
Eight more are "expected failures"; those are explained in `TESTING_STANDARD.md`, "Open failures".

**Now 9, not 56** (seen 28 December 2026, later the same day, in a `unit-tests` job on `Mainn`; the table below is still the older list). They are in `test_contacts` (6), `test_gait` (2) and `test_touches`; none is the practice pitch's. The table should be made again from a fresh run.

**The rule:** a branch of ours may not add to this list. Check with
`python3 -m tools.checks.test_report` (`run` writes a report, `compare` sets two side by side), or read the job's log. When one is mended, strike it here with the commit.

| File | Test | Fails | Errors |
|---|---|---|---|
| `test_ball_control` | `ContinuousExecutionTests.test_dribble_is_repeated_touches_not_ball_attachment` | 1 |  |
| `test_ball_control` | `ContinuousExecutionTests.test_keeper_catches_only_after_actual_paired_hand_contact` |  | 1 |
| `test_ball_control` | `ContinuousExecutionTests.test_near_defender_can_make_actual_tackle_and_leg_contact` | 1 |  |
| `test_ball_control` | `MovingPassDecisionTests.test_nominal_release_detects_own_body_block` | 1 |  |
| `test_ball_control` | `PhysicalControlTests.test_aerial_body_contacts_are_physical_not_automatic_possession` | 1 |  |
| `test_ball_control` | `PhysicalControlTests.test_airborne_foot_contact_requires_actual_jump_and_reach` | 1 |  |
| `test_ball_control` | `PhysicalControlTests.test_foot_sweep_activates_inside_shared_tick` | 1 |  |
| `test_ball_control` | `PhysicalControlTests.test_ground_receiving_in_motion_and_overhit_limit` | 1 | 6 |
| `test_ball_control` | `PhysicalControlTests.test_loose_ball_can_be_controlled_after_physical_recovery` |  | 1 |
| `test_ball_control` | `PhysicalControlTests.test_loose_ball_pursuit_starts_after_cue_and_resolves_earliest_contact` | 1 |  |
| `test_ball_control` | `PhysicalControlTests.test_moving_control_requires_sustained_reach_and_compatible_speed` |  | 1 |
| `test_ball_control` | `PhysicalControlTests.test_moving_loose_ball_race_is_resolved_by_actual_contact` |  | 1 |
| `test_ball_control` | `PhysicalControlTests.test_ratings_separate_on_hard_passes_only` |  | 1 |
| `test_ball_control` | `PhysicalPassReleaseTests.test_teammate_obstructs_release` | 1 |  |
| `test_ball_control` | `ReceptionPressureRegressionTests.test_grazing_contact_is_not_repeated_each_tick` | 1 |  |
| `test_ball_control` | `ReceptionPressureRegressionTests.test_pursuit_does_not_target_receiver_body_centre` | 1 |  |
| `test_ball_flight` | `BallStateTests.test_match_cross_dispatch_and_deflection` |  | 1 |
| `test_ball_flight` | `BallStateTests.test_match_dispatches_physical_pass_boundary` |  | 3 |
| `test_contacts` | `PlayerContactTests.test_a_held_player_is_slowed_until_let_go` | 1 |  |
| `test_contacts` | `PlayerContactTests.test_a_shove_comes_from_a_leg_set_back_and_a_lean` | 1 |  |
| `test_contacts` | `PlayerContactTests.test_an_overpowered_shielder_gives_ground_on_its_feet` | 1 |  |
| `test_contacts` | `PlayerContactTests.test_leaning_into_a_push_holds_more_ground` | 1 |  |
| `test_gait` | `DirectionTests.test_shuffle_backpedal_and_diagonal_keep_the_feet_apart_and_smooth` | 1 |  |
| `test_keeper` | `KeeperDiveTests.test_lateral_dive_has_real_push_flight_and_landing` | 1 |  |
| `test_match` | `BoundedPhysicalMatchTests.test_actual_touchline_exit_sets_correct_restart` | 1 |  |
| `test_match` | `BoundedPhysicalMatchTests.test_consecutive_actions_preserve_ownership_clock_and_roster` | 1 |  |
| `test_match` | `BoundedPhysicalMatchTests.test_corner_and_goal_kick_resume_on_persistent_clock` | 1 |  |
| `test_match` | `BoundedPhysicalMatchTests.test_goal_and_kick_off_resume_on_persistent_clock` | 1 |  |
| `test_match` | `BoundedPhysicalMatchTests.test_mixed_actions_commit_and_replay_physical_endpoints` | 1 |  |
| `test_match` | `BoundedPhysicalMatchTests.test_passive_obstruction_needs_no_reaction_and_is_not_a_certain_loss` | 1 |  |
| `test_sandbox_studio` | `SandboxStudioTests.test_three_players_and_unique_non_overlapping_video_export` |  | 1 |
| `test_shared_clock` | `SharedBodyContactTests.test_fast_ball_hits_body_before_tick_end` | 1 |  |
| `test_shared_clock` | `SharedBodyContactTests.test_rebound_stops_at_actual_boundary` | 1 |  |
| `test_shared_clock` | `SharedBodyContactTests.test_rebounds_can_return_to_passer_and_then_receiver` | 1 |  |
| `test_shared_clock` | `SharedClockTests.test_shared_clock_at_nonzero_match_time` | 1 |  |
| `test_shared_clock` | `SharedClockTests.test_shared_clock_matches_independent_prediction` | 1 |  |
| `test_shared_clock` | `SharedClockTests.test_shared_clock_stops_at_fractional_boundary` | 1 |  |
| `test_touches` | `SoleControlTests.test_sole_braking_from_above_leaves_only_a_friction_limited_residual` | 2 |  |
| `test_touches` | `SoleControlTests.test_sole_drags_a_resting_ball_backwards` |  | 1 |
| `test_touches` | `TouchMechanicsTests.test_closing_limb_after_resolved_contact_is_released_not_passed_through` | 1 |  |
| `test_touches` | `TouchMechanicsTests.test_grazing_closing_below_release_tolerance_is_not_released` | 1 |  |
| `test_touches` | `TouchMechanicsTests.test_running_carrier_stops_at_the_target_with_the_ball_at_his_feet` | 1 |  |
| `test_touches` | `TouchMechanicsTests.test_standing_start_carry_and_turn_reach_the_target_with_the_ball` | 2 |  |
| `test_touches` | `TouchMechanicsTests.test_straight_carry_is_repeated_deliberate_touches_with_retained_control` | 2 |  |
| `test_touches` | `TouchMechanicsTests.test_unstarted_touch_is_revalidated_after_a_contact` | 1 |  |

Why each one fails has **not** been looked into here. Only that both branches fail alike.

## Practice pitch

None. `KnowsWhoseBallItIs` failed for a while during step 2, because it found too few men running with the ball while they went long too often. It passes again; the test wasn't changed.
