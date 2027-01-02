# Bounty #4 — Attacking support forecast timing

**Evidence only, no runtime change.** Mainn frozen at `919d72b` (#185). Confirmed a recurring numerical discrepancy, but a blanket change is not justified by football evidence. Physical development and protected datasets untouched.

## What already exists

`practice/mind/think.cpp`: `without_it` builds 0.9/1.6 s attacking scenes and blends one credible future receiver in the late scene (#140). `imagine` values passing, space, displacement of a nearby marker and prospective retention through `Moment::worth`. The player's movement uses `Way` at each scene clock. In contrast `Places` (298–338) calculates all attacking teammate occupancy from `Now + velocity*carries(1)`, reused at both times by `weigh` (618–637). Defensive coverage already shares conditional scenes, but its responsibilities include opponent threats and held/pressure relief, not appropriate attacking duties. Manager reference `belongs`, personal positional cost and transition cost are distinct legitimate mechanisms (see #141 and #176–177). Do not remove them.

## Isolated matched diagnostics

24 ordinary rating75 4-3-3 120 s matches (8640001–24, 48 simulated minutes); 82 complete real possession passages from the four previously authorised German learning matches (18.47 simulated minutes, each one focal off-ball attacker amongst 21 recorded players and ball; stable roster and actual controlled transfer). A 24-match initial diagnostic compile perturbed trajectories, so discarded it for behavioural evidence. The final isolated harness calls the exact unmodified native brain for real choices and the diagnostic brain only on a copy of the same pre-thought state; all defined Frame/Thought/Event fields hash-identical to stock Mainn for **24/24 ordinary and 82/82 professional** passages. Match actual selected aim/pace/value and actual held teammate; exclude mismatches. No hypothetical option is executed.

Three price-only revaluations of existing options:
- **Clock:** use existing `carries` at .9/1.6 s for teammate occupancy; unchanged nominal shape, tactical gain, effort, transition debt and perception.
- **Scene:** use actual shared attacking scene positions, same role costs. Adds existing holder relocation/offsides assumptions, not another forecast.
- **Successor:** blend the late scene's existing candidate-holder occupancy using the already calculated confidence, never certainty.

| Matched actual possession thoughts | Ordinary (20,929) | Professional (946) |
|---|---:|---:|
| Eligible successor | 11,444 | 451 |
| Raw best changes, clock vs fixed 1s | 380 | 18 |
| Raw best changes, scene vs fixed 1s | 415 | 20 |
| Raw best changes, scene vs clock | 79 | 2 |
| Raw best changes, successor vs scene | 9 | 0 |
| Raw best changes, full vs fixed 1s | 411 | 20 |
| Clock and full agree | 20,852 | 944 |

These are repeated thoughts, not independent possessions or enacted behaviour. 351 clock flips involve >1m difference in the late reachable pose in ordinary games (17 professional). 104 ordinary full revaluations selected the same actual/raw-best target initially and identified a >1m different, higher-gain alternative with higher revalued net worth across 22/24 matches; this is material interference, not automatically a better football decision. Most ranking differences are timing, not successor selection. 24 ordinary matches suffice for this read-only discovery (>20k relevant thoughts), not acceptance of a shared runtime change.

## Actual nearest-teammate forecast accuracy

Compare mean absolute distance to the nearest teammate to each unchanged formation slot (metres), excluding self and keeper, against actual tracking/simulation at that horizon. Require the original carrier still controls throughout or the predicted successor actually receives; use actual future positions **only in hindsight**, never player input.

| Conditional event | n ordinary | Fixed 1s / clock / scene | n professional | Fixed 1s / clock / scene |
|---|---:|---|---:|---|
| Same holder, .9s | 13,296 | 1.861 / 1.875 / 1.867 | 495 | 1.713 / 1.736 / 1.720 |
| Same holder, 1.6s | 9,136 | 2.707 / 2.605 / 2.576 | 309 | 2.503 / 2.352 / 2.300 |
| Correct successor, 1.6s | 860 | 2.515 / 2.442 / 2.448 | 35 | 2.318 / 2.279 / 2.289 |

Clock-only late same-holder error improves in 21/24 ordinary seeds and 40/52 eligible professional passages; early improves only 2/24 and 14/66 respectively. Small useful late forecast improvement, no consistent early improvement; crossed possessions not guaranteed. Case 8640018 at 55.625s late same-holder slot-distance MAE 2.623→1.826 using scene coordinates; more central alternative (74.76,33.04) vs actual originally intended (72.62,29.92), but the subsequent attack still does not prove that moving centrally is better. Case 8640024 20.825s predicts the actual subsequent receiver 4, yet successor coverage MAE worsens 3.955→4.790. Don't use forecast consistency as a proxy for football value.

## Wide-run counterexample: root cause

DFL-MAT-J03WOY half 0 side 0, source phase 3527–3581, thought 1.891667s (original and isolated observation exact), focal full-back slot 1. Real man advances 4.14m along touchline over next 1.6s; receives no pass himself but remains wide during real goalkeeper recycle and subsequent flank progression. Nearest opponent approaches from 12.27m at 1.8s to 2.4m at 10.4s. This is a plausible purposeful action, not proof of a counterfactual scoring benefit. Mainn is 1.12m from him initially and chooses hold.

| Existing option | Tactical gain | Fixed price | Clock price | Effort | Fixed net | Clock net |
|---|---:|---:|---:|---:|---:|---:|
| Hold (39.98,66.15) | .005969 | .010587 | .010817 | 0 | -.004619 | -.004848 |
| Advance wide (late pose 44.25,66.90) | .005900 | .013487 | .013717 | .003267 | -.010854 | -.011084 |
| Tuck/back inside (late pose 37.77,62.42) | .006198 | .007561 | .007512 | .003267 | -.004630 | -.004581 |

Clock-only changes raw winner **hold to inward**, same winner as full-scene, no successor. Personal cost and effort unchanged. Only role-1 collective vacancy changes hold vs inward at the late horizon: closest teammate believed 7.40m away at fixed projection, 8.06m at 1.6s, actual 6.70m in the recorded phase. Inward late pose about 7.26m from nominal slot (32.33,57.61); the overestimated vacancy gives it conditional coverage credit. Early comparative shared role cost unchanged. The nominal role price is doing its intended job, but may rely on a wrong conditional prediction, and simply changing the clock amplifies this error.

The brain **already considers** a wide forward option, passing lanes, space and marker response; it does not assign that particular forward option greater immediate tactical gain. No future-holder scene activates: the high-value ground backpass to GK is actually recognised (native nominal completion .999916, expected value .005932), but .15s release + 1.534759s flight = 1.684759s, just outside the existing 1.6s evaluation horizon. The real keeper controls about 3.4s into the passage (~1.51s after this thought), then plays wide. The later tactical benefit of holding width across this recycle is not represented in the short held-carrier scenario. That is a specific limitation, not permission to extend the horizon, force width, lower role costs or treat a future pass as certain. The player cannot see the actual future.

**Verdict:** Confirm temporal inconsistency and modest late-distance forecast improvement; do not implement the blanket clock or defensive-scene substitution. The actual wide-running control gets worse even with pure timing; later-only clock change would still create the demonstrated vacancy incentive. Preserve legitimate formation and risk/effort; reuse existing predictions rather than add a score. Reopen a bounded runtime experiment only with evidence that the same conditional occupancy and existing tactical value jointly recognise useful support before a transfer, and distinguish maintaining width/creating space from genuinely necessary recovery of a role. Show both positive and negative genuine passages, fresh 320 paired matches, full regressions and fixed cumulative 110% CPU gate versus 4859ec6 before retention. No runtime change or CPU improvement claim here.

## Evidence and reproducibility

Full 24 ordinary and 82 professional source/shadow recordings, combined clock/scene/successor diagnostics, scripts, two isolated native diagnostic patches and actual menus are backed up in the owner's saved files: `Bounty 4 - full passage and clock audit evidence.zip` (SHA256 `f21ab326ebb76630272796819a6493333bf937bf8c5f582ded021929df5e3a65`). `Bounty 4 - attacking support decision comparisons.mp4` shows actual full movement and thought values; green arrow denotes a numerical alternative, not simulated counterfactual motion. No protected data opened. Reconstruct source using frozen Mainn; apply diagnostic-only patches to separate copies, compile using existing `practice.lab.lib`, use unchanged Mainn brain for execution and diagnostic library on copied thought. Archive includes `discovery.py`, `pro_more.py`, `clock_analysis.py`, exact parity logs, option/slot-distance tables and complete underlying traces.
