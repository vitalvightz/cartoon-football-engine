# Goalkeeper match-first validation — frozen Mainn, 31 December 2026

**Discovery accepted by user; not a runtime candidate or closed match gate.** Mainn `79c06caac12e78cebdae4e52fd4111f440ccadd2` (#157), all 36 practice C++/Python source/test blobs verified exact. A–D foundational judgement remains accepted; match evidence exposes problems that checklist/controls alone did not show. [Method recovered from Claude's five investigations](METHODOLOGY.md) · [pre-stated match plan](PLAN.md) · [match-discovered follow-up plan](TRACE_PLAN.md). No protected data, new physics, runtime change or new CPU gate.

## 1. Exposure and comparability

64 frozen normal 120s games at seeds 8920001–64, balanced 4-3-3, level/keeping75, natural vision, first 15s excluded using existing `practice.real` live filter: **102.68 live minutes**. Existing seven German fixed-camera men's Bundesliga 1/2 learning matches, 368.76 live minutes; these were fitted previously, not held-out proof. 11,480 real and 5,116 practice sampled keeper contexts across both sides (one second apart, current/recent controlled low ball, all 22 present), common carrier proxy using real.carrier. Side/phase clocks reflect last touch; controlled carrier required for the selected moment; transition/settled bins are proxies, not exact historical possession. Existing practice live proxy excludes stationary-ball frames and the first 15s, whereas the German live flag comes from tracking metadata. Especially for keeper holding, this may alter sample availability and stopped/unresolved outcomes; even pressure/depth matching cannot remove that measurement limitation. Define attacking direction x=105 for the keeper's own team; x is distance from own goal line.

Like-for-like cells: initial ball x band, lateral distance from centre (0–10/10–20/20+), number of goal-side defenders (0–1/2–4/5+), approach speed proxy and phase. Match sim exposure to real cell means, minimum five observed real samples per cell. Block bootstrap resamples whole German match (both halves) and practice seed; 500 resamples, descriptive intervals for this learning data only. No protected or extrapolated off-screen keeper data. Use comparable situations, not averages as targets.

## 2. Recurring positioning problem: further from goal during 20–35m attacks

| Opponent-controlled ball x | Practice contexts / matched | Practice keeper x | Matched real x | Difference |
|---|---:|---:|---:|---:|
| 0–12 | 95 / 14 | 1.93 | 2.15 | −.22 (few matched) |
| 12–20 | 189 / 51 | 3.56 | 2.74 | +.82 |
| **20–35** | **198 / 164** | **6.55** | **4.74** | **+1.81m**, descriptive block interval +1.22 to +2.15 |
| 35–50 | 241 / 235 | 10.54 | 9.63 | +.91m (interval −.06 to +1.52) |
| 50–70 | 679 / 656 | 15.09 | 14.13 | +.96m |
| 70+ | 1,156 / 1,151 | 21.40 | 20.10 | +1.30m |

In 20–35m contexts, distance from ball-to-goal ray .55 vs .92m, distance behind nearest-depth outfielder 11.80 vs 15.39m, so keeper also follows ball angle more tightly and has less separation from line. Line gap partly reflects outfield positioning; not a keeper-only causal comparison.

**Same 21 real men and same ball:** 836 eligible attacks in the existing `replay.attacks` extraction, 32 sampled per ball band (0–20, 20–35, 35–55); selection on earliest eligible controlled ball and evenly spaced original spell IDs, not results. Start one second before selected moment, run 4s; substitute only simulated keeper, same initial keeper position and recorded velocities. In 20–35 group at 4s real x3.30, ours x5.69 (+2.39m); 14/32 >3m farther out (central start 8/15, wide start 6/17), none >3m closer. 0–20 group +.46m (0/32 >3), 35–55 group +1.01m (13/32 absolute depth error >3, both directions). Replays are imposed paths, not counterfactual match outcomes: real attackers cannot react to changed keeper.

**Competing explanations (not a runtime trial):** 14 discrepant 20–35 replays same starts, perfect sight reduces mean final x excess 3.93→3.17m; 12 improve somewhat but 8/14 still >3m. Two near-match controls change little. The perception contribution is real, not the whole gap. Frozen *pre-goalkeeper* #152 base `c28194bf` (local equivalent e93ffdb, verified all 36 source/test blobs) on the same 30 selected off/own discrepancy and near-match tracks at ordinary sight: **30/30 keeper paths exactly identical to current** (max coordinate delta 0). Thus these discrepancies predate C/D and are not evidence those accepted mechanisms caused them; selected clips are not a population effect test.

**Earliest traced judgement:** 4 earliest selected off discrepancies plus 2 near-depth controls; actual-world tracked capture (#152 shim), 3 thoughts per clip, verified imposed ball/21 other player positions/holder at every thought. For the 12 discrepancy thoughts compare chosen movement with existing option whose target is closest to real keeper's later position (not his private intention; mean nearest-target gap 1.83m). Mean raw preference gap +.01507 model units: gain difference only +.00011, positional-price saving +.01138, effort saving +.00358; price saving exceeds absolute gain difference in 11/12. Mean perceived ball error .47m. E.g. spell 132, ball wide near x30/y64, actual real keeper around (3,35), ours (6,41), inferred reference (6,40). Existing `belongs -> keeps_goal` is ball-relative ray/depth; `Places::costs` strongly favours that position, while attacking scene valuation often cannot distinguish other positions far from a shot or credible short future receiver. Real keeper stays more central as ball is wide. Spell 56 shows actual retreat but later/deeper than the original. Observed [matched paths](KEEPER_PATHS.png), not just final x.

**Don't assume real keeper's position is automatically better.** Existing `shot` read-only static check on 14 controlled-carrier captured observations with same other players: 7 nonzero current conditional shooting values; simulated keeper's position yields lower shot value in 5, higher in 2. In discrepancy clips only 3 nonzero, 2 lower, 1 higher; other moments are out of shooting range. Future-holder conditional values also trade off threats (spell 441). This is evidence of overly rigid/reference-dominated positioning as a lead, not established wrong shot valuation or proof always retreating is superior. Prospective cross/longer receiver, line, cover, manager and actual danger may explain central real positioning. **Priority controlled investigation:** take recurring same-geometry 20–35 examples and context-equivalent controls (central approaching carrier, wide/switch/cross threat, effective defender cover vs exposed goal); test whether an existing contextual protection/anticipation calculation can appropriately value another reachable position despite reference cost. Preserve C/D, no tuning of reference/weight to depth averages, and do not force central position.

## 3. Own-possession depth, transitions and recovery

In normal matched own possession, average depth is similar mid/high (35–50m ball: ours12.57 vs12.74; 50–70:16.82 vs17.18; 70+:23.97 vs23.31), but ray distance is much tighter (35–50:1.03 vs2.87m; 70+: .94 vs2.79m). Same 21 real players in 72 build-up spells (24 per band, own held non-GK, no keeper reception during clip): at 4s ours vs real x12.16/14.13 (20–45), 18.23/21.43 (45–70), 24.43/28.32 (70+). Middle 45–70 group 13/24 >3m closer to goal; some move too far forward instead, absolute gap >3 in 19/24. Selecting the 13 too-deep clips for perfect sight changes mean discrepancy −9.22→−9.11m (12/13 still >3). Four traced discrepant clips, 12 thoughts: mean chosen-vs-real-like candidate raw gap +.03633, positional-price saving +.03185, gain only +.00007; price dominates gain 12/12. E.g. spell 354 real keeper remains x27–29, ours retreats to x16–18 even though same team possession. In own matched observations some thought holder is misclassified or loose; derived reference for loose period is an illustrative proxy (side-on-ball can carry over). Current vs pre-GK exact path parity noted above.

**Interpretation:** generic ball anchoring can fail to follow the actual defensive line/teammate support context in real situations, but normal matched own depth not broadly deficient. Do not remove D or overfit aggressive real keepers. Secondary investigation can share the same reference/context question once the discrepancy is traced to actually undervalued outlet/protection; retain D's loss consequence.

Actual advanced-keeper transition recovery, conditional on recent own controller and new enemy controller ≤1.2s apart, keeper ≥12m out, opponent keeps it in ensuing 3s (no own controller), ball <70m: 54 real/10 practice cases, 9 matched by starting depth, ball depth and cover. Mean start x16.45 vs15.61; after 1/2/3s retreat .32/2.23/3.94m vs −.08/.51/1.44m. Small and selection-dependent, no general recovery delay established (ours retreat faster here). Must not infer all keepers should retreat sooner from section 2. Actual continuous match and physical footwork/rules remain separate.

## 4. Approaching loose balls and shots

Loose ground entries moving towards goal behind nearest-depth defenders, x<35, central |y−34|<18, not controlled by either side: 113 real and 59 practice. Real first controller within 3s: 40 keeper, 10 defender, 16 opponent, 32 stopped/live mask ends, 15 unresolved. Practice 14 keeper, 4 defender, 7 opponent, 27 stopped/live mask ends, 7 unresolved. These are *proxy* loose entries, not annotated through balls or catches. Among resolved controller events, 24/25 practice match real cells on ball-x and initial keeper-distance bands (66 real). Keeper first .542 vs weighted .759; own first .708 vs .834. Small sample, different defender/attacker movement, tracking proxy misses hand control. Initial keeper-ball distance unadjusted 6.90m vs12.04 real; do not compare unconditioned outcomes. A/B distinction still plausible in prior controls, but worth later isolating actual reach, arrival, perceived looseness and touch/catch before claiming brain wrong. No save-calibration target.

125 actual simulated shot releases after 15s: 16 first-linked goal, 46 saved/caught and 63 other outcomes (18 total goal events, so do not compute a save percentage from these incomplete links). No keeper >12m out at release, and in 24 selected goal/save-shot paths none crosses >12m within the examined two seconds. Mean release distance goal group keeper x4.75 vs save/catch4.40, shot distance 11.75 vs11.93. Cannot distinguish match shot performance from physical stand-in without event-labelled real shots. Pre-release natural thought trace: 12 first goal-linked and 12 closest shot-distance save/catch controls; all notes verified on exact original seed frames/events. Last thought before release active possible next-holder 5/12 goals, 3/12 controls; actual shooter already perceived holder 9/12 vs10/12; two perceived vs actual frame holder disagreements each (causal latency; 10Hz frame proxy). Prior C validated conditional anticipation; here activates in actual attacks, no demonstrated live performance gain or specific failure. No scene alteration or privileged target; no real shot labels available in converted tracking. Keeper dive uses simplified reach/touch/contact gates, wait for physical authority. Revisit if repeated early threat misjudgement appears rather than treating every conceded goal as a brain fault.

## 5. Distribution — shorter, but not proven wrong pass preference

Same keeper-control proxy (≥.4s control, subsequent first other controller within 5s); real 409 episodes, 257 own, 9 opponents, 21 stopped/live mask ends, 122 unresolved; practice 164, 101 own, 10 opponents, 47 stopped, 6 unresolved. **Condition on a resolved controller**, do not count unresolved as failure. 102 of 111 practice resolved episodes match real origin depth/pressure cells (266 resolved real).
| Matched resolved episodes | Practice | Weighted real | Practice−real descriptive match-block interval |
|---|---:|---:|---:|
| Own first control | .902 | .958 | −.123 to +.024 |
| Progress x | 9.44m | 14.09m | −7.28 to −.05m |
| Release to first control distance | 15.63m | 24.25m | −11.03 to −5.29m |

Thus shorter distribution is a repeatable learning-sample lead, completion difference uncertain; no evidence simply forcing longer balls would be better. Real tracking does not identify hand releases or distinguish goal kicks reliably, cannot validate the subset below. Practice events: 231 keeper distributions; 74 following caught event with no subsequent own release/restart (inferred hands), 58 own first control, 11 opponent, 4 stopped/other, 1 unresolved. Claude #126 found .21 losses of 68 hands deliveries and no perfect-sight gain. Current 11/74 (14.9%) opponent first control under this definition, no direct before/after claim given different extraction. Hands losses average attempted distance 18.59m, successful13.65m.

All 11 losses traced strictly before actual kick, plus ten nearest successful same-kind/length controls (only one successful lofted eligible, so 10 not 11). Re-run same seeds to byte-exact normal frames/events; 11/11 last pre-kick target recipient matches actual intended recipient; 8/11 raw-top choices, others small gap (max .00121 model units). Chosen likely value .866 loss vs .963 matched controls; chance is brain's estimate, not measured calibration. First events 8 opponent GOT, 3 blocks incl. one .033s immediate contact with own teammate. On 8 traceable ground losses and 8 matched ground controls, existing #137/#138 `pass_contact.race` offline earliest reach based on same actual early ground flight and velocities, replacing actual vs perceived locations at thought. Opponent earlier by actual geometry 2/8 losses, 1/8 controls; perceived geometry 2/8 losses, 0/8 controls. So 6/8 losses despite predicted teammate-first reach. 7/8 loss deliveries never bring intended recipient within 1.8m before opponent control (all 8 controls within 1.6m). In 4/8 cases the estimated earliest reachable teammate differs from the intended recipient; reach is not intention. The intended receiver's actual thoughts: at least one WIN chosen in 6/8 losses and 7/8 matched controls; 3/8 loss vs 4/8 control first post-release thought WIN, other cases perceive ball still held or prefer move; some normal reaction delay occurs in both. One .46s interception (seed8920010) recipient still thinks keeper holds at +.19s; at seed8920028 sees loose but chooses move on first thought, later chases and misses. [Observed kick traces](DISTRIBUTION_PATHS.png) show actual receiver and ball paths, not just expectation. Different kick path, earlier contact, receiver intention/response, control/reach or ordinary perception can matter. No isolated recurrent keeper-specific wrong pass value demonstrated.

**Follow-up warranted:** isolate whether hand-delivery target/physical release, initial receiver's expected arrival/control or commitment/communication is the earliest wrong understanding in repeatedly lost teammate-first ground releases. Reuse actual hand cases and nearest successful controls, frozen exact kick and receiving paths, existing safe-pass methodology #126; test competing explanations one at a time. Do not repeat perfect sight indiscriminately or change global pass length/reward. Existing body/first touch, hand/foot execution and collective timing may be necessary; shortness alone is not proof of overly cautious brain.

## 6. Disposition

- **Priority:** keeper positional reference/context, especially 20–35m opponent-controlled ball: recurring gap in ordinary match cells and real replacement, persists perfect sight and pre-#152. Actual value decomposition points to reference/price, not demonstrated wrong direct shot judgement. Test specific repeated central/goal protection or support contexts before proposing smallest correction; no forced depth or wider angle.
- Next: hands distribution and actual receiving path, distinguish keeper judgement from shared receiving/intention/control/execution. No evidence for global passing preference fix. Own-possession tactical height/lateral difference is a related lead, but normal matched depth close; leave separate until role/manager context clear.
- Track loose-ball intercept and recovery evidence as provisional samples; defer save/catch/parry/dive outcome realism, cross/aerial claims, full-body locomotion/reaction, legal handling and continuous match authority to approved physical/rules development, or future real event-labelled evidence.
- Preserve A–D (#152), CB recovery (#154), foundational FB/CDM, and 46/46 research/controlled checklist. Do not pronounce match validation accepted; await independent review of this evidence and controlled follow-up priorities. Once goalkeeper match gate accepted, repeat CB, FB, CDM before another role. Current last fixed CPU 103.4% vs110%; source identical, no candidate or new CPU proof.

## Reproduce / files

From frozen Mainn practice checkout with existing dependencies, put these **offline** scripts on the path and set explicit output and learning folder (never protected). All source and selected evidence in this folder; bulky raw game/observation exports are generated on demand, not duplicated in repository.
```sh
p=docs/experiments/goalkeeper-match
export GK_EVIDENCE_OUT=$(mktemp -d)
export GERMAN_LEARNING_FOLDER=/path/to/previously-used/german
export PYTHONPATH=.
python3 "$p/matches.py"
python3 "$p/measure.py"
python3 "$p/replays.py"
python3 "$p/tracked_notes.py"
python3 "$p/perfect.py"
python3 "$p/live_notes.py"
python3 "$p/distribution_race.py"
python3 "$p/receiver_notes.py"
python3 "$p/recovery.py"
python3 "$p/shot_check.py"
python3 "$p/summarize.py"
python3 "$p/compact.py"
python3 "$p/plots.py"
# Frozen prior runtime: separate git archive, absolute script/output/data paths.
abs=$(realpath "$p"); base=$(mktemp -d)
git archive c28194bf3a53399838572824de5344658cd7dcab | tar xf - -C "$base"
(cd "$base" && PYTHONPATH=. python3 "$abs/historical.py")
```
[Matched summary](SUMMARY.json), [per-replay depth](REPLAY_SUMMARY.csv), [historical exact path summary](HISTORICAL_SUMMARY.csv), [tracked thought components](TRACKED_SUMMARY.csv), [ordinary thought trace](LIVE_SUMMARY.csv), [distribution races](DIST_RACE.json), [receiver thoughts](RECEIVER_NOTES.json), [conditional shot checks](SHOT_CHECK.json), [recovery](RECOVERY.csv), [shot releases](SHOTS.json). The seven exact public file names are enforced in measure.py. Real and simulated ball/path comparisons are descriptive; figures actually inspected at selected starts.


Follow-up: user approved the discovery and requested a bounded contextual-positioning investigation. See [causal findings](CONTEXT_RESULTS.md); runtime unchanged and distribution remains separate.
