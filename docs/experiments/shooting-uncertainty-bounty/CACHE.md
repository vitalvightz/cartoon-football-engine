# Numerical reuse checkpoint — validated numerical reuse; independent review pending

The first expected-value candidate passed fixed CPU at 107.55%, but cost 6.28% more total thinking CPU than the same-session combined baseline. Profiling 12 ordinary native 25s simulations (fresh seeds 8621001..12) found 134,558 uncertain goalkeeper shot calls, 133,657 inside Moment::worth. 119,781 (89.62%) of those had the same exact five-value scene key as the preceding call observed at the same Moment address; 123,203 of all calls (91.56%) matched one of the previous eight call keys. These are measured repetition counts, not measured cache-hit rates, because a stack address can be reused.

A scoped experiment reuses only the goalkeeper lane-openness factors inside the existing Moment. Key contains ball x/y, keeper x/y, keeper positional variance; these are exactly the input values on which the four fixed keeper-only ray calculations depend. Finishing and hurry still determine aiming accuracy separately; all other defenders are evaluated exactly as before. Key comparison makes moves/undo/re-imagine safe without adding tactical rules or changing uncertainty. No new global memory or perception.

Native regression verifies exact same Moment value with cache hit/miss after outfield moves, keeper moves, undo, changed variance and changed ball position. It passed, including the original uncertainty, tackle, leg, keeper and decision checks. Fresh full defined-field trace parity and full repeated CPU gate are required before retaining the cache. The original candidate's 320 paired ordinary run is underway; cache must match the original runtime, not improve results by numerical accident.

High-quality footage of two directionally opposite judgment changes and a fully live retained shot control was delivered. No merge or performance-improvement claim.

## Full same-session repeat gate — passed

96 identical 25s starts/version, 2,400 simulated seconds each, interleaved four builds on fixed CPU6. Reference 66.193214s, Mainn (#183/#184) 69.823472s, original expected value 72.895922s, exact memo 70.575878s. Fixed ratios 100.000%, 105.4843%, 110.1260% (**fails**), 106.6210% (**passes**). Memo saves 2.320045 CPU seconds, 3.182% of entire uncached candidate thinking time, 3.505 percentage points against fixed baseline. Remaining same-session added cost vs Mainn 1.1367 percentage points (1.078% relative). Same thought counts 112,151 cached and uncached. These actual savings, not the 89.62% repeated-key count, determine whole-engine cost.

All 20 full ordinary defined-field SHA256 hashes match; all 32 shadow and 32 live professional trajectories and every complete native menu/aim/option field match exactly (1,249 notes). No stale reuse: exact key and existing Moment lifetime; no cross-thought cache. Full cached 320 per-seed comparison and regression suite still running. Original candidate's full practice suite passed 65/65.

Final 320/320 per-seed ordinary outcome summaries identical, including all rich first40 shot/keeper geometry; full cached 65/65 practice passed. Exact reuse is recommended for retention, subject to independent PR review. No changes to the underlying expected-value calculation.
