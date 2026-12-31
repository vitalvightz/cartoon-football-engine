# Physical development guide

Binding for physical body, ball and solver changes, alongside [AGENTS.md](../../AGENTS.md) and the [testing standard](../TESTING_STANDARD.md). Read only the relevant [sandbox guide](../SANDBOX_GUIDE.md) section and benchmark. Physical work remains subject to the [roadmap](../MASTER_ROADMAP.md#current-development-state) approval gate.

- Practical contact-overlap guidance: up to 1 cm is generally acceptable; brief 1–3 cm may be acceptable for soft-tissue compression; greater overlap in very rare complex collisions may be deferred if it has no meaningful visual/gameplay impact. These are not rigid numerical limits.

- Before writing physics mathematics, look for an established algorithm in research or maintained libraries. Check licences for code/assets, cite sources in code, and borrow the algorithm rather than the dependency. If none fits, explain why. Measured humans establish realism; outside simulators check mathematics only (see [library experiments](../../benchmarks/physics_library/README.md)); identify assumed parameters.

- Keep external physics libraries out of runtime. Exceptions require approval, licence check, repeat-run determinism and a 22-player timing on the target machine.

- Test new solvers/force laws in `benchmarks/` against an outside reference before production, with pre-set limits across relevant poses, movements, builds, directions and tick rates. A new spring or light-part contact must add no energy at 120/240 Hz; for contact-law changes report peak force at 120/240/480/960 Hz.

- Prefer native C++ harnesses for large physics sweeps, retaining Python integration/regression tests. Use the shared sandbox (`tools/viz/lab.py` for agents, `tools/viz/sandbox.py` for humans). Discover `list`, `schema`, `metrics` before new scripts; baseline with `--out`, isolate with `ab`, batch with `sweep`, prefer compact JSON. Extend existing backend (`controls.py`, `geometry.py`, `lab.py`) instead of duplicating tooling.

- For physical changes, measure and watch affected scenes (slow motion/multiple angles as needed; whole passages regularly). Investigate visibly unrealistic movement even when tests pass. For new movements compare reference illustrations with engine drawings; use existing rendering tools, only for affected scenes. Time comparable scenes before/after; if over roughly 10% slower, stop and explain what the cost buys. Show speeds in km/h.
