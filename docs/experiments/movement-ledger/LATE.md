# Cover before a delayed contact

The 105-pair comparison uses the frozen 110742d. The first shared build with the carrier correction is 3fa55a4. The late build changes only the generic formation credit earned when a conditional contact stretches beyond an ordinary movement sample.

## Why the earlier calculation was misleading

Reviewed [PR 141](https://github.com/vitalvightz/cartoon-football-engine/pull/141) at d546a10, its archived patches and [decision record](../../history/testing/DEFENSIVE_COVER.md). Both the future cover and teammate-only timing experiments increased perceived gaps. Charging distance and then delay could inflate the spread of option values and penalise genuine shared protection. The [team map](../../PLAYER_INTELLIGENCE_2_TEAM.md) also records why changing a global shape weight failed. This trial neither increases a teammate's distance nor assigns him a man.

- In think.cpp, run_on integrates speed along a direction. The keeper forecast adds only extra achievable recovery beyond coasting, retaining observed uncertainty. The existing keeper rule applies to a current or credible subsequent opposing holder. A loose-ball forecast has a separate rule. We preserve both. Way uses the same integrator to locate the observer at each sample and Way::at continues it to a later contact.
- In guess.hpp, soon estimates the direct travel time using velocity along and across the run, acceleration and top speed. This is an estimate of possibility. It does not predict a teammate's intent.
- In worth.cpp, Moment::opponent already estimates travel and interception along candidate routes. Moment::protection reads cached arrival, delay, stop, pressure, screen and certainty. Those are evidence about actual options. Adding them as a second reward would double count them.
- Places separately values shape relative to standing in one's nominal position. A teammate and the observer compete by minimum squared distance. In 1008 the forecast gave CB2 credit for being 19.24 m from the far role because the nearest alternative was 21.91 m away. The [original breakdown](slot1008.csv) gave the far role alone a 0.001866 advantage against a raw winning margin of 0.000175. Both normal checks were looking at the same extended 2.503 s contact.

### What changed

The old team term used the smaller of the candidate and teammate squared distances. For an extended forecast only, when the observer's direct arrival estimate exceeds the event time, the new lower bound is the smallest of three squared distances to that role. Those are the nearest projected teammate, the nominal observer, and the observer at the ordinary movement sample. Consequently the term cannot improve on both normal progress and nominal cover solely through the extra projection. Existing positive vacancy costs remain. A role the player can reach retains the original shared comparison. Specific opponents, tactical routes, personal position, effort, possession probability, doubt, random draws and execution retain their existing rules. No distance threshold was added. The direct arrival estimate still has a boundary at event time and is optimistic about a player actually choosing that route.

[Transit](transit.patch) simply retained current duties until contact and left CB2's gap at 18.70 m. [Broad restriction](credit.patch) suppressed credit even during ordinary runs. It reached 5.97 m but [failed two regressions](regression-credit.txt), free attacker 4.234 m against a limit of 4.2 and the teamwork comparison 0.03986 against 0.03. Both patches apply separately to 3c3d4cb. The retained version preserves the ordinary sample. [All 65 tests passed](regression-late.txt) with the existing limits and additional partial-cover and recovery checks. [Isolated CPU](cost-late.txt) was 102.8% of 4859ec6.

## Professional replay

At 0.083 s the inward move's raw score changed from −0.010616 to −0.013964. Its price rose from 0.001276 to 0.004624 as the extra credit disappeared. Gain and effort stayed at −0.002163 and 0.007177. The other destination (40.75, 47.87) kept its score of −0.010791 and won. [Full paths](late-six.csv) compare both CBs in 58, 68, 156, 225, 1006 and 1008. In 1008 CB2's independent gap was 4.70 m accepted, 19.98 m carrier and 5.97 m late. CB3 still diverged at 20.26 m against 15.88 m accepted. With all defenders autonomous the two gaps improved from 15.11 and 17.36 to 11.25 and 13.09 m, still above 6.23 and 11.73 m accepted.

Across 152 transition shadows mean path gap was 7.26 m accepted, 6.76 carrier and 6.70 late. Over 44 settled shadows the same values were 7.89, 7.73 and 7.37. The 14 full-team replays were mixed. Distance to the ball averaged 5.40, 6.17 and 5.71 m by case. Settled reversal distance increased from 31.46 to 36.36 to 37.58 m. The problem of maintaining discipline when multiple players respond remains open.

## Direct check and practice

The [instrumented recovery check](recovery.txt) reproduced both native 1008 hashes at 0c6666a. For the far full-back place, soon estimated 4.293 s against a 2.503 s event. The keeper's three-step run_on calculation with the observer's own legs predicted 15.14 m of the 28.76 m needed on a direct run. The partner role was 18.46 m away with 15.36 m attainable. Reading Moment::protection left value at 0.006232805. Its HERE stop estimate was 0.00013 and delay 0.00015 for the inward option. It had not mistaken the run for a useful immediate block. The error arose when using later progress as extra formation cover. [New prices](slot-late.csv) reconcile to the actual options. This uses the keeper's recovery principle and the shared event clock. No goalkeeper logic or route values changed.

[Control](short-control.csv) and [late](short-late.csv) each played 500 seeds in two orientations of the free-attacker exercise. At 3 s the closest defender averaged 3.66 → 3.50 m, the next 9.60 → 9.15 m. In 64 FA openings, control, carrier and late recorded 14, 21 and 20 regains or tackles, 44, 35 and 36 shots, and 53, 53 and 52 carrier crossings. The six frozen exercises showed final nearest distance 5.72 → 6.30 m, unchanged from carrier. The [36 small games](coaching.csv) retain runner and pressure-exchange concerns.

On the 18 additional professional passages previously used for review, independent path error went from 7.65 to 7.52 m but reversal rose from 28.61 to 29.24 m. For the whole unit, path error fell from 8.01 to 7.53 m and reversal from 29.36 to 24.55 m. In outer-quarter observations, team path gap worsened on the original panel (10.65 → 12.17 m) and improved on the additional one (10.29 → 9.77 m). These are reused controls. Case 1008 gives direct causal evidence for one decision and does not establish a general cure for wide defending.

## 105 fresh pairs

[Matched starts](paired-cover.csv) used 9734101–9734205, two minutes each, both sides playing the same build. Only the accepted benchmark and the frozen late candidate played. These comparisons evaluate the whole refactor. They cannot isolate its latest change from the preceding carrier build. Intervals resample paired seeds.

| Measure | Accepted | Late | Change with 95% interval |
|---|---:|---:|---:|
| Longitudinal m per CB per live minute | 138.26 | 123.73 | −14.53 [−19.61, −9.64] |
| Reversal m per CB per live minute | 29.52 | 29.98 | +0.46 [−2.60, 3.61] |
| Separation between CBs, m | 11.85 | 11.02 | −0.83 [−1.21, −0.45] |
| Gap from nearest outfielder to two deepest threats, m | 4.01 | 3.81 | −0.21 [−0.30, −0.12] |
| CBs goal side after three uninterrupted seconds, % | 83.58 | 90.28 | +6.70 [2.57, 11.03] |

[All 58 flags](line-summary-cover.csv) reproduced. Raw 32 → 26, body beyond 24 → 23, body plus control or touch 14 → 13, confirmed followed by shot 5 → 5 and by goal 1 → 3. The confirmed difference interval is −11 to +9. No clear line-break advantage or recurring breakdown is established. Team tackles fell 83 → 57 and beaten events 112 → 79. Those counts alone cannot decide whether a CB made a better judgement.

### Separate pressure check

[Reception timing](receipt-comparison.csv) counted inferred outfield receipts with the preceding second live, excluding repeat touches by the same receiver. The high-third nearest gap was already 8.62 → 8.97 m one second before the touch and 7.86 → 8.26 m at the touch. The first nearest player's progress toward the initial receiver position was 0.98 → 1.05 m. All three difference intervals include zero. Within 3 m on receipt fell from 20.6% to 17.0%. Of 1180 candidate receipts, the nearest outfielder at the touch occupied slot 8–10 on 998, and CB slots 2–3 on just seven. Benchmark counts were 828 and 12 of 1024. More receipts took place with the attacking side also in possession one second earlier (806 → 967). These observations support investigating earlier team positioning and the mix of possessions before changing press timing. They do not implicate CB pursuit or establish that the cover change caused a weaker press. No pressing code was changed.

### Reproduction

Apply the existing replay instructions from README.md with the frozen checkout and label late. Use slot.py, slot_summary.py and recovery.inc for the opening audit. Check native digests before drawing conclusions. Run short_cover.py per checkout, then fresh.py cover-NAME.csv held-cover-NAME.csv --cover from this directory with each selected checkout on PYTHONPATH and new output paths. NAME is control or late. Run paired.py on the cover files. Replay using verify_line.py for each, then line_summary.py on the resulting line-cover files. Run fresh_summary.py on held-cover files and receipt_summary.py on receipts files. All comparisons take the control first. The 105 pairs are the only new match set. Keep the accepted branch unchanged pending independent review.
