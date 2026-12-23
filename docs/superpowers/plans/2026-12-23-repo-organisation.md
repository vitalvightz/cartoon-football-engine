# Repository organisation: plan

> Worked through in one session with superpowers:executing-plans.

**Spec:** `docs/superpowers/specs/2026-12-23-repo-organisation-design.md` (its rules and proof apply to every task)

## Review focus
- Replacing a function in a test must reach the file that uses it, or the test checks nothing.
- "This word is absent" source checks must read the whole package, or they pass on an empty file.
- Scripts must run from the repository root after moving.
- Workflows must name the new paths.
- Setting the connected-body switch on the old module must fail loudly, not silently do nothing.

- [x] **1. Baseline:** `tools/checks/same.py`, recorded on the original code.
- [x] **2. Tidy:** reports to `docs/`, benchmark scripts to `benchmarks/`, their data to `benchmarks/results/`, tests to `tests/`; fix paths, links and workflows. Prove, commit.
- [x] **3. Split** `body`, `ball`, `movement`, `physics_clock` into packages; every top-level statement moves unedited. Prove, commit.
- [x] **4. Split the two test files** by class; the same 486 tests are found. Prove, commit.
- [ ] **5. `PhysicalPlayer`:** methods grouped by topic. Prove, commit.
- [ ] **6. `match`:** shared variables become one state object; nested functions move to `match/` by topic. Prove, commit.
- [ ] **7. Map:** `README.md`, `CLAUDE.md` paths. Push.
