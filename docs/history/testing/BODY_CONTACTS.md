# Body contacts, balance and shielding

Historical and case-specific evidence migrated from the testing standard. Dates, pre-registered criteria, results, uncertainties and rejected variants are retained; they are not current status unless the [roadmap](../../MASTER_ROADMAP.md) says so. For numbered scientific sources and rated anchors see [attribute calibration](../../ATTRIBUTE_CALIBRATION.md#sources); for B1–B8, P1–P6 and current measurements see [benchmarks](../../BENCHMARKS.md); for permanent rules see [testing standard](../../TESTING_STANDARD.md).

### Collisions between players

Written on 29 December 2026, before the runs it judges (only a trial of 4 seeds a cell on the unchanged code had been
seen, and an earlier sweep of head-on runs). Tool: `tools/checks/collisions.py`. No study was found that counts how
often footballers fall when they run into each other, so **no fall rate below is a measured benchmark**: each is an
expectation about football, marked estimate. What is measured is how people regain balance, and how much body and
strength decide a collision in rugby.

**Evidence** (abstracts only, except [16]; numbers as the abstracts give them)

| What | Found | Who | Used for |
|---|---|---|---|
| Spread of recoverable lean | 32.2 ± 3.0°, so 9% between young men; older men 23.5° (.73 of the young) | untrained, laboratory [16] | how wide the balance scale may be |
| Strength and recovering | leg strength explains 8–19% of the furthest lean recovered; step length, hip push and an upright trunk together 69% | 117 older adults [52] | balance counts for more than strength |
| | joint strength did not predict it well | young and older, single step [53] | same |
| | ageing's loss of strength matters after a backward loss of balance only for very short or long steps | simulation [54] | same |
| Training | runners recover in one step more often than the inactive, with no stronger legs | 19 young, 30 older [55] | training moves balance, not only strength |
| | varsity ice hockey players let their centre of mass go 27% less far (1.03 against 1.41) than untrained men | 10 and 10, minor journal [56] | athletes above 1, by how much is not measured |
| Weight and strength, feet in place | 1° more lean takes 8.6% less weight or 15.3% more strength | 9 obese men, model [57] | both count, modestly |
| Bracing beforehand | ankles already pressing raise the lean recovered by 11 ± 14% | 23 young adults [58] | being ready helps, and little |
| Leaning and moving into it | a centre of mass further forward or faster is more stable against going over backwards | 47 young adults slipped while walking [59]; model and 927 slips of 99 [60] | a runner leaning into a knock is harder to knock back |
| Who wins a rugby collision | body and strength explain 21% (forwards) and 23% (backs) of it | 51 international women [61] | ratings should decide a part, not all |
| | mass, speed and momentum alone do not predict it well | 60 tackles [62] | no guaranteed winner |

**The balance scale** follows from this. 30 (untrained young adults) stays 1. At 1 it is .73, the older men's share:
young men's own spread puts their weakest 3% at .82. At 99 it is 1.35, an **estimate**: nearly four of the young men's
spreads, as far above them as the best jumpers and pushers are on their scales. A wider scale (.55 to 1.65 was tried
as a probe) has no support.

K11 and K12 were added after the run on the unchanged code and before any candidate's results had been read. There the
ratings explained .00 and the body .20.

**Expected** (24 stride phases a cell; ratings are strength/balance; speeds at impact, each player)

| id | Kind | What | Expected | Accept |
|---|---|---|---|---|
| K1 | software | equal players: neither side favoured | falls of a and b alike | within 10 points over all head-on cells |
| K2 | software | a better rating never harms its owner | 99/99 falls no more than 78/78 against the same player | not over 5 points more, over all ways and speeds |
| K3 | software | ratings are not passed on: the other player's falls hardly change | 78/78 against 99/99 as against 78/78 | within 15 points |
| K4 | estimate | the better player comes off better | 99/99 against 32/17: the weaker falls more in head-on, 45° and crossing runs | at least 20 points more over all speeds |
| K5 | estimate | nothing is guaranteed | the same pair | the better still falls sometimes; the weaker still stays up sometimes |
| K6 | estimate | faster is worse | falls rise from 7 to 22 km/h starts | each step at most 10 points back |
| K7 | estimate | two good players bumping at a jog (up to about 13 km/h) stay up; at a sprint most meetings floor someone | 78/78 head-on | up to 10% falls at the slowest; someone down in at least half at the fastest |
| K8 | [61] | who comes off better, in a league's spread of players | body and strength and balance explain a part | .05–.35 of the variance |
| K9 | estimate | heavier and equal in the rest: falls less | 90 against 64 kg | the lighter at least 10 points more |
| K10 | universal | leaning helps only against a push it leans into | the limit for a push from behind or the side is the same | exact |
| K11 | requirement | ability leads, body shapes it (the owner's rule, 29 December 2026: attributes are the primary driver; height, weight and proportions must not consistently overpower them) | in the league's spread, strength and balance together against weight and height together | the ratings' share of the variance at least the body's |
| K12 | requirement | the same, one thing changed at a time | against the same 78/78, 76 kg, 1.80 m player: how many points of falls 99/99 instead of 32/17 saves, against what 90 kg instead of 64, and 1.93 m instead of 1.68, save | the ratings save more than either |

**Results** (29 December 2026; 24 seeds a cell from 1000, not looked at while choosing; before → after)

What changed: the wider balance scale, and a runner with both feet in the air is credited for leaning into a push, as a
standing one already was. Each was run alone and then together. Points of own falls saved by 99/99 instead of 32/17, by
90 kg instead of 64 and by 1.93 m instead of 1.68: before 17, 19, 8; scale only 26, 19, 7; lean only 21, 24, 11; both 30,
21, 16 (seeds from 0).

| id | Result | |
|---|---|---|
| K1 | a and b within 5 points | met |
| K2 | 99/99 falls 3 points less than 78/78 | met |
| K3 | the other's falls change by 1 point | met |
| K4 | 17 → 20 points | just met |
| K5 | both ways, except that at a sprint both always fall | met |
| K6, K7 | 78/78 head-on by start speed 7, 10, 13, 17, 22 km/h: 4, 29, 67, 92, 96% → 4, 29, 25, 67, 100% | met |
| K8 | .23 → .26 | met |
| K9 | 12 → 15 points | met |
| K10 | exact (`test_contacts`) | met |
| K11 | ratings .19 → .20, body .22 → .25 | **not met** |
| K12 | ratings save 24 → 33, weight 12 → 19, height 3 → 10 | met |

- **K8 and K11 were run again** after review: splitting a run into parts drew other pairs for the same seed. The first draw gave
  ratings .18 → .23, body .25 → .30: the same verdict.
- **K11's population was changed before the final run.** The first was a guess (ratings 70 ± 10, 76 ± 7 kg, 1.81 ± .07 m).
  It is now the game's own 404 players: strength 70 ± 18, balance 73 ± 14, 48–140 kg, 1.55–2.15 m. In them strength goes
  with weight (.75), so the two shares overlap, and the weights reach far beyond real squads. With one thing changed at a
  time (K12) ratings lead. Not tuned further: the scale is as wide as the evidence allows.
- **Between good players ratings decide little.** Against the same 78/78, 360 meetings each: 78/78 falls 33%, 99/99 30%,
  strength alone 99 35%, balance alone 99 26%, 32/17 71% (its opponent 45%). Strength alone does nothing that can be told
  from chance here; [52] gives it 8–19% of recovery.
- **The same player opposite a better one can go down more**, about half a second later: nearly always by tripping over
  the one already lying there. His own rating is untouched.
- **One run proves nothing.** The scene `headon_both6` is dead in line, both in mirrored strides: 3 of 10 stride positions
  floor someone there, 8 to 10 of 10 from nearly any other distance. The first tables also mixed in running style, which
  the game picks by build and ratings, and the starting stride, which goes by the player's name; both are held fixed now.
- **Tried and left out:** counting a push only once it has turned the runner back. Head-on sprints then floored nobody
  (K6, K7).

**Contests** (`-only contests`, 16 seeds a cell; an observation, no expectation had been written). Side by side at 6 to
24 km/h hardly anyone falls; run into from behind, 32/17 falls 33% and 78/78 7%. A shielder side-on, low and with an arm
out, met by a defender starting at 6, 12, 18 and 24 km/h (about 9, 14, 19 and 25 as they meet): 78/78 falls 0, 94, 100,
94% (before 6, 94, 100, 94%), 32/17 44% at the slowest. So good players hold up at a jog, and nearly every shielder goes
down from about 14 km/h, whatever his ratings: whether that is too many is not known. How far he is driven back does not
follow his ratings (226, 206 and 171 cm for 99, 78 and 32/17, who falls sooner). This goes with the open failure
`test_the_stronger_player_wins_a_sustained_push`.

**Overlap in contests** is above the guideline, before and after alike: arms 5–7 cm in for up to 2 s, trunks 4–7 cm for .2 to
.55 s. Arms are dealt with [below](#arms-sinking-into-bodies). It follows from `LIMB_STIFFNESS` (2,000 N/m: 100 N presses 5 cm) and `FLESH` (each chest gives 3.5 cm). Not changed
here: every contact in the engine rests on them.

### Strength in shielding

Limits written on 29 December 2026 before any change to the engine, after measuring it as it was (`33381b3`).
Tool: `tools/checks/shielding.py` (64 starts a cell; only one strength changed at a time).

**The fault.** Strength 50, 78 and 99 are driven back the same: 83, 86, 87 cm at a walk, 95, 91, 92 at 5 km/h. A 78 could
push back with 9 m/s² and a 99 with 11, but from where their feet stand only 3.3 can come. The feet are set for the push
a player is already giving, and that is no more than his feet allow, so his strength never gets in.

**Evidence.** Pushing as hard as they can, people want about 70% of their height from front to back for their feet
([Lee 2018](https://doi.org/10.3233/wor-172671), 23 young adults, abstract). Of 25 rugby forwards those lower and with a wider stance pushed harder
(stance width r .54, pelvis height −.56 to −.59; [Green 2017](https://doi.org/10.1080/24748668.2017.1309094), abstract).
Body and strength explain about a fifth of who wins a rugby collision [61]. No study was found of how far a footballer is
driven back while shielding, so every number below is an **expectation**, not a benchmark.

| # | What | Limit |
|---|---|---|
| S1 | shielder 99 against 78, same opponent, at 2 and 5 km/h | driven back at least 10% less, and by more than two standard errors |
| S2 | shielder 50 against 78, same | at least 5% more, by more than two standard errors |
| S3 | no guaranteed winner | in at least 10% of the same starts the 99 gives more ground than the 78 |
| S4 | even players (78, 78) | driven back no further than before, and no less than 60% of it |
| S5 | falls at 2, 5 and 9 km/h | no cell over 5 points up; the weaker still fall more |
| S6 | face to face, 48 starts | 99 v 20 at least 10 cm (as the test asks), 99 v 75 more than two standard errors; 90 v 65 kg still ahead |
| S7 | falls in running collisions, by rating (`collisions.py`) | within 5 points |
| S8 | tests | none newly fails, no limit changed |
| S9 | time a tick | at most 10% more |
| S10 | the look, drawn from the side and the broadcast camera | a set, wide stance; no foot sliding, jumping or legs beyond their reach |

**State, 29 December 2026: the wrong order is fixed and merged, approved by the user with the limits it leaves (below).**
The causes, as found before the fix:

The limits above were written for a shielder met .15 s after the start, with a foot still in the air. Given time to set himself
(`-set`: the other starts 1.6-2.2 m off) it is worse: **more strength loses ground**. At 5 km/h a 50 gives 46 cm, a 78 67, a 99
72; at 9 km/h 106, 128, 136 (32 starts; again over 48: 46, 67, 71 and 110, 128, 134).

1. **Why it is the wrong way round.** `brace` drives a player back under his trunk when the push is more than his feet can answer.
   He feels a push up to his own strength, so a strong man counts as overpowered sooner, and he goes back with what strength he
   has left, so he goes back faster. With strength taken out of the whole engine, 50, 78 and 99 give the same to the centimetre; let
   into only one of these two places, it brings the wrong order back (13 and 8 cm at 5 km/h). Alone in the arms, legs or answer it does not.
2. **Why 50 to 99 hardly differ.** His feet, on average one of them down, can hold about 3.3 m/s² from where they stand; a 50 has 7,
   a 99 11 to give. Where a foot stands decides, as in B4.

| Tried | Result |
|---|---|
| Feet set further out, for .3, .5 or .7 of what he could give | nothing changes: he has passed over the foot before the other lands |
| No going back at all | the wrong order goes, but 78s fall in 47% instead of 9 (5 km/h): it is needed |
| Going back only as far as his balance is in danger | still the wrong way round, more falls |
| Both places limited by the turf's grip, the same for all (two lines) | the wrong order goes: 63, 63, 63 cm; a 20 now clearly loses ground (125 cm; face to face 99 v 20 gains 79 cm, before 40). **Not taken**: weak players fall less in running collisions (50 to 39%, S7), trunks sink 8.4 cm (limit 7.5) and a thigh 7.2 (limit 7), and a 99 is still no better than a 50 (S1, S2) |

`test_the_stronger_player_wins_a_sustained_push` looks at three distances. Over 24 of them and both ends the 99 already gains
.40 ± .05 m on the 20, against the .1 it asks; at those three he happens not to. The starting strides alone sway an even contest by up to .8 m.

**The fix** (`Player::yielding`, native/movement/player.hpp): a player feels a shove, and steps back under one, with his own
strength up to that of a 50, no more. Below that he is as before. **The 50 is an estimate**, chosen among the versions below: no study
found says from what strength a man stops giving ground sooner for being stronger. Measure it again if stance or footwork changes.

| Set shielder against a 78, 192 starts | Strength 20 | 50 | 78 | 99 |
|---|---|---|---|---|
| ground lost at 2 km/h, cm, before → after | 99 → 102 | 70 → 79 | 86 → 79 | 87 → 75 |
| 5 km/h | 91 → 93 | 52 → 56 | 70 → 54 | 73 → 56 |
| 9 km/h | 117 → 117 | 112 → 114 | 130 → 120 | 134 → 124 |
| falls, 2 km/h, % | 70 → 74 | 24 → 30 | 19 → 22 | 15 → 14 |
| 5 km/h | 67 → 67 | 16 → 17 | 18 → 14 | 16 → 9 |
| 9 km/h | 96 → 93 | 55 → 60 | 50 → 52 | 43 → 43 |

- At 9 km/h a small wrong order is left: a 50 loses 6 ± 1 cm less than a 78 (was 17), a 99 4 ± 1 more (as before). They also fall
  less: going back is how a player stays up, so there the ground buys balance.
- Running collisions: falls in every group of ratings within 3 points (S7); best v weak still 20 points apart (K4). Cost the same (S9).
- **Not met: S1, S2** (a 99 no better than a 50, why is next); S5 by one point in one cell (a 50 at 2 km/h, 24 to 30%, about 1.3
  standard errors); S6 for 99 v 75 (+7 ± 8 cm).
- **The two tests that newly failed at their single starts (S8)** now look at starts spread over one whole stride, on `Mainn` and
  the branch alike (user's yes, 29 December 2026). `test_a_swinging_thigh_does_not_sink_through_a_standing_one`: 40 starts, limit still a mean of 7 cm.
  `test_trunks_bend_rather_than_sink_into_each_other`: straight again in at least 95% of 120 starts (before: its one start), what is left under 1°;
  its 7.5 cm holds for the old start as before, and for the mean of 40.

  | Whole stride | `Mainn` | With the fix |
  |---|---|---|
  | thigh in thigh, 120 starts: mean; deepest | 4.60 ± .15; 8.0 cm | 4.73 ± .16; 8.5 cm |
  | trunk in trunk, 120 starts: mean; deepest | 6.78 ± .07; 10.7 cm | 6.74 ± .07; 9.4 cm |
  | trunks straight at the end, those 120 starts; 480 others | 120; 468 (97.5%) | 117; 475 (99.0%) |
  | most bend left | .37° | .1° |

  Everyone with some bend left is on the ground, and it cannot be seen: no defect. The first 40 starts tried for the trunks
  gave 37, one short; hence the 480 others, and all 120 in the test. Close to the three old thigh starts the fix does sink thighs
  .9 cm deeper (5.5 to 6.4 cm, 75 starts); over the whole stride it does not.
- **S10, how it looks: fine.** Strips of a 50 and a 99 at 5 km/h show the same lean into the contact as before, both on their feet.
  48 starts of each: planted feet slide less than .1 cm (before up to .5), no limb jumps further than before (most in 1/120 s 23 cm, before
  31), feet about 60 cm apart, head no lower. In the sandbox's shielding scene he stays closer, so an arm is over 3 cm in for .31 s
  instead of .22 (± .03); jostling and barging as before. In the side-on scene 5 of 24 starts have a fall, before 2.
- `test_a_player_knows_who_is_behind_it_by_memory_and_touch` (already on the known list) asks for 5 cm less movement by one who had
  looked. Over 48 starts there is no such effect, before (.2 ± 2.1 cm) or after (-3.7 ± 2.2).

| Other versions tried | Why not |
|---|---|
| Everyone feels and steps back as an ordinary (74) man would | best order of all, and face to face 99 v 20 gains 78 cm, but it lends the weak legs they do not have: K4 falls from 21 points to 12 (1200 new runs) |
| His own strength, up to an untrained adult's (30) | right order, but at 2 km/h a set 78 falls in 38% instead of 14 |
| Stepping back no harder than the push exceeds what his feet hold | right order, more falls for the strong at 9 km/h, K4 18 |
| Only one of the two places | half the wrong order stays |

**How strength and balance share the work.** Every mix of 30, 60, 78 and 99 was run, 48 starts each. Balance decides who stays up
(strength 99 met at 9 km/h: falls 62% with balance 30, 29% with 99) and hardly touches the ground lost (within 3 cm). Strength
counts .3 of the balance limit (`BALANCE_SHARE`), and sets how hard a player can answer. The two never meet beyond that: better
balance does not let a player hold a stance in which he could use his strength.

**Why strength above about 50 brings a shielder little.** What he gives back is the least of his strength (7 m/s² for a 50, 11 for a
99) and what his planted feet allow from where they stand (about 3.3). The second is the limit about 80% of the time, so the rest of
the strength is never used. Forwards push harder with a wider stance (r = .54) and lower hips (r = -.56 to -.59)
([Green et al. 2017](https://doi.org/10.1080/24748668.2017.1309094), 25 rugby forwards); the most push comes with the feet about 70% of
stature apart, front to back ([Lee 2018](https://doi.org/10.3233/wor-172671)). (Abstracts read.)

**What it would take** (posture and footwork, left alone by the user's decision, 29 December 2026): (1) a set player keeps both feet
down, or steps one at a time, instead of having on average one down while pushed; (2) how low and wide he can stay for a given time
follows from his strength, and holding it as he is moved from his balance; (3) his feet land where the coming push will need them.
Then S1 and S2 apply as they stand.

### Arms sinking into bodies

Written on 2026-12-29 **before** any change was run (branch `physics/arm-overlap`). Not blind: the depths above had been measured. An arm is to be moved aside by its joint
while flesh gives only what the same force presses in: two springs in a row (Hooke), as the joint's give is now drawn as arm inside chest.

**Evidence.** Fraunhofer IFF for the DGUV, over 100 people struck lightly with a 14 mm or 30 mm body ([report](https://www.dguv.de/medien/ifa/en/fac/kollaborierende_roboter/ifa-skl_final_report.pdf), table 2; an institute's report,
not peer reviewed): toe and then linear part, N/mm: chest muscle 3.5 to 6.1 mm, then 9.0; upper arm (humerus) 7.6 to 3.9 mm, then 23.7. At 120 N that is 17 and 8 mm.
**Estimates:** adding the two (25 mm); that a forearm, wider, sinks less for the same force and a slow lean more, the two roughly cancelling. The joint's stiffness stays the engine's own estimate.

| id | What | Accept |
|---|---|---|
| O1 | One arm on a held chest, by itself: depth at 120 N | 17-33 mm (a third either way) |
| O2 | The same against the exact answer for two springs, 120/240/480/960 Hz: depth and force; energy | within 5%; none added at any rate; peak force at each rate reported |
| O3 | `eng_jostle`, `eng_barge`, `eng_shield`, `shield_side`: time an arm is over 3 cm in | at most half of before, in each |
| O4 | The same: deepest an arm goes; trunks and legs | no deeper than before by over .5 cm; time over 3 cm no longer by over .1 s |
| O5 | Fastest any arm part goes in these and `tools/checks/solid.py` | no faster than before by over 10% |
| O6 | `tools/checks/collisions.py`, falls for each pair of ratings | within 5 points of before; K1-K10 as before |
| O7 | Tests that touch contacts, tackles and arms | none newly fails |
| O8 | Time per tick (`tools/checks/cost.py`) | under 3% slower |
| O9 | The scenes of O3: time the bodies touch at all. **Added after the first run, and stricter:** that run met O3 mostly by shoving the players apart (jostling touched for .90 s, before 2.19) | at least 80% of before, in each |

**Result: every limit met but two, and one test fails; the user accepted all three as known limitations and the merge (29 December 2026).** The shoulder's own stiffness is now used: 175 N m/rad tensed ([Yahya 2022](https://doi.org/10.1109/TBME.2021.3138398)) at an estimated .5 m, so 700 N/m
at the hand, and more nearer the shoulder, as the square of the lever. That players on their feet hold their arms tensed is an estimate; at rest it is 45. Flesh (`ARM_FLESH`) is what pushes. Jumping and falling
players are left as they were. A hand stopped at the skin of the body it goes for has landed (it used to count only once it had sunk in).
O3-O5 and O9 are judged on the mean of 24 starts a few cm apart (`tools/checks/overlap.py`), not one; this was decided **after** seeing single runs, then eight. "Before" is the same 24 starts.

| id | Before | Now | Verdict |
|---|---|---|---|
| O1 | - | 24 mm | passes |
| O2 | - | exact, no energy left over, at all four rates; peaks at 120/240/480/960 Hz, damped, closing at 7.2 km/h: at the hand 380, 377, 376, 375 N, halfway up the arm 546, 542, 538, 537 N | passes |
| O3 | shield .59, jostle 1.86, barge 1.41, side-on shield 1.03 s | .22, .75, .45, .60 s | **side-on shield misses** (58% of before), accepted by the user as a known limitation (29 December); the others pass (37, 40, 32%) |
| O4 | deepest arm 5.6, 6.9, 7.7, 6.5 cm | 4.5, 4.8, 5.0, 5.3 cm; trunks and legs no worse; an arm in its own body no longer either | passes |
| O5 | an arm's fastest 57, 24, 47, 23 km/h; `solid.py` 109.5 m/s | 28, 23, 45, 24 km/h; 97.2 m/s | passes. Jostling first gave 32 km/h: not a push, but a hand's target jumping 20-30 cm in one tick as a forearm went from barring to holding (the old engine did it too). A hand now goes to its new place no faster than an arm moves (`ARM_SPEED`) then as well |
| O6 | falls, first and second player, about 470 runs each on `Mainn` `3c59129`: even 24/23%, best v even 22/21, best v weak 29/43, weak v weak 45/43, strong v even 23/22, steady v even 21/23 | 22/21, 20/22, 27/43, 46/46, 23/22, 20/20 | passes, within 3 points. Barges and shielding within 6 (32 runs each). By body: within 7, but a small best man falls to a big weak one in 64% against 54 (96 runs) |
| O7 | - | one | **fails**, accepted by the user as a known limitation, below |
| O8 | .81 ms a tick (median of 5) | .79 ms | passes |
| O9 | 1.76, 2.25, 1.69, 1.60 s | 1.76, 1.90, 1.36, 1.63 s | barge 80%, on the line (79% before the last merge), accepted by the user as a known limitation; the others pass (84% or more) |

Of the tests that failed on the way, all pass but one:

- `test_leaning_into_a_push_holds_more_ground` passes, limit unchanged. With the user's yes it now averages 24 starts 3 cm apart, a whole stride of the one who pushes, not four starts within 15 cm. Leaning away gives .90 m against .54 leaning into it (before: .91, .52).
  Correction: it was first written here that the closest starts begin with the bodies in each other. They do not; none was left out. There he is met with a foot in the air and is driven back however he leans, before and now.
- `test_a_fall_and_getting_up_are_continuous` passes. The toes' bend was off by a whole turn once a foot tipped past upright (`fit_boot`), which put them up to 2.5 cm into the turf: over 48 falls 7 did it at first, now none.
- `test_an_off_centre_hit_turns_a_player_and_boots_stop_it` **fails and stays open**, limit unchanged at .5 rad/s. With the user's yes it now averages 64 points of the walker's stride, not eight. There `Mainn` itself gives .48 on one side and fails, this branch .38.
  Those averages scatter by .11 to .17. Over 256 runs a side: `Mainn` .69 ± .08 and 1.34 ± .04, now .51 ± .06 and .90 ± .04: **a quarter to a third less turn, really**. Where the bodies meet chest to chest the turn is as before (1.30 against 1.21);
  it is less where the walker's hand or arm gets there first, which now gives and softens the hit.

Also seen: in the three-man sandwich of `solid.py` two fallen men's thighs lie 16.4 cm in each other (10.6 before); its other scenes are as before or better.

Tried and dropped: a loose shoulder (45) for arms not reaching for anybody (players slide past each other more easily, and a jumper's arms block); the shoulder stiffening with load along its published curve (no better, two limits worse);
leaving arm against arm out (more overlap); counting a bar as landed from where it was going (nothing gained once jumpers were left out).
