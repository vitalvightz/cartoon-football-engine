# Tests that already fail on `Mainn`

Kept apart from the brain's work, so old failures can't hide new ones. **None of these is accepted.** They belong to the game's body and ball work, not to the practice pitch.

**Counted 28 December 2026** from the `unit-tests` job on `Mainn` (`1b3c7a9`, [CI 52292999393](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52292999393)): 620 tests run, **9 failures**, no errors. Seven more are "expected failures"; those are explained in `TESTING_STANDARD.md`, "Open failures".
Before that day's merges it was 56 (`2cc7e82`); that list is in this file's history at `d4ba101`. Four of the nine were not on it.

**Now 9, not 56** (seen 28 December 2026, later the same day, in a `unit-tests` job on `Mainn`; the table below is still the older list). They are in `test_contacts` (6), `test_gait` (2) and `test_touches`; none is the practice pitch's. The table should be made again from a fresh run.

**The rule:** a branch of ours may not add to this list. Check with
`python3 -m tools.checks.test_report` (`run` writes a report, `compare` sets two side by side), or read the job's log. When one is mended, strike it here with the commit.

| File | Test | On the earlier list |
|---|---|---|
| `test_contacts` | `PlayerContactTests.test_a_fall_and_getting_up_are_continuous` | **no** |
| `test_contacts` | `PlayerContactTests.test_a_held_player_is_slowed_until_let_go` | yes |
| `test_contacts` | `PlayerContactTests.test_a_player_knows_who_is_behind_it_by_memory_and_touch` | **no** |
| `test_contacts` | `PlayerContactTests.test_a_shove_comes_from_a_leg_set_back_and_a_lean` | yes |
| `test_contacts` | ~~`PlayerContactTests.test_leaning_into_a_push_holds_more_ground`~~ passes since `50ed837` | yes |
| `test_contacts` | `SolidTests.test_no_body_is_moved_further_in_a_tick_than_it_was_going`: **new from that change**, below | **no** |
| `test_contacts` | `PlayerContactTests.test_the_stronger_player_wins_a_sustained_push` | **no** |
| `test_gait` | `GaitTests.test_planted_feet_roll_without_sliding` | **no** |
| `test_gait` | `DirectionTests.test_shuffle_backpedal_and_diagonal_keep_the_feet_apart_and_smooth` | yes |
| `test_touches` | `TouchMechanicsTests.test_standing_start_carry_and_turn_reach_the_target_with_the_ball` | yes |

**The new one** (`claude/happy-fermi-eqonoz`): a part moves at 22.035 m/s, limit 22.0. Two fallen, tangled bodies spring apart, an old fault that this crash now happens to reach. Over 400 crashes it is no commoner (16 runs and 26 ticks, before 20 and 40), but the worst single jump was larger (90 m/s, before 47). Not accepted and the limit not raised; it belongs with the fallen-body contacts.

Why each of the others fails has **not** been looked into here. Whether the four new ones came with a merge or show only on the CI machine isn't known either.

**Passes but checks little:** `test_body_shape` `SpineTests.test_a_hurt_neck_is_held_as_a_head_is` compares two poses that are the same whatever is hurt, because a live player's hands are kept from the last tick. It did so on `Mainn` too. Its head-on run went from 14 to 22 km/h, as equal players now often stay up at 14; what it asserts is unchanged.

## Practice pitch

None. `KnowsWhoseBallItIs` failed for a while during step 2, because it found too few men running with the ball while they went long too often. It passes again; the test wasn't changed.
