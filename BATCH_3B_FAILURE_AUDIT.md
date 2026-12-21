# Batch 3B — failure audit

Source: `benchmark_batch3a_possession.json` and `passing.py` at ee015e9e9072f62ade158c380eace4045bf32959. Recomputed from phase runs, joining actions to telemetry by ordinal within each run. All 47 attempts used non-fallback selection; 39 completed. All eight failures had positive predicted lane margins.

| Scenario | Seed | Distance m | Nearest defender m | Margin m | Final holder |
|---|---:|---:|---:|---:|---|
| Deep | 1 | 9.82 | 7.19 | 5.784 | Opponent |
| Deep | 2 | 4.33 | 5.94 | 4.666 | Opponent |
| Midfield | 0 | 8.62 | 8.94 | 0.371 | Opponent |
| Midfield | 2 | 4.99 | 4.62 | 5.722 | Opponent |
| Attacking third | 0 | 26.36 | 5.50 | 0.500 | Other teammate |
| Attacking third | 0 | 14.82 | 2.05 | 4.719 | None |
| Attacking third | 1 | 4.67 | 5.47 | 6.509 | Opponent |
| Attacking third | 2 | 9.62 | 8.54 | 0.177 | Opponent |

Six opponent holders, one teammate holder, one no holder. Final holder does not identify first contact or failure mechanism. Four of six opponent-holder failures have predicted margins above 4 m. The lane forecast samples four flight fractions, nominal speed and common movement limits; actual pursuit, launch errors and first-touch outcomes may differ. No causal conclusion yet. Audit completion definition separately from intended-receiver success.

Next: replay identical release states, capture actual launch versus nominal, target prediction error, first contact, touch chain, receiver control and defender trajectories. Compare lane predictions with actual contacts for selected and counterfactual candidates using isolated copies of state/RNG. Do not loosen filtering or tune completion until mechanism identified. Expand seeds and retain holdout. Test variable possession timing separately from lane changes. Real-world reference: committed `STATS_BOMB_360_PASS_BASELINE.csv` and `STATS_BOMB_360_PASS_SOURCE.json`, 1602/1684 filtered passes; see `BATCH_3A_RESULTS.md` for definitions and comparability limits. No new simulation or production changes in this audit.
