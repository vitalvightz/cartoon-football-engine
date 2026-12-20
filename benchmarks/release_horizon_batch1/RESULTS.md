# Batch 1 release-clearance results

Reproduced with `benchmark_release_horizon.py 6 original 36 120` on the local Windows host. Six fixture/seed pairs were used, up to four physical passes per pair; the runs produced 21 passes per variant.

| Clearance variant | Completed | Completion | Mean nearest-defender distance | Mean selected pass distance | Runtime |
|---|---:|---:|---:|---:|---:|
| Original clearance | 18/21 | 85.71% | 14.358 m | 14.881 m | 22.886 s |
| Expanded 36 ticks | 18/21 | 85.71% | 14.358 m | 14.881 m | 22.992 s |
| Expanded 120 ticks | 18/21 | 85.71% | 14.358 m | 14.881 m | 25.073 s |

Pass receiver and distance selection signatures were identical across all three variants. Expanded 36 ticks added no measurable runtime cost at this sample size and kept the broader body clearance check. The 120-tick variant had no completion or selection improvement and was 2.081 seconds slower than 36 ticks across these runs. Retain 36 ticks; 120 ticks is not adopted.

## Legacy regression

Current 30-match legacy run: 24,435 passes, 21,264 completed, 87.02% accuracy. The pre-Batch-1 30-match baseline was 87.02% (from the preceding CI realism run). Aggregate accuracy is unchanged. Batch 1 changes the bounded physical clearance path; it does not alter the legacy pass path.

## Limitations

This is a bounded four-pass-per-case sample, not a broad match calibration. Runtime is host-specific. The comparison establishes that 120 ticks did not help this sample; it does not establish equivalence for every fixture, seed, or defensive configuration.
