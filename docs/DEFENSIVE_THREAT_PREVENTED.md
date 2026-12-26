# Defensive threat prevented (DTP)

Proposal only; no gameplay or rating changes.

For each meaningful attacking decision snapshot S, estimate V(S) = sum over mutually exclusive legal actions a of P(select a|S) * P(success|a,S) * value(a). Include retain/carry/shot alternatives where supported; use compatible expected possession values, not mixed units. DTP_i = V(S without defender i's interception influence) - V(S). Recompute selection and success probabilities, preserving legal offside state and other players' positions. This measures marginal influence, not tactical correctness.

Reuse existing trajectory, reach, orientation, reaction, fatigue and perception models; distinguish attacker perception from actual defender reach. Start with passes; extend to shots/carries only after validation. No new RNG or gameplay changes. Sample once per decision, deduplicate repeated states; keep per-opportunity average and exposure count separate from cumulative totals. For overlapping defenders evaluate coalition marginal contributions (exact for small groups, deterministic sampled Shapley otherwise), reconcile to collective prevention; retain signed effects. Keep actual tackle/interception rewards separate and test overlap before rating integration. Benchmark runtime and compare against unchanged seeded gameplay.

## Acceptance scenarios
- Dangerous lane vs harmless lane; equal alternative available; two overlapping defenders; slow or fatigued defender; wrong orientation; high vs ground ball; legal vs offside receiver; identical repeated snapshots; interception overlap; cover abandonment; mirrored pitch; no defenders; probabilities normalized; team credit reconciliation. Compare realistic tactical alternatives before labeling positional errors. Validate against tracking evidence and independent match seeds before choosing a V8 coefficient.

## Sources
- Cascioli et al., Quantifying Off-Ball Defensive Impact through Cover Shadows (2025), https://lirias.kuleuven.be/retrieve/799f6a67-e48b-43c5-92a8-0f722d32951e — counterfactual threat, pass selection and completion.
- Kothari (2021), Quantifying Defence: Pass Prevention and Shot Prevention, https://analyticsfc.co.uk/blog/2021/04/26/quantifying-defence-pass-prevention-and-shot-prevention/ — pitch control and trajectory-based prevention.
- Space and Control in Soccer (2021), https://doi.org/10.3389/fspor.2021.676179 — spatial control and value.
- Rating Player Actions in Soccer (2021), https://doi.org/10.3389/fspor.2021.682986 — off-ball valuation and tactical limitations.
- Offside Control (2025), https://doi.org/10.1016/j.chaos.2025.116445 — offside-related pitch control.

The proposed aggregation and attribution rules are engineering hypotheses, not validated coefficients.
