# Computing optimisation history

Historical and case-specific evidence migrated from the testing standard. Dates, pre-registered criteria, results, uncertainties and rejected variants are retained; they are not current status unless the [roadmap](../../MASTER_ROADMAP.md) says so. For numbered scientific sources and rated anchors see [attribute calibration](../../ATTRIBUTE_CALIBRATION.md#sources); for B1–B8, P1–P6 and current measurements see [benchmarks](../../BENCHMARKS.md); for permanent rules see [testing standard](../../TESTING_STANDARD.md).

### Computing cost cut with play unchanged

Software, no rating (29 December 2026). Expected: 110% of the tenth version (`4859ec6`) or less, and every frame and event the same as before, bit for bit.

| | Before (`76d98be`) | Now | Verdict |
|---|---|---|---|
| Cost, 40 minutes of play | 111.1% | **99.5%** | passes |
| Matches of 60 s with every frame, event and count of thoughts the same (seeds 3700001 to 3700064, two kinds of side) | | 64 of 64 | passes |
| Practice tests | | all 52 pass | passes |

- **What went:** a player no longer works out how to explain himself in a run nobody can look into (`explains`; the page and the viewer still do); what losing the ball in each place costs is remembered while only opponents move in his head; so is how far each place is from both goals; and undoing a pictured move copies less.
- **The count itself was mended.** `compare.py --cost` timed one brain for some 15 s, then the other, on a machine whose speed drifts by up to a quarter. Now they take turns match by match. The same brain against itself: 100.5%. The older counts of 107% to 118% carried that drift; the limit has not moved.
- `test_a_moment_is_put_back_exactly` now also checks that what is remembered is never out of date. A version that forgets to forget fails it.
