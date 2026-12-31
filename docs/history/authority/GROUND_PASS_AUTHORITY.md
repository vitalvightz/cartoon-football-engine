# Ground Pass Authority

Historical evidence migrated from [PHYSICS_AUTHORITY_AUDIT.md](../../PHYSICS_AUTHORITY_AUDIT.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PHYSICS_AUTHORITY_AUDIT.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

## A1 — routine ground receiving (first validated increment; phase still open)

- Replace the moving triangular foot-swing cue for routine ground reception with a timed, neutral-foot technical intent. The existing shared body sweep must generate a real foot contact after reaction; the ball is neither attached nor repositioned. The same contact-response function drives both diagnostics and actual continuation.
- A deliberate ground touch can reduce relative ball velocity and spin, with a provisional maximum velocity change of 12 m/s multiplied by control quality, independent of sprint-speed capability and effective contact mass. It is an engineering approximation of active cushioning, not a measured biomechanical limit, calibrated reception probability, or guaranteed outcome. Existing sustained reach and competing-player checks still decide possession. Airborne, passive, tackle and keeper responses retain the existing impulse model.
- Identical 24-case stationary/start-pursuit lab: 23/24 to 24/24 (12/12 stationary, 12/12 pursuit). Identical already-running lab: 9/36 to 22/36 (33 actual deliberate receiving contacts, 3 contacts before reaction). By initial speed 1/3/5/7 m/s: 9/9, 6/9, 5/9, 2/9; by quality .50/.80/.95: 5/12, 8/12, 9/12. Same 9 m/s launch and predicted foot target; starting speeds are not necessarily contact speeds. Some high-closing-speed failures exceed the provisional touch capacity; do not remove them from the denominator or treat this synthetic sample as a representative match rate.
- The full 179-test suite passed, including deterministic moving control in three directions, an overhit low-quality miss, late/passive contact, actual opposing turnover, shared clock/roster and no teleport. The four-pass continuity test uses seed 1 rather than seed 2 because the latter no longer produces a turnover; the turnover assertion is retained. Compilation and whitespace checks passed. The 30-match legacy canonical JSON regression is unchanged (1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1).
- A1 is **not complete**: ordinary reachable in-motion reception has not been validated against the 90–98% target; the unfiltered moving result is 61.1% (22/36). Next isolate actual contact speed and direction, turning/deceleration, wrong-foot/late intent and physically playable follow-up touches. Do not raise the capacity merely to meet a percentage, start A2, or activate full-match physical authority. The legacy default remains unchanged.

## A1 — prepare movement for a reachable first touch

- Diagnosis: some receivers starting at 3 m/s accelerated to roughly 7 m/s by contact; a player sprinting against or across a pass needs a much larger change of relative ball velocity than a player receiving at normal running pace. Quoted initial speeds must not be treated as measured speed at reception.
- Before the contact, if the existing predicted foot touch would fail the reach/retention check, the player can issue a reaction-delayed movement cue to brake at that predicted point, or aim at the next quarter-second of unimpeded ball travel. Test at most two alternative cues using the existing movement and swept-body trace, keep only a lower relative-speed reachable foot contact, and prefer a playable predicted touch. Neither the forecast nor the cue writes actual position, possession or a completion result. Actual opponents and ball contact still resolve chronologically. The 12 m/s provisional touch capacity, skill mapping, and legacy match path are unchanged.
- Matched moving lab: 22/36 to 30/36 (83.3% unfiltered). 30/33 deliberate contacts controlled (90.9%); three initial-overlap contacts occur before the specified reaction delay and remain passive. Three further failed controls are .50-quality players moving across the delivery at roughly 7–8 m/s at impact. By initial speed 1/3/5/7 m/s: 9/9, 8/9, 8/9, 5/9; by quality .50/.80/.95: 8/12, 11/12, 11/12. Matched stationary/start-pursuit lab remains 24/24. Do not force the remaining difficult cases to succeed.
- Tests now cover a real braking preparation changing the movement cue after reaction, reduced speed at physical contact, no repositioning, and a difficult crossing run that can still fail. Existing low-quality overhit, passive/late, opponent-first, continuity, aerial and other action tests remain. All 179 unit tests, compilation and whitespace checks passed locally.
- The matched deliberate-contact sample reaches the lower proposed in-motion acceptance range, but it is a small synthetic and uncontested scenario; not a professional first-touch rate or a representative match completion rate. Further A1 direction/turn/pressure and follow-up validation remains open before A2 or full-match authority.
- The complete 30-match canonical legacy JSON regression remains identical (SHA-256 1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1).

## A1 — turning and contested reception benchmark (2026-12-20)

Reproduce with `python benchmark_reception.py`. Per-attempt results are committed in `RECEPTION_BENCHMARK_2026-12-20.jsonl` (92 rows). Tested against engine revision 192baa41a3b6db36e17ec54389578d01ca64a5f9; no production physics or legacy changes. All 179 unit tests passed (69.384 s), benchmark clock, finite state, initial ball/body clearance and player displacement assertions passed. Previous 30-match regression hash is retained above; no new legacy run claimed.

### External measurements (not hardcoded probabilities)

| Source and sample | Observed | How to use |
|---|---|---|
| Carling (2010), 30 Ligue 1 matches, 28 players | Reception speed 10.3 ± 0.9 km/h (2.86 ± 0.25 m/s); possession 1.1 ± 0.1 s, 2.0 ± 0.2 touches | Weight future drills around normal running speeds; distinct from contact-event count or time to control. |
| Dos'Santos et al. (2022), 18 EPL fixtures, LiDAR | About 90% of significant turns begin below 5.5 m/s; 63–70% have angles of 120–180° | Use 45/90/135/180° direction-change cues with low/moderate entry speeds and a rare high-speed stress case. Measured turns require deceleration and acceleration; our commanded angles are not measured match turns. |
| SkillCorner / SCOUTED (2024), senior World Cup | 82.9% pressured pass completion; 51.1% difficult passes under high pressure (xPass below 65%) | Context only. These are whole-pass outcomes, not reception success or predefined defender-distance categories. |

Source links: https://doi.org/10.1080/02640410903473851 ; https://doi.org/10.1080/02640414.2022.2109355 ; https://skillcorner.com/articles/making-the-leap-1 . See PHYSICAL_PASS_TARGETS.md for existing pass-length and pressure references. No directly comparable professional first-touch success rate was found; do not grade these equally weighted stress drills against match completion rates.

### Measured synthetic results

| Scenario | Intended receiver controls | Defender controls | Uncontrolled |
|---|---:|---:|---:|
| Moving, corrected initial placements | 33/36 (91.7%) | 0 | 3 |
| Turning cue (0/45/90/135/180°, 2.5/5/7.5 m/s entry) | 23/30 (76.7%) | 0 | 7 |
| Matched stationary pursuit, no opponent | 1/2 | 0 | 1 |
| Defender contest, lane/side/beyond, 1/2/4/6 m initial separation | 7/24 (29.2%) | 6 | 11 |

- Moving: previous 30/36 matched result remains recorded; three starts overlapped the launch ball before reaction. Replace only those three 7 m/s along-delivery launches (9 to 12 m/s): all three now control; all 36 starts clear. Actual contact speed below 4 m/s: 17/17; average 4.90 m/s (stress sample, higher than Carling's 2.86). Remaining three failures are .50-quality cross-running contacts at 6.90/8/8 m/s. Keep them as failures. Historical stationary/start-pursuit 24/24 remains unchanged in the prior benchmark, not rerun here.
- Turning: 0/45/90/135/180-degree cues control 3/6, 6/6, 6/6, 5/6, 3/6. By entry speed 2.5/5/7.5 m/s: 8/10, 8/10, 7/10; actual mean contact speed 3.85 m/s. All .95-quality cases control (15/15); .50 quality 8/15. Every trial uses a 12 m/s launch towards a predicted foot, not a representative distribution of passes or actual completed turn angles.
- Defender contest: receiver first contact in 14/24, defender first in 10/24. By initial separation 1/2/4/6 m, receiver control 1/6, 2/6, 2/6, 2/6; by lane/side/beyond 0/8, 3/8, 4/8. Quality .50: 0/12; .95: 7/12. The matched uncontested delivery itself defeats .50 quality at 12 m/s launch (10.07 m/s arrival). Therefore do not attribute every failed contest to pressure. Lane defenders can legitimately block a pass even when initially far from the receiver. Distances at first contact are logged independently from initial distances.

### Failures found — do not advance authority yet

1. Three nominally successful moving controls (1 m/s initial speed, along delivery, all qualities) register **115 player-contact events each**. One traced case confirms the 114 follow-up events are passive contacts on the same left foot between 0.968 and 1.438 s, not 114 intentional football touches. Initial contact was deliberate; end control at 1.446 s. Only 30/36 moving drills achieve control without this repeated-contact issue. A real two- or three-touch recovery is fine; repeated same-foot contacts nearly every tick are not. Investigate sustained contact/overlap exclusion before calibrating control further.
2. Eight of 24 contest drills have receiver/defender centre separation below 0.5 m at first ball contact, with two at 0.0025 m. This suggests overlapping player bodies, not realistic shielding; the drill deliberately exposes the missing/insufficient player-player separation constraint. Do not interpret the 29.2% control figure as a calibrated pressure outcome until addressed.
3. Test ordinary delivery speeds and matched no-defender baselines before changing the provisional cushioning capacity. Continue to keep contact, subsequent recovery, and pass completion distinct. Next isolate repeated same-foot collisions and player-player separation, then test a multi-touch follow-up and re-run this benchmark unchanged. A1 remains incomplete.

## A1 — contact release, pursuit spacing and length-aware pace (2026-12-20)

Baseline: 246e4abaabd57c8bdf52663a82900a4d5d3d3280. Raw baseline reception data retained. Changes:
- Same-foot chatter was caused by roughly 14–16 micrometre gaps between the swept contact and actual advanced body. Use a 0.1 mm numerical release tolerance only for an already-excluded player, not an expanded collision radius. The three affected cases now have one actual contact event each rather than 115, with successful retention preserved.
- In competitive pursuit, a defender whose planned body target would occupy the receiver's projected body centre approaches from its own side instead. Nominal chest width is derived from the existing body spheres (2 × 1.8 × (.045 + .09) = .486 m); this changes an intent, not a live position or outcome. It is NOT a full player-player collision solver. The original 24 contest cases have zero first-contact separations below .485 m, versus eight before. In the expanded pace drill three side contests at 10 m still have a .4552 m separation, and the full match can still contain unrealistically close teammates. These are open issues, not removed from the data.
- The opt-in physical routine pass aims for 5 + .06 × distance m/s at the target, inverted through the current sliding and rolling law; legacy short launch remains unchanged. The prior pace was 4 + .08 × distance. Preserve execution errors, quality, reaction times, contact geometry and actual outcome. This is a provisional ordinary pace, not a fitted match rate.

See PHYSICAL_PASS_TARGETS.md for real sources/limitations. Published short-pass drills report 11.7–13.3 m/s at 4.2–7.9 m and 20.5–20.6 m/s initial speed at 14 m; the standardized reception drill used 5.28 m/s. These are different tasks, not interchangeable launch/arrival figures. No distance-stratified representative match ground-pass speed distribution has been verified.

| Intended length (m) | Previous launch (m/s) | Routine launch (m/s) | New intended arrival (m/s) |
|---:|---:|---:|---:|
| 5 | 6.24 | 6.91 | 5.30 |
| 10 | 7.89 | 8.40 | 5.60 |
| 14 | 8.85 | 9.44 | 5.84 |
| 20 | 10.10 | 10.65 | 6.20 |
| 30 | 11.97 | 12.32 | 6.80 |

### Reproducible drill checks

Run `python benchmark_reception.py` (92 cases; unchanged coordinates) and `python benchmark_pass_pace.py` (96 cases; paired old/new pace using revised shared contact/pursuit code, 5/10/20/30 m × three receive qualities × four defender layouts). Raw results: RECEPTION_BENCHMARK_AFTER_2026-12-20.jsonl and PASS_PACE_BENCHMARK_2026-12-20.jsonl.

| Scenario | Before control | After control |
|---|---:|---:|
| Corrected moving reception | 33/36 (three had chatter) | 33/36 (no chatter; maximum one contact) |
| Turning | 23/30 | 23/30 |
| Original defender contest | 7/24 | 8/24 (four defender controls, 12 loose) |
| Matched uncontested fast delivery | 1/2 | 1/2 |
| Pace comparison: open | 12/12 | 12/12 |
| Pace comparison: defender 2 m beside receiver | 12/12 | 12/12 |
| Pace comparison: defender in lane | 3/12 | 3/12 |
| Pace comparison: defender 1.5 m beside launch | 12/12 | 12/12 |

Pace comparison alone changes no completion counts (39/48 each). The pass-side drill starts after a known successful strike, so it does not model the kick execution error under direct pressure; do not count it as FIFA pressured pass completion. Intentional contact, interception and subsequent recovery can differ. All original benchmark assertion checks passed.

### Bounded engine comparison

Run `python benchmark_engine_pressure.py 0 1 2 3 8 10` on baseline and candidate; first fixture (Omnitrix vs Titans), four-pass cap, independently seeded RNG. All twelve runs reach cap. Raw records including distance, launch, passer-nearest-defender distance, first contact and outcome: ENGINE_PRESSURE_BENCHMARK_2026-12-20.jsonl. These are six kickoff chains, not representative full matches or independently identical pass attempts after the first action.

| Measure | Before | After | Real-world context |
|---|---:|---:|---|
| All bounded ground passes | 12/24 (50.0%) | 17/24 (70.8%) | Short/medium match completion ~85–86% all heights |
| Passer nearest defender <=4 m (distance proxy) | 6/16 (37.5%) | 9/15 (60.0%) | Senior WC pressured passes 82.9%; different definition |
| Passer nearest defender <=2 m | 6/13 (46.2%) | 8/13 (61.5%) | No direct comparable reference |
| Passer nearest defender >4 m | 6/8 (75.0%) | 8/9 (88.9%) | No direct comparable reference |
| In-lane defended drill, paired pace | 3/12 (25%) | 3/12 (25%) | Difficult high-pressure senior WC passes 51.1%; NOT the same category |

One 0.195 m pass before and two after (0.230 m unsuccessful, 0.181 m completed) are retained in headline denominators. Excluding sub-1 m targets in a sensitivity view gives 12/23 before and 16/22 after. Their presence indicates a remaining close-player/selection issue; do not silently discard them. Passer proximity is a proxy only, not an active contest label; difficulty requires validated xPass or matched situational data. No honest one-to-one SkillCorner rate comparison yet. Need longer representative sample, actual pressure intent and contact geometry, and realistic teammate/defender spacing before authority. The legacy 30-match JSON hash remains identical (1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1).

Verification: all 182 unit tests passed (90.617 s); three added regressions cover grazing contact, close pursuit cues and length/arrival inversion. Continuity test now uses seed 0 rather than 1 to retain the actual opponent turnover assertion (seed 1 no longer turns over). Compilation and diff whitespace checks passed. Bounded opt-in only; no full-match switch.

## A1 — real proximity baseline and pressure-aware decisions (2026-12-20)

The next production change is decision-only: use existing nearest-opponent pressure cue to reduce the weight of forward ambition and increase weight of blocked lanes, while retaining every feasible risky option and the existing skill/decision-based selection. Physical pass options also exclude overlapping teammate body centres / targets immediately occupying the ball vicinity (nominal .486 m chest width); this is target selection, not a player-player collision response. In the previous probe, the 0.181 m pass went to a teammate whose centre was only 0.0081 m from the carrier. Actual player collision/avoidance during continuous play remains open. Legacy decision weights use pressure zero, and outcomes are still resolved by real swept contacts.

Real data: StatsBomb Open Data 360, three Euro 2020 fixtures. Exact attribution, methodology, source SHA and 1,684 derived per-event rows are in PHYSICAL_PASS_TARGETS.md, STATS_BOMB_360_PASS_SOURCE.json and STATS_BOMB_360_PASS_BASELINE.csv. The geometric nearest-outfield-opponent bands now match the engine's launch proximity measurement; real lengths are recorded endpoints, engine lengths are intended targets. Visible-area filtering excludes 523 of 2,207 eligible passes. This is more directly useful than comparing receiver stress cases to SkillCorner's pressured pass completion. It is not an exact mapping to their xPass difficult-pressure category.

Expanded bounded engine comparison: 12 runs per version, 48 attempts per main version, first three fixtures, first fixture seeds 0/1/2/3/8/10; holdout fixtures 1/2 seeds 0/1/2. Before baseline revision 246e4ab; after the 749c6ee contact/pace and the new selection change. All main runs hit four-pass cap. Reproduce engine with benchmark_engine_pressure.py --fixture N SEEDS. Full raw baseline, candidate and rejected experiments are in ENGINE_PRESSURE_EXPANDED_2026-12-20.jsonl.

| Common distance proxy | Original engine | Revised engine | StatsBomb Euro 2020 |
|---|---:|---:|---:|
| All ground attempts | 24/48 (50.0%) | 38/48 (79.2%) | 1602/1684 (95.1%) |
| Opponent <=4 m at launch | 11/27 (40.7%) | 14/20 (70.0%) | 799/866 (92.3%) |
| Opponent <=2 m | 11/24 (45.8%) | 14/19 (73.7%) | 279/315 (88.6%) |
| Opponent 2–4 m | 0/3 | 0/1 | 520/551 (94.4%) |
| Opponent >4 m | 13/21 (61.9%) | 24/28 (85.7%) | 803/818 (98.2%) |
| Length 5–20 m | 13/21 (61.9%) | 16/17 (94.1%) | 1292/1342 (96.3%) |
| Length 5–20 m, opponent <=4 m | — | 4/5 (80.0%) | 665/703 (94.6%) |
| Length 20–30 m, opponent <=4 m | — | 10/15 (66.7%) | 110/115 (95.7%) |
| Length 20–30 m, opponent <=2 m | 6/12 (50.0%) | 10/15 (66.7%) | 36/38 (94.7%) |

The last row is a measurable length/proximity scenario, NOT a model of difficult pass xPass <65%. It cannot be equated to SkillCorner's 51.1%. StatsBomb additionally tags 214/238 (89.9%) passes under pressure; the engine does not yet classify an equivalent active contest. Sample selection and differing recorded/intended endpoints matter. These small bounded chains must not be claimed as fully calibrated match rates. Revised main sample has zero sub-1 m targets (two in original), but too many long ground passes: average 21.77 m vs original 19.48 m and real 13.84 m. Holdout alone improved 12/24 to 20/24; proximity <=4 m improved 5/11 to 6/8.

### Experiments deliberately not activated

- Added a soft 15 m distance penalty to option weight (based on real mean distance); 37/48 completed, 13/21 <=4 m, mean 19.90 m. It did not convincingly improve the pressure benchmark, and kickoff-chain length mix is not representative. Rejected rather than tune the rate.
- Tested a firmer length-dependent curve adding .10 × max(0,distance−10) to routine arrival speed; launches at 20/30 m became 11.42/13.97 m/s, intended arrivals 7.2/8.8 m/s. 37/46 completed, 14/19 <=4 m; one run stopped at restart after two passes. The matched pace lab (FIRM_PASS_PACE_EXPERIMENT_2026-12-20.jsonl, 'routine' label denotes the experimental firm curve) controlled 36/48 vs 39/48 on previous pace; three added loose outcomes at 30 m. Rejected for ordinary passes, so production retains the prior 6.91–12.32 m/s 5–30 m routine curve. A distinct driven-pass intent may be useful later; do not globally increase power to chase a completion rate.

Verification: 182-test full suite passed (105.322 s), additional pressure-choice regression and strengthened bounded turnover/spacing assertion passed in focused run; 183 distinct tests verified across the two runs. Legacy 30-match canonical JSON hash identical (1fcf534d70fa25ce6ad407bc1af0bd99da0eeb0f5243e524c8b5f96c8712c3c1), compile and whitespace checks passed. Legacy unchanged. The geometric comparison gap has been resolved; matching real-world rate and full player-player collision authority remain open. Next isolate long-pass interception/reception and continuous body spacing, rather than applying success rolls or raising strike speed blindly.

## A2 — legal kickoff, collective spacing and pass selection (2026-12-20)

Baseline remote commit e3b813d29b1b785e64b8ec859512656304263e03. Sources and exact measured contexts in PHYSICAL_PASS_TARGETS.md (A2). Under the old code, formation depth was clipped at .49 for every advanced row, producing identical centres and opponents only 1.05 m from the ball. That violates the 9.15 m kickoff rule. In the bounded physical mode only, distribute formation rows across provisional 40 m in-possession / 35 m out-of-possession blocks, with widths 48 / 40 m; enforce legal kickoff placement and retain player movement instead of teleporting them during play. Subsequent targets follow the ball at the action boundary; the current action uses the same physical clock and all actual contacts. The centre offsets of 4 and 8 m and shape dimensions are provisional tactical choices, not measured constants. Legacy play and ball contact physics are unchanged.

Reproduce `python benchmark_spacing_pressure.py` (12 four-pass chains, first three fixtures, seeds 0/1/2/3/8/10 and 0/1/2 on each holdout). All 36 runs across three versions reached four-pass cap. Raw launch snapshots of 22 players, velocities and nominal positions, pass endpoints, intended lengths, outcomes, first contacts, pressure geometry and team metrics are committed in SPACING_PRESSURE_BASELINE_2026-12-20.jsonl, SPACING_PRESSURE_KICKOFF_2026-12-20.jsonl and SPACING_PRESSURE_CANDIDATE_2026-12-20.jsonl. The candidate is the retained bounded implementation. For the isolation experiment, apply SPACING_KICKOFF_EXPERIMENT.patch to the baseline (not to the candidate). No raw rows removed. Team shapes are measured at launch, excluding goalkeepers, not time-weighted. Stretch is mean Euclidean distance from the outfield centroid; area is convex hull. Line groups use nominal player roles, not live tactical roles; nearest player metrics are centre distances and lane clearance is static perpendicular distance to the interior of the intended segment. Close pairs (<.486 m) are a nominal chest-width proxy, not proved collisions.

| Measure | Old baseline | Legal kickoff only | Legal kickoff + compact targets (retained) | Real-world context |
|---|---:|---:|---:|---|
| Kickoff minimum opponent gap (m) | 1.05 | 9.15 | 9.15 | IFAB >=9.15 |
| IP length / width (m) | 44.35 / 57.63 | 50.64 / 51.91 | 39.09 / 45.57 | 31–46 / 35–48 |
| OOP length / width (m) | 43.39 / 52.34 | 46.98 / 50.43 | 35.29 / 43.73 | same heterogeneous review |
| IP / OOP stretch (m) | 25.52 / 24.77 | 25.39 / 23.39 | 20.81 / 19.60 | 7–16; differing definitions |
| IP / OOP hull area (m²) | 2319 / 2051 | 2239 / 2109 | 1557 / 1397 | ~900 review |
| OOP nominal line gaps (m) | 24.00 / 14.84 | 20.93 / 21.86 | 15.22 / 16.99 | 10.22 / 13.30 (not nominal roles) |
| OOP GK nearest (m) | 13.72 | 10.97 | 17.59 | 9–30 context |
| Close teammate pair samples | 35 | 0 | 0 | Not measured in source |
| Cross-team close pair samples | 11 | 9 | 4 | Not measured in source |
| Mean intended pass length (m) | 21.77 | 16.56 | 18.20 | WC all-height 20.5; Euro 2020 selected ground recorded 13.84 |
| All bounded completion | 38/48 | 28/48 | 27/48 | WC 81.3% all-height; not comparable samples |
| Passer gap <=2 m | 14/19 | 4/4 | 6/9 | Euro 2020 selected ground 279/315 |
| Passer gap 2–4 m | 0/1 | 1/4 | 1/5 | Euro 2020 selected ground 520/551 |
| Passer gap >4 m | 24/28 | 23/40 | 20/34 | Euro 2020 selected ground 803/818 |
| After kickoff, mean passer gap (m) | 9.19 | 11.45 | 8.70 | No universal pressure-distance target |
| After kickoff, mean nearest-defender closing speed (m/s) | 1.42 | 2.95 | 2.53 | No verified match distribution |
| Pass length bins <10 / 10–<30 / >=30 m | 4/44/0 | 9/39/0 | 6/42/0 | WC 19.4/62.9/17.7%; bounded ground candidates capped near 30 m |

The more realistic shape reduced width, stretch and overlap but did NOT improve completion vs the old illegal start. Legal kickoff alone explains most of the change (28 vs 27 completions with compact shape); one pass difference does not establish equivalence. Keep the legal shape and compact target experiment in opt-in mode because the measured geometry is better, not because a match rate has been solved. All 12 corrected kickoff snapshots per revised version satisfied own-half, centre-circle and nominal body-separation checks. Live cross-team overlap and excessive stretch remain open; not a full player collision solver.

Critical failure: by pass stage, completions were 10/10/8/10 of 12 per stage before, 9/0/11/8 after legal kickoff only, 9/1/8/9 with compact targets. Intended receivers at the second launch averaged 1.73 m/s originally, 7.51 m/s with legal kickoff, and 7.73 m/s with compact targets. An example (fixture 0, seed 1, second pass) targets the nearer foot at (34.68,26.17) while the intended receiver is moving at 8 m/s; the first contact is an opponent at (36.48,19.87), 3.21 s after launch. This is evidence of a moving-target problem, not proof all misses share one cause. Next isolate passer lead and receiver braking/intent versus lane interception using identical launch frames. Do not increase pass power or add completion rolls. Do not interpret pressure bands, all-height World Cup mix, or these kickoff samples as full-match calibration; PPDA and representative multi-phase 11v11 tracking remain pending.

Verification: 183 unit tests passed with compact targets (77.305 s); 183 passed with the kickoff-only isolation (84.301 s). Focused bounded tests passed with the final compact version (3 tests, 15.590 s), including actual turnover, chronological possession and ball continuity, kickoff geometry and touchline restart. Compile and whitespace checks passed.

Legacy regression: isolated kickoff implementation compared 30 fresh seeded matches (first 30 league fixtures, seeds 0–29) byte-for-byte against the remote baseline: 30/30 identical; concatenated canonical JSON SHA-256 76c4a08e3c433075b3fa64a667be3e4d0035f2ac2269ee6d78725f123400690d (new serialization protocol, not the prior historical hash). Final compact implementation separately compared the first three fixtures with seeds 0–2: 3/3 identical. The changed functions are only involved in the bounded physical path; full 30-match repeat for the final compact variant was not run locally.

## A3 — moving receivers and time-aware ground-pass decisions (2026-12-20)

Baseline remote revision fd0e074e1c895802aa24749141631de0af40fc48. The poor 27/48 bounded completion was not evidence for raising pass power or adjusting the contact impulse. The second-pass receivers travelled ~7.73 m/s, while the aim was their old static foot location. Eight first contacts were the passer's own body (seven failed deliveries within ~0.03 s); numerous other misses came from opponents reaching the lane before the receiver. Some failures were genuine possession contests. These causes overlap; counts are not independent.

Changes, restricted to the opt-in bounded ground build-up mode:
- `passing.lead_target` forecasts the receiving foot using the existing movement integrator and nominal distance-dependent delivery speed (three iterations of approximate mean-speed travel time); no live position is moved. Cap the target at 30 m to keep this bounded ground-pass experiment in scope.
- `physical_pass_options` checks the nominal release against the passer's actual swept body for 36 ticks (0.15 s), with the same post-strike movement target as the live solver. Prefer physically clear options, while retaining a fallback when none is clear. The actual noisy strike and all interactions still run through the original shared solver.
- `lane_margin` estimates projected defender reach at four points along the nominal ground delivery using current velocity, existing reaction cue, acceleration and top speed. The .5 m planning allowance, four flight samples, 3 iterations and 1 m fallback shortlist are provisional decision heuristics, not collision tolerances or measured human response distributions. First prefer positive-margin options; if none exists, rank the least exposed options and retain existing tactical selection within the shortlist. The shortlist is deliberately cautious for routine build-up and does not represent progressive or risky passing policy. It does not predict/assign a completed pass or an actual interception.
- Receiver reaction, turning, braking, contact preparation, cushioning, shared clock and actual outcomes are still supplied by the existing `plan_pursuit` and `plan_receiving_control` pathways. No change to launch-power law, ball physics, movement limits, attributes or legacy selection/outcome math.

### Experiments and independent sample

Reproduce the original 12 chains with `python benchmark_spacing_pressure.py`. Each experiment patch with its matching name applies to the baseline revision independently. Original A2 baseline raw data retained in SPACING_PRESSURE_CANDIDATE_2026-12-20.jsonl. Four variants logged in MOVING_PASS_*_EXPERIMENT_2026-12-20.jsonl; the final refactored build reproduced the lane experiment byte-for-byte in [MOVING_PASS_FINAL_2026-12-20.jsonl](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/benchmarks/results/MOVING_PASS_FINAL_2026-12-20.jsonl). That duplicate pathname was retired after verifying the exact same Git blob (b07174cda0c0f8df3f4ef6d46669efbf0e1ebb01); the identical raw data remain in [MOVING_PASS_LANE_EXPERIMENT_2026-12-20.jsonl](../../../benchmarks/results/MOVING_PASS_LANE_EXPERIMENT_2026-12-20.jsonl). Source patches establish the precise experimental variants.

| Measure | A2 baseline | Lead only | Lead + release | Lead + release + lane shortlist (retained) | Continuous lane risk weighting |
|---|---:|---:|---:|---:|---:|
| Complete / launched | 27/48 | 30/47 | 26/47 | 43/47 | 31/47 |
| Completion | 56.3% | 63.8% | 55.3% | 91.5% | 66.0% |
| Second pass completed (of 12) | 1 | 4 | 4 | 10 | 5 |
| First contact with passer | 8 | 3 | 0 | 0 | 0 |
| Completed with intended player | 26 | 29 | 25 | 43 | 31 |
| Mean intended length (m) | 18.20 | 17.51 | 19.01 | 17.17 | 16.68 |
| Mean launch speed (m/s) | 10.02 | 9.76 | 10.11 | 9.71 | 9.58 |
| Forward >2 m (counts) | 12 | 16 | 16 | 13 | 11 |

Each revised variant had one chain stop after its third attempt on a restart; retain that boundary event and the missing scheduled slot. Relative to 48 scheduled pass slots, the retained version was 43/48 (89.6%). The softer continuous risk variant used original tactical weights with forecast geometry and a logistic margin risk (3 m scale); it was rejected because it still chose many physically contested routes in routine build-up. Lead and release in isolation were insufficient; no changes to physical success rules were made to force a rate.

Independent holdout, not used to choose the initial lane shortlist: fixtures/seeds (0,17), (1,19), (2,23), (3,5), (3,17), (4,11), four-pass cap. Replay via `benchmark_spacing_pressure.run(fixture,seed,4)` on the baseline and retained lane patch. Raw labelled output MOVING_PASS_HOLDOUT_2026-12-20.jsonl. Baseline 13/24 (54.2%); revised 21/23 (91.3%, or 21/24 scheduled slots). Second pass 1/6 to 5/6. Own-body first contact 6 to 0. Mean intended length 21.33 to 16.14 m; forward >2 m 10/24 to 5/23. Combined original + holdout: 40/72 (55.6%) to 64/70 (91.4%), or 64/72 scheduled slots (88.9%). No independent evidence yet that the more cautious choice policy is calibrated across every tactical phase.

### Limitations and next gate

- The 81.3% all-height World Cup reference is not interchangeable with this repeated short ground build-up sample. The filtered Euro 2020 ground-pass sample was 95.1%; its selection and recorded-versus-intended endpoint caveats are in PHYSICAL_PASS_TARGETS.md. Do not lower the new success rate artificially to match an all-pass mean.
- Pressure distribution changed substantially: original A2 7/14 completed with opponent <=4 m; revised 0/1. More completed actions reduce turnovers and close contests. Holdout <=4 m: 0/2 before, 0/1 revised. These tiny pressured subsets cannot establish pressured completion, pressing quality or 81–83% representative match calibration. Matched pressure/release/receiving scenarios and broader phase/long-pass mix remain the next gate.
- Mean actual shape at launch, primary sample: IP 40.30 m length / 48.26 m width, OOP 32.41 / 40.93 m (A2 39.09/45.57 and 35.29/43.73). Same shape parameters, different action history. Two nominal close teammate pairs and one cross-team close pair remain; no full body-separation solver. One projected sub-.486 m target was chosen in the no-clear-option fallback and resulted in a failed pass and restart; the holdout encountered a similar failure. Do not relabel or discard these failures. Live overlap and what to do when no feasible immediate pass exists require preparation/dribble/hold-up actions rather than a forced short pass.
- 43/47 completions went to the intended player; 44/47 first contacts were intended receiver. New mean launch speed declined rather than rising. The second-pass intended runners still averaged ~7.99 m/s, so success does not come from silently slowing players.
- 186/186 unit tests passed (89.095 s), including new tests for stationary vs moving target, closing defender margin and own-body release rejection. Final bounded turnover fixture changed to fixture 1 seed 2 because old fixture 0 seed 1 no longer turns over; preserves original turnover, continuity, legal kickoff and no-teleport assertions. Final benchmark exactly equals lane experiment bytes; compile and whitespace checks pass.

Legacy regression: three fresh seeded legacy matches (first three fixtures, seeds 0–2) compared against fd0e074 byte-for-byte using sorted JSON: 3/3 identical. The final compact variant's full 30-match replay was not repeated here.
