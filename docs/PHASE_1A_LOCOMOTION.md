# Phase 1A locomotion validation

Base `Mainn` at `0b99d7bc7afd45db9d24cfb63ce0808d5950aeb4`. Work is on
`physics/phase-1a-locomotion`. The two conditions here are the rated movement
integrator used by default and the experimental connected-body movement path.
The default in `physics/settings.py` is off. These are isolated movement
experiments. They do not certify a full match or the three execution paths.

## Controlled comparison

Run `python -m benchmarks.benchmark_locomotion OUTPUT` on each revision.
The script uses the production player entry point and the game's own rating
mapping through `tests.body_helpers.footballer`. It holds pitch, intent, capacity,
freshness, body and random draw fixed except for the named input. The reference
is 1.80 m, 75 kg, fresh and rated 65. The main sweep uses key `k` for all 15
presets. Use `--connected-only --key a` or `--key b` to repeat with a different
draw and initial stride phase. This is a software sensitivity experiment.

- Standing start, eight seconds straight ahead. Splits are interpolated root
  crossings 5, 10, 20 and 40 m from the initial position. Peak speed is the
  maximum tick sample. The CSV contains forward acceleration and speed at 240 Hz.
- Observed stride length is same-foot touchdown-to-touchdown distance. Step rate
  uses both feet. Contact time is measured from touchdown until lift-off. These
  summaries sample the final three seconds of the sprint.
- The stop and turn start at 25.38 km/h. The stop reports forward distance to
  speed below 2.52 km/h. The cut targets a point 90° to the left, and reports
  time to rotate the **velocity** by 60°, plus peak downfield overshoot.
- Height, mass, strength, pace and acceleration are perturbed one at a time.
  The controls use a fixed mass when changing height or strength. Mass-only
  trials match because the running joint allowance and supported load are
  expressed per kg. At equal relative strength, the heavier body still needs
  more absolute force and torque for the same acceleration. External contacts
  and mass distribution are outside this comparison.
- There is no per-player thigh-to-shin length ratio input. For sensitivity only,
  two throwaway native builds transferred 0.02 of stature (3.6 cm) from thigh
  to shin and vice versa, holding the combined length, height, mass and ratings
  fixed. Only `THIGH` and `SHIN` in the copied `native/constants.hpp` changed.
  These global perturbations are engineering probes and do not establish human
  segment-proportion ranges or validate a player-specific anatomy feature.

## Findings and repair

All 15 connected gait presets differed by at most 0.047 s over 20 m and
0.004 km/h at peak on the baseline. The corresponding 40 m spread was 0.039 s.
The default integrator's trajectories were identical across gait presets. There
was no evidence for a large straight-line gait penalty in these conditions.
After the repair, the largest within-key 20 m gait spread across three draws
was 0.076 s. The corresponding peak-speed spread was under 0.004 km/h.
The reference quick stepper kept a 3.87 m stride and 4.60 steps/s, while the
long strider kept a 4.37 m stride and 4.07 steps/s.

The planted-leg solver takes an opposition direction. The ground force acts
opposite that vector. The eccentric allowance was applied when that force
pointed along the body's velocity. A fixed torque-limited leg pose
(`tests.test_native.StrideTests`) produced 944 N for braking and 1,227 N for
propulsion when scaled to 75 kg at unit relative strength and 2.5 body weights
of vertical load. After reversing the direction test, the forces exchange
places. The perpendicular-force tolerance remains in place. The model's existing
1.3 eccentric multiplier, joint torques, lever arms and grip apply. No per-gait
torque adjustments were warranted by the isolated results. The multiplier is
the existing muscle-strength approximation, not a measurement of joint-specific
eccentric force during a football stop.

| Connected reference, key k | Before | After |
|---|---:|---:|
| 5 / 10 / 20 / 40 m from movement command (s) | 1.713 / 2.413 / 3.617 / 5.882 | 1.722 / 2.426 / 3.632 / 5.898 |
| Observed peak (km/h) | 32.096 | 32.095 |
| Stride (m) / cadence (steps/s) / contact (ms) | 4.121 / 4.324 / 94.9 | 4.123 / 4.324 / 95.8 |
| Stop distance (m) | 6.414 | 5.572 |
| Cut to 60° (s) / downfield overshoot (m) | 1.142 / 6.346 | 1.125 / 5.972 |

| Connected one-factor sweep after repair | 20 m (s), low / high input | Peak (km/h), low / high | Stop (m), low / high | Cut (s), low / high |
|---|---:|---:|---:|---:|
| Height 1.65 / 1.95 m | 3.630 / 3.648 | 32.09 / 32.10 | 5.37 / 5.82 | 1.075 / 1.167 |
| Mass 60 / 90 kg | 3.632 / 3.632 | 32.10 / 32.10 | 5.57 / 5.57 | 1.125 / 1.125 |
| Knee height −3.6 / +3.6 cm | 3.641 / 3.632 | 32.10 / 32.10 | 5.46 / 5.64 | 1.125 / 1.125 |
| Strength 40 / 90 | 3.682 / 3.618 | 32.10 / 32.10 | 6.31 / 5.10 | 1.300 / 1.113 |
| Pace 40 / 90 | 3.860 / 3.525 | 27.33 / 36.56 | 5.57 / 5.57 | 1.121 / 1.121 |
| Acceleration 40 / 90 | 4.236 / 3.513 | 32.02 / 32.10 | 6.17 / 5.54 | 1.450 / 1.083 |

The finite eight-second peak for acceleration 40 is sampled while the player
is still gaining speed. Rerunning the reference yielded identical tick traces.
The two builds produced identical default-integrator traces for all 25 cases.

## Research checks and limits

The benchmark conditions and acceptance ranges are from
[TESTING_STANDARD.md](TESTING_STANDARD.md#benchmarks). The controlled sweep
above is separate from the human benchmarks. Loturco et al. used timing gates
over an indoor track and a standing start 0.3 m back. Reinhardt et al. used
1 m high timing gates on artificial turf with a forward-leaning split stance
0.5 m back. Lin et al. used radar for maximal stops following 15 m sprints in
32 team-sport men. The comparisons use the existing code's root crossings,
its experimental dry-turf body, and for B3 the existing near-stop threshold.
[Loturco et al.](https://doi.org/10.1371/journal.pone.0216806)
[Reinhardt et al.](https://doi.org/10.1371/journal.pone.0217782)
[Lin et al.](https://doi.org/10.1002/ejsc.70014)

| Benchmark | Before | After | Acceptance |
|---|---:|---:|---|
| B1 match / connected, 5 m (s) | 1.114 / 1.166 | 1.114 / 1.169 | Both above 1.06 |
| B2 match, 10 / 20 m (s) | 1.730 / 2.921 | 1.730 / 2.921 | 10 m passes, 20 m 0.009 s below the fast bound |
| B2 connected, 10 / 20 m (s) | 1.780 / 2.977 | 1.785 / 2.982 | 10 m 0.005 s above the slow bound, 20 m passes |
| B3 connected, mean deceleration (m/s²) | 4.136 | 4.612 | Below 4.63; near-stop travel 7.18 → 6.17 m |

The B2 match row reports the current executable test's defaults. B1/B2 connected
use the documented explicit body settings. The B3 result is the benchmark
fixture's single phase. The style sweep uses a separate starting condition.

The first steps remain slow. A diagnostic initialization with the front foot
0.10 m ahead, the back foot 0.20–0.40 m back, the hips lowered 0.05 m and a
forward lean of 0.20 rad improved the first 0.20 s markedly. It left the B1
gated split at 1.170–1.180 s and the B2 10 m split at 1.785–1.793 s.
Changing the initial pose alone did not resolve the gated miss. The simulation
needs matched start and gate measurements before changes to the early force
curve can be attributed to an observed football defect. No benchmark ranges or
rating mappings were changed.

## Regression and visual checks

The direct torque test failed on the baseline and passed after the repair.
`tests.test_movement`, `tests.test_gait`, `tests.test_native.StrideTests`
and `tests.test_shared_clock` ran 119 checks after the repair with one
existing failure and four expected failures. The shuffle's fastest boot
sample fell from 74.18 to 72.27 km/h against a 72 km/h limit.

The paired contact, jump, keeper and shared-clock suites ran 105 checks per
revision. Four baseline failures became three, with three expected failures
on both. The held-player slowdown test passed after the repair. The remaining
failures were the standing shove (298.1 → 304.0 N against a 291 N upper
bound), giving ground against a stronger shielder, and the difference in
ground held when leaning into a push. These checks cover systems touched by
the leg-force calculation and are tracked for their respective Phase 1 work.

The repository's `tools/viz/draw.py` rendered the start, stop and 90° cut
from the shared ball/player clock. Slow-motion frames show forward lean on
the start, a foot planting ahead of the hips during braking and the cut
completing upright. The stopped-run and sprint traces are also available as
a Matplotlib chart. The checkout has no existing Matplotlib plotter.

Six fresh-process timings per revision alternated builds on the same host.
Each timed sample averaged three runs of the start, stop and cut scene batch
after warm-up and excluded compilation and rendering. Median batch time was
242.0 → 251.0 ms (+3.7%). Observed times were 232–269 ms before and
231–312 ms after, so the estimate is noisy. An initial in-process check
shared Python caches across revisions and gave +11.1%; the fresh-process
protocol isolates the builds.

## Expanded native combination sweep

Run `python -m benchmarks.locomotion_matrix OUTPUT` to feed production
player and rating rows into the C++ `advance` function. The inner loop uses
the existing 240 Hz tick and makes no Python calls. The same 15 gaits and
four fixed style draws/starting phases cross all 32 combinations of stature
(1.65/1.95 m), mass (60/90 kg), strength, pace and acceleration (40/90), plus
the reference profile. This is 1,980 setups and 5,940 maneuvers per build.
Endpoints match the isolated sweep. The native cadence summary counts
touchdowns over the full three-second window and a hard stop/cut intent is
active at the first tick. The hull of this factorial design includes uncommon
combinations and is for sensitivity, with no claim about their frequency.

| Spread within matched profiles | Mainn median / max | Torque fix median / max | Torque fix, uniform turf median / max |
|---|---:|---:|---:|
| 20 m (s) | .039 / .170 | .047 / .191 | .055 / .201 |
| 40 m (s) | .051 / .187 | .060 / .209 | .062 / .205 |
| Peak within 8 s (km/h) | .005 / .712 | .005 / .732 | .005 / .732 |
| Braking distance (m) | .239 / .512 | .166 / .437 | .196 / .407 |
| Turn to 60° (s) | .079 / .308 | .071 / .271 | .069 / .154 |
| Setups including a fall | 160 | 84 | 0 |

Across 960 matched extreme-profile pairs for each variable, pace 40 → 90
increased sampled peak speed in every pair by 8.32–9.26 km/h. Acceleration
40 → 90 shortened every 20 m time by 0.534–0.782 s. Strength 40 → 90
shortened every hard stop by 1.01–1.74 m. The 60 and 90 kg sprint times
matched exactly at fixed strength, as expected for this unopposed per-kg model.

At 1.95 m with strength, pace and acceleration 90, one matched pair reached
20 m in 3.368 and 3.559 s. Their speeds after 0.5 s were 4.80 and 4.83 km/h.
During the walk-to-run transition, the slower player landed with its hips
lower and spent several ticks using the full vertical force allowance. At
those ticks very little was available for acceleration. The difference is
gameplay-relevant in a close chase. The largest sampled speed gap occurs at
1.65 m with strength 40, pace 90 and acceleration 40. An eight-second peak
samples remaining acceleration and should not be read as a steady-state
top-speed deficit. In the slow-stop replay the boot begins slipping at 1.292 s
and the player falls after passing below the near-stop threshold. Holding grip
uniform while retaining the same nominal boot grip eliminated all falls in
the matrix. This leaves an interaction to revisit in the grip and recovery
work, without evidence for a universal gait-specific torque increase.

Repeating the full sweep in both temporary limb builds moved the knee
by ±2% of stature, or 3.3–3.9 cm across the extreme profiles. Relative to the
production proportions, the median paired difference in 20 m time was
0.004 s for the shorter shin and 0.002 s for the longer shin. The maxima
were 0.106 and 0.116 s. The largest peak-speed change was 0.028 km/h.
Falls increased to 124 and 108 setups on the patchy pitch. The final
forecast fix yielded byte-identical isolated movement metrics across all
1,980 standard setups.

The existing batch prediction discarded the current contact state for
forecasts ending within the live tick. From a 21.60 km/h airborne stride, the
single query coasted at 21.60 km/h while the batch returned 21.648 km/h at
1/240 s. The batch now calls the same live advance for that short interval.
The software regression covers a partial tick, a full tick and a longer
forecast. Longer forecasts continue to use stride-averaged movement.

Further benchmark investigation kept the binding B1–B3 ratings and bands.
A torso-envelope gate at 1 m gave B2 connected 1.824/3.025 s from upright
and 1.823/3.026 s from a provisional staggered stance. The gate protocol
improved the 20 m match to the study and increased the 10 m discrepancy.
For B1, a torso-height sensitivity sweep between 0.9 and 1.1 m gave
1.214–1.247 s across the two starts. The actual B1 photocell heights are
unspecified. These virtual gate results are diagnostic, based on the
existing collision volumes and with arm and leg crossings excluded.
An exploratory grid of nominal acceleration (5.84, 7.5, 9.0 m/s²) and force
falloff exponent (1, 1.5, 2) found no connected configuration within both B1
and B2 bands. It did not justify changing capability ratings or force curves.
Across 24 equally spaced initial gait phases the B3 mean was 4.508 m/s²
with default turf and 4.513 m/s² with uniform turf. Eight starts in each
condition passed. The baseline phase miss therefore extends beyond a
single unlucky starting phase.

The targeted after-fix run covered 122 gait, movement, native and shared-clock
checks. The new batch regression passed. The same shuffle failure and four
expected failures remain. All five sole-control checks passed before and after
the batch change. No phase 1B changes are included here.

The isolated native prediction microbenchmark alternated builds six times.
Three samples within one tick took a median 9.85 → 14.35 µs per batch
(+46%, +4.49 µs). That path now solves the actual contact state. A batch
of three samples at 0.1, 0.2 and 0.3 s took 20.61 → 21.33 µs (+3.5%).
These are per-query costs, not match runtimes.

## Follow-up from `2f3975f`

### Propulsive landing force

**Withdrawn before merge.** The cap described here is not in the code. See
[Withdrawal of the landing force cap](#withdrawal-of-the-landing-force-cap).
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

## Acceleration transitions and braking contact from `1ca2b5c`

The braking values below are from a candidate experiment. The production
locomotion branch keeps the `1ca2b5c` force law while acceleration is open.

The shared-clock transition audit recorded the collision-body geometry at
60 Hz and contact events at 240 Hz. It covered three gaits from standing
in three directions, from walking, jogging, backpedalling and shuffling,
through a 90° jogging cut, and during steady running at 8 m/s. Foot
placement was measured relative to the pose-weighted centre of mass.
Horizontal net force per unit mass was inferred from velocity change.
The visual comparison uses the solid renderer from the side, front and
rear, with the views aligned to the exit direction.

| Textbook gait | Time to first landing (s) | Progress along exit at first / fifth landing (m) | Lean into exit at first / fifth landing (°) |
|---|---:|---:|---:|
| Standing | .246 | .012 / 2.30 | 1.2 / 29.0 |
| Standing to the side | .279 | .08 / 1.76 | 7.9 / 25.0 |
| Standing, reverse exit | .283 | .02 / 1.48 | 1.4 / 27.6 |
| Walking | .321 | .54 / 5.45 | 8.9 / 24.9 |
| Jogging | .304 | 1.32 / 8.08 | 23.4 / 18.0 |
| Backpedalling | .129 | −.24 / .23 | 7.6 / 22.4 |
| Shuffling | .188 | .07 / 1.72 | 20.8 / 21.8 |
| Jogging cut | .292 | .08 / 2.09 | 6.6 / 13.3 |

The first standing swing places the boot about 42 cm behind the
pose-weighted centre of mass. The first few landing-to-landing intervals
after that first touchdown increase with the changing contact and flight
pattern rather than with a steady sprint rhythm. The first four intervals
are about .21, .21, .30 and .28 s. Median forward force during the first
quarter-second is much lower than in the ensuing drive. In the gated
fixture, the first leg releases when the rising pelvis goes out of reach.
The second and third releases reach the hip-extension boundary. The
first flight is about .16 s. Fast field-sport athletes in Murphy et al.
report about .05–.06 s flight and .17–.20 s contact in their opening
steps from a staggered stance. The Loturco standing gate and Reinhardt
forward-leaning split stance are distinct protocols. The current gates
are retained. [Murphy et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3963247/)

Tests of earlier trunk preparation, higher torque allowances, altering
the nominal stance window, shortening flight and advancing the next
swing did not jointly recover the split times and a credible contact
sequence. The initial horizontal drive and rise still need to be solved
together. An isolated increase in early heel clearance brought the
visual knee flexion closer to the upper experimental ranges with less
than 0.02 ms change in either sprint split. It was a sensitivity test.

A separate probe across all 15 gaits found steady swing knee-flexion
ranges of 98–105° at 4 m/s, 107–114° at 5 m/s, 114–121° at 6 m/s and
124–132° at 9 m/s. Across the three standing-start gaits the first
four complete swing peaks were 31°, 48–52°, 56–62° and 70–87°. The small
opening peaks go with slow body movement in this fixture. Treadmill
sprinters in Mao et al. show roughly 116–125° at 4–6 m/s. Gurchiek et al.
show lower peaks in recreational overground running. The reported
three-point sprint-start peaks from van den Tillaar et al. come from
trained sprinters in spikes. These are different speeds, populations
and start tasks. They support measuring the swing as part of its
transition, with no change to joint range or heel clearance.
[Mao et al.](https://doi.org/10.52082/jssm.2024.603)
[Gurchiek et al.](https://doi.org/10.1249/MSS.0000000000003577)
[van den Tillaar et al.](https://doi.org/10.3390/jfmk11030352)

The braking force fit can request a negative initial normal loading
slope by prioritising the pelvis height at toe-off. The solver already
clips tensile force when applying it, so actual impulse then differs
from the force fit. For the braking portion of the adaptive stance
pulse, enforce the initial loading condition on the fitted skew. At
a fixed state the impulse coefficient is preserved and the height
target yields. This changes the distribution of load within stance
and allows the planted foot to transmit earlier braking shear. Harper
et al. describe the rapid rise in ground reaction forces in maximal
horizontal deceleration. The calibration comes from the unilateral
contact condition rather than a fitted deceleration multiplier.
[Harper et al.](https://doi.org/10.1007/s40279-022-01693-0)

The first braking stance lasts 125 → 129 ms in the measured isolated
replay. Horizontal load peaks after 50.0 → 29.2 ms at 0.69 → 1.01 body
weights, while peak vertical load remains 4.5 body weights. Horizontal
braking impulse in that stance is 0.364 → 0.661 N·s/kg.

| Unchanged benchmark protocol | `1ca2b5c` | Experimental candidate | Range |
|---|---:|---:|---:|
| B1 5 m, connected (s) | 1.169 | 1.169 | .98–1.06 |
| B2 10 m, connected (s) | 1.785 | 1.785 | 1.67–1.78 |
| B2 20 m, connected (s) | 2.982 | 2.982 | 2.93–3.06 |
| B1 5 m, pose-weighted (s) | 1.197 | 1.197 | .98–1.06 |
| B2 10 m, pose-weighted (s) | 1.808 | 1.808 | 1.67–1.78 |
| B3, isolated (m/s²) | 4.709 | 4.977 | 4.63–5.57 |
| B3, pose-weighted (m/s²) | 4.449 | 4.866 | 4.63–5.57 |
| B3, 24 pose-weighted phases, mean (m/s²) | 4.393 | 4.497 | 4.63–5.57 |
| B3, 24 pose-weighted phases, passing | 0/24 | 4/24 | |

The 24 pose-weighted phases span 4.134–4.944 m/s² after the change.
The deterministic stopping regression runs both the isolated and the
pose-weighted shared-clock replay. Phase 1A remains open for braking
robustness and early acceleration. Phase 1B stays paused.

The variable-turf 1,980-case matrix retains all 15 gaits, 33 body and
rating profiles, and four gait keys. All recorded 5, 10 and 20 m
splits are identical to `1ca2b5c`. The worst matched 20 m gait spread
remains 0.084 s. No player fell in either build, mean steady support
remains 1.0012 body weights at the median, and the fully airborne energy
and speed checks are unchanged (1.42 × 10⁻¹⁴ J/kg worst energy error,
zero horizontal change). All 960 matched pairs per attribute retain
the expected pace, acceleration and strength ordering.

In the hard-stop matrix 570 setups stop sooner, 300 take farther to
stop and 1,110 are unchanged. Median distance moves from 5.908 to
5.881 m and the worst gait spread remains 0.410 m. The largest
shortening is 0.296 m in the 1.95 m, 60 kg, strength-40 long strider.
The largest increase is 0.305 m in the 1.65 m, 60 kg, strength-40
stiff-hips case. The worst gait spread in cut time remains 0.142 s.
The pose-weighted transition audit matches sample for sample in
24 of 27 cases. In the three backpedal reversals, the highest
sampled speed difference is 0.00021 km/h.

Four interleaved process-CPU samples per revision put the median
start, stop and cut scene batch at 209 → 213 ms (+2.2%) for the
earlier `57c8b20` → `1ca2b5c` change, within the range of earlier
estimates. The new braking change measures 419 → 420 ms (+0.4%)
during a separate, busier run. Sample spread exceeds the measured
differences. These are scene costs, without a full-match CPU estimate.

The fully rebuilt candidate library completed the full matrix in 211.15 s
of wall time under concurrent tests and rendering. Its metrics match
the separate preloaded-experiment matrix byte for byte. The 28 focused
gait and shared-clock checks completed in 8.816 s, including the existing
expected B1/B2 failure.

The wider 200-test run took 348.412 s. It had the eight baseline
failures, three expected failures and one additional failure. The
braking pulse changed how far a player bracing for someone behind them
gave ground. A matched baseline replay passed. Duty and running-blend
probes retained the failure. Later scratch experiments scoped by stronger
running or by external bracing passed that pair of tests only. The
candidate and its stop regression were archived in the workspace, and
the locomotion code was restored. A phase-robust brake fix is unvalidated.

### Integration of the braking and turning audit

The audit at [`1d799bb`](https://github.com/vitalvightz/cartoon-football-engine/blob/1d799bb/docs/BRAKING_TURNING_ROOT_CAUSE.md)
uses the newer sandbox on `35e27bc`. The Phase 1A branch and that
baseline diverge at `0b99d7b`. The tooling correction and independent
reproduction are on local branch `phase-1a/sandbox-audit` at `5a408c2`,
with no change to either engine's physics.

| Sandbox check | Original measurement | Corrected measurement |
|---|---:|---:|
| B1 pro 5 m gate (s) | 1.193 | 1.186 |
| B2 pro 10 m gate (s) | 1.797 | 1.792 |
| B2 pro 20 m gate (s) | 2.997 | 2.992 |
| Dry / wet / heavy mud radar deceleration (m/s²) | missing | 3.78 / 3.80 / 3.49 |
| 505 turn contact diagnostic (ms) | 816.6 | 566.6 |

The gate correction measures crossing the beam along the lane. It leaves
the accumulated running-distance metrics available separately. On the
sandbox, B1 and B2 10 m still miss their unchanged bounds. The 505
diagnostic still brings a player almost to rest before requesting a
turn. A run-through with the same turn trigger overshoots by 10.02 m.
The preset now reports protocol unverified and its plant metric describes
the foot supporting the reversal itself.

The independent sandbox B3 retest reproduced 3.78 m/s² and 10.01 m.
Strength 99 gave 4.49 m/s² and 8.25 m. Disabling the stopping planner's
cap affected 505 approach timing and left B3 telemetry identical to
baseline. It does not establish that raising the planner's number will
repair B3. The reported 194 deg/s plateau was reproduced in the two
cut-angle fixtures. It does not apply across all turning tasks. The
505 diagnostic itself reached 372 deg/s peak facing rate.

Phase 1A sequencing remains running gait and early acceleration first,
then braking force and preplanned turning. The 505 approach needs a
valid line attack and plant before its comparisons can support a
physics decision. Phase 1B remains paused.

### First-step force and flight trace

After workspace recovery, the existing connected B1 runner was traced
at 240 Hz, using the original isolated fixture and engine. The trace
recorded the requested forward acceleration, solved stance limit,
support geometry limit with unlimited joint torque, and traction
limit. The logging build reproduces the original gate split at
1.169483 s. These measurements use the isolated B1 fixture rather
than the separate 1.186 s sandbox preset.

Across 55 forward-demand ticks in the first centimetre of travel,
the median request was 6.328 m/s². The median solved and
geometry-only limits both rounded to 0.042 m/s², while the median
traction limit was 8.870 m/s². On all 55 ticks the geometry-only
limit was within 0.03 m/s² of the solved limit. A stronger muscle
or more grip would have little effect on this part of the start.
The rearward step landed at 0.250 s with 1.2 cm of forward travel
and a speed of 0.32 km/h.

The runner crossed the 0.30 m timing plane at 0.592 s at about
5.86 km/h. In the measured 5 m interval, 132 of 280 ticks were
airborne (47.1%). The first full flight lasted 0.159 s.
This separates the slow preparation before the clock from the
continued loss of force opportunity inside the timed interval.

A scratch variant aimed the airborne swing clock at the next foot's
reachable landing height instead of the steady running pelvis level.
B1 slowed to 1.182620 s and B2 10 m slowed from 1.784623 to
1.820530 s. A separate diagnostic bypassed only the landing
reach check. B1 stayed at 1.169483 s and B2 10 m gained only
1.04 ms. This rules out the landing reach veto alone as the cause
of the extended early flights. Neither variant was retained.
The take-off impulse and the time until the next planned support
are still candidates for an integrated correction. Phase 1A
remains open with no change to the locomotive force law.

### Visual check against the supplied acceleration references

The reference sheet distinguishes initial support and projection,
progressive drive, a directional plant and the rise into established
running. The track block sequence provides a reference for how the
movement develops. Its crouch is specific to its start protocol.
The upright football sequence is the closer comparison for the
standing start.

In the `lone_start` strip, the command changes at 0.20 s. The
0.30–0.45 s frames show the boot moving backwards while the trunk
remains mostly upright. Forward lean and visible drive develop after
the rearward placement. The front and rear views of the jogging cut
show a lateral plant and recovery steps before the player aligns
with the exit direction. The steady 28.8 km/h clip shows alternating
swing and arm drive. These observations identify where to improve
support and force timing. The reference sheet does not set joint
angles, poses, stride timing or numerical tolerances.

A scratch ablation allowed the current stance leg to test against
full anatomical extension in the upward reach check. It moved the
isolated B1 split from 1.169483 to 1.171233 s. Using only the joint's
anatomical hip extension limit left B1 and B2 unchanged. Combining
the two moved B1 to 1.171659 s and B2 10 m to 1.788788 s. The
combined variant shortened one tall, strong quick-stepper 20 m time
by 0.024 s while slowing the two other checked gaits. That is not
evidence for a general extension change. A separate scratch variant
allowed standing weight transfer before lifting even at maximum
urgency in an unopposed start. B1 slowed to 1.229051 s and B2 10 m
to 1.831173 s. No variant was retained.

The visual acceptance target remains forward projection while the
support foot can transmit force, followed by progressive drive
and a natural rise. For a directional launch, the plant should turn
the trajectory before the runner accelerates along the exit. These
must arise from contact, available force and body geometry. No
animation, physical limit or benchmark threshold was changed here.

### Coupled pressure and swing experiments

These trials used the original connected B1/B2 ratings and timing
ranges. They also tracked absolute time from the command to each
plane. The sandbox branch adds gate-entry time and speed
(`a844c50`) so a delayed entry is visible alongside a faster gated
split. Its nine regression tests pass. The physical candidates
below were run as separate native overlays.

| Candidate | B1 0.30 m arrival (s) | B1 5.30 m arrival (s) | B1 gated 5 m (s) | B2 gated 10 / 20 m (s) |
|---|---:|---:|---:|---:|
| Baseline | .592 | 1.762 | 1.169 | 1.785 / 2.982 |
| Ground pressure and pitch momentum | .654 | 1.786 | 1.133 | 1.754 / 2.951 |
| Swing timed from projected travel and voluntary stance placement | .516 | 1.668 | 1.152 | 1.772 / 2.970 |
| Swing timed from projected travel alone | .514 | 1.685 | 1.171 | 1.786 / 2.984 |

Using the ground-pressure moment to drive pitch increased the
lean at the first rear plant from 1.7° to 7.4°. It delayed that
plant from .250 to .275 s. Entry speed increased from 5.86 to
6.71 km/h, so despite the gate result the player took 24 ms longer
to reach 5.30 m from the command. In the 1,980-case matrix the
median 5 m from command was 48 ms slower, and the worst slowdown
was 211 ms. It also regressed the hard-start arm-swing check.
The rendered side, front and rear views show clearer early pitch
but provide no basis to accept those regressions.

The combined placement and swing candidate moves the body forward
sooner in the reference B1 case. It still misses B1 by 92 ms.
Its full matrix has zero falls, but the worst matched 20 m
gait spread grows from .084 to .147 s. One setup slows by .152 s
from the command to 20 m. The 62 focused gait and shared-clock
tests retain the existing shuffle failure and expected sprint
failure. The wider matrix is the reason this candidate was held.

Using projected travel alone shortened command-to-20 m time by
a median .067 s. The worst matched spread grew to .146 s,
concentrated in the tall, high-acceleration, low-strength
profiles. The 186-test run exposed a new release-from-hold
failure. The held and released displacements were essentially
unchanged, while the free player's displacement rose from
1.797 to 1.958 m. At the original cutoff the released player
now covered 77% rather than 84% of the free distance. Including
the expected opposing force when predicting the swing restored
that check, but failed other contact behaviours that pass on the
baseline, including the response to a remembered player behind.
Using the actual planned boot path to estimate swing direction
also introduced gait and contact failures.

The first timed 5 m remains about 47–48% airborne in the
baseline and the stronger candidates. They mostly trade off
setup time, entry speed or the first support. They have not
reconciled early propulsion and flight timing. No physical
candidate was retained and no benchmark boundary changed.

The independent braking probe stayed outside the production
changes. On the sandbox replay with the Phase 1A physics overlaid,
the early-loading pulse increased the first complete post-line
braking impulse from .182 to .249 N·s/kg. Whole-stop radar deceleration
fell from 4.50 to 4.40 m/s² and stopping distance increased from
8.58 to 8.60 m. The earlier isolated B3 result is insufficient
evidence for adopting the pulse.

### Independent coordination audit after `cdd86f3`

The 47–48% airborne measurement is an observation over the complete
gated interval, including partial contacts. It is not an acceptance
limit. Takai et al. measured contact and flight with a 20 N force
threshold and reported the first four analytical steps from a standing
split stance on an indoor track. Soccer players wore running shoes.
The medium-speed group averaged 5.38 m/s, .159 s contact and .073 s
flight. The ratio of those two group means gives 31.5% flight.
High-speed soccer players had .148/.073 s, or 33.0%. At maximal
speed the medium group had .111/.112 s, or 50.2%. Flight fraction
depends on speed and phase. The maximal-speed observation does not
validate the same fraction during a start.
[Takai et al., Table 1](https://doi.org/10.1371/journal.pone.0322216)

In the baseline B1 trace, the complete contact starting at 4.01 m
begins at 20.08 km/h. It lasts .1125 s, followed by .1375 s flight,
a 55% flight share for that complete step. The next contact at
23.12 km/h lasts .1083 s, again followed by .1375 s flight. The
preceding contact at 16.19 km/h lasts .125 s followed by .1542 s
flight. These differences support investigating early support
coordination. A cohort average across four steps and one modelled
contact are not matched experimental distributions, so the
published means have not become new test thresholds.

The native phase trace exposes a coordination mismatch beyond
direction choice. `Moment::rate()` estimates the stride rate from
speed and the stored swing time. `Tick::set_pace` then applies
rescue-time, swing-travel, braking and flight constraints to that
rate. During the first .3 s, their median rates were 4.55 and
3.89 cycles/s. The largest difference was 1.72 cycles/s. During
.7–1.0 s the medians were 2.02 and 1.41 cycles/s. Vertical force
predicts the next landing using nominal period or the earlier
rate estimate. The resolved rate is not carried into that
calculation.

Passing the resolved rate directly into the vertical-force
calculation was tested through two coupled C++ source overlays.
The experiments used it for flight alone, then for both stance
period and flight. Both gave B1 1.177149 s and B2 10 m 1.793416 s,
slower than baseline. Both failed the original B3 and braking
posture checks in a 23-test targeted run. Combining the resolved
clock with the path-based swing preserved those failures and
regressed the step-around turn. The clock mismatch is confirmed,
but correcting that one estimate has not established a complete
physical correction.

A further coupled probe used the measured velocity change over
the tick to forecast the pelvis level at the end of stance.
B1 measured 1.171667 s and B2 1.785884/2.982860 s. It still failed
the braking posture check. Shorter recovery under a sustained
propulsive request, paired with the corresponding landing-clock
change, also slowed the benchmark. These failed targeted
experiments were not promoted to full matrices or production.

The path-based swing changes the rate of the common phase, and
that phase controls both feet. It therefore changes the supporting
foot's release and pelvis response, not just the recovering foot.
In the stored path replay, the braking posture and step-around turn
fail alongside contact-response checks. Restricting path direction
to zero speed or initial double support preserves the targeted
checks and gives identical sprint results. The useful gain
develops while one leg supports the body, where the coupled support
effects must be handled.

The native matrix now appends gate-entry times, entry speeds and
the .3 m-offset 5 m and .5 m-offset 10/20 m splits. The existing
command-time splits remain available. A 15-preset targeted run
preserved all 19 original columns exactly, and new gate times
matched the existing Python replay through the native entry point
within 1e-10 s. The added columns do not change physical execution.

The full 1,980-setup measurement run took 55.356 s wall time and
55.067 s process CPU. Every original CSV value was preserved exactly.
This is the measurement harness cost on the recovered instance,
without a physical simulation change. The revised measurements and
the failed coordination probes are saved with the existing results.
Phase 1A remains open at coordinated support and recovery.

## Withdrawal of the landing force cap

The cap limited the whole leg force whenever a player pushed along its travel,
in shoves and collisions as well as sprinting. Merged with `Mainn` at `2cc7e82`,
five contact checks that pass on `Mainn` failed: fall and get-up continuity,
swinging-thigh penetration, the stronger player's sustained push, head-on crash
momentum and trunk penetration. Reverting each physics change on its own traced
all five to the cap. Limiting it to the running share of the force did not
remove them and lost the sprint gain, so the cap was removed.

| 1,980 native setups, variable grip | With cap | Without cap |
|---|---:|---:|
| Matched-gait 20 m spread, median / max (s) | .038 / .084 | .047 / .191 |
| Matched-gait 40 m spread, median / max (s) | .044 / .114 | .059 / .209 |
| Median 20 m / 40 m time (s) | 3.781 / 6.267 | 3.781 / 6.267 |
| Falls | 0 | 0 |

B1, B2 and B3 are the same with and without it: 1.169 s, 1.785 / 2.982 s and
4.709 m/s². The wide spread for a tall, strong quick stepper is open again. A
replacement needs to reserve forward force without taking support away from a
player in contact.

## Driving off from standing

Pictures of a false, a parallel and a split start (Frost & Cronin 2011,
10.1519/JSC.0b013e31820d9ff6, figure 1) show the lean built within the first
step, off a foot set back. Field athletes' first two contacts last .20 and
.17 s (fast) or .23 and .19 s (slow), with .05 s of flight between them, knees
still bent at toe-off (Murphy et al. 2003, PMC3963247). The engine stood
upright on straight legs for a quarter of a second first. Two causes:

1. **The first step was timed as a sideways one.** At rest there is no
   direction of travel, so the rescue-step time fell back to the slow sideways
   figure (.27 s) rather than straight back (.16 s). A body barely moving now
   takes the direction it means to go, unless it is set against a push.
2. **The lean it had was not spent.** Push past where the feet reach is paid by
   the trunk coming upright, but only runners had that reserve. A body leaning
   the way it drives on now has it in proportion to that lean. An upright one
   has none, and one slowing down has none: it has no later steps to pay the
   rotation back in. (Without that limit a walker stopped in .21 m.)

| Connected body | Before | After |
|---|---:|---:|
| B1, 5 m gate (.98-1.06 s) | 1.169 | 1.131, still open |
| B2, 10 m gate (1.67-1.78 s) | 1.785 | 1.756, passes |
| B2, 20 m gate (2.93-3.06 s) | 2.982 | 2.954, passes |
| B1 body, 5 m from the command (s) | 1.715 | 1.583 |
| All rated 50, 5 m from the command (s) | 2.025 | 1.764 |
| Matrix gait spread at 5 m, median / max (s) | .014 / .162 | .017 / .074 |
| at 20 m | .047 / .191 | .050 / .123 |
| at 40 m | .059 / .209 | .064 / .208 |

No falls in 1,980 setups; braking and turning are unchanged; no measurable
extra cost. The rated force law with no body at all gives B1 1.114 s at the
5 m gate, so most of the rest of B1 lies in the rating mapping, not the gait.

Tried and left out: a quicker swing clock while speeding up (6 ms at 5 m, but
the 5 m spread went back to .159 s and three more tests failed); the same for the
landing clock (slowed the cut of a player rated 90); pushing off the trailing
leg without a cap (slower); a runner's force law from standstill (launched the
body .28 m up). Flights between steps 2 and 5 are still .12-.18 s.

Three checks that passed now miss. Each is a consequence of the quicker start:

- *Released player* covers .792 of a free one's distance against .8. Both are
  quicker; the released one is also bumped by its holder.
- *Guarding arm*: the defender arrives at 2.12 rather than 2.03 m/s and knocks
  the shielder over. Over 14 closing speeds of .6-3 m/s shielders fell at two
  before and three now, at isolated speeds both times.
- *Lean into a turn*: the runner enters it at 21.3 rather than 18.7 km/h, so the
  head is .10 m inside the hips about .12 s after the fixed window starts.

*An overpowered shielder gives ground on its feet*, which failed, now passes.

## Bringing the next braking foot down

A braking runner lost most of its time in the air between contacts: steps came
every .28 s against .25 s while running. The limit on how fast a leg saves the
body from a knock also applied to any body in a hurry, and braking counts as one.
It read the ordinary distance still to swing as extra distance and held the legs
to the running rhythm (1.9 strides/s when the swing clock allowed 2.4). It now
applies only to a body that has been knocked, tripped or leant on.

| Connected body | Before | After |
|---|---:|---:|
| B3 body, mean of 24 stride phases (m/s2; 4.63-5.57) | 4.586 | 4.706 |
| phases inside the range | 14 | 10 |
| B3 sandbox, mean of 10 stop lines (m/s2) | 4.394 | 4.566, still short |
| its stopping distance (m; 3.6-6.2) | 8.47 | 8.05, still long |
| Strength 75 body, mean of 24 phases (m/s2) | 5.293 | 5.764 |
| 90 degree cut, B1 body (s) | 1.108 | 1.087 |
| Matrix gait spread at 40 m, max (s) | .208 | .199 |
| Matrix braking spread, median / max (m) | .145 / .410 | .125 / .428 |

No falls in 1,980 setups, or in the same with one uniform style; no measurable
extra cost. In the drawings the leg reaches ahead and the trunk is back about one
step sooner. More phases gain above the range's floor than below it, so the mean
passes while fewer single phases do.

Tried and left out: stopping the braking leg's force from starting below zero
(three versions: 4.65 m/s2 alone in the native run, nothing in the sandbox, and
nothing on top of this change).

Still open: the flight already under way when the order comes and the stance
after it cost up to .24 s.

- *A walker told to stop* now travels .280 m from 5.4 km/h; the test wants more
  than .30 and had .301. It stops 2 cm sooner. The limit is not changed.
- *Who is behind it* averages four starting places and now misses by 6 cm. Over 20
  places a player who looked moves .502 m and one who did not .541 (.504 and .510
  before), so the behaviour holds and the sample is too small.
- *A sliding runner recovers* no longer slides from 25.4 km/h. The test now also
  runs from 27.5 km/h, where it slides .30 m and recovers. Its limit is the same.

## The 505 attacks its line

The 505 preset sent the runner to a stopping target on the turn line, so it crept
up to the line and stood there before it turned (4.08 s). It now sprints at a
target beyond the line and is told to turn at x = 28.25 m. The line is where its
furthest foot comes down, 15.20 m from the start gate (14.5-15.5 is checked), and
the timing gate is 5 m before that. It enters at about 25 km/h.

The order point is fixed, so each run is one stride phase, and neighbouring order
points change the result:

| Order at x (m) | Approach (m) | 505 (s; 2.16-2.48) | Plant contact (ms; 370-560) | Deficit (s; .35-.58) |
|---|---:|---:|---:|---:|
| 27.75 | 14.35, too short | 2.729 | 271 | .872 |
| 28.00 | 14.91 | 2.746 | 271 | .889 |
| 28.10 | 15.00 | 2.733 | 271 | .876 |
| 28.25 (the preset) | 15.19 | 2.736 | 271 | .879 |
| 28.40 | 15.31 | 2.788 | 267 | .931 |
| 28.50 | 15.64, too long | 2.821 | 242 | .964 |

(Measured with everything below in place. The valid order points gave 2.90-3.13 s at
first and 2.94-3.00 s before the last fix here.) The protocol is now valid and the
result is still slow, by about .25-.3 s.

**The next foot no longer lands in its way.** The outside foot sent the body back at 1.3
km/h, and the next one landed .29 m in front of it, stopped it dead and held it for a
quarter of a second. It was *aimed* right, behind the body. But every foot is kept on its
own side of the body, and side-on halfway round, the left foot's own side is where the
player is going. Its boot already pointed the way the hips would face; now its side may be
theirs too, if that keeps it nearer where it is wanted.

| Turning round, about 250 runs each | Before | Now |
|---|---:|---:|
| 180 degrees from 25 km/h, to 5 m back (s) | 3.464 | 3.331 |
| 180 degrees from 14 km/h | 2.933 | 2.822 |
| 165 degrees from 25 / 14 km/h | 3.558 / 2.954 | 3.534 / 2.938 |
| 150 degrees | 3.497 / 2.988 | 3.507 / 3.000 |
| 135 degrees | 3.262 / 2.856 | 3.274 / 2.894 |
| Falls in all 7,920 | 18 | 18 |

The full stall came at some step phases only (1 of 30 turns tried; the preset was one),
which is why the preset gains more than the average. Scene: `lone_about`. Sprints and the
90 degree cut do not change. In 4 more of the 13,860 retreats a player falls.

A leg that would be out of reach by the next tick now leaves the turf in time also when it
is the way forward that takes it there, not only sideways: with the new footing, boots were
dragged 7-10 mm in their last tick in 18 of 48 turns, now 11 (10 before).

Tried for this foot and left out: that side always (55 falls in the 180 degree turns
instead of 3), the nearer of the two outright (.02 s quicker, but the swinging foot jumps
30 cm in a tick when the choice changes), and an even blend (half the gain). Players
pressed by another body are left out: their feet are set for that, and the stronger player
fell in 3 of 150 pushing contests instead of 0.

What is left is mostly the last step in and the slow start back: the outside foot is down
270 ms where players take 370-560.

Tried earlier and left out:

- *Holding the outside foot down until the other can push*: no gain at walking
  speed, and at running speed 76 falls in the matrix.
- *Turning the hips sooner for a reversal* (looking 1.5 steps ahead): 180 degree
  turns 3.180 to 3.100 s, but the 90 degree cut slows from 1.087 to 1.179 s. Two
  and three steps ahead are worse and make runners fall. Limited to targets
  behind the runner it leaves cuts alone, but more bodies fall at 135-165 degrees.

## Lifting the heel for the step being made

In the first strides the swinging foot skimmed the turf. Its height followed the
stride length of the speed the runner already had, not of the longer step it was
making. While speeding up it now rises for that step, as far as the swing gives it
that step's time to rise.

| Sprint start, B1 body, swing starting at | Knee bend before | After | Foot height before (m) | After |
|---|---:|---:|---:|---:|
| .17 s | 2 | 11 | .02 | .04 |
| .37 s | 29 | 29 | .10 | .10 |
| .57 s | 36 | 41 | .15 | .19 |
| .73 s | 42 | 45 | .18 | .20 |
| 1.05 s | 54 | 59 | .24 | .26 |
| 1.31 s | 60 | 64 | .26 | .29 |

Knee bend is in degrees, from segment centres. It is a modest gain: the first three
swings are still lower than in the reference pictures. Without the time limit they
bent 31-48 degrees, but the foot was flung up at 8.7 m/s (4.2 now and before) and
an arm jumped with it, so that version was left out.

No falls in 1,980 setups or in the uniform-style set; sprint, braking and turning
times and gait spread are unchanged within a few ms; no measurable extra cost.

One more check misses: *wet players*, in its last line, where a dry and a wet pair
pushing head-on should end within 5 cm. It uses one starting gap (.60 m), which now
gives 7 cm and gave 3. Over 41 gaps the mean difference is .3 cm (.8 before) and 11
gaps are over 5 cm (9 before), so the push is the same and one gap is too few. The
limit and the test are not changed.

## Falling over in a turn

The matrix only cuts by 90 degrees, so it never showed this: running back at an
angle, players fell over on dry turf 1-2 s after the order. All 1,980 matrix bodies
now also turn 180, 165, 150 and 135 degrees from 14 and 25 km/h, each at half of
those eight (7,920 turns). 458 fell; on `Mainn` before this branch it was 459.

Two causes, both around 6-8 km/h, between walking and running:

- The rule that lifts a foot left behind counted a body barely running as a runner
  and took its only foot off the turf while it was not rising. It dropped, landed
  low, lost that foot too, and sank until it counted as fallen. A lone foot now stays
  down unless the body is rising into a flight, as a walker's already did.
- Pushed hard aside, the foot landed as far out as the whole push needs, so the leg
  ran out after about .1 s with the other still .1 s away. The body moves a T^2/6
  away from its foot on average during that step; the foot now lands that much
  nearer. This fades out below 1 m/s and as running takes over. (Since replaced by the
  leg's own reach: [Backing off and jockeying](#backing-off-and-jockeying).)

A third fault: a runner reversing straight back began to turn its hips early or not
at all depending on which side of zero its sideways drift was (.007 km/h was enough).

| | Before | After |
|---|---:|---:|
| Falls in the 7,920 turns | 458 | 55 |
| of these, in the first .1 s, from the sweep's own starting pose | 12 | 12 |
| Fresh sample, turning round, acceleration 90 | 46 of 192 | 0 of 192 |
| Same, acceleration 65 | 0 of 192 | 0 of 192 |
| Backing off at an angle, still facing forward | 144 of 384 | 104 of 384, open |

Sprint, braking and 90 degree cut times are the same to the millisecond, the matrix
has no falls, and there is no measurable cost.

Tried and left out: applying the first rule to the rhythm's own lift as well (28 new
falls at 180 degrees and one body braked in 7.2 instead of 5.1 m); letting the lone
foot go once over-stretched, or for a player knocked or hurried (147-249 falls);
the second without its .27 s limit (first 5 m 1.58 to 1.74 s).

An option, not taken: letting the lone foot go only when the body rises fast enough
to fly until the other foot lands brings the 55 falls to 24, but a stopping player's
planted boot then drags 2.3 mm (limit 1.5) and the first 5 m take 4 ms longer.

Backing off at an angle is dealt with in the next section, and the limbs that jumped
in falls after it in [Limbs that jump in a fall](#limbs-that-jump-in-a-fall).

## Backing off and jockeying

Backing off at an angle while facing play is everyday defending, and it threw players
over. Every matrix body now also backs off at 90-180 degrees from 0, 7, 14 and 25 km/h
(13,860 runs, 2.5 s each).

| | Before | Now |
|---|---:|---:|
| Falls in those 13,860 | 519 | 39 |
| Fresh sample of 96 bodies, four retreats, acceleration 90 | 104 of 384 | 1 of 384 |
| Ground made in 2.5 s: 135 degrees from 14 km/h (m) | 1.19 | 1.84 |
| Same, 150 degrees from 14 km/h | .17 | .81 |
| Same, sideways (90 degrees) from 7 km/h | 3.95 | 3.58 |
| Same, straight back from standing | 6.24 | 6.24 |
| Falls in the 7,920 turns above | 55 | 18 (12 from the starting pose) |

Four causes, each found by following a fall tick by tick:

- A foot was set out for its push as if the hips were at standing height, though they
  were 20-30 cm lower by then: too wide. It now uses the height they are at.
- A trailing foot landed so far out along the push that, as the body drifted off it,
  the leg ran out before the other could be down. It now lands as much nearer as its
  leg needs to last until then (`lasting`). Runners, who fly on, and players braced
  against a body are left alone.
- A leg pushed off although the body barely rose, so it only dropped. It now leaves
  when the body rises at least half as fast as would carry it to the next step.
  (Asking for all of it is the option above: slower starts.)
- Any chosen lean or crouch made a player stop to put a foot right in mid-stride. Only
  a stance that says where the feet go does now.

The second of these first let a sidestepping foot come down on the other one: legs
8.8 cm through each other for 46 ticks in a shuffle, which `Mainn` never does. The rule
that keeps each foot on its own side now has the last word, and one that comes down level
with the foot it stands on leaves its shin room (now .1 cm for 3 ticks). That costs the
.4 m sideways above. Keeping the full stance between the feet everywhere cost far more:
316 falls and a 90 degree cut in 1.233 instead of 1.087 s.

Most of the falls that are left follow a boot sliding more than 10 cm: the hardest
accelerators ask the turf for .86 g and it does not hold. That happens in about 3 in 10 of
the flat-out retreats at 135-165 degrees from 25 km/h, mostly without a fall. Whether a
player should ask for that little less is open.

### What it looks like

First comparison withdrawn: it used American football cornerbacks, who stay bent over
their feet. That is another movement. References now: photographs of association
football defenders jockeying and retreating supplied by the project owner, Tomori
against Grealish (England training, 2023), and a backward-running sequence. They
show no single posture: upright retreat, side-on retreat ready to turn and run, and a
low reactive stance. What they share is a trunk that is upright or a little forward
over bent knees, with the hips sitting back.

The engine had the whole push in the trunk: straight legs and a body tipped up to 20
degrees backwards like a plank. The push is the same; a player backing off now folds at
the hips (trunk about 10 degrees forward) over knees bent about 45, both read off
pictures and so estimates. It comes with the backward movement and its push, goes when
they do, and gives way to any posture a player chooses.
Scenes: `lone_backoff`, `lone_jockey`, `lone_jockey_front`, `lone_jockey_switch`.

### What research says about jockeying

| Finding | Source | Engine |
|---|---|---|
| Upright backward running, backward shuffling and the crouched backpedal are different movements | Backward running thesis, AUT 2019, chapter 7 | one posture, deeper only if a player chooses |
| Top backward speed about 70% of forward, 26-30% slower at matched effort | same thesis; 10.3390/sports6030077 | 55-67% by agility |
| Steps shorter and quicker than forwards at one speed (12% each) | same thesis | shorter reach, so quicker |
| Longer flight and stiffer bounce than forwards, 3-17 km/h | 10.1242/jeb.057562 | not compared |
| Above about 12 km/h backwards, speed comes from step rate, not length | 10.1002/ejsc.70255 (women's rugby sevens) | not compared |
| Defenders spend 10% of purposeful movement going straight back, 11.5% sideways, 10.5% shuffling; others 5-6% back | Bloomfield et al. 2007, PMC3778701 | not compared |
| Distance closes and relative speed rises just as a 1v1 breaks | 10.2174/1875399x010030100016 (under-13s) | for Phase 4 |

The thesis and 10.1242/jeb.057562 disagree on flight time; the second measured it on a
force platform over the whole speed range. Coaching sources (not peer reviewed) agree
on side-on, knees bent, on the balls of the feet, short quick steps, feet never crossing
or closing, about an arm's length off, and sprint to close then short steps for the
last 2-5 m.

Left for later: *when* to jockey, which side to show and how far off to stand are
decisions (Phase 4, dribbling and jockeying). The body can be told to retreat side-on
and to switch sides, but nothing in the match orders it yet. At 45 degrees side-on the
feet still pass each other as in walking back, where a shuffling defender keeps them
apart. Backward top speed for low agility is under the measured 70%.

Tried and left out: aiming the foot for the whole push with a flat boot or a fixed wait
(135 degrees from 14 km/h took 4.4 s instead of 2.9), only its sideways part, no
allowance for the push's own movement (128 falls), hurrying the swinging leg when the
standing one is about to run out (no effect), and moving the feet forward under the
folded trunk (750 falls).

## Limbs that jump in a fall

48 falls from a collision, each from another starting place; every tick in which a part
of a falling body moves faster than 20 m/s, sorted by what moved it:

| | `Mainn` | Before this fix | Now |
|---|---:|---:|---:|
| Such ticks | 53 | 88 | 38 |
| Fastest (m/s) | 98 | 108 | 93 |
| Starting places with one | 22 | 33 | 19 |
| Whole bodies shoved more than 4 cm in a tick | 11 | 15 | 5 |

Two faults, both older than this branch, in an arm pushed aside by another body:

- The push was kept as asked for, not as far as the elbow let it go. It added up until
  the hand was sent to 2-6 cm from its own shoulder, where a folded elbow stops at 17,
  and there the smallest change swings the arm right round. Only what the joints
  allowed is kept now.
- One hair past its shoulder's range, a pushed arm fell back to under half the push: 15
  cm in a tick, into the other player, and both bodies were thrown 8 cm apart. It now
  turns back to the edge of its range, as an arm that reaches does.

The same for pushed legs made it worse (107 ticks) and was left out. What is left is
mostly a foot pushed aside by up to 10 cm in a tick, and one place, up behind the
shoulder, where an arm still changes sides.

## Failing tests, against `Mainn`

Ten tests fail in the suites these changes touch. `Mainn` fails three of them too (the
shove from a leg set back, the shuffle's 20 m/s foot, the carry from standing), and one
that passes here (a shielder giving ground). Each of the others was repeated from many
starting places on both:

| Test | Misses by | Repeated |
|---|---|---|
| Fall is continuous | a limb at 32.5 m/s, limit 20 | fewer such ticks than on `Mainn`, above; lowest heads .17-.42 against .17-.34 m (limit .4) over 24 falls |
| Forearm bar on a man closing in | held 44%, wants 90% | 3 of 16 shielders are knocked over on both; held 82% against 84% |
| Held player let go | 1.875 m, wants 1.883 | goes further than before (1.87 against 1.51 m); the free runner it is compared with goes 31% further |
| Seen behind | 20.438, wants 20.384 | `Mainn` fails it too in its own CI run of 2026-12-28; no effect of seeing on either (.500/.492 against .512/.512 m over 24) |
| Wet players pushing | 7.8 cm, limit 5 | no trend with wet; `Mainn` differs by 17 cm at another gap |
| Walker told to stop | .28 s, wants .3 or more | stops up to 16% sooner from eight of ten moments, as soon from one and 4 ms later from one |
| Lean into a turn | 8.9 cm, wants 10 | least at the first instant looked at (8.9 against 11.8); the mean over the turn is within 1.3 cm, over four turns |

None of the limits is changed. The two that compare players seen and wet do not measure
what they say with so few starting places, on `Mainn` either.

## Where the gait spread comes from

Of the 15 gaits ten have the same sprint times to the millisecond. The spread is step
length alone: against its group's median over 40 m a quick stepper gains 22 ms on
average, stiff hips lose 19, powerful 28 and a long strider 41 (.7%). 36 of 132
matched groups differ by more than .1 s. The worst (.197 s) are all 1.65 m players
rated pace 90, acceleration 90 and strength 40: a longer step needs a harder push in
the same contact, and that is what weak legs lack. It grows with every step from 10 m
on, while top speeds stay within .2 km/h. That is strength at work, not a fault in a
gait, so nothing was equalised.

## Where Phase 1A stands

Sandbox benchmarks, one run each, `Mainn` before this branch against now:

| Benchmark | Before | Now | Wanted |
|---|---:|---:|---:|
| 5 m gate, professional (s) | 1.196 | 1.161 | .98-1.06, missed |
| 5 m gate, recreational (s) | 1.370 | 1.268 | 1.01-1.18, missed |
| 10 m gate (s) | 1.807 | 1.785 | 1.67-1.78, missed by 5 ms |
| 20 m gate (s) | 3.008 | 2.985 | 2.93-3.06 |
| 20 m from first movement (s) | 3.674 | 3.527 | 3.30-3.52, missed by 7 ms |
| Stopping distance (m) | 8.58 | 7.70 | 3.6-6.2, missed |
| Braking (m/s2) | 4.50 | 4.47 | 4.63-5.57, missed |
| 45 degree cut, lowest speed (km/h) | 22.23 | 22.74 | 13.5-22.5, now missed |
| 90 degree cut, lowest speed (km/h) | 16.23 | 16.72 | 8.5-16.5, now missed |
| 505 (s) | 4.176, wrong protocol | 2.736 | 2.16-2.48, missed |

The two cuts are not weaker. Over eight cut points the runner arrives .2 km/h faster
(23.7 against 23.5) and its lowest speed is .2 km/h higher.

The match tests, full and bounded, pass before and after in the same 14 s.
