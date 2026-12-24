# Body checks

Working scripts behind the figures in `docs/PHYSICS_AUTHORITY_AUDIT.md` and `docs/PERFORMANCE_AUDIT_2026-12-23.md`. Run from the repository root. Each takes about a minute or less and uses up to 4 processes. Nothing here is used by the engine.

| Script | What it measures | Last figures (a208eb7) |
|---|---|---|
| `deep.py` | how deep bodies go into each other in run-ins and slides | over 8 cm for 1.25 s, deepest 16 cm |
| `fast.py` | frames with a body part over 20 m/s across 25 scenes | 33 frames, fastest 28 m/s |
| `pilevar.py` | the same for 20 pile starts | 20 frames, fastest 34 m/s |
| `solid.py [-only TEXT] [-hz N]` | 45 collisions: depth, bones passing through, momentum, energy, limb speeds, posts, ball. All of them take about 3 minutes, so use `-only` | trunks 8.2 cm deep at most, 10 bones through (133 before) |
| `crouch.py` | low crouches after a clip | 4 of 14 over .3 s, longest .46 |
| `knocks.py` | sideways knocks: recovered or fell | falls at 3 m/s |
| `slip.py GRIP UNEVEN` | slips in flat-out stops and cuts | 1 slip at .97 grip, 8 at .7 |
| `same.py record FILE`, then `compare FILE` | whether matches, physical runs and body scenes are exactly as before | |
| `baseline.py record`, `check`, `outcomes`, `compare`, `passages` | how the Python engine behaves, for the C++ one to be held to (`docs/superpowers/plans/2026-12-23-cpp-migration.md`); data in `tests/data/` | |
| `cost.py spread 22`, `pairs 6`, `crowd 8` | what a tick costs with the full body on (`docs/PERFORMANCE_AUDIT_2026-12-23.md`); after phase 6d of the C++ migration 1.5, .95 and .65 ms | 52, 31 and 19 ms (efe8e3b) |
| `onematch.py . 1` | the statistical match with the body module off | `[1, 1] 3ef1ba38dd35` (same after merging `Mainn`) |

The rest are shared set-up. Drawings: `tools/viz/draw.py`.
