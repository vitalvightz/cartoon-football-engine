# Goalkeeper — history

[Position checklist and acceptance](../../GOALKEEPER_INTELLIGENCE.md). Historical evidence, not an active instruction to restart work. Read only relevant sections.

## Historical research workflow (completed; do not restart)

1. Read AGENTS.md, the roadmap's current state and this file. Verify the branch/base and overlapping work; keep protected datasets closed.
2. Follow the **Current task** above. Research sections 1–6 in order. Gather evidence as needed within a section; section 6 is the cross-check of the source coverage, not a reason to repeat previous searches.
3. For every checklist ID, record: **finding**, **source/link and relevant section**, **type of evidence** (measured / coaching / inference / unknown), **limits**, **implication for goalkeeper judgement**, and **unanswered question** if any. Reuse valid prior evidence and references. Do not invent rates or treat observations as rules.
4. Save the evidence under its matching heading. Tick research items only when the question is adequately researched for foundational scope, or a limitation and disposition are recorded. A research tick is not proof that the engine implements the capability.
5. After each batch of three research sections (1–3, 4–6), update **Current task / Next action** and commit on the working branch; verify the remote commit. Save audit and implementation checkpoints separately. Leave partial results recorded if blocked. No new PR per section; no merge without approval.
6. After sections 1–6, complete section 7: trace actual implementation, body dependencies, earlier experiments and tests against the research. Record each item as already handled/validated, missing and testable, deferred with dependency and resumption condition, or not applicable with reason.
7. Before section 8, propose a minimal implementation plan with pre-written expectations and request approval. Do not modify runtime during research. Run targeted tests before proportional regression, visual and CPU checks. The 110% cumulative gate uses the existing reference, not a new baseline.
8. Update the roadmap/map as appropriate. Apply the binding completion gate before asking to advance to another foundational position. No specialist roles until the foundational pass is complete.

## Checkpoint log

- 31 December 2026 — Created the ordered working research record. All checklist items open pending evidence; previous informal findings retained only as investigation leads. Next: section 1.

- 31 December 2026 — Sections 1–3 recorded (17/46 foundational checklist items addressed, with limitations). Verified core FIFA sources and Murphy abstract; outstanding secondary leads reserved for section 6. Next: sections 4–6, then commit. No runtime changes.

- 31 December 2026 — Sections 4–6 recorded; 32/46 items addressed. Verified core original study abstracts and FIFA published match analyses; excluded unverified secondary claims. Next: section 7 architectural audit. No runtime changes.

- 31 December 2026 — Section 7 code/architecture checkpoint: shared vision, arrival, risk, decision and possession reused; ball-relative keeper reference interacts with alternatives, not an automatic script. Identified proof gaps, physical-authority deferrals; 37/46 items assessed, 7.4 remains open for recurring controlled evidence. No runtime code modified.

- 31 December 2026 — A–D controls completed: 128 live starts + 16 matched lane-closure replays, static causal checks. Checklist 38/46 assessed; Section 8 remains open. D-first proposal, C independently conditional. No runtime changes, PR or merge.

- 31 December 2026 — Approved D implemented with relative keeper exposure within existing near-goal loss value; 128 paired controls, 65/65 and updated choice harness, 106.0% full CPU. A/B preserved; C reviewed and paused. [Validation](../../experiments/goalkeeper/D_VALIDATION.md).

- 31 December 2026 — Approved C implemented, 48 additional controls + 24 short closure/abandonment replays, all 128 originals preserve first actions; 65/65 and C/D same-session CPU 106.8%/104.9%. C retained as judgement only. 45/46 assessed; final 8.4 comparison disposition and foundational review remain. [Evidence](../../experiments/goalkeeper/C_VALIDATION.md).

- 31 December 2026 — User approved C, retained D and explicitly accepted the foundational evidence. Compared A–D with verified football research, closed 8.4 (46/46) and recorded resumption conditions. Goalkeeper development paused; merge authorised after checks. Centre-back awaits handoff.

- 31 December 2026 — PR review identified replay inspection dropping tracked inputs from checkpoint reconstruction. Corrected diagnostics only: capture notes while the actual track is being run, verify actual holder/ball/other-player coordinates at every captured thought; reran D/C closure and abandonment only. Revised evidence confirms the same qualitative C conclusion; no runtime changes or new experiments. [Corrected revision evidence](../../experiments/goalkeeper/C_VALIDATION.md#review-correction--actual-tracked-revision).
