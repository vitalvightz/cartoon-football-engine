# A1 Ball ground kinematics — 2026-12-20

## Scope and source handling
This is an isolated **routine ground-pass** numerical benchmark against the current `ball.py`, not a full-match, representative pass-rate or measured match-speed distribution. Uses the same `Surface(sliding=True)` as the reception drills (rolling resistance 0.8 m/s², sliding coefficient 0.2, tick 1/240 s). Initial spin is zero for passes; pure rolling tests start with spin matched to ball velocity. The recorded test outcomes are in `GROUND_PASS_KINEMATICS_2026-12-20.jsonl` and the executable regression benchmark is `benchmark_ground_kinematics.py`.

**Primary sources independently checked for this audit:** [Forcher et al. (2021), *Entropy*, Table 2](https://www.mdpi.com/1099-4300/23/12/1607) reports mean pass velocities 11.67 ± 5.28 m/s (4,992 passes in successful attacks) and 11.87 ± 6.50 m/s (6,362 in unsuccessful attacks) for the last four passes in attacking sequences. [Herold et al. (2022), *Frontiers in Sports and Active Living*, Table 1](https://doi.org/10.3389/fspor.2022.1019990) reports 10.96–12.40 m/s mean pass velocities in four pre/post professional-match groups, a small pilot. Definitions of reported *pass velocity* must be checked before equating those values with the simulated launch or time-average speeds. [Baker (1990), ASTM STP25348S](https://store.astm.org/stp25348s.html) reports almost 90% of decelerations for six natural-turf professional-club pitches within 0.45–1.5 m/s²; these are standardized rolling tests, not observed match-pass flight deceleration. Both published velocity samples have different tactical selections from this routine ground-only synthetic drill; none provides an empirically measured routine *arrival* speed.

**Other contextual numbers supplied by the user, not independently verified in this commit:** 2022 World Cup all-pass mean 20.5 m and CIES/InStat 2021/22 team mean range 15.7–19.0 m. They use different competitions/definitions and must not be averaged. The 13.84 m figure in `PHYSICAL_PASS_TARGETS.md` is the correctly labelled **filtered ground-pass subset** (1,684 Euro 2020 passes, with pass length restricted to <=30 m), not a universal mean. Do not target the 11–12 m/s pass-velocity means by adjusting `ball.py` until the exact velocity measurement convention and representative pass mix are established.

## Baseline measurements

| Target distance | Launch m/s | Mean m/s | Arrival m/s | Travel s |
|---|---:|---:|---:|---:|
| 5 m | 6.90724 | 6.10362 | 5.30000 | 0.81919 |
| 10 m | 8.40238 | 7.00119 | 5.60000 | 1.42833 |
| 15 m | 9.67833 | 7.78916 | 5.90000 | 1.92575 |
| 20 m | 10.65071 | 8.30072 | 6.20000 | 2.40943 |
| 30 m | 12.31931 | 9.22774 | 6.80000 | 3.25107 |
| 40 m | 13.82942 | 10.14838 | 7.40000 | 3.94152 |

Rolling at 5 m/s: deceleration 0.8 m/s²; stop distance 15.625 m. Rolling at 11 m/s: deceleration 0.8 m/s²; stop distance 75.625 m. Initially non-spinning sliding-to-rolling at 5 / 11 m/s: stop distance 9.70247 / 46.95996 m. Mixed regimes produce a different **effective** deceleration from pure rolling.

## Decisions and limits

- **No physics coefficient change.** The current rolling value is within the supplied published range; do not force observed mean routine launch/average speed to equal a selected elite-attack study's mean across a completely different pass mix.
- Ground distance-to-launch inverse agrees with its chosen arrival target within 0.02 m/s at all six distances; launch >= mean >= arrival. Tests also reject speed gain or backwards movement.
- The arrival target `5 + .06 * distance` is an **engineering assumption**, not empirically measured match arrival speeds. These tests check internal consistency, not prove the target is realistic.
- Empirical match-level flight-speed distributions, differing pass types, pitch conditions, movement, pass selection, the sliding phase and true rebound control still require validation. Leave existing legacy match behavior and the A1 bounded mode unchanged.
- Initial numbers were reproduced with a standalone copy of the exact ground-motion and launch-inverse functions; GitHub Actions runs the committed benchmark against the actual repository and is the authority for reproducibility. Check run status before claiming remote CI passed.

### Reproduce

```sh
python benchmark_ground_kinematics.py > ground-results.jsonl
diff -u GROUND_PASS_KINEMATICS_2026-12-20.jsonl ground-results.jsonl
```

The comparison tolerates tiny floating-point variation through rounded output (5 decimal places). CI executes these checks and compares the file to the recorded baseline.
