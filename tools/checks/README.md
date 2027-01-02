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
| `collisions.py [ROOT] [-n SEEDS] [-from SEED] [-only BLOCK,..]` | who falls when two players meet, by rating, body, speed and direction, and in barges and shielding. One block (`ratings`, `single`, `bodies`, `contests`, `league`) takes one to three minutes | [results](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/BODY_CONTACTS.md#collisions-between-players) |
| `overlap.py [ROOT]` | how long and deep arms sink into bodies in shielding, jostling and barges, over 24 starts | [results](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/BODY_CONTACTS.md#arms-sinking-into-bodies) |
| `shielding.py [ROOT]` | whether strength holds ground, shielding and face to face, over 64 starts | [limits](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/testing/BODY_CONTACTS.md#strength-in-shielding) |
| `slip.py GRIP UNEVEN` | slips in flat-out stops and cuts | 1 slip at .97 grip, 8 at .7 |
| `same.py record FILE`, then `compare FILE` | whether matches, physical runs and body scenes are exactly as before | |
| `baseline.py record`, `check`, `outcomes`, `compare`, `passages` | how the Python engine behaves, for the C++ one to be held to ([historical migration plan](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/superpowers/plans/2026-12-23-cpp-migration.md)); data in `tests/data/` | |
| `cost.py spread 22`, `pairs 6`, `crowd 8` | what a tick costs with the full body on (`docs/PERFORMANCE_AUDIT_2026-12-23.md`); after phase 6d of the C++ migration 1.5, .95 and .65 ms | 52, 31 and 19 ms (efe8e3b) |
| `onematch.py . 1` | the statistical match with the body module off | `[1, 1] 3ef1ba38dd35` (same after merging `Mainn`) |

The rest are shared set-up. Drawings: `tools/viz/draw.py`.

## Test and benchmark efficiency

Use these for diagnosis, not to waive the standards in `docs/TESTING_STANDARD.md`.
Existing equivalence, migration, physics and CI checks remain in place.

- First pass: `python -m tools.checks.affected Mainn` suggests topic tests from changes (including the working tree). Shared helpers, native C++, unknown paths and package initializers fall back to full discovery. This is a conservative topic map, not a proof of dependencies; run full discovery and relevant integration checks before merging.
- Strict test report: `python -m tools.checks.test_report run --out /tmp/after.json`. Append test module names for a targeted report. It buffers routine test output, prints failures and counts, and exits nonzero for failures/errors/unexpected successes. JSON includes test IDs, failure signatures, skips, commit, scope and environment.
- Baseline: run the same command on the exact clean base checkout, using the same tool version and environment, with `--out /tmp/before.json`. For a pre-upgrade base, copy the candidate report script outside both checkouts and run it from the base root as `PYTHONPATH="$PWD" python /tmp/test_report.py run --out /tmp/before.json`; this keeps the base clean. After running on a clean candidate, use `python -m tools.checks.test_report compare /tmp/before.json /tmp/after.json --base-sha BASE_COMMIT`. Same test and assertion signature = baseline; changed signature = new/changed. Missing tests, new skips and expected failures are flagged. An unchanged failure is still a failure. A signature is diagnostic evidence, not proof of an identical root cause.
- CI saves unit-test JSON even on failure. On a PR it attempts to retrieve the exact base commit's push artifact, never a nearby commit. Missing, expired or incompatible reports are explicitly unclassified; they do not green-light a failing suite. Historical failures are documented in the testing standard and migration report; do not treat them as a current allowlist.
- Detailed benchmark `run --out /tmp/result.json` retains the existing JSON list and includes commit, clean/dirty status, environment, seed, scenario, action limit and workers. Save files outside the checkout. Compare clean, matched workloads with `python -m benchmarks.benchmark_detailed compare /tmp/before.json /tmp/after.json --base-sha BASE_COMMIT`. Each argument can instead be an extracted artifact directory containing `result.json` shards. The comparison reports changed runs and outcome-count deltas, ignores noisy timings and does not invent pass/fail thresholds. Older reports still work with `summary` but cannot be verified for paired comparison without provenance.

The existing full CI suite, physical smoke, detailed benchmark matrix and sandbox remain independent gates. Ground kinematics also runs on native source changes.

## Seeded native physics properties

Run from the root with the usual C++ compiler. The Engine tests workflow runs
48 fixed cases on every PR and 4,096 on manual dispatch. The Python driver uses the game's
rating mapping and player-row packer once per case. The live steps, poses,
collisions and replay run in C++ against the existing native build.

```sh
python3 -m tools.checks.physics_properties
python3 -m tools.checks.physics_properties --cases 4096 --seed 23 --jobs 4
python3 -m tools.checks.physics_properties --seed 23 --case 17
```

A case is determined by seed and index, independent of sweep length and worker
count. The driver reports a digest in case order for same-build comparisons.
A failure prints its first violated rule and a replay command. The JSONL
report records every failed configuration and command in input order. CI
uploads it on failure. Locally it defaults to
`tools/checks/__pycache__/physics-failures.jsonl`; use `--report` to save a
particular run. Replay on the same revision and compiler.

The universal rules cover rigid limb lengths and joint limits, first contact
and turf penetration, gravitational and contact impulses, and energy. The
software checks cover finite state, step completion and repeatable traces.
Ratings vary the inputs and carry no expected performance. Active gait is
checked for anatomy and stability. Its muscles can add energy, so the passive
energy checks apply to the ball in vacuum, including its gravitational
potential, and to an isolated impact after subtracting work from the prescribed
moving surface. Windy flight is checked for stability and turf clearance.
The moving capsule uses a posed shin with uniform radius for an independent
geometric oracle. This complements the existing random multi-contact solver
test and body-overlap scenes, which still exercise tapered shapes and coupled
player collisions.


## First-divergence diagnosis

For an existing visual scene, record full frames before a change and compare
afterwards using the same environment:

```sh
python3 tools/checks/same.py trace-record /tmp/scene.json sprint_clip
python3 tools/checks/same.py trace-compare /tmp/scene.json sprint_clip
```

Reports the first differing recorded frame, time, player or ball field and
both values. Frame indices are zero-based, not necessarily engine tick IDs.
Comparison is exact, like the existing equivalence check; it is not a realism
benchmark or proof of root cause. Only scene frames are supported, not full
match traces. Existing record/compare commands and gameplay are unchanged.

For more context at the first differing frame, append `--details` to
`trace-compare`. This prints every changed recorded field at that frame
only, including available gait, balance, player and ball state. It does
not reconstruct unrecorded forces or internal solver state.

For visual investigation, use the existing renderer on each checkout,
for example `python3 tools/viz/draw.py strip sprint_clip /tmp/candidate.png`.
Use separate output names for base and candidate. The existing solid
renderer also shows contact pushes in supported two-player scenes.
No automatic rendering or gameplay instrumentation is added.
