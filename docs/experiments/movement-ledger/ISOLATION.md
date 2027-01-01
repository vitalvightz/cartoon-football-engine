# High pressing and the first decision in 1008

Review of 3fa55a4. No playing code, tactics, ratings or acceptance tests changed. The 105 starts reuse the first 105 saved seed pairs from the fresh comparison. This is a diagnosis on known evidence. The old 320-match experiment was not rerun.

## Tactical question

The [manager plan](../../PLAYER_INTELLIGENCE_1_MANAGER.md) separates line height from pressing. The [team plan](../../PLAYER_INTELLIGENCE_2_TEAM.md) asks what teammates already cover and records the cost of weakening shape globally in section 2.2. The [map](../../PLAYER_INTELLIGENCE_MAP.md) records an inward pull from nominal places. The [CB specification](../../CENTRE_BACK_INTELLIGENCE.md) asks the player to weigh central protection against supporting teammates and tracking runners. The earlier [tactical audit](../../TACTICAL_INTELLIGENCE_AUDIT.md) investigated a different pressing selector. The current C++ uses belongs for height, im.taste[1].loss for how much winning possession matters, and Places for what is left open. No fixed number of pressers is selected here.

## What changed high up the pitch

Across the matched 105, when an opposing outfielder controlled the ball in their own third, the nearest defender was 7.83 m away in the benchmark and 8.95 m away in the candidate. Within 3 m fell from 16.0% to 11.9%. On uninterrupted one-second carries the gap shrank by 0.45 and 0.79 m respectively. These are actual positions. The closer player can change, and the last measure excludes dispossessions.

[Decision comparisons](high105.csv) use the candidate's own perceptions, separately from those frame measurements. After 15 seconds, with the perceived ball beyond 70 m and an opposing holder, each outfielder who believes he is closest reruns without_it on copies of his mind and race estimates. No restart or ball in hands. Each alternative keeps the same perception, choice epoch, skill, commitment and random keys. Only the original branch plays on. All 105 match rows and all 315 third-level rows reproduced the saved candidate. The measurements below cover 6,846 decisions, including mistaken beliefs. They count intentions, not executed tackles.

| One calculation changed | Choices changed | Contest choices | Change in planned approach, m |
|---|---:|---:|---:|
| Unchanged candidate | 0 | 179 | 0 |
| Teammates coast as before | 148 | 180 | −0.00004 |
| Marked opponents coast as before | 181 | 181 | −0.00005 |
| Original positional price with isolated outcomes | 363 | 175 | +0.004 |
| Offer direct approach and screen at sprint only | 767 | 185 | −0.017 |
| Restore leaked delay credit only | 190 | 351 | +0.090 |

Planned approach is the reduction in distance to the current perceived ball after 1.6 s along Way, before another decision. It is a directional check, not predicted separation from a moving opponent. Intervals in the table file resample the 105 matches as clusters. The old price arm changes the pricing formula only. The leak arm calculates the delay from the direct sprint as the original menu did and passes it to the tackle while keeping the current architecture.

The biggest local change came from removing a false benefit. The old tackle inherited the preceding sprint's credit for slowing the carrier. In the imagined tackle he either wins possession or is beaten. He cannot also be counted as still screening. Restoring that credit switched [172 decisions in 79 games](switches105.csv) into challenges. Median internal win estimate was 3.24%, and 151 were below 25%. The estimate is W.duel times steals adjusted for competing teammates, not an observed success rate. The body checks lunge separately. For example, seed 9627102 at 51.117 s, slot 10, changes from running to (74.53, 20.01) to challenging 4.19 m away with a 1.54% estimate.

This explains fewer attempted close challenges in the decision menu. It does **not** explain the entire 1.12 m difference. Beyond 6 m only five extra contest decisions appeared in 4,586 looks. Removing the run option reduced mean approach there from 0.930 to 0.881 m. The player can start too far away before he recognises a carrier. The remaining question is where the first presser was while possession was changing. The experiment holds those earlier decisions fixed. Keep the isolated outcome fix. Neither a blanket pressing bonus nor reducing the whole formation price is justified.

## What CB2 misunderstood

At 0.083 s in [1008](roles1008.csv) the ball is airborne at (95.16, 37.66). CB2 sees (95.20, 37.66). The ball travels out towards y=60.9 by 5 s. His professional counterpart moves out with it. The model values returning inside from (41.04, 47.72). This passage starts with no pre-roll, so later memory and initial uncertainty matter.

The [price breakdown](slot1008.csv) reproduces both prices within 0.000001. Both opponent forecasts refer to the same possible contact at 2.503 s. They each have half weight. At contact the inward run puts him at (33.00, 39.35). He is still 19.24 m from the far full-back place (33.01, 20.11). Because the nearest alternative is 21.91 m away, he receives a reduction of 0.001866 in his total price for improving that remote gap. His partner's nominal position accounts for another 0.001924 difference. The entire raw winning margin is just 0.000175. The price rewards being less distant from several gaps even if he cannot protect them all at contact.

| Isolated change to CB2's defensive forecast | First destination | Mean path gap, m | Final y, m |
|---|---|---:|---:|
| None | 30.66, 36.90 | 19.98 | 39.31 |
| Remove far full-back role at first look | 40.75, 47.87 | 5.97 | 58.39 |
| Remove partner role at first look | 36.17, 46.58 | 20.07 | 36.24 |
| Remove both at first look | 36.17, 46.58 | 20.07 | 36.24 |
| Remove far full-back role throughout | 40.75, 47.87 | 5.97 | 58.39 |
| Remove both throughout | 36.17, 46.58 | 6.00 | 59.71 |

The professional finishes at y=64.8. These are complete 11.8 s replays. Removing a role zeros its generic contribution and recomputes the reference for every option. No body, runner, formation anchor or specific marking term is removed. This isolates a sufficient cause of the initial turn. The interaction with the partner role shows why simply deleting distant positions is unsafe. Earlier 10 m clipping worsened penetration. Preserve the incentive to recover open space and separately examine whether one player can credibly protect it in time.

## Reproduction

From the candidate root use isolate_press.py with an empty temporary destination. Run press105.py with that destination first on PYTHONPATH followed by the checkout and give it the destination as a log directory. Save stdout to a CSV. Run high_summary.py on that CSV in this directory. The parallel batch uses practice.lab.many. In switches105.csv the pace field for a contest contains its internal win estimate.

For 1008 use the existing settled replay setup with IDS=1008 and separate output folders. Use slot.py on a new temporary copy and slot_summary.py on the replay stderr. Compare native hashes with the original. Use role_probe.py to prepare a different copy and the normal dual and preview world tracing patches. Set OMIT to each mask 0, 16, 8, 24, 17, 25 and name the folders check followed by the mask. Bit zero extends beyond the opening look and bits three and four remove the corresponding formation terms. Run role_summary.py on the parent folder containing these and the carrier traces. The unmodified replay checks identical trajectories. Pass the six trace folders in the order above to viewer.py.
