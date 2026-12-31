# Falls Regressions And Final Status

Historical evidence migrated from [PHASE_1A_LOCOMOTION.md](../../PHASE_1A_LOCOMOTION.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PHASE_1A_LOCOMOTION.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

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
