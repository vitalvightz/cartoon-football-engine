# Uncertainty, tactical value and decisiveness — 31 December

Evidence-only follow-up to #149, Mainn #148 (`3453752`). #146 covariance and #142 clearance remain held. [Expectations](EXPECTATIONS.md), [pair diagnostics](summary.log), [gain decomposition and skill controls](components.log), [revision examples](revision.log). No reserved data, new match experiments or runtime tuning.

## Architectural audit and the research

Rechecked AGENTS/CLAUDE, brain map §§6–8 (especially 8.6/8.7), locomotion/body/authority maps, master roadmap, testing standard, #143–149 and their regressions. The relevant chain already exists:

| Question | Current mechanism | Gap or caution |
|---|---|---|
| What do I know? | sight/guess posterior, age, velocity; #146 corrects omitted future covariance; surprise, visible ball changes prompt rethinking | A precise location does not imply a precise difference in action value. |
| What could I do? | `Moment::weigh/worth`, `imagine`, `Places`, existing pass shortlist, positional costs and movement opportunities | Outcome risk (pass completion, tackle, possession loss) is already priced, not comparative confidence. |
| What does changing cost? | `Way` starts from actual felt velocity; `weigh` charges running distance, velocity change/braking via existing W.running/W.turning. On-ball turning reduces safe release probability; carry and wait consider lost possession and elapsed holding time. | Do not add a second turn/switch penalty to the same value. These are already option values, not the separate opportunity cost of delaying a decision for new information. |
| What do I prefer? | `choose` ranks expected worth plus skill-dependent keyed noise. Reception uses its own intention/doubt. | Residual skill judgement is not forecast error. Median scales both noise and positive evidence, allowing irrelevant candidates to affect choices. |
| When do I revise? | Positive raw margin over median spread, leaky `m.doubt`, elapsed commitment urgency (`W.sure*exp(-elapsed/URGENT)`), ball news grants fresh reconsideration, #148 consumes reaffirmed permission. | Existing urgency is an estimate, not a measured football criterion. Different evidence scales cannot simply replace the old denominator. Repeated posterior estimates are not independent observations. |

Research reviewed against the implementation (primary paper/author abstract where full text not accessible; no football threshold derived):

- [Gredin et al. 2018, PMID 30024211](https://pubmed.ncbi.nlm.nih.gov/30024211/), expert/novice soccer anticipation task: experts adapted gaze and expectations to prior tendencies, and were less harmed by incongruent information. Supports weighting evidence by relevance rather than demanding greater persistence of better players.
- [Gredin et al., online 2020/issue 2021, PMID 33320053](https://pubmed.ncbi.nlm.nih.gov/33320053/), skilled soccer video anticipation, manipulated reliabilities of previous tendencies and unfolding movement. Reliable new movement information reduced reliance on weak priors. This supports reliability-sensitive revision; doesn't measure tactical choice margin in goals or validate a prescribed switching rate.
- [Musculus et al. 2021, PMID 34470909](https://pubmed.ncbi.nlm.nih.gov/34470909/), expert/non-expert soccer with opponent pressure, time constraint and 360° scenes. More skilled players chose better; shorter decision time improved option/decision quality in that task whereas opponent pressure impaired it. Pressure is not the same as elapsed time; do not just turn up urgency when opponents approach.
- [Raab and Laborde 2011, PMID 21462689](https://pubmed.ncbi.nlm.nih.gov/21462689/): 54 handball players, laboratory tactical choices; intuitive preference associated with both faster and better choices. Supports existing limited good-option-first search, not forcing the first option in football or changing the shortlist size.
- [Folke et al. 2017](https://doi.org/10.1038/s41562-016-0002), repeated value-choice experiments: low confidence predicted subsequent revision and higher-confidence choices had fewer preference inconsistencies. Eye behaviour indicating uncertainty was not itself a sufficient predictor of revision. No direct mapping from geometric SD to a commitment threshold.
- [van den Berg et al. 2016, PMID 26829590](https://elifesciences.org/articles/12192), four subjects in lab motion discrimination/reaching; late sensory evidence could change confidence without changing action, or reverse both. Model accounts for sensory/motor processing delay and energetic cost. Supports reuse of evidence and revision, not a second decision brain or a football-specific numeric threshold.
- [Burk et al. 2014](https://pubmed.ncbi.nlm.nih.gov/24651615/) manipulated physical effort in changing reaching choices; [Tajima et al. 2016](https://doi.org/10.1038/ncomms12400) distinguishes value-maximisation from merely maximising correctness, where reward and time costs matter. [Cisek et al. 2009](https://pubmed.ncbi.nlm.nih.gov/19759303/) supports urgency acting on updated evidence in changing lab conditions; [De Martino et al. 2013](https://doi.org/10.1038/nn.3279) separates confidence in a value comparison from outcome risk. These support the distinctions, not the exact game arithmetic.

## 1. Confidence and potential gain are not interchangeable

Same archived paired scene distributions (strict fixed endpoints where available; semantic-only receiving explicit). For each D=A−B, sign confidence P(D>0), favourable amount E[max(D,0)], adverse amount E[max(-D,0)], and net difference = favourable − adverse. The latter two quantify model consequences, not just frequency. Current option value already accounts for risks and own movement effort. These perturbations keep existing scene covariance within each sample; do not treat sample means as independent calibrated posterior utility or multiply outcome probabilities by confidence again.

| Actual-geometry diagnostic | Pairs | Raw nominal choice wrong | Sample-mean choice wrong | Sign-majority wrong | Total model regret, nominal → mean → sign (goals) |
|---|---:|---:|---:|---:|---|
| Held movement | 395 | 38 | 37 | 36 | .03362 → .02472 → .02503 |
| Held possession | 130 | 20 | 18 | 16 | .00305 → .00224 → .00223 |
| Held receiving (semantic) | 140 | 14 | 13 | 13 | .02060 → .01461 → .01466 |
| Real learning receiving (semantic) | 82 | 10 | 7 | 8 | .02451 → .01754 → .01902 |
| Incoming pressure (semantic) | 65 | 33 | 36 | 34 | .24522 → .31279 → .28049 |
| Exact positive movement challenges | 96 | 18 | 20 | 20 | .01222 → .01896 → .01896 |

The pressure caveat is consistent with earlier synthetic geometry/availability limitations. The 96 exact challenges are conditioned on the existing noisy liked option being a positive challenger; replacing the initial ranking indiscriminately is not supported even there. Totals are summed model regret across correlated snapshots, not expected goals in a match or actual human errors.

Same sign confidence need not imply same gain. In the 96 exact cases, 44 are unanimous over 32 pictures, but cases 6 and 15 have mean net improvement .000158 vs .020318 goals (129×) with equal unanimous confidence. Case 1 has confidence 29/32 (90.6%) yet .008719 net improvement, much greater than some unanimous cases. The action may be both risk-bearing and worthwhile. Correct choice frequency alone is insufficient.

### Frozen evidence substitution (not runtime decisions)

Reuse the exact previously accumulated old doubt and current urgency only to expose units mismatch. No new parameter and no threshold fit. Signed sign score = 2P−1; consequence-balanced score = E[D]/E[|D|] (equal to favourable-minus-adverse divided by their sum); both are dimensionless. For one thought substitute nonnegative score for old positive normalized margin. A fully certain tiny gain and fully certain large gain both yield one; neither metric expresses absolute benefit.

| One-thought experiment | Switches /96 | Switches with negative actual-geometry margin | Holds with positive actual-geometry margin | Model regret (goals) |
|---|---:|---:|---:|---:|
| Existing median | 57 | 9 | 30 | .04975 |
| Exact relative SD substitution | 90 | 16 | 4 | .02136 |
| Sign-confidence substitution | 83 | 15 | 10 | .02778 |
| Consequence-balanced substitution | 87 | 15 | 6 | .01965 |

The bigger number of switches is **not inherently bad**: all three arithmetic variants reduce model regret on this selected frozen panel, because they accept more positive (sometimes sizable) gains, while being wrong more often on negative-margin alternatives. The initial-pair result is mixed (above); prior doubt still in old units, not a continuous trajectory or a validation of new evidence. No justification for setting the old .6 bound in new units; do not tune it to recover old counts. A confidence-only rule also ignores actual stakes, and changing noise scale with this would conflate residual skill with forecast error.

## 2. Tactical gain: narrow the expensive part

Recovered existing nominal option fields (one nominal thought per previously selected snapshot, no extra sample re-evaluations for §1). Across 1,795 controlled and 97 learning receiving pair fields, nominal value errors vs previous captures ≤2.42e-7 goals (compiler roundoff). In the 96 fixed cases, exact sampled gain SD exceeds price SD in 10/96 (earlier *local* estimate 11/96). Nominal absolute gain contrast correlates .757 with gain SD, but case 93's nominal tactical gain contrast is 9.2e-8 goals while actual sampled SD is .000793; nominal magnitude is not a safe uncertainty surrogate. On-ball physical success-risk proxy sqrt(pA(1−pA)+pB(1−pB)) correlates .349 with relative SD, only .082 with absolute truth error in 130 held possession comparisons; on 82 real receiving semantic pairs .333/.015. Do not reuse physical success probabilities as confidence in the value difference.

One targeted diagnostic decomposes the existing `Moment::worth` return into its four already-computed additive terms (HERE, ranked positive routes, open ground, losing possession), preserving the same side, horizon and future-holder blending. No new value model. Same 96 fixed pairs and 32 perturbation directions; exact component sum agrees within 7.7e-9 goals; recompiled total max difference 6e-7 vs saved reference; max relative SD difference 0.0042%. The exact **ranked routes** term is largest of four in 61/96; open ground 24, HERE 7, loss 4. In the ten gain-dominant cases, routes largest five, open ground five.

| Exact sampled price + one gain component (oracle, not cheap estimator) | Within factor 2 of total SD |
|---|---:|
| Price only | 93/96 |
| + HERE | 94/96 |
| + ranked routes | 96/96 |
| + open ground | 93/96 |
| + loss | 92/96 |

The route contribution is a promising narrow location for improving the estimate, not a runtime fix: it still relies on `Moment::weigh` chances, positive-route max, spatial overlap weighting, defensive recovery/loss and shared geometry. The 96/96 result uses exact **sampled** price and routes, not approximate held-aware price or cached nominal routes; no claim of a cheaper route estimator. A fixed right-now route can become unavailable; cannot simply differentiate one selected lane or add outcome risk. On-ball/receiving remain distinct because no price term exists and availability/targets change. Future work should explore shared sensitivity of the already cached route contributions *only if* the commitment/evidence interpretation has a defensible validation. No new repeated runtime brain evaluation.

## 3. Reconsideration is not inherently wrong, and better players already recognise good options earlier

Observed existing #147 frozen natural trajectories of four causal starts: 611 choices with an incumbent, 29 where current was both raw and felt best but a positive doubt balance remained below the bound, without fresh news. A signed-evidence subtraction could extinguish all earlier doubt in some situations. Two next positive switches would be delayed because they need that earlier evidence. Revaluing each exact chosen and incumbent path against recorded actual current geometry (fixed target and gear, original/corrected covariance separately):

| Player/time | Nominal improvement (original) | Actual-geometry improvement | Additional movement effort already charged |
|---|---:|---:|---:|
| 2 at 2.283s | .000864 | .001260 | .001274 |
| 7 at 3.142s | .000956 | .001627 | .001057 |

Both decisions are better under the same value model despite expensive turns; similar truth margins with corrected covariance. Thus no evidence that simply subtracting earlier doubt whenever current is best would improve these two decisions. #148 already handles resolved reaffirmation. General invitation to reconsider and positive preference for a particular alternative are not identical; carryover might be useful when earlier evidence is incomplete. Do not remove it just to suppress switches. These examples are not observed human intentions or downstream outcome proof.

Reuse the prior 645-start #148 and #146+#148 panels; 32 matched rating-40/95 starts. In #148 first best *perceived-valued* intention is selected 15/32 vs 28/32, mean first regret .0000970 vs .00000408 goals; first thought time .05s both. Switches total 15 vs 13; median release .275 vs .258s (different action types, not reaction time calibration). #146+#148 same initial best count and switches, similarly lower regret for rating 95. Better choice quality at the first thought is already present, not merely fewer revisions. No changes to skill, perception, or execution.

## Disposition

Retain current production commitment mechanism and calibrated forecasts in their existing branches. Pair confidence and tactical difference are useful but do not justify an old-bound substitution; no calibrated joint uncertainty for on-ball choices or inference of the value of waiting for another observation. Keep physical switching cost in existing action values and time urgency/revision in the existing chooser; don't double-price. The smallest promising future direction is to measure **value of delaying versus acting on current evidence** separately using existing wait/current-path and horizon machinery, with matched situations where a cue becomes clearer or disappears; compare regret of delay to regret of acting, not merely switch count. The route component is the narrow existing gain term to examine if a cheap estimator is justified. Do not add a new action-selection system, parameter, decision head, or threshold based on these frozen diagnostics. Existing skill effect and useful changes of mind must remain.

No production code changed. No candidate survived the joint confidence/commitment gate to validate in live behaviour, regressions or full CPU. Previous unchanged #148 runtime full gate 96.5%, #146+#148 99.7% vs 110% (65/65 both, CI baseline-identical failures). No new full benchmark is meaningful for evidence-only changes. [Targeted native test recheck](native-recheck.log) passed: 1,024 seeds, 631 useful stronger alternatives preserved, rating errors 422/285 and 472 new-epoch changes unchanged. #146 open, clearance paused.

## Reproduce

Use the earlier saved frozen captures and disposable evaluators from #149 and #147/#148 evidence. Copy `nominal.cpp` to the #149 shared evaluator and `nominal-fixed.cpp` to the prior fixed-pair evaluator; compile against their existing guess/sight/worth source. Copy scripts to a sibling experiment directory as before. `extract.py` obtains matching nominal fields; the existing cheap-sensitivity/run.py driver produces nominal-fixed.jsonl. `analyze.py` only consumes saved sample arrays and those nominal fields. Apply `gain-components.patch` to the previous disposable reference evaluator (not runtime), compile reference.cpp, use same run.py for gain-parts.jsonl; `components.py` uses those and previous paired control results. `revision.cpp` uses prior four-case frozen evaluator input base capture 3 and exact ordinal pair; no extra simulations. Only compact aggregates and reproducible source committed.
