# Acceleration Transitions

Historical evidence migrated from [PHASE_1A_LOCOMOTION.md](../../PHASE_1A_LOCOMOTION.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PHASE_1A_LOCOMOTION.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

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
