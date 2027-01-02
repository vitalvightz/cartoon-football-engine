# Tests that already fail on `Mainn`

Kept apart from the brain's work, so old failures can't hide new ones. **None of these is accepted.** They belong to the game's body and ball work, not to the practice pitch.

**Counted 28 December 2026** from the `unit-tests` job on `Mainn` (`1b3c7a9`, [CI 52292999393](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52292999393)): 620 tests run, **9 failures**, no errors. Seven more are "expected failures"; those are explained in [historical open failures](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/PHYSICAL_BENCHMARK_HISTORY.md#open-failures).
Before that day's merges it was 56 (`2cc7e82`); that list is in this file's history at `d4ba101`. Four of the nine were not on it.

**Earlier on 29 December: eight**, confirmed across [#107 CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52504331320) and [#108 CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52524534702), and reproduced locally on `Mainn b7b2e75` (29 December 2026, Python unittest, eight targeted tests in 36 seconds). The falling/getting-up continuity test passed in CI after [the falling-leg merge `989056b`](https://github.com/vitalvightz/cartoon-football-engine/commit/989056b51e25894ad960dc4c7382c2f4e3eb83a1). Seven expected failures remain separate.

**Latest verified baseline:** [Mainn `f13f03d` CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52557413616), 29 December: 692 tests, eight assertion failures, nine errors and seven expected failures. The lean-into-push check now passes; the solid-body speed check is the eighth failure. [#109 CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52560575972) on the same base ran 693 tests with the identical failures and errors, including the added passing reporting test. The nine errors are listed below; they predate the reporting follow-ups and are not accepted.

**The rule:** a branch of ours may not add to this list. Check with
`python3 -m tools.checks.test_report` (`run` writes a report, `compare` sets two side by side), or read the job's log. When one is mended, strike it here with the commit.

| File | Test | On the earlier list |
|---|---|---|
| `test_contacts` | ~~`PlayerContactTests.test_a_fall_and_getting_up_are_continuous`~~ passes after [`989056b`](https://github.com/vitalvightz/cartoon-football-engine/commit/989056b51e25894ad960dc4c7382c2f4e3eb83a1) | **no** |
| `test_contacts` | `PlayerContactTests.test_a_held_player_is_slowed_until_let_go` | yes |
| `test_contacts` | `PlayerContactTests.test_a_player_knows_who_is_behind_it_by_memory_and_touch` | **no** |
| `test_contacts` | `PlayerContactTests.test_a_shove_comes_from_a_leg_set_back_and_a_lean` | yes |
| `test_contacts` | ~~`PlayerContactTests.test_leaning_into_a_push_holds_more_ground`~~ passes since `50ed837` | yes |
| `test_contacts` | `SolidTests.test_no_body_is_moved_further_in_a_tick_than_it_was_going`: **new from that change**, below | **no** |
| `test_contacts` | `PlayerContactTests.test_the_stronger_player_wins_a_sustained_push` | **no** |
| `test_contacts` | `PlayerContactTests.test_an_off_centre_hit_turns_a_player_and_boots_stop_it`: **new from `physics/arm-overlap`**, accepted by the user as a known limitation (29 December 2026), limit unchanged ([why](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/BODY_CONTACTS.md#arms-sinking-into-bodies)) | **no** |
| `test_gait` | `GaitTests.test_planted_feet_roll_without_sliding` | **no** |
| `test_gait` | `DirectionTests.test_shuffle_backpedal_and_diagonal_keep_the_feet_apart_and_smooth` | yes |
| `test_touches` | `TouchMechanicsTests.test_standing_start_carry_and_turn_reach_the_target_with_the_ball` | yes |

**The new one** (`claude/happy-fermi-eqonoz`): a part moves at 22.035 m/s, limit 22.0. Two fallen, tangled bodies spring apart, an old fault that this crash now happens to reach. Over 400 crashes it is no commoner (16 runs and 26 ticks, before 20 and 40), but the worst single jump was larger (90 m/s, before 47). Not accepted and the limit not raised; it belongs with the fallen-body contacts.

Why each of the others fails has **not** been looked into here. Whether the four new ones came with a merge or show only on the CI machine isn't known either.

**Earlier passed but checked little (now errors on the latest baseline):** `test_body_shape` `SpineTests.test_a_hurt_neck_is_held_as_a_head_is` compares two poses that are the same whatever is hurt, because a live player's hands are kept from the last tick. It did so on `Mainn` too. Its head-on run went from 14 to 22 km/h, as equal players now often stay up at 14; what it asserts is unchanged.

### Earlier baseline: reproduced first failing assertions (`b7b2e75`)

| Test | Actual versus expected |
|---|---|
| Held player released | 1.635 m travel, expected >1.780 m |
| Awareness of player behind | Braced/memory case 20.438 m final x, expected <20.393 m |
| Shove from back leg and lean | Fixed-bar young-adult peak 303.9 N, expected 233–291 N |
| Lean into push | 0.437 m difference measure, expected >0.509 m |
| Stronger player sustained push | Equal-strength player falls at 1.529 s, expected no fall |
| Shuffle/backpedal/diagonal | Foot point reaches 75.4 km/h, limit 72 km/h |
| Planted feet | 5.70 mm sole-point displacement per tick for 1.99 m player, limit 1.5 mm |
| Standing-start carry/turn | Skill 55 carry does not reach target |

These are reproducible behavioural/physical assertions, not failures caused by GitHub installation or reporting. The underlying causes are not yet isolated. No tolerance or rating was changed. Contact/bracing, gait/sole and carry are separate investigations; body development remains paused pending the Unreal comparison.

### Errors on the latest baseline (`f13f03d`)

- `test_a_hurt_neck_is_held_as_a_head_is (tests.test_body_shape.SpineTests.test_a_hurt_neck_is_held_as_a_head_is)`
- `test_a_brave_man_flinches_the_same (tests.test_flinch.FlinchTests.test_a_brave_man_flinches_the_same)`
- `test_nothing_that_is_no_shock_makes_him_flinch (tests.test_flinch.FlinchTests.test_nothing_that_is_no_shock_makes_him_flinch)`
- `test_the_head_goes_a_fifth_of_a_second_after_the_strike (tests.test_flinch.FlinchTests.test_the_head_goes_a_fifth_of_a_second_after_the_strike) (kmh=80)`
- `test_a_brave_man_flinches_the_same (tests.test_guard.GuardTests.test_a_brave_man_flinches_the_same)`
- `test_nothing_that_is_no_shock_makes_him_flinch (tests.test_guard.GuardTests.test_nothing_that_is_no_shock_makes_him_flinch)`
- `test_the_head_goes_a_fifth_of_a_second_after_the_strike (tests.test_guard.GuardTests.test_the_head_goes_a_fifth_of_a_second_after_the_strike) (kmh=80)`
- `test_worse_danger_moves_them_further_but_no_sooner (tests.test_guard.GuardTests.test_worse_danger_moves_them_further_but_no_sooner)`
- `test_a_man_down_guards_his_head_from_the_boots (tests.test_limbs.LimbTests.test_a_man_down_guards_his_head_from_the_boots)`

Seven flinch/guard errors report `ValueError: Time outside forecast`; the neck and downed-player tests report `StopIteration`. No cause or tolerance change is proposed here.

## Practice pitch

None. `KnowsWhoseBallItIs` failed for a while during step 2, because it found too few men running with the ball while they went long too often. It passes again; the test wasn't changed.
