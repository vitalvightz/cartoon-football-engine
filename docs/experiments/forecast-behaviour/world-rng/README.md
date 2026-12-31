# Shared world randomness — architecture audit (31 December)

**Classification: confirmed causal-isolation/reproducibility fault; no demonstrated gameplay-distribution or intelligence fault.** A separate perception stream is worth considering for reliable experiments, not as a way to make players more realistic or recover possession statistics. No runtime change, no new dependency, no merge. #146 and median calibration remain open; clearance #142 and detailed physics stay paused.

## Present implementation and evidence

Read AGENTS, brain map 7.2/8.6/8.7, roadmap, body/authority, practice-versus-engine boundary, testing standard, #143 randomness evidence, existing replay/inspect/edit tests and [#146 frozen-thought and event trace](../adverse-causal/README.md). Mainn `413ff03` and #146 original `5ebce75` have identical World, sight, body and state files for this mechanism.

- **Brain:** #143 addresses each decision draw by player, thought epoch, purpose and semantic option. No advance of the world RNG for choosing an option. Existing skill and change-of-mind effects remain.
- **Practice world:** `practice/world.hpp::State` stores one `Luck`, seeded in `World::begin` as match seed×7919+13. Increment-and-mix (SplitMix64-style) produces uniforms; Box–Muller produces normal errors using two uniforms. No future draw is read by the brain. `World::look` consumes at least four uniforms for ball noise, even on exact sight; accepted player measurements consume eight each, and an accepted noisy ball velocity adds four. Acceptance uses geometry, attention and prior uncertainty. Position errors of adjacent players and ball intentionally share two Gaussian components: preserve this correlation, not the incidental sharing of the world cursor.
- The same state supplies pass/cross/shot execution, dribbles, spill/body touches, tackles, interceptions and keeper outcomes (`practice/world.cpp`). Their existing error scales and eligibility use physical evidence and attributes. Changing an earlier sight changes what numbers these events get, even when their inputs are fixed. The next unused draw does not become intrinsically worse merely because an earlier draw was consumed.
- **Replay:** `State` includes the random cursor in kept checkpoints; inspect (`World::look_into`) reruns a copy, edits restore a checkpoint. Same-seed replay within one unchanged version is already deterministic. These guarantees do not imply the same random event draws between versions. `SameSeedSameGame` and `ChangedWhileItRuns` cover this. #146's three adverse replays and one contrast already show the first common-before-state look consuming respectively 28→32, 32→16, 36→12 and 84→60 uniforms. This shifts later sight and execution draws before or after the first material decision. Do not infer that this caused the losses; the event-level audit remains the relevant evidence.
- **Detailed match:** `match/state.py::Dice` already provides named streams for movement, passes, pass physics, shot physics, touches, crossing, aerials, discipline, timing etc. This is a useful existing architectural principle. The practice pitch is not the detailed C++ body, which must not be changed for this audit.

## Why this is primarily a testing issue

A good pseudorandom stream approximates independent draws. Under that model, state-dependent stopping/consumption based on observations already made doesn't change the conditional distribution of the next unused variate. Reassigning draws can create a different realised pass, not intrinsically a different pass-error law. Conversely, common-random-number comparisons work when the **same** random inputs are used for comparable purposes; merely setting the same seed does not ensure that. This is established simulation methodology, not a claim about how humans generate movement errors.

Sources: [L'Ecuyer, 2007 simulation keynote, common random numbers and synchronization](https://www.iro.umontreal.ca/~lecuyer/myftp/papers/esm07keynote.pdf#page=2); [Steele, Lea & Flood, 2014 SplitMix generator research](https://2014.splashcon.org/details/oopsla2014/48/Fast-Splittable-Pseudorandom-Number-Generators); [Salmon et al., 2011 keyed counter-based RNG research](https://thesalmons.org/john/random123/papers/random123sc11.pdf). SplitMix-family statistical tests are not proof this exact application is free of bias. Counter-based draws are an alternative for deeper causal diagnostics, not a recommendation to add a library or rewrite the runtime.

## Actual native isolated-event evidence

[Predeclared scope](EXPECTATIONS.md). [Native diagnostic](probe.cc) links unchanged World/Look/body/mind code; it does not replace or simulate the pass/touch formulas. Freeze all physical inputs and the executing player's own state, then call the unrelated defender's `World::look` once before actual `World::kick` or `World::touches`. Compare a third copy with the original random state restored *after* the look, solely as a diagnostic. Two skill inputs (.40/.95), 4096 fixed seeds each, two information states (unused extra look, genuine noisy extra look at a later past snapshot), 32,768 paired event comparisons including reused baseline cases. Not independent matches or evidence about population player ratings.

- First ordinary extra look consumed 4 uniforms without an accepted noisy observation. The later snapshot probe consumed 16 (ordinary observation accepted). Even exact-sight control consumes 4: on fixed seed 74101 identical strike changed launch from (13.6981, 0.4073) to (13.7074, 0.2151) m/s. No acting player's state or physical inputs changed. **Every** event sample changed some realised ball velocity; restoring the original RNG made every compared execution exactly identical (velocity, holder and event). That is direct mathematical interference at the seed/path level.
- Below, ordinary four-draw and 16-draw extra looks compared with the same no-look baseline. Error SD in degrees, touch control out of 4,096 seeds per group. Existing formula predicts 37.86% / 85.00% holds for this deliberately fixed 20m/s incoming ball, and passing angle SD 1.662° / .559°.

| Skill | No-look pass angle SD | Four-draw / 16-draw look SD | No-look first-touch control | Four-draw / 16-draw look control |
| --- | ---: | ---: | ---: | ---: |
| 40 | 1.660° | 1.638° / 1.665° | 1573 (38.40%) | 1547 (37.77%) / 1529 (37.33%) |
| 95 | .558° | .551° / .560° | 3508 (85.64%) | 3512 (85.74%) / 3458 (84.42%) |

First-touch categorical result flips in 1938/4096 (47.3%) and 988/4096 (24.1%) with four-draw look, 1906 (46.5%) and 1020 (24.9%) with sixteen-draw look. Despite many flips, all paired descriptive 95% mean-difference intervals include zero: pass angle, speed, and control rates. Pass mean speed changes are under .005m/s, error SD and skill gaps retained. These intervals describe this fixed seed panel, not proof of exact independence or equivalence. [Full compact output](summary.log). No tackling, saving, whole-match realism or RNG quality battery claimed. No previous benchmark rerun necessary; no runtime changes.

## Recommendation for review

This is **not a third demonstrated brain defect**. Do not change the chooser, calibrated forecasts, perception model or physical probabilities. It is a genuine cross-subsystem reproducibility defect: introducing an attention change can scramble an unrelated event's random error, increasing the noise in matched gameplay tests. Therefore I would favour the smallest separate-stream change **for engineering/test quality**, independently reviewed and benchmarked, not bundled into #146 or interpreted as a gameplay improvement.

If approved: keep existing execution `Luck`, add one sight-only `Luck` in the existing `State` (8 bytes before alignment), use it only in `World::look`. Keep current generator and number/type of draws, exact-sight and intentional ball/nearby-player correlation. Derive reproducible distinct streams without a fitted parameter: fixed odd state increment means a high-bit offset equals a half-period jump (2^63 increments), nonoverlapping for practical same-seed run lengths. No need for a new RNG class, per-player/per-event registry or dependency. Do not imply the two streams are proven statistically independent. Extend existing checkpoints automatically through `State`; old-version same-seed trajectories are not expected to stay identical.

Acceptance: the existing frozen-action look perturbation produces identical execution with/without the extra look; first-touch and kick distributions/skill gaps retained; same-seed repeat, inspect/undo/edit, sight and uncertainty, choice, play and contact regressions pass; cumulative CPU ≤110%. No expected additional random draws, but cost must be measured if implemented. Two streams remove sight→execution interference only; differing earlier kicks/touches still shift later execution draws, and sight branching can shift other sights. Exact per-event comparison still needs frozen snapshots or paired event-specific diagnostic draws. Do not build a speculative address system just to force identical paths.

Keep clearance paused pending the separate median/forecast decisions. Do not treat this alone as evidence for rejecting or accepting #146.

## Reproduce

In this folder, set `p` to an unchanged repository's `practice` directory.
```sh
g++ -std=c++17 -O3 -ffast-math -fno-associative-math -march=x86-64-v3 -I "$p" probe.cc "$p"/world.cpp "$p"/look.cpp "$p"/body.cpp "$p"/mind/*.cpp -o probe
./probe > raw.csv 2> exact.log
./probe stale > stale.csv 2> stale-exact.log
python summarize.py
```
Only small authored code and aggregate evidence retained, not redundant CSV or native binaries.
