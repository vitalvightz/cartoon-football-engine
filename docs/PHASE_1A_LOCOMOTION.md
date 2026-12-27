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
