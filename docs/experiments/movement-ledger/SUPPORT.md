# Current support before a possible turnover

The corrected build keeps the existing duty when the team last had possession and the projected opponent contact is later than the sample. During that interval the player can anticipate the danger in tactical value but cannot treat an opponent as already having taken possession when pricing his own position. This correction was motivated by the [slow-ball regression](RUNS.md#regression-and-correction). The native choice checks and all three existing loose-ball tests passed. The serial [CPU comparison](cost-support.txt) measured 102.5% of 4859ec6 across the fixed 96 starts.

| Independent shadow group | Mean path gap, m | Longitudinal travel, m | Reversal, m |
|---|---:|---:|---:|
| Transition accepted | 7.26 | 55.33 | 37.05 |
| Transition corrected | 6.50 | 49.16 | 31.26 |
| Settled accepted | 7.89 | 49.30 | 32.65 |
| Settled corrected | 7.34 | 45.85 | 27.79 |

All 98 development passages were replayed. The six named cases have [separate control, first candidate and corrected traces](results.csv) checked for exact agreement between the native and diagnostic runs. The 14 full-team cases show mixed transfer. Transition CB reversal decreased from 45.26 to 40.38 m. Settled reversal increased from 31.46 to 33.95 m. In #1008 the two individually substituted CBs have path gaps of 18.60 and 10.37 m against 15.88 and 4.70 m. In a full-team replay of the same passage the closest defender's mean distance to the carrier's ball increased from 3.36 to 4.28 m while distance to the two goal-nearest opponents decreased from 4.50 to 4.34 m. The problem of deciding when to move out to meet the ball remains.
