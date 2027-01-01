# Capability 3 — coordinated defensive depth (1 January 2027)

**Scope:** experiment, not accepted or merged. Capability 2 evidence-only #160 merged; #159 remains the accepted runtime. No detailed physics, goalkeeper visibility, set pieces, private intentions, protected learning data or specialist work.

## Root cause and correction

[Recorded matches](RECORDING_REVIEW.md) and [pre-registered criteria](EXPECTATIONS.md). In the actual public Zig/WASM match, the current threat calculation already prefers several shallower options to an isolated drop. The existing ball-relative positional responsibility assumes the deepest group has already recovered; therefore Wonder Girl was receiving a cheaper positional price for dropping far behind useful defensive colleagues. Terra's long-clip judgement shows the same issue before the loose ball. This is a responsibility-context problem, not deficient shot danger, new runner options or a missing scripted line.

The smallest experiment changes `Places` only: when an outfield defender in the deepest nominal manager-defined group already lies behind the conservative one-second projected depth of his deepest playing same-line peer under perceived opposition control, use that shared depth, capped by the projected perceived ball and respecting the nominal manager instruction, for the existing personal/same-line positional references. Reuse existing covariance, movement and spatial cost; leave the choice set, direct and successor risk, perception, effort and other role geometry unchanged. Shape is relative responsibility, not a target imposed on movement. No fixed distance, extra penalty/weight, mandatory offside trap or central coordination. One broad variant was rejected and reverted because it weakened appropriate collective retreat; see [archived evidence](BROAD_REJECTED.md) and its patch.

### Exact counterfactual of the user's recording

Same seed 1, public default Omnitrix balanced/Titans counter, ordinary sight; reproduced actual browser thought and movement. The diagnostic fork enables the candidate at the relevant thought (16.091667s, observing slot 13; disposable [patch](SAME_STATE_DIAGNOSTIC.patch), never production). Pre-16s frame bytes identical. All perceived positions, uncertainties, risks, immediate/future holder (Swampfire/Gwen, weight .2624), candidate identities, gains and effort identical at the selected thought. Values below are UI units per 100 moments.

| Existing movement option | Team gain | Price base → correction | Effort | Total base → correction |
|---|---:|---:|---:|---:|
| Drop towards 1.274m from goal (original choice) | -2.6380 | .7054 → 2.4557 | .4041 | -3.7475 → -5.4977 |
| 14.773m from goal (new choice) | -2.3126 | 2.9725 → .3525 | .1984 | -5.4835 → -2.8634 |

At 18.1s the three CB depths in metres from goal are 11.76/6.27/15.53 baseline; 11.49/14.77/14.97 same-state fork; 13.54/15.40/14.86 full candidate (different earlier path and later threat, not a same-state comparison). [Raw matched judgement and paths](SAME_STATE.json), [visual](same-state.png), visually inspected. The keeper's anticipated recovery remains #154; sight obstruction not assessed. Long clip establishes the same faulty price before free-ball pursuit; that later pursuit is out of this bounded change and the full first clip is not claimed fixed.

### Causal controls

56 natural imperfect-sight matched starts = seven distinct geometries, mirrored pitch sides, four seeds each. All 56 initial perceived evidence, existing action identities, tactical gains and effort exact. Same-line shared positional price changes in all eight supported, runner, pressure, ball-behind and keeper-displaced starts and none of eight each already-deep-peer or recovering-peer starts. Selected first target unchanged in six categories; when the ball behind the peers makes deeper protection valuable, 3/8 choose a deeper alternative (mean x8.125→7.440). Independent native checks verify the uncertainty dependence, no-peer, other role, keeper, restart, own possession, loose-ball, already-ahead and deeper-ball conditions. These demonstrate a changed valuation without a forced alignment, but do not exhaust all possible goalkeeper displacement/last-man contexts. [Compact control evidence](CONTROL_SUMMARY.json), [reproduction](depth_controls.py).

### Professional learning replays (seven authorised German learning matches only)

Pre-existing selection from #132: 23 runner-behind episodes, seven ball-moving-away episodes. Additional 64 selected evenly in original order from 184 eligible near-goal controlled-opponent attacks, not by experimental outcome. Two seconds per start; first compare a single defender vs 21 tracked players and real ball, then defending team while opponents/ball follow the same real observations. Descriptive deepest-outfielder gap and movement, not optimum or forced target.

| Context / measure | Professional | Single base → candidate | Whole unit base → candidate |
|---|---:|---:|---:|
| Runner: selected defender x movement (m; negative towards own goal) | -6.595 | -3.693 → -3.655 | -3.907 → -3.920 |
| Runner: gap >3m at end | 2/23 | 5/23 → 5/23 | 7/23 → 7/23 |
| Ball away: selected defender x movement (m) | +3.103 | +2.011 → +2.011 | +2.591 → +2.591 |
| Ball away: gap >3m at end | 0/7 | 2/7 → 2/7 | 3/7 → 2/7 |
| Near goal: selected defender x movement (m) | -3.610 | -2.460 → -2.273 | -2.545 → -2.234 |
| Near goal: deepest gap (m) | 1.207 | 1.559 → 1.381 | 2.002 → 1.739 |
| Near goal: gap >3m at end | 3/64 | 9/64 → 6/64 | 13/64 → 11/64 |

Only 1/23 runner and 4/64 near-goal single paths change by >1cm; 0/7 away. Runner 8400720 selected defender retreats less than baseline (2.49→1.62m vs real 4.65m); whole-unit path unchanged. Do not hide that variation. Near-goal 8400057 baseline selected defender drops 8.24m, candidate 3.30m vs real 5.72m; single deepest gap 4.67→.27m vs real 2.15m. Candidate can under-retreat too; real paths are comparisons, not truth labels. Visually inspected [representative paths](learning-paths.png). Qualitative agreement with professional coaching on coordinated covering, reading runners and flexible depth (existing [research specification](../../../CENTRE_BACK_INTELLIGENCE.md)); no validated numerical spacing or proven match performance. The known under-retreat/step-up and wider responsibility gaps remain. 

## Reproduction

Use the original frozen Mainn runtime `db20d47dc3a89865ace96bdc4c33bfe5bfaf4523`, the candidate revision and fixed reference `4859ec6` in separate trees. From each corresponding engine directory (with repository Python dependencies), `PYTHONPATH=. python /path/to/defensive-depth/matches.py base` or `candidate`; likewise `depth_controls.py` and `learning_depth.py` with matching label. `GERMAN_LEARNING_FOLDER` must explicitly point to the existing seven-file authorised learning directory, which the script checks before opening; do not supply protected files. `analyze.py` reads those labelled outputs; `cpu.py /path/to/4859ec6 /path/to/frozen-Mainn /path/to/candidate` uses the established `practice.compare.timed` and `think`. Run the CPU gate alone. No new benchmark framework.

For the actual browser replay build the existing sandbox via `python -m practice.play build /tmp/out.html` (CI-pinned ziglang 0.17.1); `node wasm_trace.js /tmp/out.html /tmp/trace 20.6`. The disposable fork patch selects the relevant thought after the identical initial trajectory; compare the binary frames and thoughts via `practice.lab.Frame`/`Inside`. Do not deploy the fork. Raw outcome rows and summary are retained below; scripts generate full local traces rather than duplicating them in the active docs.

## Ordinary matches — fresh paired 320 × 120s, seeds 8970001–8970320, teams 75/4-3-3/ordinary sight

All 640 completed; interrupted executor resumed only missing seed captures, integrity checked. First 15s excluded for standard live context; whole-seed paired bootstrap (2,000 draws) for descriptive uncertainty, no protected matches. Goal-side and offside geometry are observed positional proxies; actual offsides are authoritative events. No data from candidate used to select real clips.

| Measure | Base → candidate | Paired 95% difference interval |
|---|---:|---:|
| Near-goal deepest gap, mean | 2.518 → 2.133 m | −.529 to −.248 m |
| Near-goal isolated central CB (>3m) | 476/2594 (18.35%) → 306/2496 (12.26%) | −8.57 to −3.63 pp |
| Second-deepest outfielder depth near goal | 15.258 → 15.356 m | −.389 to +.603 m |
| Midfield isolated central CB (>3m) | 702/3686 (19.05%) → 590/3767 (15.66%) | −5.30 to −1.41 pp |
| Midfield second-deepest outfielder depth | 36.090 → 36.083 m | −.344 to +.355 m |
| Near-goal runners made geometrically legal by deepest CB per sample | .0925 → .0765 | −.0365 to +.0050 |
| Midfield corresponding legal runners per sample | .2792 → .2487 | −.0613 to +.0014 |
| Near-goal passes released with receiver only legal because of deepest CB (nearest frame proxy) | 40 → 29 (20 → 18 retained) | −28 to +7 releases |
| Dangerous open passing routes | 1577/3624 (43.52%) → 1505/3432 (43.85%) | −2.23 to +3.17 pp |
| CBs goal-side of the ball per near-goal sample | 1.150 → 1.056 | −.155 to −.033 |
| Near-goal threatening deliveries* | 386 → 341 | −102 to +10 |
| Threatening deliveries retained* | 242 → 224 | −62 to +30 |
| Shot within 5s of threatening reception with complete follow-up | 130/231 → 132/216 | −4.27 to +14.18 pp |
| Shots | 607 → 622 | −41 to +71 |
| Goals | 97 → 104 | −17 to +31 |
| Pass retention | 5197/6931 (74.98%) → 5263/7030 (74.86%) | −1.52 to +1.34 pp |
| Progress per retained pass | 5.091 → 4.850 m | −.672 to +.176 m |
| Tackles | 270 → 280 | −35 to +56 |
| Offside decisions | 28 → 30 | −12 to +15 |
| Clearances | 246 → 222 | −65 to +16 |

*Geometric proxy: launch within 45m of opposing goal, destination inside 30m, pass ≤22m. Neither counts nor conditional proportions alone establish better defence. Exposure changes between games so subsequent shots after a reception cannot be attributed to a single defender. Aggregate result: isolated drops reduce, the rest of defence does not automatically step up, but CBs are less often goal-side of the carrier, and broad threatening outcome effects are inconclusive. The significant goal-side change requires examining where the ball and other protection are, not assuming a closer line gives good defence. See context-specific follow-up below. 

## Regression verification

65/65 existing practice tests passed; all original thresholds unchanged. Due executor disconnection after the first 27 passing dots (nine prior to native test output + 18 after), resumed tests 28–65 in exact standard unittest order, all 38 passed. Includes existing keeper recovery/C/D, native exact coordinated-depth checks; offside, scanning, skill, variability, shared defensive cover, one presses/another covers, player edit J8, and physical movement gates. Logs preserved. CI on detailed engine is a separate PR check, not yet claimed.

## Protection follow-up — consequential adverse evidence

Using only the existing 640 match captures, stratified near-goal opponent possession by ball depth and central/wide location; no runtime tuning. Actual ball-relative cover is not the same as position relative to other defenders. This descriptive analysis is exploratory and whole-seed paired; it is not a causal proof for every event.

| Event-context proxy | Base → candidate | Difference interval |
|---|---:|---:|
| No outfielder goal-side of ball (all near samples) | 267/2594 (10.29%) → 380/2496 (15.22%) | +2.65 to +7.27 pp |
| No back-four player goal-side | 277/2594 (10.68%) → 395/2496 (15.83%) | +2.77 to +7.56 pp |
| No outfielder goal-side, central ball within 20m | 169/1064 (15.88%) → 222/1049 (21.16%) | +1.38 to +9.22 pp |
| Central ball within 20m, no CB goal-side and opponent shot within 3s | 258/1064 (24.25%) → 305/1049 (29.08%) | +.27 to +9.16 pp |
| No outfielder goal-side, ball 10–20m | 119/1166 (10.21%) → 171/1075 (15.91%) | +2.68 to +8.82 pp |
| No outfielder goal-side, ball within 10m | 121/326 (37.12%) → 144/389 (37.02%) | −8.77 to +8.50 pp |

The central adverse exposure persists within ball zones, not just differing numbers of attacks. Shot-follow-up proxy does not prove a direct possession chain, and total shots/goals remain inconclusive. However, losing already useful goal-side cover is contrary to the acceptance criterion. The candidate does not freeze the back line mechanically, but the narrower geometry still confuses peer **depth** with effective collective protection.

Example chosen by largest central uncovered sample changes: seed 8970171, opponent drives after receiving at ~30s; first native frame divergence at 30.5; at 30.375 the same perceived state and existing weak-side full-back (slot15, our goal coordinate x17.37) chooses x20.54, with unchanged gain/effort, yet price falls .004146→.001583. At 30.875, baseline selects deeper x14.77 while candidate selects x26.37; positions have already diverged, so the alternatives are not a strict identical-state attribution. Ball reaches x19.9 by 32.6s with all candidate outfield players behind the ball in attacking direction (deepest defender x22.3), goalkeeper x6.3. Seed 8970070 and 8970108 also show opponent carrying beyond every defender after a changed sequence (first uncovered 31.7s/22.2s respectively). This is a warning, not proof all exposures arose from wrong choices: different play paths and pressure matter. [Exact selected adverse thoughts](ADVERSE_TRACE.json), [capture-only context audit](context_audit.py) and compressed per-seed results in CONTEXT.json.gz. No speculative third patch.

## CPU gate

96 interleaved 25s starts per version using fixed reference 4859ec6, no other simulation or analysis workload during benchmark. Reference 94.8599s; frozen Mainn 98.8527s (104.21%); candidate 100.4003s (**105.84%**, +1.63 percentage points versus same-session Mainn, 4.16 points below 110%). Counts 125,614 / 113,238 / 113,154. [Raw CPU runs](CPU.json).

## Recommendation — reject and revert the candidate; keep the capability open

A real mispricing was demonstrated in the user's recording, and it is possible to improve the judgment without scripting. But 320 match pairs reveal a material defensive exposure trade-off despite 65/65 regression and the CPU gate passing. Reducing isolation must never become a substitute for maintaining actual protection. The current experimental reference treats predicted peer depth as enough evidence of collective coverage even when a deeper defender may provide important last-man protection; in future consider existing threat, cover, movement and anticipated interaction together, not another spacing cost. This is not a request to revive rejected timing/hand-off proposals or perfect all defensive intelligence. Preserve the exact rejected runtime patch, the prior broad rejection, all evidence and #159; no runtime change retained, no advance to another capability until independent review. Goalkeeper visibility and physical development remain separate/paused.
