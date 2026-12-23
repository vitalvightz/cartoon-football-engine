# Repository organisation: design

**Why:** bugs are hard to find when five files hold 2,000-3,500 lines each and one function is 2,156 lines long.
**Goal:** each file covers one topic, a map says where to look, and the simulation plays out exactly as before.

**Not goals:** changing physics, tuning, speeding up, or fixing the tests that already failed.

## Approaches
1. Tidy only: move reports and benchmarks. Low risk; the god files stay.
2. Also split the files by topic, moving code without rewriting it.
3. Also break up `match` and `PhysicalPlayer`, which changes how they share state.

**Chosen (by the user, 2026-12-23):** all three, in that order, "keeping match results identical after each one".

## Rules
- Files in a package are layered: imports run one way, never in a circle. Helpers used by several files sit low.
- `body`, `ball`, `movement` and `physics` (was `physics_clock`) re-export their names, so `from ball import BallState` still works.
- The connected-body switch lives in one place, `physics.settings.CONNECTED_LEG_GEOMETRY`.
- Tests that replace a function use `tests/swap.py`, which replaces it in every file of the package.
- Tests that read source to check something is absent read the whole package.
- The two unapplied patches in `tools/batch4b/patches` target the old files; they are kept as records.

## Proof after each stage
- `tools/checks/same.py compare` against a recording of the original code: every run identical.
- The full tests give the original list: 486 run, the same 4 failures and 1 unexpected success.
- No 30-match benchmark.
