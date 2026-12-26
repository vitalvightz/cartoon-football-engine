# VAEP integration

Source: https://socceraction.readthedocs.io/en/stable/documentation/valuing_actions/vaep.html

Use socceraction 1.5.3 in an isolated environment. Do not reuse the legacy xG environment. VAEP uses three consecutive actions and predicts scoring/conceding within ten actions.

## Recording audit

- match/passes.py: pass IDs and timestamps exist; failed nonphysical passes can lack endpoints; body part and offside result are not consistently recorded.
- match/shooting.py: shot origin, outcome and body part exist; terminal coordinates are not consistently exported.
- match/duelling.py and duels.py: tackles have defender, attacker, technique and outcome, but only minute-level time and no explicit contact coordinates.
- defending.py: interventions have player, technique and outcome, but lack exact time and coordinates.
- match/referee.py: fouls have minute-level records; exact contact location is available at the decision site.
- match/reporting.py: unified action_events currently includes only passes, take-ons and shots. It is not a complete SPADL stream.

Do not infer contact coordinates from a player's tactical target or treat every defensive intervention as a successful interception. Record actual observed endpoints and possession results at the originating event. Preserve existing action_order for xG links; introduce a separate chronological sequence only when all action producers can share it. No RNG calls or gameplay changes.

## Validation gates

1. Reconcile all SPADL action types against recorded events, including restarts, carries, clearances, recoveries and keeper actions. Verify period-relative time and pitch orientation.
2. Reject incomplete sequences for production VAEP; do not silently drop events.
3. Use official StatsBomb conversion and VAEP features for real-data training. Split by entire matches before feature fitting and validation; evaluate both scoring and conceding probabilities against base-rate predictions using Brier score and log loss.
4. Save model provenance, feature configuration and held-out results. Verify data/model redistribution rights.
5. Report offensive and defensive VAEP separately from legacy ratings. VAEP does not measure all off-ball contributions. Do not assign arbitrary 3–10 weights.
6. Verify identical seeded gameplay and player form with analytics enabled and disabled.

No pretrained VAEP artifact has been verified. This document does not establish model accuracy or event completeness.
