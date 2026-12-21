# Batch 2 diagnostic: 100 physical passes vs StatsBomb 360

Run: `python benchmark_compare_360.py --attempts 100`. Runtime was **150.20 s** (0.666 attempts/s) across 27 varied fixture/seed matches. All attempts came from naturally occurring match states; none used constructed pressure placements.

## Real-world reference, independently bucketed

From the committed filtered CSV: **1602/1684 completed (95.13%)**.

| Nearest visible opponent | Attempts | Share | Completion | Mean pass distance |
|---|---:|---:|---:|---:|
| 0-2m | 315 | 18.71% | 279/315 (88.57%) | 12.11 m |
| 2-4m | 551 | 32.72% | 520/551 (94.37%) | 13.45 m |
| 4-6m | 350 | 20.78% | 340/350 (97.14%) | 13.92 m |
| 6m+ | 468 | 27.79% | 463/468 (98.93%) | 15.40 m |\n
## Engine sample

| Nearest defender | Attempts | Share | Completion | Mean pass distance | Mean launch speed |
|---|---:|---:|---:|---:|---:|
| 0-2m | 0 | 0.00% | 0/0 (0.00%) | 0.00 m | 0.00 m/s |
| 2-4m | 5 | 5.00% | 3/5 (60.00%) | 16.11 m | 9.63 m/s |
| 4-6m | 3 | 3.00% | 1/3 (33.33%) | 3.60 m | 6.51 m/s |
| 6m+ | 92 | 92.00% | 83/92 (90.22%) | 15.92 m | 9.55 m/s |\n\nOverall engine completion: **87/100 (87.00%)**. Direction totals: backward 64, forward 23, sideways 13. First contact was the intended receiver on 87 passes and an opponent on 11; 87 passes ended in successful reception. Failure categories are in the raw JSON.\n\n## Comparison and causes\n\nThe engine has no attempts in 0–2 m, only 8% within 2–6 m, and 92% at 6 m or more. StatsBomb has 18.70% in 0–2 m and 20.78% in 4–6 m. This is primarily a sampling/selection difference: the engine’s pass selector screens release clearance and lane risk before attempting a pass, while StatsBomb records attempted ground passes including risky ones. Engine outcomes therefore do not sample the same pressure distribution. The engine’s nearest-defender distance uses full simulation state; StatsBomb uses only visible 360 freeze-frame opponents.\n\nThe engine’s 87.00% aggregate completion is below the StatsBomb 95.13%, but this raw aggregate is not a calibrated apples-to-apples comparison. The engine’s 2–4 m bucket is only five attempts (60% completion), and 4–6 m has three (33.33%); these are too small for stable estimates. Pass selection also yields 64 backward passes out of 100. StatsBomb completion means no recorded event outcome; engine completion means the intended teammate retained control. StatsBomb has no direction in this derived CSV, so direction is reported for engine only.\n\n## Existing benchmark context and limits\n\nBatch 1’s bounded 21-pass release sample completed 18/21 (85.71%), which is close to the current 100-pass engine aggregate (87.00%) but differs in fixture/seed selection. The StatsBomb 360 source reference has 1,684 rows across three Euro 2020 matches. Neither sample is population-wide. This benchmark does not justify changing engine behavior; it identifies pass-eligibility and pressure-distribution as the main causes of aggregate discrepancy. Results should be reviewed before any 250- or 1,000-attempt scale-up.\n