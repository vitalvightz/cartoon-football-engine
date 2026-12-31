# Coordination And Force Cap

Historical evidence migrated from [PHASE_1A_LOCOMOTION.md](../../PHASE_1A_LOCOMOTION.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PHASE_1A_LOCOMOTION.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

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
