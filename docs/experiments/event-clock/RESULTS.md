# Event-clock refactor: chronology corrected in isolation, football not yet accepted

**All runtime trials rejected at source control gate.** No production changes, protected matches, physical changes or 320/CPU claims. Continue #177's approved architectural work, not a new positional weight. Existing #166/#168 remain untouched. We define three event-clock invariants: the contemplated self position and all observed/conditional participants of a tactical scene use the same elapsed time; protection before a hypothetical possession/access event is distinguishable from possible help after it; role release shall not be granted for an event that cannot yet have occurred. A defender may prepare before contact if credible threat and opportunity justify it. Preserve present manager role, uncertainty, skill and purposeful movement. No new time horizons.

## Source and tests

Reused the 24 independent CB shadows from #176/#177 across seven complete German learning transition passages and five settled strata, same source, initial body, seed, other 21 players and ball. These are individual shadow replays, not two simultaneously replaced defenders, no actual counterfactual team result. A, A+B, C, A+C each 24 shadows; B standalone 14 key shadows. All direct Notes timing and chosen options matched native Thought for each compiled runtime trial. The additional print-only causal/route-type/central-condition diagnostics reproduced exact full native Frame/Thought/Event field hashes and all Notes for cases1006/1008 compared to #176's original traces. No separate plain-build benchmark repeated for failed proposals. 134 per-shadow/per-version rows in RESULTS.csv including 24 baseline. Original source-selection and phase boundaries retained; no protected data or invented training cases.

## A: same candidate and scene clock

Existing `moment` uses `t=max(ahead,met)` to place all participants, then `imagine` inserted self position at the earlier fixed `.9/1.6` Way sample, even when the hypothetical ball contact is later. Replace self insertion with the existing `Way/run_on` continuation evaluated at the actual conditional `Scene::since`, retaining original two movement samples exactly and existing late discount. It is a conditional continuation, not a guaranteed future plan. If destination achieved, stop there. This is not more forecast scenes or new weights. Also applies to existing successor scene.

#1008 RCB mean path gap14.7→10.0m. At9s baseline(36.0,34.8), A(22.8,40.6), recorded pro(23.24,59.25): depth improved without adequate ball-side coverage. #1008 LCB gap4.4→5.6m. #58 LCB longitudinal reversal37.1→27.0m versus actual pro4.4m. #1006 RCB safe own-phase gap2.9→4.3, #1015 RCB4.1→4.0. #43 RCB reversal worsens72.4→86.6. A corrects one chronological contradiction but not an accepted independent runtime.

## B: current holder route timing, not a new scene

Replace the first known opponent-holder defensive scene with the *currently observed* scene, keep later sample and future holder. Candidate's attainable movement after existing NOTICE reaction time is the start of potential route interception/recovery, absolute time relative to scene; direct body screen, current offside line, current immediate shot and direct pressure remain evaluated from actual current geometry. Other defenders still use existing uncertain perceived motion. Added no third scene or extra danger score. Loose ball retains original conditional contact scene because there is not currently a holder to launch a pass. Tested standalone and combined with A. #1008 RCB unchanged with B alone (14.7m gap), A+B10.4; #225 LCB gap5.6→9.9/10.1; #1004 RCB gap12.8→6.4/6.6 but reversals20.6→45.0/45.4; #1006 RCB2.9→6.0, LCB4.8→2.0. B did not deliver balanced football, reject.

## C: event-conditioned role release

While ball is genuinely loose, evaluate existing manager/mark role at both existing sample times using same-time teammate/mark coasting, current role retained in each conditional outcome before predicted contact, own/opponent roles conditionally weighted by existing race estimates after possible contact, ordinary known-possession roles unchanged. Existing post-regain risk retained in the not-yet-resolved remembered-own branch; no new weights. Move `held` relief to the conditional defensive branch only once its holder could exist, rather than all role cost at an earlier time. Existing `Kind::win` special relief (previously discounted *whole approach* price regardless of actual self arrival) now uses same existing self-first confidence only for possible own branch after self contact can occur. This does not magically prove secured control; `race` still first arrival, #176 validated contact control evidence for key case1006 remains. Never remove preparation from tactical valuation: even before contact, A's existing conditional tactical scene still values prospective opponent danger.

C only and A+C both reject. #1008 RCB mean gap17.0m; at9s(18.6,34.5) too central/deep, pro(23.24,59.25). #58 LCB C-only reversal38.5 and A+C50.3, pro4.4. Some useful contrasts #1006 safe role preserved more than previous #176/#177 variants (RCB gap4.4 in both, LCB4.1 C-only /2.4 A+C), #225 RCB reversal38.3→22.4 both, #1004 RCB gap12.8→5.2 both but LCB reversal worsens17.9→36.3 C-only/33.4 A+C. Chronological consistency does not itself represent which ongoing rest-defence responsibility is threatened.

At identical case1008 .875s model self(41.056,43.937), role prior(44.684,30.363), loose p_own=.588 and both predicted contacts2.183s, after both samples. C correctly refuses release before contact, but the retained remembered attacking role prefers inward(42.85,39.27) at costs .855/.796 vs outward(39.26,48.60) 1.021/1.143. A's same-clock prospective tactical calculation actually reduces opposing worth at later sample .003516→.002831 for outward, yet after own-side opportunity competing, full gain only .000132→.000161. The old favorable outward choice partly came from *future* `held` credit .328/.405 applied to earlier movement. Removing that invalid relationship exposes missing continuing responsibility rather than proving the old discount concept good in all situations. No new arbitrary role price reduction.

## Exact simultaneous clock/availability audit

Same-state diagnostic calculates original and A versions side-by-side then restores state; no chosen baseline decisions changed (exact hashes and all Notes). Case1008 5.575s p_ours=.626675, t_ours=2.920132, t_them=1.961705, self at(39.189,44.981), role(37.785,35.918). Original menu central (37.785,35.918) pace .6 vs wide (25.369,50.812) pace .6. A puts central at(37.785,35.918) and wide at(32.878,47.644) at actual 1.9617s conditional opponent contact. Both sample scenes then use same physical positions, same late valuation discount relative to each sample.

Highest-value LA receiver route from that conditional holder is native WAY39 **lofted**, to (15.798,54.625), access 2.039707s after contact. Existing teammate RV is currently estimated y44.85, actual y44.03, velocity(-3.0,+.25); LA currently actual y52.12 and velocity(-3.8,+4.5). RV future route certainty .498261, direct screen0, possible stop .418714, goal-side delay .639207, arrival2.281422. The candidate self:
| A same-event calculation | central | wide |
|---|---:|---:|
| self route arrival s | 4.468151 | 2.460511 |
| self possible stop | .006968 | .330955 |
| self predicted delay | .000677 | .584083 |
| self current/direct screen | 0 | 0 |
| route chance | .29279843 | .29279843 |
| route goal value | .02225251 | .02090296 |
| opposing worth late sample | .00529190 | .00517168 |
| total weighted gain | −.00177408 | −.00166238 |
| existing positional price | .00384741 | .01405786 |
| existing effort | .00436516 | .01087382 |

Identical route chance is not an arithmetic error: existing aerial `Moment::weigh` takes minimum survival (strongest stop) because shared uncertain landing is correlated. RV is forecast better stop than our improved wide candidate. The route's actual direct screen from mate2 .089 is distinct from RV's potential future help, and #177's positive case1006/#1004 current multi-lane controls show genuine simultaneous protection can exist. Do not blindly multiply all aerial stop probabilities or give each player an exclusive mark. The recorded actual RV remains centrally placed y~43–44 through9s, and pro RCB tracks LA goal-side from2–10s while LA never receives. That supports a continuing responsibility interpretation without proving RV physically could not contest a hypothetical high ball or revealing professional intentions.

**Conditional diagnostic, not runtime/intention estimate:** only for WAY39, suppose RV stays with that observed central work through this *hypothetical* LA aerial arrival. Preserve RV direct screen (zero), all other RV routes, all other players/routes, general behind coverage. Temporarily remove his possible future landing stop and delay on that specific alternative (proof by condition, not action taken); restore all arrays after evaluating. Baseline parity exact.

| A + RV conditional unavailability for WAY39 only | central | wide |
|---|---:|---:|
| route chance | .34846923 | .33700305 |
| route goal value | .03932155 | .02650486 |
| opponent worth late sample | .00632450 | .00550033 |

The existing tactical wide improvement becomes 6.85x on that late scene (.00082417 instead of .00012022). But after averaging the two original samples and weighting the opposition possession branch (.373325), it contributes only approximately .00026 **extra** gain to the full comparison (original A gain gap .00011170). Existing price/effort gap .016719 exceeds that by a large margin. Even a defensible conditional availability distinction cannot alone explain enough improvement to claim a working role change. Other future responders still matter. This is not a claim that a teammate would actually choose to stay central under all opponent choices, or that the pro would concede otherwise.

## Next architectural investigation boundary

The precise outstanding distinction is physical ability to reach a future path vs actual availability while maintaining existing protection. Role geometry measures manager shape and geometric mark vacancy; these remain legitimate residual future tasks (personal anchor, remote/uncertain shapes and tempo). `Moment` values actual route potential but independent `room/holds/stops` treat every potential path as if that defender can choose it in isolation. The current factual evidence shows no justifiable simple modification of loft aggregation, no fixed limit on how many threats can be covered, no certainty about teammate intentions. It does show why self improvements can disappear inside existing projected teammate protection, and why correcting chronology alone cannot create competent defending. The next bounded investigation should assess whether a teammate can provide prospective help without relinquishing present protection before the opponent accesses it, using observed movement/reaction, actual route time, direct multi-lane screen and existing uncertainty. It must preserve simultaneous compatible screens, distinguish conditional assistance from current coverage, and measure actual football on full matched passages. Any shared runtime change needs competent current source controls first, then fresh paired320, professional replays, regressions and fixed cumulative CPU <=110% of4859ec6. No adoption of A/B/C yet.
