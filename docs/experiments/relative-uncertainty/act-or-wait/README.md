# Acting now or waiting for clearer information — 31 December

**Archived by user direction, 31 December.** Evidence-only continuation of #149. Do not expand the commitment system without a recurring football problem demonstrably attributable to missing intelligence. Return to mathematical median interference; do not use this experiment to change urgency or commitment. Mainn #148 unchanged; #146 covariance open, clearance #142 paused. [Expectations](EXPECTATIONS.md), [timing and pressure audit](summary.log), [integrated and causal results](integrated.log).

## Architectural audit

Reused AGENTS/CLAUDE, current roadmap, brain map 8.1–8.7/7, paused body/locomotion and authority maps, testing standard, #143–149 evidence and the [six requested papers](../decisiveness/README.md#architectural-audit-and-the-research). No new research assumptions or constants. The linked Gredin studies support updating with reliable evidence, Musculus distinguishes opponent pressure from time restriction; Folke and van den Berg separate revisable confidence from action, Tajima distinguishes value maximisation from correctness. None supplies a football threshold or tells us to force early decisions.

The four questions already have components:
- **How sure?** Existing posterior, sight age, forecast covariance, uncertainty-weighted race/lane calculations and skill-dependent felt ranking. Pair-specific error is not the chance of completing a pass.
- **How much to gain?** Existing `Moment::worth`, routes, protection/loss, `Places`, `imagine`. `without_it` averages tactical and positional value at .9/1.6 s; `with_it` forecasts completed options and costs of failure.
- **What does switching cost?** Existing `Way` and movement effort in `weigh` charge distance, velocity change/turning and stopping from felt own motion; ball turning reduces `keeps(turn)`, and execution requires facing, reach and .2 s backswing in `World::kick`. Do not charge those costs twice.
- **Can I afford to wait?** Holding already has explicit .7 s future/retention/hope cost; progressive carries lose the benefit of hoping for something better with elapsed holding time. First-time control vs release includes .45 s settling and deadline .2 s until commitment. `choose` accumulates positive worth differences over median spread, leaky evidence and elapsed commitment urgency; ball news grants reconsideration, #148 resets resolved permission. Actual scheduled thought cadence .25–.45 s on ball, .35–.75 s off ball, with surprise/news able to trigger earlier thinking. The .7 s deliberate holding action is **not** the same as deciding to wait for one more look; changing its duration would change an existing physical/tactical option.

The unpriced question is not “is waiting bad?” but whether one more observation could recover more value than is lost by postponing this particular preferred action. Existing return values price risks and motion but the persistence bound still sees scaled margin/elapsed time, not the opportunity expiring or evidence becoming more useful. Do not add a second pressure or turning bonus.

## 1. Existing wait and observed movement

Same archived 96 selected ordinary positive go/go challenges; exact previous pair margins reverified within 2.4e-10 goals, all 96 recorded selections reproduced by the frozen evaluator. 57 switched, 39 retained incumbent target (36 same gear). These snapshots are from the **historical** corrected-covariance/split-stream capture before #148; frozen individual thoughts incorporate #148 as in #149. Current #148 full trajectory is not claimed identical.

With 19 of the 39 retained cases having the same actual holder, perceived holder and perceived possession side on the next thought, 15 had positive actual-geometry net margin initially, nine later, seven lost their positive margin and one gained it. **All seven lost-margin cases had increased relative movement effort** under the existing physical cost arithmetic. Information did not necessarily get clearer: comparative error improved in six of 19, mean absolute error .000683→.000849 goals. Current-geometry revaluations on a natural path, not true human counterfactuals. Prior model value is not actual match benefit.

On-ball observations, all existing 168 captures (1,054 possession/reception thoughts):
- 447 movement-panel possessions and 112 pressure-control possessions with both wait and release available. In pressure controls, descriptive nearer/farther opponent-time halves: median .7 s survival .820/.998; release more valuable 55/56 versus 50/56; wait selected 0/56 versus 4/56. Existing wait value **already responds to pressure**. Do not increase urgency from pressure alone.
- Of 561 possession thoughts, 14 retained a carry while a positive release was felt better. Only three pairs had both exact endpoints at current geometry; 13 semantic pairs were available (seven model-positive); nine subsequent same-holder/no-news semantic releases, only four closely matched endpoints. These observations do not isolate a general wrong timing belief.
- Of 493 reception thoughts, 23 retained a control-like intention despite a positive release. No strict actual-geometry endpoint match, 17 semantic pairs, ten positive. Pressure and arrival geometry change; do not bypass the existing reception commitment mechanism or infer missing direct clearance.

## 2. Combine timing and effort on the same two horizons

Use the original `Way`, forecast `Moment`, `Places` and two fixed targets. Hypothetical delayed challenger follows the incumbent until the normal next thought, then switches; both branches evaluated at the **same original absolute horizons**. No fresh information is assumed in the initial forecast. Zero-delay gain/price reproduction exact. Same-path split integration control median zero; 34/39 retained challenges lose tactical-minus-positional value beyond absolute same-path numerical difference when delaying, four improve. This does **not** include two-leg effort, so cannot itself justify choosing sooner.

For relative full value, first leg is identical for delayed A and B and cancels. Reuse the unchanged effort formula for both *second* legs from the same predicted future body/velocity with remaining horizon. No invented new effort rule and no double-charging shared acceleration. Test against 19 same-context recorded next thoughts, using actual time to that thought and shortening its horizon to the original absolute times (not comparing different future times).

| Same-horizon diagnostic | 19 cases | 17 exact gear continuations |
|---|---:|---:|
| Delayed net margin sign agrees with actual next geometry | 16/19 | 14/17 |
| Rank correlation | .714 | .696 |
| Mean absolute error, predicted vs actual margin | .000663 | .000490 |
| If assuming present margin unchanged | .001172 | .001136 |
| Relative movement effort rank correlation | .803 | 1.000 |

Median own-position error .000016m, velocity vector error .000028m/s; tails include gear/situation changes. Same-gear effort MAE .0000143 goals. **This is meaningful evidence the existing movement calculation can recognise the cost of postponing a turn.** Rolling horizons at next look had poor association; matching horizon is essential. Small selected sample, not proof of full gameplay improvement.

## 3. Is perfect information worth the delay?

Reuse exactly the prior 32 shared geometry pictures for each of the 39 retained positive challenger pairs; same sample margin maximum error 2.4e-10 goals. Let D_now be net A−B (incl costs); D_delay net relative to continued incumbent with shared first leg. Compare E[D_now] with E[max(D_delay,0)] (give waiting perfect information *between these two routes*). This measures benefit/cost in the same units, with no new threshold or evidence scaling. It is a model-relative diagnostic, not absolute action value over a causal physical counterfactual or a calibrated human posterior; covariance retained inside the samples. Full future menu not valued.

- Exact relative model favours now 35/39, wait four. Current perfect-info value median .0000234 goals; median now advantage above ideal delayed pair selection .000366 goals.
- A more generous **absolute** upper bound for waiting with zero extra turn effort and only the delayed path's minimum existing distance cost is beaten in just one of 39, zero if waiting also has free running. This illustrates uncertainty about absolute cost of two-leg delayed path. Do not present 35 as proved wrong decisions or assign the shared first leg's absolute cost twice.
- Cheap approximation of relative delay loss from already-computed early/late gross margin slope × actual scheduled interval plus predicted change in existing relative effort: rank .720 against exact sampled loss, right sign 33/39, within factor two with right sign 26/39. Reusing previous held-aware 8-picture price-only uncertainty with that approximation selects act in 28/39; agrees 32/39 with full relative model (0 false acts, seven false waits **against that oracle only**). 16 pictures same agreement. Selection deliberately conditioned on positive noisy challenges; always-act has lower total regret than this approximation on that selected model panel, not evidence to always act. Do not introduce this as a runtime override.

## 4. Causal simulation check

A disposable native hook grants exactly one already-felt-positive movement preference permission to change at the selected thought (same skill/keyed noise and normal gear selection, then all natural brain/body decisions). No scripts or override of movement physics. This is an **intervention to measure**, not a new policy. 39 paired 3.5s starts, exact +1.6s endpoint. Historical #146+#147 trajectory reproduced completely (current #148 trajectories diverge as expected from reaffirmation, so did not mislabel the historical control). All 39 interventions hit once, same pre-intervention trace and split RNG state logic, no re-evaluation of skill. All 39, including 11 cases cheap model said wait, reported.

| Exact 1.6s later (deciding player's side) | Natural all 39 | Act earlier all 39 | Natural cheap-act 28 | Act earlier cheap-act 28 |
|---|---:|---:|---:|---:|
| Own holder | 10 | 10 | 9 | 7 |
| Opponent holder | 7 | 7 | 5 | 4 |
| Loose | 22 | 22 | 14 | 17 |
| Extra forward ball progress | — | -0.184m | — | -0.024m |
| Extra running distance for actor | — | +0.727m | — | +1.049m |
| Closer to alternative target | — | 0.927m | — | 0.898m |

Scene values can only compare 13 pairs (both had a holder), eight positive, five negative; cheap-act ten both-held pairs six positive/four negative. No goals; same all-39 releases and controls (29/29 each), mixed cheap-act. End of prior 3.5s window own holder 10→9 all, 10→7 cheap-act. No established outcome improvement; no inference of more defensive laziness or poorer football from just this short selected panel. It does show earlier switching actually moves the player towards the option, often with extra running. **Do not retain a new permission rule simply because the model favours it.**

## Decision

We now have a defensible *form* of comparison of confidence, expected tactical gain, current physical switching cost and cost of delaying: express in the same actual value units, compare act-now against possible improvement after another observation, subtract only nonshared movement costs. Existing calculations can recover some of that information. But the cheap estimate is not accurate enough across the sampled cases, total gain/receiving uncertainty unresolved, and no downstream advantage demonstrated. Keep existing choice, skill differences, urgency and execution intact. No new threshold, new mechanism or runtime intervention carried forward; the median scale remains unresolved. Neither simply suppressing changes nor allowing more early changes is a validated solution. Next test, only if justified, should isolate a beneficial observable cue or lost opportunity with a downstream outcome and test a refined existing-value calculation there rather than broaden this gate; leave #146 open and clearance paused.

No production changes; no candidate survived for current Mainn live/regression/full CPU gate. Previous exact native regression and 65/65 plus 96.5% (#148) / 99.7% (#146+#148) against 110% remain the unchanged runtime checks. Do not label diagnostic intervention as a new benchmark or implementation.

## Reproduction

Apply the evidence-only [evaluator.patch](evaluator.patch) with zero-context support to previous #149 disposable fixed-pair evaluator, never production. Compile movement.cpp, ball.cpp, opportunity.cpp with existing guess/sight/worth (same -O3 -ffast-math -fno-associative-math -march=x86-64-v3). Reuse cheap-sensitivity run.py driver for movement and opportunity-relative; run-ball.py for existing panel/pressure; to compile aligned.cpp change the disposable AHEAD array from constexpr to static (remaining horizon only); run-aligned.py uses the saved movement cases. Scripts assume scratch sibling folders as previous evidence. The prior current forecast+reaffirmation tree with [live-hook.patch](live-hook.patch) (includes removing #148 line solely to match the recorded historical baseline) and replay_one.py yields causal rows; run for all 39 once. Analysis scripts consume those diagnostic outputs; no raw tracking or binary captures committed, only aggregate logs and small reproducible sources.
