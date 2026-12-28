# Physics library investigation

28 December 2026, `Mainn` at `000e6fe`. Research only: no production code was changed. The rules in section 8 are proposed in the same pull request as this report. Experiments, results and how to repeat them: [benchmarks/physics_library](../benchmarks/physics_library/README.md).

Labels used below: **Measured** = run here, repeatable. **Published** = from a cited source. **Estimate** / **Assumed** = neither.

## Answer

1. **Do not add a physics library to the game.** None fixes what is wrong, and the engine beats a passive ragdoll where both can be held against people (falls).
2. **Cost is not the reason.** On one fast core of the same laptop, 22 full ragdolls cost .3-.6 ms a tick and the engine's whole tick 1.7-2.1 ms, within the 4.17 ms budget (section 4). The reasons are control, regression risk and a second source of truth.
3. **Borrow one piece of mathematics**: the implicit damped spring (Catto 2011, used by Jolt). It would give pushed limbs, and later the neck and trunk, a relaxed and a braced state, which the engine lacks altogether. A prototype (3.8), and one of the push that drives it (3.9), work still and mid-swing, with limits given there, but it has to spring at the limb's joints: the simpler hand-only form first suggested here does not pass.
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

From these few cases the hand-only spring looked enough, as the engine already stores that offset (`Player.aside`). **The wider test in 3.8 shows it is not.**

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

### 3.8 Prototype of the limb spring

[limb_spring.cpp](../benchmarks/physics_library/limb_spring.cpp), held against the same limb jointed in MuJoCo by [limb_spring.py](../benchmarks/physics_library/limb_spring.py). Arms and legs, five poses, three builds (1.70 m 62 kg, 1.80 m 76 kg, 1.92 m 95 kg), relaxed and braced, four directions, two sizes of blow. The limits, 15% throughout, were fixed before the first run. They are provisional engineering limits. **The reference is a simulator, so this checks the mathematics, not realism.** Hip and knee stiffness, and the arm swing's shape, are assumed.

Four forms were tried:

| Form | Struck while still | Struck in a running swing |
|---|---|---|
| The hand or foot alone on a spring | 90% of offsets pass, but 54% in a running pose; what the body receives is up to 52% of the blow out | not tried |
| The joints, knowing only the pose | 99% pass | 44% passed on a first, partly faulty reference; on the corrected one a relaxed arm is typically 26% out |
| The joints, each bone as two points, the arm's shape taken from its pose | 99% pass (identical to the form above) | 97% pass |
| **The same, with the limb's true shape and turning** | **All pass** | **100% pass**; 98% in a sprint |

The last form in full. "Pass" is the share of cases within 15%:

| | Still | Running arm swing, 1.4 a second | Sprinting, 2.2 a second |
|---|---|---|---|
| Offset: typical error, worst, pass | 3.1%, 8%, 100% | 4.5%, 14%, 100% | 5.8%, 20%, 98% |
| Offset, relaxed / braced pass | 100% / 100% | 100% / 100% | 96% / 100% |
| Push passed to the body, at 50 / 100 ms, pass | 100% / 100% | 100% / 100% | 100% / 96% |
| Turn passed to the body, at 50 / 100 ms, pass | 100% / 100% | 96% / 93% | 94% / 88% |

- **Two faults in the mathematics were put right** after the first version. The offset is now a real rotation (the left Jacobian of SO(3), [Sola 2018](https://arxiv.org/abs/1812.01537), eq. 145), where it had been a straight shift that made a knocked limb longer. And each point's speed is carried on as the tick solved it: measured along its arc, half of what turning in a circle takes was lost, at any tick rate.
- **Not every case passes.** The misses in turn are blows aimed almost through the shoulder, whose own turn is small.
- **Relaxed and braced differ as they should.** 3 N s moves a relaxed hand 14.6 cm at most (median) and a braced one 7.4; the prototype gives 14.1 and 7.0.
- **Heavier limbs move less**: 15.2, 14.6 and 14.0 cm for the three builds; the prototype gives 14.6, 14.1 and 13.5.
- **Offsets over 20 cm** pass as well: all 59 (still), worst 10%.
- **Momentum.** What the limb does not carry, the body has, so none can be lost. With the whole body in the air, its trunk's speed is typically 6% out and its turning 5%. A leg held aside is worst, 31%, and is not explained by the two faults above; at a hundredth of the blow that falls to 2%, so the size of the movement causes it, not the mathematics.
- **Stability.** 3,000 random limbs, from a hundredth to twice the normal mass, stiffnesses 10 to 100,000 N m/rad, 30-960 Hz: energy never rose, and nothing went wild. By a rough estimate, two thirds of these would blow up if the spring were taken at the start of the tick. 11 limbs too weak to hold their own weight were refused. In a sprinting swing the energy of a relaxed arm's offset can double for a moment, as the swing itself works on it; after half a second at most 37% was left.
- **Tick rate.** Against a very fine tick: 11% out at 60 Hz, 6% at 120, 3% at 240, 1.5% at 480.
- **Repeatable** bit for bit on this machine.

Contact itself was not part of this; it is in 3.9.

### 3.9 Prototype of the push

What gives the spring something to act on. The engine treats a struck limb in two unconnected ways: `push_apart` works out a force that only the bodies feel, and `keep_apart` moves the limb out of the way with no speed. The prototype has one push that does both. It is [Catto's soft contact](https://box2d.org/files/ErinCatto_SoftConstraints_GDC2011.pdf), solved at the end of the tick together with the limb's joints. Friction (Coulomb, with the engine's own grips) and the ends of the joints (the engine's own ranges, as one-sided springs) are pushes in the same solver. It is in the same [limb_spring.cpp](../benchmarks/physics_library/limb_spring.cpp), tested by [limb_contact.py](../benchmarks/physics_library/limb_contact.py).

**Verified**: only the mathematics, against MuJoCo's jointed limb under the same laws at 7,680 steps a second. **Assumed**: that the flesh stiffness below holds for wide contacts, its damping, the joint stiffnesses of 3.8, the shapes of the arm and leg swings, and how hard joints stop (250 N m/rad, from the hip's passive moments in [Silder 2007](https://pubmed.ncbi.nlm.nih.gov/17359981/), used for every joint). **Nothing here is checked against people being pushed.**

**The first test**, one build and arms only: struck on the upper arm, forearm and hand by a 60 kg body running past (3.6, 10.8 and 21.6 km/h), by another arm (3 kg; 7.2 and 14.4 km/h), and by a body leaning on it with its own trunk behind (1.8 and 3.6 km/h). Three poses, relaxed and braced, and four moments of a running swing. No friction or joint ends.

![How far the hand moves](../benchmarks/physics_library/results/limb_contact.png)

| Limit, fixed before the first run | First version | Now | |
|---|---|---|---|
| Hand's offset within 15% (286 cases moved up to 20 cm) | 87% | **98.6%** pass; typical 4%, worst 39% | Four miss |
| The same, moved further (158 cases, not part of the limit) | 25% | **All** pass, worst 13% | |
| Momentum the striker loses within 15%, at 50 / 100 ms | 96% / 93% | **98% / 98%**; typical 2% | Mostly met |
| Push passed to the arm's body, at 50 / 100 ms | 96% / 92% | **99% / 98%**; typical 2% | Mostly met |
| Deepest overlap within 1 cm | .8 cm | all pass, worst .6 cm | Met |
| Energy never up by over 1% at 120 and 240 Hz | 1,069 random cases | never up in 3,000 random cases at 30-960 Hz, with friction and joint ends | Met |
| Under 3% of the engine's tick, all arms of 22 players pressed | 1.7% | 2.9% | **Just met**; see below |

**The wide test**: 600 cases of anyone at all, drawn at random. Height 1.62-1.98 m, body mass index 20-27, limbs 8% shorter to longer and 15% lighter to 20% heavier than their owner's build, from half the relaxed stiffness to twice the braced, damping .1-.6, arms and legs, still or in the stride of a run or a sprint, struck anywhere from any side at up to 43 km/h by 1 to 100 kg, grip 0, .45 or .7, joints that end. The limits are the same.

| Pass, within 15% | Offset | Striker's momentum at 100 ms | Push on the body at 100 ms | Overlap |
|---|---|---|---|---|
| Moved up to 20 cm (257) | 98% | 95% | 94% | 100% |
| Moved further (341) | 96% | 98% | 98% | 99.7% |
| Arms / legs | 95% / 99% | 95% / 98% | 95% / 98% | |
| Struck while still / in a stride | 99% / 94% | 99.7% / 93% | 99% / 93% | |
| Shortest / tallest third | 98% / 96% | 97% / 97% | 96% / 98% | |
| Lightest / heaviest limbs for their owner | 97% / 97% | 96% / 99% | 97% / 98% | |
| Weakest / strongest third | 95% / 96% | 98% / 94% | 98% / 94% | |

No build, proportion or strength stands apart, so nothing is tuned to one body. What does cost accuracy is a limb in full stride and a fast, brief brush: at a tick 16 times finer every still case in the first 400 passed, so there the tick length is the cause and not the mathematics.

**In slow motion.** The arm: the engine's own scene, a man run past at 10.8 km/h; the other two rows have only the runner's trunk, as a ball, and a shoulder that stays, so compare how the arm moves and not how far. The leg: the engine has no such scene, so its row is its rule, imitated.

![Clipped arm](../benchmarks/physics_library/results/limb_slow_arm.png)
![Clipped leg](../benchmarks/physics_library/results/limb_slow_leg.png)

(Moving: [arm](../benchmarks/physics_library/results/limb_slow_arm.gif), [leg](../benchmarks/physics_library/results/limb_slow_leg.gif).) The prototype's foot is never more than .8 cm from MuJoCo's; the imitated rule's is up to 29 cm away.

- **The hooked forearm is put right.** Where a passing body caught a swinging forearm, the momentum it lost was out by 71-103% at worst; now by 1-5%. The cause was the straight shift in 3.8.
- **It behaves as an arm should.** Clipped at 3.6, 10.8 and 21.6 km/h a relaxed hand goes 16, 25 and 34 cm and a braced one 11, 15 and 19 (MuJoCo 16, 25, 34 and 11, 15, 19). Today's rule, imitated, passes none.
- **The reference's shoulder was changed too.** Its three hinges in a chain gave a spring that depends on which comes first. It is now a ball with the same spring as the prototype's. Against the old chain, the random cases moved up to 20 cm still pass at 95% (offset) and 94% (momentum), and those moved further at 88% and 95%. The limb-spring test in 3.8 keeps the chain.
- **Small steps.** A tick in which something goes by at over 5 mm a tick is taken in two ([Macklin 2019](https://doi.org/10.1145/3309486.3340247)). Without it only 64% of the brushes that move a limb up to 20 cm gave the striker the right momentum at 240 Hz.
- **Friction needs many rounds** where a light arm carries it between two bodies. Each contact therefore starts from what it was a tick ago. One trapped arm costs about .7% of a tick. All 44 arms trapped at once, which no match has, would cost 30%.
- **How hard joints stop matters little.** Four times softer or harder: hand movement typically 1% different, nine in ten within 19%, in the 48 cases that reached an end.
- **Peak force depends on the tick rate**: typically 85, 89, 94 and 95% of the reference's at 120, 240, 480 and 960 Hz. Single cases at 240 Hz range from 74 to 98%. So nothing should be decided by a limb contact's peak force. The momentum, which is what moves players, holds.
- **An arm trapped dead centre between two round bodies** may slip out either way, so it is left out of the first table; 95% of those 55 cases now pass as well.
- **Flesh stiffness.** 20 N/mm, about what [Fraunhofer IFF](https://www.dguv.de/medien/ifa/en/fac/kollaborierende_roboter/ifa-skl_final_report.pdf) measured on forearms and upper arms once pressed in (20.9 and 23.7; softer for the first 4 to 7 mm), on volunteers with a 14 mm square. The engine's 2 N/mm is its own estimate. It matters little for movement and much for force and overlap: at 2 N/mm the hand moves 23% less, the striker loses 34% less, and overlap is 3.4 times as deep. From 10 to 40 N/mm movement changes by 3% at most.
- **Cost** leaves out finding what touches what, which the engine does already. The 2.9% is for a steady press, against an engine tick of 1.53 ms; another run the same day had the engine at 1.36, which would make it 3.3%, so take it as on the limit. That is with 44 arms pressed at once; with every arm struck so fast that every tick is taken in two, it is 5.8%. With all legs on springs as well but untouched, 4.2%.

### 3.10 Trial in the game, arms only

On the branch `physics/arm-spring-trial`, **not merged**. `native/physics/swings.cpp` holds 3.8 and 3.9 for arms. It replaces, for arms, the shift in `keep_apart` and the exponential in `swing_back`. Legs, gait, the ball and an arm that nothing touches are as before. "Before" is the `Mainn` it was built on (`1ecccdb`); all figures are from this laptop. **`Mainn` has since improved the very shift that this replaces** (`ae4ef29`), so "before" is no longer what players get, and the branch now clashes with it in five files. It has to be brought up to date and measured again before any decision to merge.

**What the arm now does.** It keeps its speed from one hit to the next, meets other arms by the same rule as bodies, and is stiff when its player braces (low stance, a push he awaits, being off balance) or works with it. The spring pulls with no more than the muscles can (100 N m at the shoulder and 70 at the elbow, times strength: estimates).

| Measured | Before | Trial |
|---|---|---|
| Energy made in a tick by contacts of arms alone, 120-960 Hz | up to .20 J | none |
| Peak push, the second of two hits .25 s apart, at 120 / 240 / 480 / 960 Hz | 243 / 242 / 260 / 348 N | 70 / 70 / 70 / 71 N |
| Two arms side by side at 18 km/h, the same | about 66 N | 16 / 16 / 17 / 21 N |
| Arms crossing face to face, the same | about 190 N | 50 / 49 / 52 / 54 N |
| Momentum lost or made | | none, to rounding |
| 120 brushes and collisions: ticks with an arm over 3 / 5 / 7 / 10 cm into the other body * | 6,118 / 2,542 / 194 / 18 | 2,114 / 707 / 76 / 0 |
| 240 collisions: ticks with an arm over 72 km/h / over 216 km/h * | 355 / 30 | 362 / **55** |
| The same with the leg fix (`physics/lying-leg-pose`) merged in, on this laptop only * | | 32 / 0 |
| The same, with a leg over 72 / over 216 km/h * | 809 / 91 | 646 / 83 |
| The same: falls * | 435 | 414 |
| Off-centre hits, 16 cases: turned the wrong way | 2 | 0 |
| Two who jump side by side, 18 distances: ticks a hand holds the other off, mean | 30 | 50 |

Rows marked * were measured on the final code, the others on the first version of the trial (`0020dab`), before the four fixes below.

**Fixed after the first version.** Each was a fault in the arm's pose, not a speed limit:

1. A forearm on its way to a new pose turned by its direction in the world and could flip right over. It now turns on its own elbow.
2. An elbow past the end of its shoulder's range jumped to the other end. It now goes round by the side.
3. Shoved, a body left its arms behind ten times as fast as a hanging rod would be left (20, an estimate without a source; now 2, from the rod).
4. A hand starting to fold into a bar leapt in its first tick.

- **Merge the leg fix first.** Most fast arms that are left are thrown by legs that flip over in a fall: alone, this branch has more arms over 216 km/h than before; with the leg fix, none.
- **Where nothing pushes a player, nothing changed.** Of 53 drawing scenes with one player 41 are the same bit for bit: every run, turn, jump, header and first touch. The other 12 are players shoved or falling. Over all 109 scenes, 48 are the same.
- **Shielding and holding** end within 33 cm of before, and holds last about as long (ticks: 284 to 279, 381 to 343, 201 to 227, 663 to 659).
- **Some outcomes differ**, as any change to contact makes them: the one hit in `bump_fall` and both in `arm_shirt` now fall, the one in `bump_side` no longer does, and the falls in `slide_two` and `slide_high` come at 1.30 s and .79 s, not .55 and 1.41.
- **Still worse than before**: a guarding arm at full stretch across the body jumps in 19 ticks over 48 guards, against 16 (the worst is slower: 130 km/h, against 311).

**Time for a tick** in the C++ (18 alternating rounds on one fast core, median of the ratios; the same tree against itself differs by up to 5%):

| | Trial against before |
|---|---|
| 22 players running | -2% |
| Six pairs leaning on each other | +10% |
| Eight in a crowd | +8% |
| All 22 on one spot, first .4 s | +10% |
| The same, .9 s | **+14%** |

It was +55% on that spot until arms looked for contacts only near themselves, by an older way of timing. The last is still over the 10% limit. No match has 22 on one spot, and the tick took 1.2 ms of the 4.17 it has. What costs is that some twenty arms swing at once there, each against everything within 20 cm.

**In slow motion**, before on the left and trial on the right: [runner brushing an arm](../benchmarks/physics_library/results/arm_trial/brush.mp4), [arms side by side at speed](../benchmarks/physics_library/results/arm_trial/beside.mp4), [shielding](../benchmarks/physics_library/results/arm_trial/shield.mp4), [bumped from the side](../benchmarks/physics_library/results/arm_trial/bump.mp4), [two jump for a header](../benchmarks/physics_library/results/arm_trial/header.mp4). In the first, the brush used to drag an 18 km/h runner down to 14.4; now he drops to 16.2 and is back at 17.5 within half a second, and the arm swings aside.

**Estimates, not measurements**: the muscles' limits, the 30 m/s above which a movement counts as a pose drawn anew and not a blow, how hard joints stop, and when a player braces. No person was measured for any of this.

**Tests still open.** The whole suite with the leg fix merged in, against the same suite before: one failure gone (`an_overpowered_shielder_gives_ground_on_its_feet`), six new. No test and no limit was changed, so the branch is **not ready to merge** until each is settled:

| Test | Result | What it shows | Proposal |
|---|---|---|---|
| `an_arm_folds_to_a_bar_without_a_jump` | 13.2 m/s, limit 12 | **A real fault, small**: the arm at full stretch across the body, for 2-3 ticks | Mend the pose |
| `an_upper_arm_gives_way_below_the_shoulder…` | fails | Old behaviour: it calls the shift that this replaces | Ask the same of the swing |
| `an_arm_strikes_as_fast_as_it_moves…` | fails | Old behaviour: it wants a swung arm to shove no more than a still one, which denies the arm its momentum | It shoves by what its own mass carries |
| `a_hit_turns_the_shoulders_square` | .42, needs .5 | Probably old behaviour: a struck arm was a strut and now gives. Over 25 starts the mean goes from .84 to .66, and 21 pass, not 25 | Average over several starts; the limit is the owner's to judge |
| `a_held_player_is_slowed_until_let_go` | 1.33 m, needs 1.44 | Before, a leftover push helped the player on for .15 s after the hold was let go; now nothing touches. Over 9 starts, .80 of the free distance, .86 before. **Fails on GitHub's machine without this branch too** | Find why the first strides after a hold are slow |
| `leaning_into_a_push_holds_more_ground` | .46, needs .48 | Chance: over 12 starts leaning gains nothing before (-.08 m) or now (+.01). **Fails on GitHub's machine without this branch too** | Leaning itself needs mending |

## 4. Cost of 22 players

**Correction.** The first timings, in the second table, let Windows choose the core. This laptop has fast and slow ones, and other programs were running. Held to one fast core, everything takes about a third of the time, and the engine is inside its budget, not over it. The proportions are much the same. Use this table (medians of two runs, ms a tick, 240 Hz, budget 4.17):

| One fast core | Apart | Pressed in pairs |
|---|---|---|
| **Engine, whole tick** | **1.7-1.8** | **2.0-2.1** |
| MuJoCo, 22 bodies | .32-.33 | .41-.62 |
| Jolt, 1 thread | .47-.65 | .55-.57 |
| **Limb spring prototype, all 88 limbs, limb mass included** | **.04** | |

The first timings, any core (i5-1235U, Windows 11, .7 GB of memory free). They still serve to compare the libraries with each other:

| | Apart | Pressed in pairs | Same end twice |
|---|---|---|---|
| **Engine, whole tick** | **5.0-5.2** | **6.8-7.3** | yes |
| MuJoCo, 22 bodies | 1.0-1.1 | 1.3-1.4 | yes |
| Jolt, 1 thread | 1.6-1.7 | 1.7 | yes |
| Jolt, 4 threads | .62 | .73 | yes, and the same as 1 thread |
| Rapier, ordinary joints | 1.0-1.6 | 1.0-1.6 | yes |
| Rapier, reduced joints | 16-29 | 20-28 | yes |
| RBDL, joint accelerations only | 2.3-2.4 | | yes |

- **Not like for like**: the engine's tick also does gait, balance, hands, sight and the ball. A ragdoll would be added on top, not instead.
- On one fast core this laptop agrees with the audit machine, whose documented tick is about 2.1-2.2 ms.
- **The prototype costs 2.4% of the engine's tick**, over the 2% set beforehand, with every limb of every player knocked at once and in the air. Half of it is working out each limb's mass. It was timed in turn with the engine on one fast core, where the engine's tick took 1.5 ms. Working out only the limbs that are off their pose would cost less (estimate, not timed).
- Jolt was built with AVX2 and its cross-platform determinism option; only this machine was tested. RBDL was timed through Python, which overstates it.
- `tools/checks/cost.py` is unreliable on Windows: its clock moves in 15.6 ms steps, and it crashed on `crowd 22 40`.

## 5. Verdict by mechanism

| Mechanism | Verdict | Accuracy | Code | Regression risk |
|---|---|---|---|---|
| Relaxed and braced arms | **Borrow algorithm** (prototype: 3.8) | Within 15% of the reference in 98-100% of cases; today's rule has no response to a blow | More than first thought: about 60 lines, and joint offsets, speeds and the last pose kept for each limb in place of `aside` | Medium: contact, hands, saved player row |
| Neck and head under a blow | **Borrow algorithm**, after the arms | New behaviour | Same function reused | Low-medium |
| Trunk giving in a barge | Improve validation first | Model says a third too much early impulse | None yet | High: touches B4 and Seminati |
| Trunk contact law | **Retain** | Steady at 240 Hz to 5% | None | None |
| Contact sharing between parts | Improve validation | Peak varies with tick rate | Likely a simplification | High |
| Limb contact, if limbs gain momentum | **Borrow algorithm** (prototype: 3.9) | Offsets and momentum within 15% in 93-99% of cases, over any build, arms and legs; no energy added at 30-960 Hz | Roughly 120 lines with friction and joint ends, in place of the limb parts of `push_apart` and `keep_apart` | Medium: tackles, shielding, holding off |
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

1. **Pushed arms spring back by their own mass and tension.** (Trial, awaiting review: 3.10.) Carry the prototype's joint form into `swing_back` in place of the exponential, relaxed or braced from the existing tension. See it as: a knocked arm swings and settles, and a braced one barely moves. Take the push from 3.9 with it: the spring has nothing to act on without it. Still open: limbs against limbs, and a limb that moves its own body while it is pressed. Do arms before legs, only limbs that are off their pose, and not while Phase 1A is changing the same player state. Accept if all present contact tests hold and the affected scene is under 3% slower.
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
- The prototype's first moving-arm test had a faulty reference: its shoulder axes skewed as the arm swung, and the arm drifted by itself. Both were put right before the figures in 3.8, and the slow-swing case agrees with the still one.
- The unit tests on GitHub fail on this branch exactly as on `Mainn`: the same 56 of 598.
- Two limbs that both give, falls onto others and long repeated contact were not tested against a library. In 3.9 the striker is a ball with a weight, not a jointed player, the limb's own body does not move, and the upper arm and thigh have no limit on turning about themselves.

## 8. Rules for AGENTS.md

Reviewed after the prototype, and put into [AGENTS.md](../AGENTS.md) as a commit of its own in this pull request. They take effect only if it is merged.

| First draft | Now | Why |
|---|---|---|
| Look for an established formula and cite it | Kept; adds the licence check, and saying why where none fits | It is the main rule |
| A simulator is a reference, never evidence of realism | Kept | 3.7: two libraries' agreement says nothing about people |
| | **New**: try a new solver in `benchmarks/` first, over the range the game will meet | 3.8: two forms passed the easy cases and failed the wider ones |
| Libraries stay in `benchmarks/`; how one may enter the game | Kept, shorter | |
| Springs on light parts "must be implicit" | Must add no energy of its own at 120 and 240 Hz | The result matters, not the method |
| Report peak force at four tick rates | Only for a change to a contact law | Too heavy for every contact change |

## 9. Sources

Biomedical records and abstracts were retrieved from PubMed unless linked elsewhere.

- Shoulder: [Yahya 2022](https://doi.org/10.1109/TBME.2021.3138398). Elbow: [Gomi & Osu 1998](https://www.jneurosci.org/content/18/21/8965), [Bennett 1992](https://doi.org/10.1007/BF02259118), [Wiegner & Watts 1986](https://doi.org/10.1136/jnnp.49.10.1171).
- Neck: [Kim 2026](https://doi.org/10.1016/j.jbiomech.2026.113703), [Eckner 2014](https://doi.org/10.1177/0363546513517869).
- Trunk: [Gardner-Morse & Stokes 2001](https://doi.org/10.1016/s0021-9290(00)00226-8) (effective trunk mass 14.1 kg; stiffness rises 37% from 20 to 40% effort), [2005 active extension study](https://doi.org/10.1016/j.jbiomech.2004.09.014), [Cholewicki 2000](https://doi.org/10.1016/S0021-9290(00)00118-4).
- Collision: [Seminati 2017](https://doi.org/10.1080/14763141.2016.1194453). Muscles there began to tighten about 300 ms **before** impact, so bracing should follow from what a player has seen coming.
- Turning: [Herr & Popovic 2008](https://journals.biologists.com/jeb/article/211/4/467), [Collins 2009](https://doi.org/10.1098/rspb.2009.0664), [Hinrichs 1987](https://journals.humankinetics.com/view/journals/jab/3/3/article-p242.xml), [Hamner & Delp 2013](https://doi.org/10.1016/j.jbiomech.2012.11.024), [Yegian 2019](https://journals.biologists.com/jeb/article/222/13/jeb197228/2704).
- Head: [Pozzo 1990](https://doi.org/10.1007/BF00230842). Falls: [Feldman & Robinovitch 2007](https://doi.org/10.1016/j.jbiomech.2007.01.019).
- Sprint: [professional footballers and sprinters](https://commons.nmu.edu/cgi/viewcontent.cgi?article=2499&context=isbs), [Murphy 2003](https://pmc.ncbi.nlm.nih.gov/articles/PMC3963247/). Walk-run change: [Kram 1997](https://spot.colorado.edu/~kram/walk-run.pdf), [Segers 2013](https://journals.biologists.com/jeb/article/216/16/3047).
- Flesh: [Fraunhofer IFF for DGUV, stiffness parameters](https://www.dguv.de/medien/ifa/en/fac/kollaborierende_roboter/ifa-skl_final_report.pdf) (read as excerpts). The spring constants in ISO/TS 15066 (30 N/mm upper arm, 40 forearm) come from a literature survey, and that report says they were never checked by experiment, so they were not used.
- Mathematics: [Catto 2011, Soft Constraints](https://box2d.org/files/ErinCatto_SoftConstraints_GDC2011.pdf); MuJoCo's [muscle](https://github.com/google-deepmind/mujoco/blob/f282b94579a3818c7aa13b42f30fad1e9f0b97ef/src/engine/engine_util_misc.c#L1657) and [joint spring](https://github.com/google-deepmind/mujoco/blob/f282b94579a3818c7aa13b42f30fad1e9f0b97ef/src/engine/engine_passive.c#L1296) code; RBDL's [forward dynamics](https://github.com/rbdl/rbdl/blob/7dfbd4b1e8cebece9fa23042ef36094bf44d75a8/src/Dynamics.cc#L320).
