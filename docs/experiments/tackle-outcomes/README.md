# Bounty 1: consistent tackle outcomes (2 January 2027)
**Current status:** #184 merged into Mainn; final reachable timeline passed 102.9% CPU, 65/65 practice and exact detailed regressions, 320 fresh paired matches and all 1,594 instrumented horizon checks. Earlier draft findings below are historical.

Baseline: `a934f52` (Mainn; includes #182). Codex's video shows a red/green local test but no pushed checkpoint; remote heads had no corresponding branch. Reproduce independently.

**Acceptance before testing.** A defender who takes the ball has no defensive positional debt; on failure both tactical danger and coverage use the same existing beaten position at both horizons. Let W be the existing weighted win value, B the conditional danger if beaten, C the full conditional positional debt if beaten, E the existing effort and p the existing chance of winning. Value is pW − (1−p)(B+C) − E. Break-even against raw alternative S is (S+B+C+E)/(W+B+C), subject to existing numerical bounds. Do not use already weighted C again in that equation. No changes to actual contact, chance estimation, option uncertainty or other options' valuations. Neither lower tackle rate nor greater success rate alone is a success criterion.

Test moving carrier, both horizons, coverage present/absent, zero and ordinary tackle chance with real native decisions; compare unchanged baseline. Vary football situations and abilities in four-plus-second live play; professional learning replays are conditional shadow-play evidence, not alternative physical outcomes. Fresh paired ordinary matches measure challenges, beaten events, retention, shots, possession and adverse passages; no forced statistical targets. Existing practice and detailed-engine regression checks, no new failures; cumulative CPU ≤110% versus `4859ec6`. Protected datasets locked. Full native contact execution is unchanged and not validated here.

## Native result
Mainn failed the new real chooser assertion: when no teammate covered, the cost of arriving at the ball was .00339815, while the cost of the actual failed forecast was .00783384 (2.31× in this independent fixture; Codex's prior 6.2× was a different start). After correction zero-chance cost = .00783384 and 6.506% chance cost = .00732413. With cover, failure cost .00405762 and 6.335% chance weighted cost .00380058. Both horizons, probability, raw gain and the break-even threshold pass in all four combinations. The test fails on unchanged Mainn and passes on the candidate; no new forecasting parameters, execution or randomness changed. The previous lunge timing heuristic is untouched.

## Learning evidence
173 distinct German tracked approach situations, one per possession passage, selected one second before a close approach from 1.6–9m; varied pitch thirds, motion directions, speeds and whether another teammate was within 6m (geometric cover proxy). Each was tested at defensive ability 40/75/90 with the same seed and initial recorded player velocities, normal sight, 8s live. These are 519 paired live runs, **not** 519 distinct football geometries. The 130 single-defender 75-rated shadow replays retain the recorded ball/21 other players, so test decisions and path rather than alternative tackle execution.

| Live short-start outcome | Mainn | Candidate |
|---|---:|---:|
| Won tackles (all) | 29 | 29 |
| Beaten (all) | 22 | 25 |
| Shots | 70 | 70 |
| Goals | 9 | 9 |
| Successful passes / attempts | 659/1130 | 683/1121 |
| Focal defender tackles won | 9 | 6 |
| Focal defender beaten | 6 | 9 |
| Focal opponent-held chosen win thoughts | 21 | 12 |
| Beaten followed by opposition shot within 5s | 7 | 7 |

The 3 skill variations share the same underlying geometry and seed; the 3 extra misses are one distinct football situation, not three independent findings. In the professional frozen replays, 1,288 opponent-held thoughts per version: chosen tackle movements 5→9, differences in 2 of 130 passages. Mean focal-to-ball gap: source 9.647 m; Mainn 10.091 m; candidate 10.093 m. Not a measurement of tackle success or professional quality.

**Full live passages from identical real starts (12s, native thoughts, 1s setup).**
- #260, 0.85s: unchanged perceived carrier, win .3062, gain −.003447, effort .004114; tackle price .007902→.008732 and raw −.015463→−.016293. The baseline chose tackling over a better raw movement option (−.015038), then won at 1.167s. The candidate chose that movement instead; the ball was later shot at 11.95s. This is an adverse example of declining a tackle that happened to work, not a proof of intrinsically worse expected judgement.
- #533, 3.558s: win .2805, gain .003328, effort .002314 unchanged; failed-path price after weighting .023572→.016401. This time the tackle is cheaper, so the ordinary uncertain chooser selects it despite a better raw retreat (−.011606 vs tackle −.015387). It misses at 3.567s. The alternative move value is unchanged; no new bias or forced tackle was introduced. This is a real adverse passage and a reminder the existing variation can choose a lower raw value.
- #785: clean tackle at 2.358s on both builds; #219: a miss at 1.125s on both. No universal tackle prohibition or forced success.
- #302: an actual shot at 4.642s on Mainn was absent in the candidate; #770 the opposite (additional candidate shot at 5.733s). #757 candidate goalkeeper tackle won at 4.942s. Do not infer improvement from the favourable clips alone.

Five extended adverse/favourable passages reproduced the original eight-second win/miss/shot event counts exactly with diagnostics enabled. The real left panel is a recorded tracked reference, not footage of a different physical outcome; source human thoughts are unavailable.

## Ordinary matched football
Fresh seeds 8600001–8600320, symmetric 4-3-3 level 75, 120s each, normal sight, 640 live matches / 1,280 simulated minutes. Bootstrap CIs below are paired resampling of the 320 games (10,000 resamples, RNG seed 184), total-count differences, not equivalence claims.

| Measure | Mainn | Candidate | Difference and 95% paired bootstrap CI |
|---|---:|---:|---|
| Tackles won | 217 | 214 | −3 [−29,24] |
| Beaten | 268 | 264 | −4 [−38,29] |
| Shots | 545 | 535 | −10 [−46,26] |
| Goals | 86 | 90 | +4 [−13,22] |
| Passes attempted | 8,357 | 8,407 | +50 [−48,148] |
| Retained | 6,734 (80.58%) | 6,770 (80.53%) | +36 [−73,146] |
| Beaten events followed by opposing shot within 5s | 65 | 74 | +9 [−9,28] |
| Held frames of 384,000 | 187,045 | 186,914 | −131 [−2568,2322] |

The last shot-related count is per missed tackle, so multiple misses can count the same later shot; not necessarily nine additional distinct shots. Neither match-performance improvement nor equivalence established. Inspect worst paired divergences and the first change.

### Ordinary adverse passage audit
The five largest +2 missed-tackle-followed-shot differences were revisited, including the full two-minute preceding decisions, not just isolated misses. In all five, the two misses in each candidate passage preceded **one** shot (four distinct later shots across four seeds and two separated shots in 8600298). Important distinction:

- 8600171: same scene until 59.492s, defender 13 by own goal. 21 non-tackle raw options exactly equal. Tackle chance .289647 and gain/effort unchanged; price .014125→.009548; its raw value −.109269→−.104693 beats retreat −.106272. Candidate misses twice (59.500, 60.233), then one shot at 61.033 goes wide. Direct adverse change; not two distinct shots.
- 8600320: same scene until 30.633s, defender 20. 21 non-tackle raw options identical. The raw tackle chance is only .028258; price .010989→−.000957 because the existing failed forecast is nearer valuable positional responsibilities. Its raw value −.034282→−.022335 beats the best raw movement value −.023377. At 31.033 he reassesses chance .265391, misses at 31.092; a pass follows, another defender misses after a loose-ball pursuit, then goal at 35.4. The negative debt is not a new reward: the existing relative-to-reference `Places` cost allows credit. This is a limitation of the existing conditional failed-position model worth further investigation, not justification for clamping a signed cost or adding a tackle threshold.
- 8600178: first action divergence 47.425s (same perceived ball, 21 unchanged alternative raw scores; a cheaper tackle selected); candidate misses at 74.05 and 75.917s, one shot at 78.333s in an already different passage.
- 8600091: first change 59.75s due to an increased conditional cost, prompting a move instead of tackle. Both later candidate misses ~21s after divergence, one shot.
- 8600298: first change 28.633s due to existing choice persistence/spread resolving an alternative movement differently when tackle score changes; all 21 movement raw options identical. Two misses in later, different passages. Do not treat as paired identical football situations.

These direct adverse outcomes merit disclosure, even though the aggregate intervals include zero. No hard cutoff, new reward, uncertainty adjustment or forced outcome proposed.

### Confirmed blocker: the inherited failed-position forecast can be unreachable
Isolated diagnostic of the actual native decision at 30.6333s in seed 8600320. The observer is at (25.798,31.346)m moving (3.810,.707)m/s; ball (29.422,31.529). `soon` to ball .743s. The same `soon` estimator shows that even a **direct** run, without first attempting a tackle or recovering, cannot reach either inherited failed position:

| Horizon | Existing failure location | Direct arrival | Conditional positional debt |
|---|---|---:|---:|
| .90s | (34.890,34.773)m | 1.614s | −.001408 |
| 1.60s | (35.146,36.198)m | 1.741s | −.000562 |

Both negative debts credit covering responsibility from physically unavailable space. This is no longer merely a bad simulated result: the first divergence is a tackle valued partly for protection the defender cannot provide. The same timing defect also occurs in seed 8600171 (.90s prediction direct arrival 1.486s) and at the subsequent seed 8600320 attempt (.90s forecast direct arrival 1.059s). The predicted beaten location was already used for danger on Mainn, but its introduction into positional debt exposes a previously hidden contradiction. The corrected expectation equation itself remains valid; the inputs are not always physically credible.

**Recommendation: retain the proven arithmetic in this draft, not merge it yet.** Do not clamp negative debts: a genuine failed challenge may still leave useful coverage. Do not further tune weights, probability, or variability. The smallest next correction to investigate is a shared conditional tackle trajectory on the *existing* horizon and arrival/Way calculations: before an attempt can occur both outcomes share the feasible approach; after an attempted challenge, the existing beaten target must be bounded by achievable movement and remaining time. The threat and coverage calculations must consume the **same** physically credible state. A direct-reach cap alone is an upper bound, not proof of a reachable path via ball contact, and may inadvertently credit a failed defender with immediate pressure. Review this bounded timing correction independently, test the two adverse passages plus clean and covered/uncertain controls first, then fresh paired match/CPU checks; no production forecast change beyond the reviewed branch.

## Regression gates and computing
- Native C++ chooser red/green exact arithmetic, all four fixture combinations pass.
- [Sandbox PR CI run 53242933191](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53242933191): 65/65 practice tests; WASM build and browser smoke successful. Full detailed [CI run 53242933232](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53242933232): 697 tests, 8 failures/8 errors/7 expected failures exactly identical to Mainn a934f52, zero new/changed failures; all 13 non-unit jobs pass. No physical development changed.
- Full interleaved `practice.compare 4859ec6 a934f52 . --cost --all`: 96 ×25s per version, same isolated cloud session. Reference 166.8s CPU projected per 90 minutes; Mainn 170.1s (102.0%), candidate 174.1s (104.4%), within 110%. Difference candidate vs Mainn +2.4 percentage points. This is a thinking gate, not a detailed-body benchmark.
- Raw manifests and structured results in this folder; selected actual 12s native full-passage recordings and complete thought/option/trajectory JSON archived with the owner. Protected data not opened. Diagnostic instrumentation executed only on separate temporary copy.

## Approved timeline refinement (02 Jan, 03:51 UTC)
Before testing: use the existing prediction of time to reach the challenge plus the existing foot swing time; until then the two hypothetical outcomes share the same approach state. From that approach position and velocity, use the existing Way/legs integrator for the remaining horizon to bound the inherited failed target. Immediate danger and positional debt use that one failed pose. A successful holder has no defensive debt only after the contest; expected success/failure values and the break-even equation use the same conditional values without multiplying failure twice. Preserve regular movement, loose-ball logic, uncertainty, actual tackle probabilities and execution. No new weights or artificial restriction. Retest the directly adverse ordinary seeds, both earlier/later horizons, cover, successful and failed tackles, and unchanged non-tackle valuation at matched first thoughts before wider validation. A feasible pose alone does not establish better football.

### Independent read-only survey outside tackling (Mainn a934f52)
Scope is diagnosis, not approved runtime changes.
- **Confirmed inspector mismatch.** `without_it` notes label scenes with nominal AHEAD and self Way samples even when `Scene.since = max(AHEAD, met)` is later and valuation uses `Way::at(scene.since)`. Loose-ball win may also be evaluated with a different `go_in` possession picture than the ordinary `im` used for notes. This is evidence-reporting inconsistency, not proved decision-value failure.
- **Conditional loose-ball risk.** `go_in.worth_it` depends on with-self possession race; initial `coverage[h]` is created only for original `im.worth_it[1]`. If pursuing introduces an opponent-held branch which was negligible in the original no-self race, `weigh` can score event danger but fall back to the earlier positional cost. Needs a fixture establishing activation (not merely geometric possibility). Existing transition rule deliberately keeps present attacking responsibilities until possession loss is credible, so do not remove it blindly.
- **Confirmed common clock convention mismatch.** Own-ball `with_it` advances launch scene by .15s; `Moment::ways_to` computes .15 + turn + flight relative to those already-advanced positions. `then(a.there)` and interception `cut_out` reconstruct from original Now using that local elapsed duration directly. Off-ball anticipated receiver adds `launch.s.since` (.15) to `launch.there`. Same relative-duration ambiguity in clearance estimates. It is a reproducible code convention difference, not yet proof which launch preparation should count or performance impact; real execution backswing .2s. Diagnostic: trace source launch time, relative flight/arrival, actual reconstructed scene time and ball contact on matched ground pass, blocked path and clearance before proposing runtime change.
- Other sequential movement adjustments in `moment` (closing, shifting, dropping, following) add displacement while limiting local velocity. Check against existing reach estimates in a separate focused diagnostic only if matched passages demonstrate a meaningful impossible prediction. No fresh broad prediction system or manager-role adjustment justified.

**First refinement result.** The native test now covers both horizons with .705s contact and 1.110s contact (the .9s horizon remains an approach), two teammate-cover states, zero and ordinary tackle chances: all 8 combinations pass actual chooser gain, price, raw worth and break-even arithmetic. The first distant diagnostic fixture at x13m was outside the existing 1.2s eligibility range; moved the *test start*, not the engine threshold, to x15m, which exercises the intended horizon. Both direct adverse seeds 8600171 and 8600320 were independently rerun to 120s. All 1,200 actual frames and all events per seed exactly match Mainn; all chosen action fields also exactly match. Previous draft's two added misses at 59.5/60.233s and the 31.092s miss leading to a goal are gone. Four already chosen option price values have changed across these replays without a forced movement or physical execution change. This is causal progress, not broad performance validation. Fresh professional starts, fresh match pairs, regression and fixed cumulative timing gates remain required.

**Contact momentum refinement.** An independent `soon` check of the same near-goal decision (seed 8600171, 59.492s) found that chaining Way samples still let the observer stop instantly and reverse: the .9s pose required 1.350s direct arrival even though the older baseline needed 1.486s. No regression claim was made from restored paths alone. Preserve momentum a defender cannot have shed within the elapsed time using already rated acceleration/braking. Bound any remaining Way/arrival disagreement on the same existing segment using `soon` (numerical bisection, not a tackle permission threshold); use the ordinary coasting forecast if a moving player cannot remain at the starting point. Both threat and positional values use that resulting pose. No new model weight or restriction on tackling.

The independent native turning/velocity test and eight conditional arithmetic controls pass. Reproduced six actual forecast/horizon pairs in the two adverse match seeds. All six now pass the existing direct arrival estimator and all post-contact estimates fit their remaining time. Seed 8600320: .9s forecast direct .743s (precontact), 1.6s forecast direct .921s, postcontact .524s of .657s. Seed 8600171: .9s direct 0s because the attempted contact is within reach, postcontact .673s of .700s; 1.6s direct .954s, postcontact .953s of 1.4s. This is coherence under the existing practice movement model, not detailed body biomechanics. Native evidence is attached below. The 80 new distinct German learning passages (previous indices excluded) include already-engaged and jockeying defenders, three skill levels each; fresh ordinary seeds 8611001–8611320.

**Final-timeline adverse controls (after momentum correction).** Seed 8600320 still reproduces every Mainn frame/event exactly; the same-state tackle raw value is now −.031732 (rather than −.022335 with unreachable credit), versus best raw movement −.023377. He does not take the 2.8%-chance challenge. Seed 8600171 now differs again in the original near-goal challenge: the reachable failure trajectory yields raw tackle −.102027 vs retreat −.106272 (same .289647 estimated chance, now physically coherent), so he takes it, misses twice then one wide shot at 61.033; Mainn conceded one shot at 60.125 and no goal either. The first refinement's exact replay result is therefore **not** the final result for that seed. A bad random outcome is not by itself a bad decision. No forced retreat or parameter adjustment. Need assess broader behavior rather than fit this case.

Fresh 80 distinct unused professional passage starts × three skill ratings (240 paired native live runs, 8s each). Tackles won 9→9, beaten 21→21, shots 21→21, goals 0→0, passes 513→507, retained 324→324. Focal defender misses 12→12, no focal wins on these starts; chosen opponent-held win thoughts 6→9, same first choices. Sixty independently shadowed professional defender paths: 519 opponent-held thoughts on each, tackle choices 4→3; mean ball-distance 12.362m source, 11.987→11.984m simulated. These are not a match-performance improvement claim. Explicit old clean-tackle/failed-tackle controls are being replayed on the final candidate too.

Final candidate also preserves the exact clean focal tackles in original learning cases #785 (2.358s) and #260 (1.167s), preserves the miss #219 (1.125s), and avoids the extra failed tackle previously introduced in case #533. Native full-passage clips include both direct ordinary adverse cases (#8600320 and #8600171) and the clean professional-start control; Mainn, first arithmetic fix and final timeline shown separately for ordinary play. No artificial movement or cherry-picking only successes.

## Fresh full-match and CI gate — final momentum/arrival runtime
Exact runtime checkpoint `2645b8ae6d6cabd650b5c36d982830e0fc1cb5a2`, ordinary seeds 8611001–8611320, symmetric level-75 4-3-3, 120s, normal sight. 640 games / 1,280 simulated minutes, 320 paired games resampled at game level (10,000 resamples, RNG seed184).

| Outcome | Mainn a934f52 | Final timeline | Difference and paired 95% bootstrap CI |
|---|---:|---:|---|
| Tackles won | 226 | 252 | +26 [0,53] |
| Beaten | 259 | 268 | +9 [−26,45] |
| Shots | 541 | 539 | −2 [−43,37] |
| Goals | 86 | 92 | +6 [−12,24] |
| Passes | 8302 | 8245 | −57 [−150,40] |
| Retained passes | 6628 (79.84%) | 6560 (79.56%) | −68 [−170,32] |
| Beaten events followed by opposing shot within 5s | 55 | 59 | +4 [−11,20] |
| Held frames (of 384,000) | 184444 | 185737 | +1293 [−1134,3665] |

No statistically secure match-performance claim; possible increase in reasonable challenges, with win share 46.6→48.5%. Neither force fewer tackles nor dismiss the adverse passages. Worst and favourable pairs inspected separately below.
Final [Sandbox CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53246140736): 65/65, browser and WASM success. Final [detailed-engine CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53246140795): 697 tests, same 8 failures/8 errors/7 expected, 0 new/changed failures, all 13 non-unit jobs green. Actual code outside the practice brain and test unaffected. No protected data opened.

**Selected new ordinary passages (actual matched first divergences).** 8611211 at 91.892s: near-tied raw tackle/retreat (−.019876/−.019957), 26.7% predicted win; miss at 92.092s and shot at 96.025s; later second miss after trajectories already differ. 8611269 at 34.792s: raw move −.017749 vs tackle −.017778, initial p=0; existing decision variation selects approach, and the physical lunge rechecks later at 35.183s (miss, then goal); no claim the original zero chance was still true at later contact. 8611085: 17.4% tackle at 12.592s, miss at 12.600, both versions face shot at 12.700 (candidate goal). Six subsequent misses in the candidate occur after differing passages; do not call seven independent identical-state failures. In contrast 8611180 goes from one clean tackle/one miss to four clean tackles/no miss in different later play, and 8611063 stops repeatedly pursuing a zero-chance candidate at 103.525s; repeated misses fall 7→1, wins 0→2. No fixed action preference or universal improvement inferred.

**Reachability audit:** separately instrumented the *actual native chooser* on all 80 new professional starts at level75 and ran complete 8s live passages (no instrumentation in normal match code). 1,594 conditional forecast horizons: 556 awaiting contact, 1,038 post-contact. Every final position was reachable by that horizon under existing direct `soon` checks; every post-contact pose was reachable from its contact pose in the remaining time. Zero violations (maximum excess negative at −0.000008s direct, −0.000153s after contact; float logs six decimals). Win forecasts ranged 0–31.58%; no artificial certainty inserted. This is evidence of coherent existing calculations, not a claim of exact biomechanics.

The selected ordinary first-divergence traces also identify a follow-up question distinct from timeline consistency: `lunge` recomputes timing-only `steals` and compares it to the stored break-even `m.needs`, whereas the initial expected-value calculation uses `W.duel*steals` and an existing teammate discount. The scale/clock difference is visible in code; the actual contact-time beliefs/threshold need a separate diagnostic before assigning fault. Do not simply prohibit approaches with low initial estimates or change the already validated chance model.

## Completion — merged runtime
Owner merged #184 into Mainn at 04:14:39 UTC, merge commit `136c1d1f13d619bd0f9f7d4f0ee559cc549e3a86`; exact tested runtime tree from `2645b8a`. Final isolated 96×25s interleaved gate then completed: reference `4859ec6` 156.6s projected thinking/90min, old Mainn `a934f52` 161.8s (103.3%), final timeline 161.2s (**102.9%**, within fixed 110%). Same-session difference −0.4 percentage point within measurement variability; no speed-up claim. Fresh 320 pairs and 65/65 practice + exact detailed CI verified; no new regressions. This validates coherent reachable tackling forecasts within practice physics, not perfect defending or a statistically established match-performance improvement. Other clock/commitment issues remain separate evidence, not implemented here. #183 combined CPU must be measured independently.
