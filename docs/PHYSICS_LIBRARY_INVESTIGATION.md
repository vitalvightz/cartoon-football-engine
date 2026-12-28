# Physics library investigation

28 December 2026, `Mainn` at `000e6fe`. Research only: no production code and no rule in AGENTS.md was changed. Experiments, results and how to repeat them: [benchmarks/physics_library](../benchmarks/physics_library/README.md).

Labels used below: **Measured** = run here, repeatable. **Published** = from a cited source. **Estimate** / **Assumed** = neither.

## Answer

1. **Do not add a physics library to the game.** None fixes what is wrong, and the engine beats a passive ragdoll where both can be held against people (falls).
2. **Cost is not the reason.** Measured on the same laptop, 22 full ragdolls cost 1.0-1.7 ms a tick; the engine's whole tick costs 5-7 ms. The reasons are control, regression risk and a second source of truth.
3. **Borrow one piece of mathematics**: the implicit damped spring (Catto 2011, used by Jolt). It would give pushed limbs, and later the neck and trunk, a relaxed and a braced state, which the engine lacks altogether.
4. **Use MuJoCo as an offline reference**, never as truth. MuJoCo, RBDL and Simbody agree to 4 parts in a billion on the same body, so what decides realism is the joint numbers put in, not the library.
5. **Two gait faults matter more than any library**: the first two sprint steps have no flight, and arms and legs do not cancel each other's turning when running. Neither needs outside code.

![Comparison](../benchmarks/physics_library/results/comparison.png)

## 1. The engine as it is

A 240 Hz reduced model: each player is a moving, turning, leaning mass, and a kinematic generator poses the limbs. There are no jointed rigid bodies, and limbs hold no momentum. Contact is a spring and damper giving impulses; a projected Gauss-Seidel pass then keeps bodies out of each other.

| Mechanism | Class | Evidence |
|---|---|---|
| Trunk contact force (`push_apart`, [contacts.cpp:237](../native/physics/contacts.cpp)) | Literature-informed, partly validated | Peak and impulse meet Seminati; contact lasts 262 ms against 85-135 (known failure) |
| Falls after a push | Literature-informed; agrees with people here | Section 3.5 |
| Balance and lateral recovery step | Literature-informed; B6 in range | XcoM (Hof), recovery leans (Cyr & Smeesters) |
| Two-handed push | Validated for B4 | 271.6 N, in range |
| 20 m sprint time | In range | 5, 10 and 30 m are not (existing B1-B2 failures) |
| First two sprint steps | Physically incomplete | No flight at all, section 3.6 |
| Walk-run change | Literature-informed; plausible | Flight starts at 8.0 km/h, ends at 7.7 |
| Running arm swing | Custom approximation | Does not cancel the legs, section 3.4 |
| Pushed limb coming back (`swing_back`, [contacts.cpp:354](../native/physics/contacts.cpp)) | Custom approximation | One rate for every limb, strength and state |
| Neck and head under a blow | Missing | Head moves at most 3 mm against the chest |
| Relaxed or braced joints | Missing, except the wrist | Section 3.1 |
| Limb momentum | Missing | Limbs are placed, not moved |
| Wrist | Literature-informed | The one real joint spring, relaxed and tense |
| Limb contact stiffness, `LIMB_MASS`, `GIVE_*`, `BENDS` | Custom approximation | Mostly estimates; the leg's mass is from Winter and the chest's give from IRCOBI 2003 |
| Non-penetration | Established method, own code | Projected Gauss-Seidel |
| Ball impact and flight | Established method | Not re-examined; covered by existing tests |

Existing checkpoints were reproduced, not altered: `lab.py validate` gives the documented snapshot (3 of 16 tests wholly in range, 12 discrepancies).

### Mathematics written twice

- `along_bone` ([ball/contact.cpp:100](../native/ball/contact.cpp)) and `Rod::along` ([solid.cpp:6](../native/physics/solid.cpp)) are the same formula line for line.
- `meeting` (contacts.cpp:6) and `nearest` (solid.cpp:39) both find where two bones come closest, by different rules.
- `relax` (solid.cpp:201) and `strike_all` (ball/contact.cpp:34) are both projected Gauss-Seidel, but one moves positions and the other makes velocities with friction. They should stay apart.
- Nine constants in `physics/constants.py` are used by no Python code: `LIMB_STIFFNESS`, `GIVE_SPEED`, `GIVE_MOST`, `GIVE_BACK`, `LIMB_MASS`, `BENDS`, `SWEPT_MASS`, `FORCE_RATE`, `YIELDING`. The engine reads its own copies in `native/constants.hpp`.

## 2. The libraries

Source code was read at the commits given.

| Library | Licence | What it is good for here | Verdict |
|---|---|---|---|
| [MuJoCo](https://github.com/google-deepmind/mujoco) 4.2.0 (`f282b945`) | Apache-2.0 | Jointed bodies with springs, exact enough, runs on Windows | **Offline reference** |
| [Jolt](https://github.com/jrouwe/JoltPhysics) (`a2902101`) | MIT | [SpringPart.h](https://github.com/jrouwe/JoltPhysics/blob/a29021013aea0eecc5659494cd3501a8b351e822/Jolt/Physics/Constraints/ConstraintPart/SpringPart.h): the implicit spring; documented determinism | **Borrow the formula**; the best fallback if ragdolls are ever wanted |
| [RBDL](https://github.com/rbdl/rbdl) (`7dfbd4b1`), through [biorbd](https://github.com/pyomeca/biorbd) 1.13.0 | zlib / MIT | Small specialist; same answers as MuJoCo | Cross-check only; brings Eigen |
| [OpenSim](https://github.com/opensim-org/opensim-core) 4.6 and Simbody | Apache-2.0 | Same answers; the format most human data is published in | Cross-check; reading human data |
| [MyoSuite](https://github.com/MyoHub/myosuite) 3.1.0 (`16bee1a9`), myo-sim 0.2.5 | Apache-2.0 code; retargeted motion data is **non-commercial only** (AMASS) | Muscle-driven limbs | Not used: its elbow failed against people (3.7) |
| [Rapier](https://github.com/dimforge/rapier) 0.36.1 | Apache-2.0 | Game ragdolls | No gain over Jolt; its reduced-coordinate joints cost 28 ms a tick |
| [Pinocchio](https://github.com/stack-of-tasks/pinocchio) (`07dd92ff`) | BSD-2 | Fast jointed-body dynamics | Read, **not run**: no Windows package; needs Eigen and Boost |
| [PhysX](https://github.com/NVIDIA-Omniverse/PhysX) (`f87feb8a`) | BSD-3 source | Articulations | Read, **not run**: large, and the packaged build is Linux with its own licence |
| [DART](https://github.com/dartsim/dart) 6.20.6 | BSD-2 | | Installed, would not load on this machine |

No library code or model asset was copied. Jolt's example ragdoll uses an asset derived from a commercial game: do not reuse it.

## 3. Experiments

The outside body has the engine's own lengths, radii and mass (1.80 m, 76 kg, de Leva shares) and takes the same blows. Joint stiffnesses are published where possible; [reference_body.py](../benchmarks/physics_library/reference_body.py) marks each as measured or assumed. **Assumed**: the braced elbow (40 N m/rad), a damping ratio of .3, the legs, and the trunk's relaxed-to-braced step, which joins two studies with different methods.

### 3.1 Relaxed and braced arms

Measured. A hand let go 10 cm out of place comes back identically in the engine, bit for bit, whether the player is weak, strong or tense: a plain exponential, half gone in .104 s. The jointed arm swings through and back, faster when braced.

Error of each candidate against the jointed arm (RMS, share of the peak), at 240 Hz:

| Model | Let go | Struck forward, 3 N s | Struck outward, 3 N s | Needs |
|---|---|---|---|---|
| Engine's rule now | 26% | no response to momentum | no response | nothing |
| Each joint alone | 4-5% | 25-35% | 7-10% | joint angles |
| All four arm joints together | 3-4% | 5-9% | 4-6% | joint angles, 4x4 solve |
| **Hand alone, its three directions together** | **9-13%** | **5-9%** | **11-18%** | **only a rate beside `aside`, 3x3 solve** |
| Hand, each direction alone | 9-13% | 34-46% | 11-18% | a rate |

The hand-only spring suits this engine: it already stores exactly that offset (`Player.aside`). The three directions must be solved together.

Published stiffness: the shoulder rises from about 45 N m/rad at rest, 2.8 times in adduction and 4.6 in abduction, at 16 N m, while its damping ratio stays the same ([Yahya 2022](https://doi.org/10.1109/TBME.2021.3138398)). The elbow at rest is about 8-13 ([Gomi & Osu 1998](https://www.jneurosci.org/content/18/21/8965)), and the moving arm is always underdamped ([Bennett 1992](https://doi.org/10.1007/BF02259118)). So a critically damped return, though simplest, is not what arms do.

### 3.2 Head and neck

Measured. A 10 N s push at 1.65 m moves the engine's head at most 3 mm against its chest, weak or strong.

Published, 43 school footballers: bracing cut the head's turn by 21.5% ([Kim 2026](https://doi.org/10.1016/j.jbiomech.2026.113703)). The reference neck with that study's stiffnesses gives 17.5-18% if the head's weight is left out, but **45-48% if it is added on top**. Inference: the published stiffness already has the weight in it. Counting it twice would be an easy mistake.

### 3.3 Barges and how force spreads

Measured, one 76 kg striker with the engine's own contact law:

| Speed | Struck body | Peak | Impulse in 100 ms | Chest moved at 100 ms | Hips |
|---|---|---|---|---|---|
| 4 m/s (14.4 km/h) | relaxed | 2.64 kN | 98 N s | 14.8 cm | 4.2 cm |
| | braced | 2.65 kN | 110 N s | 15.7 cm | 6.5 cm |
| | one rigid piece | 2.84 kN | 149 N s | 17.2 cm | 13.6 cm |

- At first the blow meets about 37 kg, not 62: the hips and legs join later. The engine moves a body as one piece, so it passes on roughly a third too much in the first 100 ms. This is a model result, not yet checked against people.
- Bracing hardly changes the peak force. It changes how much the hips come along.
- **The engine's peak force depends on the tick rate**: at 3.7 m/s, 2.40, 4.26, 2.58 and 2.78 kN at 120, 240, 480 and 960 Hz. The law alone, in one dimension, is steady (3.05, 2.88, 2.80, 2.77), so the scatter comes from how several body parts share a contact, not from the law or its integration.
- Momentum is conserved to rounding. Kinetic energy never rose by more than 5.4 J in a tick at 120 Hz, or 2.4 J at 240 Hz, and the rise shrinks with the tick.
- The law alone gives 154 ms of contact with Seminati's 50 kg bag, against 102 ± 12 measured. The rest of the engine's 262 ms arises elsewhere.
- Full barges between two engine players were also run, but arms meet first there, so they are not like for like with this table.

### 3.4 Turning, arms and legs

Measured. Share of the limbs' angular momentum that cancels in the engine:

| Speed | About the upright axis | Peak, arms | Peak, legs |
|---|---|---|---|
| 5.0 km/h | 77% | 1.7 | 2.8 |
| 9.0 km/h | 79% | 3.7 | 3.1 |
| 13.7 km/h | 58% | 5.0 | 4.1 |
| 21.6 km/h | 56% | 6.8 | 5.6 |
| 28.8 km/h | 46% | 7.6 | 7.0 kg m²/s |

Published: in walking 77-80% cancels about this axis ([Herr & Popovic 2008](https://journals.biologists.com/jeb/article/211/4/467)), so the engine's walk is right. In running, arms are "nearly equal and opposite" to legs, each about 1.5 at 2 m/s and 3.0 at 5 m/s ([Hamner & Delp 2013](https://doi.org/10.1016/j.jbiomech.2012.11.024)). The engine's are roughly twice that, and above 13 km/h its body would turn **less with no arm swing at all**.

If the arms were 25-35% smaller and about 80 ms earlier, most of the turning would go (2.4 to .4 at 13.7 km/h). **That is not proof the arms are late**: the engine's hands peak forward within 8 ms of the other foot's landing, where people's do ([Yegian 2019](https://journals.biologists.com/jeb/article/222/13/jeb197228/2704)). The legs' path may be at fault instead. Settle that against [Hamner's open motion data](https://simtk.org/projects/nmbl_running) before changing either.

About the sideways axis the engine's walk cancels 62%, people's 95%; about the forward axis 42% against 69-70%.

The running head stays perfectly level, with no pitch at all. People's heads turn up to 20° ([Pozzo 1990](https://doi.org/10.1007/BF00230842)). Its 4-7 cm of rise and fall is within their range.

### 3.5 Falls

| | Down after | Hip speed |
|---|---|---|
| Engine, 130-170 N s | .69-.71 s | 2.55-2.60 m/s |
| Passive ragdoll, same pushes | .53-.65 s | 3.4-3.8 m/s |
| People ([Feldman & Robinovitch 2007](https://doi.org/10.1016/j.jbiomech.2007.01.019)) | .63 ± .04 s | 2.46-3.16 m/s |

The engine's hip speed is within people's range; the ragdoll's is above it. The engine is a little slow to land against this study and level with the .72 s it was built on. **A ragdoll would make falls less human.**

### 3.6 First steps

| | Contact | Flight | Steps a second |
|---|---|---|---|
| Engine, steps 1-2 | 204 ms | **0** | 4.9 |
| Engine, steps 3-6 | 108-137 ms | 138-179 ms | 3.2-4.1 |
| Professional footballers, steps 1-3 ([source](https://commons.nmu.edu/cgi/viewcontent.cgi?article=2499&context=isbs)) | 164 ± 12 ms | 71 ± 9 ms | 4.3 ± .25 |

[Murphy 2003](https://pmc.ncbi.nlm.nih.gov/articles/PMC3963247/) agrees for field athletes: 170-230 ms of contact, 50-60 ms of flight. The engine shuffles for two steps of .35 m, then bounds. No library supplies this: they simulate bodies, not how people choose their steps.

Through the walk-run change the foot's sharpest acceleration (1,240-1,330 m/s²) is about what steady running at 8.6-10.4 km/h already gives (1,140-1,160). So there is no real jolt at the change itself.

### 3.7 Library checks

- **Agreement.** 26 joints, 50 random states: RBDL within 2.4e-9 of MuJoCo, Simbody within 3.6e-9.
- **Energy.** An undamped two-part arm swinging for 10 s at 240 Hz drifts by up to 57% in MuJoCo's default integrator, and by the same in RBDL with the same step; 21% at 480 Hz, 8% at 960; under a millionth with RK4. Being a library does not make an integrator accurate.
- **Muscles.** MyoSuite's elbow has a stiffness of 4-5 N m/rad when slack, in line with people. Clenched, it reaches 50 at 90° but **minus 34 at 60°**, where it is unstable; people stiffen. It has no reflexes. Not usable as evidence for bracing.
- **Contact on a light limb.** If a 2.3 kg limb took a trunk-stiff blow itself, today's law would throw it back at 2.1 times its speed at 120 Hz. At 240 Hz it rebounds at .21 against a true .11. The implicit form gives .14 and .10. Limbs do not carry momentum today, so this is a hazard ahead, not a present fault.

## 4. Cost of 22 players

Measured one at a time on one laptop (i5-1235U, Windows 11, .7 GB of memory free). Median ms a tick, 240 Hz; the budget is 4.17.

| | Apart | Pressed in pairs | Same end twice |
|---|---|---|---|
| **Engine, whole tick** | **5.0-5.2** | **6.8-7.3** | yes |
| MuJoCo, 22 bodies | 1.0-1.1 | 1.3-1.4 | yes |
| Jolt, 1 thread | 1.6-1.7 | 1.7 | yes |
| Jolt, 4 threads | .62 | .73 | yes, and the same as 1 thread |
| Rapier, ordinary joints | 1.0-1.6 | 1.0-1.6 | yes |
| Rapier, reduced joints | 16-29 | 20-28 | yes |
| RBDL, joint accelerations only | 2.3-2.4 | | yes |
| **Implicit springs, 14 axes a player** | **.002** | | |
| **The same, each arm solved together** | **.008** | | |

- **Not like for like**: the engine's tick also does gait, balance, hands, sight and the ball. A ragdoll would be added on top, not instead.
- This laptop is slow: the repository's reference job takes 8-11 ms here against 2.05 on the audit machine, where the documented tick is about 2.1-2.2 ms.
- The springs' cost leaves out working out the arm's mass for its pose. Measure that in a prototype.
- Jolt was built with AVX2 and its cross-platform determinism option; only this machine was tested. RBDL was timed through Python, which overstates it.
- `tools/checks/cost.py` is unreliable on Windows: its clock moves in 15.6 ms steps, and it crashed on `crowd 22 40`.

## 5. Verdict by mechanism

| Mechanism | Verdict | Accuracy | Code | Regression risk |
|---|---|---|---|---|
| Relaxed and braced arms | **Borrow algorithm** | Error 26% to 9-13% when let go; first response to a blow | Replaces the exponential; a few more lines and one rate a limb | Medium: contact, hands, saved player row |
| Neck and head under a blow | **Borrow algorithm**, after the arms | New behaviour | Same function reused | Low-medium |
| Trunk giving in a barge | Improve validation first | Model says a third too much early impulse | None yet | High: touches B4 and Seminati |
| Trunk contact law | **Retain** | Steady at 240 Hz to 5% | None | None |
| Contact sharing between parts | Improve validation | Peak varies with tick rate | Likely a simplification | High |
| Limb contact, if limbs gain momentum | Borrow the implicit form | Safe at 240 Hz | A one-line change to the law | Low by then |
| Falls, balance, stumbling | **Retain** | Beats the ragdoll | None | None |
| First steps | Improve the gait itself | Clear fault | Unknown | High: B1-B2 |
| Arms against legs | Improve validation | Clear fault, cause open | Likely constants | Medium: gait look |
| Gait transition | **Retain** | Plausible | None | None |
| Closest-point formula | **Simplify** | Same | About 4 lines fewer | Very low |
| Ball contact, non-penetration solvers | **Retain** | | None | None |
| Any library in the game | **No** | No gain shown | Large dependency | High |

Determinism holds for the borrowed spring: it is plain arithmetic in a fixed order. Commercial licensing is not a barrier for anything recommended.

## 6. Recommended changes, in order

Each is its own branch, with its own approval.

1. **Pushed arms spring back by their own mass and tension.** In `swing_back`, replace the exponential for the hands with the implicit three-way spring, relaxed or braced from the existing tension. See it as: a knocked arm swings and settles, and a braced one barely moves. Accept if within 15% of the reference arm, all present contact tests hold, and the tick is under 2% slower.
2. **Remove the repeated formula.** Let `Rod::along` call `along_bone`. Bit-identical results expected.
3. **Find out why the first two steps have no flight.** Diagnosis only at first.
4. **Compare arms and legs with Hamner's data**, then correct whichever is wrong.
5. **Head and neck give under a blow**, with the spring from 1. Count the head's weight once.
6. **Find what makes peak force depend on the tick rate** in contacts of several parts.
7. **Two Windows tool faults.** Give `cost.py` a clock fine enough (`perf_counter`), and let `native.build` accept a library that another process has just put in place and loaded.

### Existing code

- **Delete**: the body of `Rod::along`. The nine unused Python constants, once any notes on their sources have moved to `native/constants.hpp`.
- **Simplify**: the exponential in `swing_back`. Perhaps `meeting` and `nearest` into one, but their rules differ, so every contact result would move: not worth it alone.
- **Keep**: `push_apart`, `relax`, `strike_all`, `settle`, falls, balance, gait, ball.

## 7. What failed, and limits

- DART would not load ("DLL initialization routine failed"). Pinocchio and PhysX were read but never run.
- My first cross-library check differed by 260%: MuJoCo orders joints limb by limb. Fixed before use.
- I first took the arms to be late; the timing check in 3.4 contradicted that, so it is not claimed.
- The Consensus search ran out of allowance; PubMed and web search were used instead.
- Several sources were read as abstracts or excerpts, not in full. Before any becomes a benchmark, read the original, as [RESEARCH_INDEX](RESEARCH_INDEX.md) requires. The neck data are from adolescents, and the fall data from young adults in a laboratory.
- Tests run: `test_validation_tools` (17 pass) and `test_native` (all pass but `test_two_processes_may_build_at_once`). That one fails on Windows with "Access is denied", as the second process replaces a DLL the first has loaded. No production file differs from `Mainn`, so it is an existing fault. The other test modules were not run.
- No new benchmark or tolerance is set here. Nothing above validates the reference body itself: only its neck and its passive fall were held against people.
- Limbs struck by other limbs, falls onto others and long repeated contact were not tested against a library.

## 8. Rules proposed for AGENTS.md

**Not applied.** For approval:

> - Before writing new physics mathematics, look for an established formula and cite it in the code. Borrow the formula, not the library.
> - An outside simulator is a reference, never evidence of realism. Compare with measured people first, and say which of its numbers are assumed.
> - Outside libraries stay in `benchmarks/`. One may enter the game only with a 22-player timing on the target machine, a repeat-run determinism check, a licence check of code and assets, and approval.
> - Any new spring or contact on a light part must be implicit, and shown to add no energy at 120 and 240 Hz.
> - A contact change must report its peak force at 120, 240, 480 and 960 Hz.

## 9. Sources

Biomedical records and abstracts were retrieved from PubMed unless linked elsewhere.

- Shoulder: [Yahya 2022](https://doi.org/10.1109/TBME.2021.3138398). Elbow: [Gomi & Osu 1998](https://www.jneurosci.org/content/18/21/8965), [Bennett 1992](https://doi.org/10.1007/BF02259118), [Wiegner & Watts 1986](https://doi.org/10.1136/jnnp.49.10.1171).
- Neck: [Kim 2026](https://doi.org/10.1016/j.jbiomech.2026.113703), [Eckner 2014](https://doi.org/10.1177/0363546513517869).
- Trunk: [Gardner-Morse & Stokes 2001](https://doi.org/10.1016/s0021-9290(00)00226-8) (effective trunk mass 14.1 kg; stiffness rises 37% from 20 to 40% effort), [2005 active extension study](https://doi.org/10.1016/j.jbiomech.2004.09.014), [Cholewicki 2000](https://doi.org/10.1016/S0021-9290(00)00118-4).
- Collision: [Seminati 2017](https://doi.org/10.1080/14763141.2016.1194453). Muscles there began to tighten about 300 ms **before** impact, so bracing should follow from what a player has seen coming.
- Turning: [Herr & Popovic 2008](https://journals.biologists.com/jeb/article/211/4/467), [Collins 2009](https://doi.org/10.1098/rspb.2009.0664), [Hinrichs 1987](https://journals.humankinetics.com/view/journals/jab/3/3/article-p242.xml), [Hamner & Delp 2013](https://doi.org/10.1016/j.jbiomech.2012.11.024), [Yegian 2019](https://journals.biologists.com/jeb/article/222/13/jeb197228/2704).
- Head: [Pozzo 1990](https://doi.org/10.1007/BF00230842). Falls: [Feldman & Robinovitch 2007](https://doi.org/10.1016/j.jbiomech.2007.01.019).
- Sprint: [professional footballers and sprinters](https://commons.nmu.edu/cgi/viewcontent.cgi?article=2499&context=isbs), [Murphy 2003](https://pmc.ncbi.nlm.nih.gov/articles/PMC3963247/). Walk-run change: [Kram 1997](https://spot.colorado.edu/~kram/walk-run.pdf), [Segers 2013](https://journals.biologists.com/jeb/article/216/16/3047).
- Mathematics: [Catto 2011, Soft Constraints](https://box2d.org/files/ErinCatto_SoftConstraints_GDC2011.pdf); MuJoCo's [muscle](https://github.com/google-deepmind/mujoco/blob/f282b94579a3818c7aa13b42f30fad1e9f0b97ef/src/engine/engine_util_misc.c#L1657) and [joint spring](https://github.com/google-deepmind/mujoco/blob/f282b94579a3818c7aa13b42f30fad1e9f0b97ef/src/engine/engine_passive.c#L1296) code; RBDL's [forward dynamics](https://github.com/rbdl/rbdl/blob/7dfbd4b1e8cebece9fa23042ef36094bf44d75a8/src/Dynamics.cc#L320).
