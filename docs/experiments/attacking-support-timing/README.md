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


## Follow-up: original horizon, omitted passes and event-time causal audit (2 Jan)

**Bounty remains open. No runtime implementation approved or made.**

### Origin and reusable mechanisms

- [Historical Steps 2–4](../../history/intelligence/STEPS_2_TO_4.md): the 2.4→1.6s run-valuation change was made because the ball usually moved on before a defender would reach the carrier; by itself the original experiment reduced the nearest defender's separation from 10.4m to 6.2m. Subsequent effort/position calibration was necessary. This is pressing evidence, not an optimal universal cognitive horizon. `think.cpp:AHEAD` cites approximately 1.6s possession in seven learning matches and [Link & Hoernig (2017), Table 4](https://doi.org/10.1371/journal.pone.0179953), 60 German matches/53,354 detected individual-control intervals, average individual control duration 1.2±1.0s. That measure excludes flight before the next player's control; it is not a measurement of pass anticipation limits.
- Existing `race` uses perceived ball `path`, `meets`, `soon`, arrival uncertainty and physical reach. In `without_it` both attacking and defending loose-ball scenes use `moment(..., ahead, ..., met)`, with actual scene clock `max(ahead,met)`; `Way::at` continues the observer's attainable movement at that clock. `as_it_comes` already evaluates receiving choices at one's predicted arrival and re-bases uncertainty. `with_it::then` values an action at its predicted arrival, blending `trust(takes)` and current value (the separately recorded release-clock convention remains unresolved). #184 already uses contact and failure timelines. These are reusable, not a reason to turn hypothetical passes into certain possessions. `trust(t)` continuously falls with forecast variance; the explicit `.15+there<=1.6` guard in future-holder selection suppresses the entire extra scenario, not the existing carrier's ability to play that pass. Removing the guard alone would compare a later reception with an earlier current-holder scene, repeating the clock error.
- `place_everyone` already uses a formation prior on **present** positions: uncertain/poorly observed teammates lean toward their remembered role with teamwork and system knowledge, not perfectly observed ones; velocities remain perception-derived. `moment` then propagates velocity/variance and applies holder placement/offside to attackers. It does not model an attacker's purposeful future role maintenance/rotation. Defender motion has extra ball-oriented press/recovery/shift and goalkeeper adjustments, but no guaranteed assignments. `Places` prices nearest occupancy, not whether a teammate actually intends to fulfil a responsibility. #141/#164–169 rejected treating generic reach or reciprocal movement as guaranteed cover.

### How often does the time gate exclude a valuable receiver?

Same frozen 24 ordinary and 82 professional full passages; exact original frame/thought/event parity verified again. Read-only log of every already-valued ground route, per distinct receiver, before the existing eligibility gate. Matched actual holder and original selected aim/pace/value. A positive route means original net tactical value >0; “best > other” means greater than the best eligible ground route and existing nonpass competitor (not necessarily better than every lofted route or guaranteed to be playmaker's actual choice). No additional selection threshold.

| Evidence | Ordinary | Professional shadow |
|---|---:|---:|
| Matched held-teammate thoughts | 20,929 | 946 |
| Positive late ground route, no eligible positive ground receiver | 7,618 | 430 |
| Best positive ground route is beyond 1.6s, its receiver has no positive eligible ground route | 10,421 | 566 |
| Same, also beats existing nonpass competitor | 4,690 (22.4%) | 310 (32.8%) |
| Median arrival of best late ground route beating eligible route | 1.960s | 1.953s |
| Successful ground transfers with matched final observer(s) | 309 | 148 |
| Actual recipient positive but omitted by ≥1 observer solely by horizon | 205 | 81 |
| Same, omitted value exceeds eligible ground and nonpass competitor | 148 | 39 |
| Actual reception proxy within 1.6s despite predicted late arrival for ≥1 observer | 81 | 8 |

Ordinary successful transfers from actual kick/next control events (385 total; 143 flight >1.6s); professional 177 low-ball changes of controlled player within source possession phases (87 last-control to next-control >1.6s). Use each observer's latest matched thought in preceding 1s, not every subsequent thought as a separate pass. Professional release/control is a 5Hz proxy, and matching recipient is not proof the predicted delivery route was identical. Many genuinely late transfers should not be represented as already completed at 1.6s. Median existing provisional confidence for the high-valued otherwise-ineligible receiver if time gate were ignored: .128 ordinary/.113 professional. This demonstrates recurrent **omission of future-holder knowledge**, not a proven gain from including it.

Real sequence WMX half1 side0 phase13387, focal8 at 4.533333s: receiver5 positive net .00566853, completion .97458911, existing nonpass .00544479; predicted arrival 1.611883s, actual receiver-control proxy 1.266667s. No eligible receiver; exclusion of 12ms over model horizon. WOY phase10275, focal2 at 7.083333s: receiver5 value .00531906 vs nonpass .00341644, predicted1.866565s, recorded control proxy1.516667s. Neither passing opportunity would be removed from the **ball holder's** own choice; the off-ball movement assessor misses the extra holder scene.

### Responsibility prediction: a separate limitation

Even with the same actual carrier throughout both horizons, the clock/coasting forecast predicted that a slot would become ≥1m more vacant from .9 to1.6s in 9,232 ordinary slot-thought samples; in 4,117 (44.6%) actual nearest-teammate distance did not increase. Professional 89/311 (28.6%). Full shared scene 3,964/9,315 and 84/298 respectively. These are correlated slot-thought samples, 1m is a descriptive diagnostic bin not an engine threshold; distance alone does not prove role intention. In the same professional WOY10275 phase at 5.383s focal2, role5 expected gap 4.70→6.81m, actual 5.25→3.40m, nearest teammate5 both times. He later receives the real pass. A teammate's future responsibility is not guaranteed by present velocity, even absent a turnover. Preserve uncertainty and existing role prior.

### Arrival-event causal test, not an enacted candidate

Preserve stock .9/1.6s pressing/current-holder pictures. In a diagnostic copy, rank existing positive ground routes without the horizon eligibility gate. For best late route only, construct receive and current-holder conditional scenes at that **same predicted arrival** using existing `moment`, `Way::at`, `Moment::worth`, and original `future_weight`. Compare incremental reception-vs-no-transfer tactical value and shared positional vacancy price at this time; use existing .5 late contribution and confidence so no new risk score, tactical bonus or time cutoff. Keep personal role anchor and turnover debt. Evaluate only on copies of the actual menu, preserving original fixed price in event-only test; separately assess already tested aligned short-scene price plus event difference. No movement, perception or actual choice changed. Common predicted movement effort cancels in the conditional difference; inspect separate existing extended `Way` effort sensitivity (not a retained new formula). Do not assume beyond-horizon continuation is free or that two future branches are equally likely.

- Eight preselected real passage thoughts (correct receiver, late and misleading predictions, wide negative control) and six ordinary actual successful-transfer thoughts from three arrival bands: **0/8 and 0/6 event-only raw-best changes**, including every stock path exact. Aligned short price plus event changes 2/8 professional controls, including the harmful wide case, 0/6 ordinary. 
- Expanded to all 82 professional passages: 583 matched thoughts whose highest-valued existing ground candidate arrived beyond 1.6s. Event only changes 3/583 raw best, all >1m alternative pose separation; short-clock/shared-scene alignment plus event changes 13/583. For 526 thoughts with complete arrival context, predicted displacement error vs recorded focal displacement 4.967→4.961m (event) and 4.981m (aligned); 3 event flips, 2 closer/1 farther, but initial shadow divergences 7.9–17.1m make them weak football evidence. Extra-effort sensitivity changes 21/583 ranks, not a basis to tune effort. All 82/82 original defined-field digests identical.
- The wide-run control remains blocked: at 1.891667s the newly represented GK arrival1.684759 receives existing weight .083459. Hold net -.004619→-.004593; wide forward -.010854→-.010824; inward -.004630→-.004609. Wide option remains well below hold despite properly event-timed tactical and positional differences. Alignment again favours inward (-.004531 vs hold -.004734). Correcting the arrival eligibility is insufficient to restore that run's tactical value. The existing model reacts to imminent pass/space but does not adequately recognise the later coordinated value of keeping width through goalkeeper recycling in this instance.

**Decision:** a short pressing horizon is not a universal reception horizon, and positively valued later passes are often omitted. Arrival-based event forecasting is a viable reuse path mathematically, **not yet a justified football implementation**. The one aligned event revaluation did not functionally improve the required support; do not merge a speculative change, extend global horizon or alter weights. Investigate the already existing possession/space/role valuation at the receiver's subsequent phase, and whether its predicted teammate movement protects rather than abandons the relevant roles. Only a demonstrated causal correction preserving negative controls warrants the fresh paired 320-match, regression and fixed CPU gate. Pressing's actual behaviour cannot be claimed safe until runtime validated; here production pressing remains unchanged.

Supplemental backup in owner's saved files: `Bounty 4 - arrival-time causal audit.zip` (SHA256 `3a44b73ad5c9f6b4dfac843243919e518b8acab93537d3d50cf15940a270cc28`), containing exact diagnostic source patches, actual-route summaries, complete per-thought logs, scripts and stock parity. Existing full passage backup contains underlying recordings. `Bounty 4 - pass arrival and support examples.mp4` shows professional tracking vs stock shadow. No training, protected data, runtime or parameter modification.


### Approved bounded runtime candidate (validation pending)
The owner subsequently approved correcting the reception eligibility bug independently of the outstanding supporting-run valuation. The first incremental event-difference implementation cost 122.24% of fixed `4859ec6` (24-start screen); duplicate-work prototype was slower and nonidentical. Neither retained. The smaller candidate uses the existing late attacking scene at a credible late reception's arrival, compares continued possession and the successor at that same event time, and prices the same teammates at that time. The early scene, defensive pressing horizon, defensive next-shooter eligibility, original confidence and tactical weights remain unchanged. Unlike the read-only incremental diagnostic above, this also evaluates continued possession later; the wider football gate must test the consequences. No new parameters. Mirrored native test recognises the positive 2.648485s ground reception and verifies equal event times, conditional blending and unchanged defensive clocks. Full native decision test passes. Full 96-start 25s fixed CPU gate: reference 80.5766s; Mainn 83.9375s (104.17%); candidate 85.1728s (105.70%). This is an experimental backup, **not approved for merge**: 320 fresh paired ordinary matches, professional full passages and complete regression checks pending. Supporting-run valuation remains a separate open issue.
