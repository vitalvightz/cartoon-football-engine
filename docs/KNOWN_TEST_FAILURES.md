# Tests that already fail on `Mainn`

Kept apart from the brain's work, so old failures can't hide new ones. **None of these is accepted.** They belong to the game's body and ball work, not to the practice pitch.

**Counted 28 December 2026** from the `unit-tests` job on `Mainn` (`1b3c7a9`, [CI 52292999393](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52292999393)): 620 tests run, **9 failures**, no errors. Seven more are "expected failures"; those are explained in `TESTING_STANDARD.md`, "Open failures".
Before that day's merges it was 56 (`2cc7e82`); that list is in this file's history at `d4ba101`. Four of the nine were not on it.

**Now eight**, confirmed across [#107 CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52504331320) and [#108 CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/52524534702), and reproduced locally on `Mainn b7b2e75` (29 December 2026, Python unittest, eight targeted tests in 36 seconds). The falling/getting-up continuity test passed in CI after the leg fix. Seven expected failures remain separate.

**The rule:** a branch of ours may not add to this list. Check with
`python3 -m tools.checks.test_report` (`run` writes a report, `compare` sets two side by side), or read the job's log. When one is mended, strike it here with the commit.

| File | Test | On the earlier list |
|---|---|---|
| `test_contacts` | `PlayerContactTests.test_a_held_player_is_slowed_until_let_go` | yes |
| `test_contacts` | `PlayerContactTests.test_a_player_knows_who_is_behind_it_by_memory_and_touch` | **no** |
| `test_contacts` | `PlayerContactTests.test_a_shove_comes_from_a_leg_set_back_and_a_lean` | yes |
| `test_contacts` | `PlayerContactTests.test_leaning_into_a_push_holds_more_ground` | yes |
| `test_contacts` | `PlayerContactTests.test_the_stronger_player_wins_a_sustained_push` | **no** |
| `test_gait` | `GaitTests.test_planted_feet_roll_without_sliding` | **no** |
| `test_gait` | `DirectionTests.test_shuffle_backpedal_and_diagonal_keep_the_feet_apart_and_smooth` | yes |
| `test_touches` | `TouchMechanicsTests.test_standing_start_carry_and_turn_reach_the_target_with_the_ball` | yes |

### Reproduced first failing assertions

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

## Practice pitch

None. `KnowsWhoseBallItIs` failed for a while during step 2, because it found too few men running with the ball while they went long too often. It passes again; the test wasn't changed.
