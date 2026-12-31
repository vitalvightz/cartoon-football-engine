# Foundational defensive midfielder — A/B evidence, 31 December 2026

Mainn `1cef7360d2663efbb111668762d2674640d550fc` (#156). All 36 practice C++/Python source/test blobs match Mainn. Existing football research in [the positional checklist](../../DEFENSIVE_MIDFIELDER_INTELLIGENCE.md); no new literature or reserved tracking data accessed. [Pre-stated controls](PLAN.md), [bounded follow-up](FOLLOWUP.md), [208 per-start records](EVIDENCE.csv).

## Architecture and method

Actual `lab.side` formations, single pivot 4-1-4-1 slot5, double pivot 4-2-3-1 slot5/6; opponents 4-2-3-1. Balanced manager, level/keeping75, normal imperfect sight, mirror both coordinates and role identities, four seeds. 96 A + 80 B primary starts, 32 additional A loss-geometry starts; all 208 valid, exact no-hook/hook parity of original notes, frame and event records. Disposable diagnostics evaluate existing calculations **after** the chooser; no new candidate, RNG call, code change in runtime or private intention access. 1,024 pass and 1,600 movement option reconstructions match original values within 1e-6 (max errors 9.32e-10 and 0 respectively). Numeric values below are model units, not real probabilities of scoring or calibrated football metrics.

A: `with_it` builds perceived situation, `Moment::weigh` checks completion and risk, shortlist from existing glance values; more detailed choice weighs `then` success versus `cut_out` failure, `robbed_here` while turning, and compares with carry/wait. `Moment::costs` already includes opponent's position, defender availability, recovery and likelihood of remaining lost. Holding hope declines with possession duration; physical turn/pressure constrain free-to-act. `fresh` adjusts the existing manager on-win taste; for balanced on_win=.5 the factor 1+fresh*(.6-1.2*.5) is exactly 1. This is not a scripted counter mode or proof that different historical phases give identical tactical opportunities. No global bias adjusted.

B: `without_it` simulates existing opponent routes at .9/1.6s with actual uncertainty and #154 keeper recovery; `imagine` values movement/press/cover and recomputes team worth, `Places` prices personal and shared responsibilities, effort distinct. `note_risks` is max arrival chance×value over route variants; diagnostic ground route risk is best ordinary ground-route net selection's chance×good (not necessarily that same all-route maximum). No extra future-cover system; #141 remains rejected. A covered lane doesn't establish intent to hand over.

## A — Central possession judgement

Two geometry families: deep x34, middle x49 (translated team/opponents; compare within, not assume only x changed). Forward CM slot7, another striker/CM outlet, recycle behind, carry. All initial possession thoughts are fresh. Alternative action chosen naturally:
| Variant (8 starts per geometry) | Deep first choices | Middle first choices |
|---|---|---|
| Forward open | 8/8 pass CM7 | 8/8 pass CM7 |
| Block direct lane | 8/8 pass alternative ST10 | 8/8 pass alternative ST10 |
| Receiver pressured | 8/8 carry/hold | 8/8 pass alternative ST10 |
| Holder pressed | 6/8 pass forward CM8, 2/8 sideways/back to FB | 8/8 recycle to FBs |
| Original loss-cover shifted towards ball | 8/8 forward CM7 | 8/8 forward CM7 |
| Block + holder pressure | 6/8 forward CM8, 2/8 FB | 8/8 recycle |
| CBs wide at original depth | 8/8 forward CM7 | 8/8 forward CM7 |
| CBs wide + holder pressure | 6/8 forward CM8, 2/8 FB | 8/8 recycle |

Uncontested forward-7 estimated completion .9999/.9996; midfield blocked .6709 (raw .015504→.012823), alternate forward option .019064. Deep blocked and receiver-pressured variants omit CM7 from the detailed shortlist; midfield receiver-pressure also omits him. Removal from shortlist is not proof of zero chance. Deep receiver pressured, best carry .00950 versus best forward .00786, recycle .00877. Close holder pressure: time-to-pressure 3.45→.61s deep and 3.27→.61s middle; best carry worth falls .00980→.00418 and .01339→.00666 respectively. Deep still has a valuable forward escape; in midfield forward choices disappear and all eight recycle. Not a rigid threshold or universal direction preference.

Original cover withdrawal moved CBs into counter-pressure vicinity, lowering estimated cost of being robbed (.00718→.00586 deep; .00366→.00296 middle). That is **not** a clean exposed-defence contrast. The pre-stated follow-up keeps depth but moves CBs wide: costs .00718→.00770 and .00366→.00375. Same increase under close pressure; safe forward still wins when open, middle recycles when pressured. The loss calculation reacts to genuine current protection and nearby recovery, not an automatic penalty for advancing players. Impact modest and no independent match-benefit claim.

**Actual phase limitation:** all synthetic initial thoughts have freshness 1, not a settled-versus-regain manipulation. Small eight-game normal 45s phase check (`phases.py`; exploratory episode-first criteria, only own CDM, exclude first 15s/restart) emitted **zero selected rows** in both original and diagnostic capture. The selector floors thought time to the preceding 0.1s frame, potentially missing a new holder, and reads last-touch `Frame.side` rather than controlled possession. The zero-row result cannot establish genuine phase eligibility or absence of episodes. Preserve historical selector and no inference; a future approved audit must use actual controlled-holder/GOT event chronology, include loose-ball gaps, and verify alignment to thought time. No expansion or new physical replay. Historical team-level midfield forward/long overuse (.75/.34 vs .43/.11) and slow early deep progress remain open, not established current CDM faults. Current controlled A demonstrates discriminating route, pressure and loss judgement, not that the historical metrics are resolved.

## B — Central protection

Opposition DM carrier; central receiver slot8 vs removed to remote position, partner provides cover or not, another player already delays carrier or not. Single pivot cover supplied by another midfielder, double pivot by other DM. Compare within formation; geometries differ and not a causal single-versus-double formation evaluation.

| Context | Single ground-central risk | Double ground-central risk |
|---|---:|---:|
| Remote receiver | .003949 | .002197 |
| Central outlet | .008125 | .020268 |
| With teammate cover | .004706 | .008103 |
| Central outlet, carrier already delayed | .006881 | .014365 |
| Delayed carrier + receiver cover | .004008 | .005866 |

Central threat matters; existing shared ground protection reduces central risk in all pairs. All-route risk can remain higher (different variant, e.g. single .009554→.009222); not the same measure. Single pivot uncovered central threat: preferred backward protection gains .004210 vs staying, drops to zero with another midfielder covering; 8/8 paired first target changes (>1m), all uncovered back, covered stay. When another defender delays carrier, corresponding gains .004232→0, again 8/8 target changes. Double pivot with carrier unpressured still prefers moving towards carrier (+4.65m target on average), while central risk falls .020268→.008103; existing other threats can justify same movement. With carrier already delayed, additional coverage changes 2/8 matched first targets (>1m); no prescribed handover. Candidate movement reduced late central risk relative to drift when uncovered (single .007574→.006097, double .020425→.017170), with cover risk already substantially lower. No shot outcome/marking frequency claim. No recurrent specific wrong belief shown.

## Visual observation (existing records)

[Matched path panels](PATHS.png) show seed 89101, non-mirrored, six primary starts: initial player positions, initial chosen target, and actual CDM/ball paths for 1.8s. Middle A open ball progressed +14.39m x, while pressured example played sideways/back (−2.26m x); single B uncovered initially aimed back and moved −3.96m x, covered initially chose stay yet later moved −2.36m x as play developed. Double B with carrier delayed can have the same first target and different subsequent trajectories. The short paths show that judgement is conditional, not a fixed instruction; no claim of full-body or match outcome validation. No rerun needed to inspect the recorded frames.

## Disposition and regression

A: retain existing shared central possession judgement; preserve unresolved actual-phase/match discrepancies. B: retain existing central protection; downstream line coordination, runner sharing and role responsibilities still partial. C: no distinct pre-reception fault isolated by A/B, conditional investigation not triggered. Existing `as_it_comes` forecasts arrival, reuses `with_it`, applies orientation/turn and pressure feasibility, plus propagated forecast covariance; not a new pre-touch validation. Reopen specific repeated wrong valuation when actual relevant evidence (perceived pressure, route viability, cover, transition state) supports it, not to fit averages.

14/14 existing focused regression tests: DecisionVariability (native #154 and goalkeeper C/D and earlier randomness/covariance controls), SeesThePointOfDefending, KnowsWhenHeCanBeRobbed, TurnsWithAManOnHim, DefendsInTwos, CoversForAMate, LeavesHisPlaceWhenItCanBeSpared, SeesABodyInTheWay, PlaysItAsItComes, ObservesPassEvidence. No runtime changes; unchanged 65/65 practice baseline and fixed cumulative CPU last accepted 103.4% of 4859ec6 vs 110% ceiling; no fresh cost measurement needed for evidence-only. No body or specialist work. Independent review accepted A/B and skipped C; 46/46 assessed within foundational scope. [Real-football comparison and resumption gates](../../DEFENSIVE_MIDFIELDER_INTELLIGENCE.md#84--real-football-comparison-and-foundational-acceptance). Merge after relevant checks/no new failures and pause.

## Reproduce

From branch root with existing practice deps:
```sh
set -e
p=docs/experiments/defensive-midfielder
out=$(mktemp -d)
export PYTHONPATH=.
python3 "$p/probe.py" > "$out/BASE.json"
python3 "$p/probe.py" diag > "$out/DIAG.json"
python3 "$p/probe.py" follow > "$out/FOLLOW_BASE.json"
python3 "$p/probe.py" follow diag > "$out/FOLLOW_DIAG.json"
python3 "$p/phases.py" > "$out/PHASE_BASE.json"
python3 "$p/phases.py" diag > "$out/PHASE_DIAG.json"
python3 "$p/summarize.py" "$out"
```
The last command checks parity and exports EVIDENCE.csv in the temporary folder. No temporary hook enters practice runtime.
