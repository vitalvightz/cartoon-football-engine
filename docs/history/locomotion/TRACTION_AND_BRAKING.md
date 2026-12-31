# Traction And Braking

Historical evidence migrated from [PHASE_1A_LOCOMOTION.md](../../PHASE_1A_LOCOMOTION.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PHASE_1A_LOCOMOTION.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

## Follow-up from `2f3975f`

### Propulsive landing force

**Withdrawn before merge.** The cap described here is not in the code. See
[Withdrawal of the landing force cap](COORDINATION_AND_FORCE_CAP.md#withdrawal-of-the-landing-force-cap).
Figures recorded after this point in this report were measured with it in.

In the 1.95 m, 90 kg, strength/pace/acceleration 90 comparison (draw `b`),
the quick-stepper reached the full one-leg vertical budget for 15 ticks
in the first 1.5 s. At 1.0 s its hips were about 10 cm lower than the
rolling-hips player's. The existing live horizontal budget subtracts the
square of the vertical force from the square of the existing resultant
allowance. This left effectively zero propulsion on the saturated ticks.

The vertical planner now reserves the forward component of that same force
vector when the player is trying to accelerate along its travel. If the
planned horizontal/vertical ratio is `r`, the maximum vertical component
of a resultant `F` is `F / sqrt(1 + r²)`. This uses the existing stride
force intention, per-leg allowance, joint torques and later contact checks.
The geometric constraint introduces no gait-specific coefficient. The
football force-platform study below shows the dependence of vertical and
horizontal forces during stance. Its samples were taken at high running
speed. The allocation rule is an engineering application of the force
vector in the existing model, rather than a fitted start-force curve.

- [Exploratory vector field analysis in male soccer players and sprinters](https://doi.org/10.1111/sms.14763)
- [Lahti et al., professional football sprint force and kinematics](https://doi.org/10.7717/peerj.10507)

The quick-stepper had zero saturated ticks in that interval after the repair.
Its 20 m time fell from 3.559 to 3.402 s, compared with 3.368 to 3.361 s
for the rolling-hips player. This improves expression of acceleration
without changing the common force rating or target pace.

### Traction and braking

For the reproduced slipping long-strider, the controller expected a
traction ratio of .89725 and the local patch supported .8798. At 1.292 s
there was a small breakthrough and on the next tick the existing kinetic
multiplier reduced available traction to .5279. The boot reached about
6.5 km/h relative to the turf and slid about 28 cm. With equal traction
expectation and spatially uniform grip, the foot held and the player stopped
upright. This separates the actual patch undershoot from the higher
confidence the default uniform control normally grants.

A separate defect left the planted boot in kinetic friction when drag
had already brought it to rest. A subsequent force inside the static cone
could make it slide again. The solver now restores static grip when the
slip stops. The direct regression produces zero slip velocity with the
boot still planted, and checks that its sliding state clears. The existing
wet-pitch breakthrough test still passes. The large continuing slides
retain their original friction and remain a source of falls.

The braking experiment converted the swing's phase remaining to time using
the swing clock, weighted by the existing braking intent. It passed the
binding B3 fixture, but the wider matrix exposed a regression. The
unconditional braking clock also broke the existing braking-posture test.
The weighted clock preserved that posture test and raised the number of
falls from 84 to 124. All 40 additional falls were after reversal, in the
hard-stop maneuver whose target lies behind the overshooting player.
Other variants that removed or softened the vertical height target passed
B3 at the cost of the same posture regression. The braking-clock and
height changes were discarded.

### Sprint targets

Loturco et al. Figure 4 confirms the published 5 m average speeds behind
the existing 1.03 s target. Lahti et al. Table 2 reported theoretical
horizontal force intercepts of 7.23–7.43 N/kg and velocity intercepts of
32.15–32.51 km/h in professional footballers. As a sensitivity check, a
native grid tested the existing default integrator at 1,240 combinations
of initial force and falloff, ranging from 6.6–10.5 N/kg and exponents
0.70–2.20. No combination passed all three existing sprint bands.
The prior torso-gate probe missed both short splits. The verified source
values, rating mapping and benchmark conditions are retained.

- [Loturco et al., Figure 4](https://doi.org/10.1371/journal.pone.0216806.g004)

### Accepted revision validation

| Default terrain, all 1,980 setups | `2f3975f` | Follow-up |
|---|---:|---:|
| Matched-gait 20 m spread, median / max (s) | .047 / .191 | .038 / .084 |
| Matched-gait 40 m spread, median / max (s) | .059 / .209 | .044 / .114 |
| Largest eight-second peak speed spread (km/h) | .732 | .596 |
| Largest stopping distance spread (m) | .437 | .456 |
| Falls on variable / uniform grip | 84 / 0 | 84 / 0 |

All 84 standard-turf fall flags remained attached to the same setups. The
largest remaining 20 m spread, 0.084 s, was in the tall, weak, pace-40,
acceleration-90 profile. The largest peak speed spread was in the short,
weak, pace-90, acceleration-40 profile. The median peak speed spread was
approximately 0.005 km/h on both revisions.

| Original connected benchmark | `2f3975f` | Follow-up | Binding range |
|---|---:|---:|---:|
| B1 5 m (s) | 1.169 | 1.169 | 0.98–1.06 |
| B2 10 m (s) | 1.785 | 1.785 | 1.67–1.78 |
| B2 20 m (s) | 2.982 | 2.982 | 2.93–3.06 |
| B3 mean deceleration (m/s²) | 4.612 | 4.612 | 4.63–5.57 |

The accepted targeted run took 0.964 s for 21 tests with two expected
failures. The final 125-check regression run took 44.404 s. Both new
regressions and the earlier airborne forecast regression passed. The one
existing shuffle failure and four expected failures remain. The full
native matrix took 79.83 s with variable grip and 83.22 s with uniform
grip, running the sweeps in parallel. The earlier baseline reproduction
took 97.03 s wall and 88.07 s user CPU under concurrent investigation.
These matrix timings reflect their respective host workloads. Six
interleaved, warmed runs each of the existing start, stop and cut scene
batch gave 227.78 → 227.82 ms median with the accepted changes.

Phase 1A remains open. Benchmark B1, the short B2 split and B3 still miss.
The braking variants that met B3 introduced extra falls or a new posture
failure. Phase 1B is paused.

## Traction, braking and energy follow-up from `57c8b20`

### Slip and braking

The 84 variable-turf falls all arose in the tall, low-strength,
high-acceleration hard-stop subset. During a reproduced slip, the local
traction limit genuinely falls below the requested shear. Separately,
the balance update used the boot's accumulated **unsigned path length**
as a moment arm and added its effect again every tick. An identical
current boot anchor and slip velocity gave a different sway and lean
update when only that recorded distance was reset. The actual anchor is
already propagated into the foot-support calculation. The patch removes
the historical-distance term and retains the measured patch grip, sliding
friction, moved anchor and balance impulse from the missing traction.

The selected long-strider still slid about 23 cm in the shared-clock
scene. Peak absolute fore-aft sway fell from 1.167 to 0.559 m/s in the
isolated traction comparison. The original scene fell after about 1.73 s.
The isolated traction revision remained upright for four seconds. The
stance model continues to permit genuine slips. The mechanical distinction
between current support geometry and a history-dependent path integral is
consistent with research using the extrapolated centre of mass relative
to the base of support. [Hof et al.](https://doi.org/10.1016/j.jbiomech.2004.03.025)

With the extra sway term removed, the earlier braking-clock fix was
retested. A given swing phase predicts a shorter time to the next contact
when the swing is quickening. The model uses the existing braking intent and the
walk-to-run blend to interpolate between nominal and upcoming swing
timing. An unweighted trial affected a low-speed contact regression.
The accepted standard braking fixture reached 4.709 m/s², up
from 4.612 m/s², with the original 4.63–5.57 m/s² acceptance range.
In the separate 24-phase diagnostic, default-turf mean deceleration
rose from 4.508 to 4.585 m/s², and 13 phases met the range versus eight
previously. The one-player shared-clock trial, with the centre of mass
recomputed from its pose, gave 4.401 → 4.449 m/s². B3 passes in its
original fixture. Braking remains too soft across some phases and in
the pose-weighted trial. [Lin et al.](https://doi.org/10.1002/ejsc.70014)

### Sprint starts and support

The 5 m and 10 m fixture times are still 1.169 s and 1.785 s.
With the pose-weighted centre of mass active on the shared clock they
were 1.197 s and 1.808 s. The measured mass centre was about 5.4 cm
ahead of the simulation root at 0.6 s in the 5 m fixture. The root
starts from 0 km/h and reaches 1.04 km/h at 0.3 s and 6.00 km/h at
0.6 s in the original fixture. The earliest geometry and support
timing are still limiting. The first contact after an airborne interval
starts at about 11.4 km/h and lasts 0.142 s, with stance-averaged
vertical force of about 20.5 N/kg and 1.33 N·s/kg forward impulse. The
published early-acceleration observations in medium-speed soccer players
include 0.159 s ground contact, 0.073 s flight and 13.4 N/kg
stance-averaged vertical force. Their reported running speed was about
19.4 km/h, so these figures are contextual evidence and the contacts
are at different speeds and stages of the sprint. The source and prior
published ranges give no basis to raise joint-torque allowances globally:
even doubling the modeled propulsive torque in a diagnostic left B1
at 1.162 s. Alternative swing timing alone also left B1 outside its
range. [Spatiotemporal and kinetic characteristics in fast-running soccer players](https://doi.org/10.1371/journal.pone.0322216)

The native matrix now measures vertical support and per-tick mechanical
energy using horizontal translation and pelvis height and speed. Energy
during contact includes work by the legs and friction. The energy check
uses consecutive fully airborne ticks and does not include rotational or
segment energy, or the contact transition ticks. The regression verifies
zero horizontal velocity change, gravitational vertical acceleration and
constant ballistic energy. In the matched full matrix before and after
the previous force-sharing change, the last-three-second mean support
remained approximately one body weight (median 1.0013 → 1.0012).
Median pelvis excursion was 4.81 cm in both. Worst per-tick airborne
energy deviation was 1.42 × 10⁻¹⁴ J/kg and horizontal speed
was unchanged in all sampled flights.

### Final matrix and remaining limits

| Variable turf, 1,980 setups | `57c8b20` | Follow-up |
|---|---:|---:|
| Falls | 84 | 0 |
| Matched-gait 20 m spread, median / max (s) | .038 / .084 | .038 / .084 |
| Hard-stop distance spread, median / max (m) | .190 / .456 | .135 / .410 |
| Cut-to-60° time spread, median / max (s) | .069 / .271 | .067 / .142 |
| Median mean support in sprint seconds 5–8 (body weights) | 1.0012 | 1.0012 |
| Median pelvis excursion in sprint seconds 5–8 (cm) | 4.81 | 4.81 |
| Worst fully airborne energy drift per tick (J/kg) | 1.42 × 10⁻¹⁴ | 1.42 × 10⁻¹⁴ |
| Fully airborne horizontal speed change (km/h) | 0 | 0 |

The uniform-grip run also had zero falls. In the combined shared-clock
replay the boot still slid 28.3 cm, the player stopped after 6.79 m
and remained upright. Every one of the 960 matched rating pairs per
attribute preserved the expected direction of effect: pace increased
the sampled peak speed, acceleration shortened the 20 m time, and
strength shortened the stop. The worst eight-second peak speed spread
due to gait was 0.596 km/h on variable turf. This is a finite-window
peak. No player ratings or gait presets were changed.

Under parallel load, the full matrices took 156.47 s for variable
grip and 149.38 s for uniform grip. The 25 targeted tests took
26.093 s with one existing expected failure. Four interleaved warmed
samples per build put median CPU time for the start, stop and cut
scene batch at 379 → 406 ms (+7.2%). A second four-sample comparison
gave 376 → 380 ms (+1.1%). Timing spread was broad, so neither run
gives a precise estimate of the cost in a full match.

The broader regression run took 246.241 s for 192 tests. It had the
existing shuffle failure, all seven contact failures reproduced on
`57c8b20`, and three expected failures. No new test failed. The earlier
airborne forecast regression and the new energy and traction
regressions passed.

The Phase 1A gate remains open for the 5 m and 10 m splits and for braking
robustness across initial phases and pose-weighted execution. Phase 1B
remains paused.
