# Contact Follow Ups

Historical evidence migrated from [PHYSICS_AUTHORITY_AUDIT.md](../../PHYSICS_AUTHORITY_AUDIT.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PHYSICS_AUTHORITY_AUDIT.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

### Feet that slip

- Before: the feet's push was cut to the turf's grip, so a player turned or stopped a little wider and no boot ever moved.
- Now a foot asked for more than the turf under it holds slides away the way it pushes. The body gets only what is left of that push, topples over the foot that went and tips its trunk; the next step, the arms and any fall come from the balance model already there. There is no chance of slipping anywhere: it depends on the spot, the move and the player.
- Grip varies over a pitch in patches a few metres across and tufts the size of a boot (`turf_grip`, fixed for each pitch). Worn, wet or diseased patches grip less (Straw et al. 2020; Veith 2026). The 10% spread is an estimate.
- Studs let go at their hardest hold (Koerber et al. 2026) and leave the friction and shear under the sole (Forrester et al. 2019), here .6 of it (estimate).
- `trusts`: a player keeps in hand what his decisions tell him to, eases off once he has felt the slip (his reaction), and leaves the foot alone until it lands again.
- Flat-out stops, cuts and turns by an average player, 24 of each: at .97 grip one slip (26 cm) and no fall; at .7 (wet) eight slips of 7-39 cm at up to 2.2 m/s and two falls. Slipping feet in walking falls move at least 10 cm at .8 m/s (Cham and Redfern 2002).
- One attribute at a time over five wet slips: good reading and decisions (95 rather than 40) cut the slides from 31 to 20 cm on average and the falls from three to none. Balance and strength change how far he tips, agility when the next foot is there. No attribute rules a slip out.
- He pushes harder than he runs only while a body pushes him, as the comment there always said; it used to go for any loss of balance.
- Left: kicks do not load the standing foot yet, so it cannot slip under a shot. After a clip, four of 14 crouches last over .3 s, the longest .46. A 2 m/s knock takes about 2 s to shake off rather than 1, and a 4 m/s one now fells a player of poor balance (35), who used to save it.

### Bodies pressed into each other

- Before: the contact force (fitted to instrumented tackles) lets two trunks come 10 cm closer at 4 m/s and 20 cm at 6.5 m/s, and the rigid pose showed all of it as one chest inside the other.
- Now flesh takes the first 7 cm between them (a thigh sat on flattens by 36 +- 8 mm, Mischo et al. 2026) and past that each trunk bends back at the waist, the chest at most 10 cm (estimate). The force between them is unchanged: it is worked out from how far the two are pressed together, bent or not.
- Arms give way during a kick or a slide too; before, any foot action froze them in place.
- A leg pushed aside in a pile is no longer snapped back when its player is up. That was the 43 m/s foot.
- Twelve run-ins at 3.5-6.5 m/s and six slides: chest in chest at most 11 cm (20 before); time with anything over 8 cm deep 1.25 s (1.53 before). Over 25 scenes 33 frames above 20 m/s (41 before), the fastest 28 (43 before). Twenty pile starts are no better: 20 frames, the fastest 34 (19 and 34 before).
- Tried and dropped: limbs moved aside faster (9 m/s), and a slider's straight legs giving. Neither lowered the overlaps for sure, and feet jumped at up to 50 m/s.
- Left: limbs. A slider's shin still passes up to 16 cm into the other's thigh for under .2 s, a trapped arm up to 14 cm into a trunk and a shin 13 cm into a body lying down. A limb pressed from both sides, or hit faster than it moves aside, has nowhere to go.


### No body goes through another

Measured with `tools/checks/solid.py` (45 collisions on the connected body, 240 Hz), the same script on both versions. The connected body stays off by default, so matches do not use this: `same.py` finds all matches, shadowed matches and short physical runs exactly as before.

Why bodies crossed (found by tracing the solver, not guessed):

- The force between trunks was fitted to 4 m/s tackles. Above that it could not absorb the energy in the room there was, and nothing else stopped the hips.
- Once two trunks were deep, the averaged direction between them cancelled out or turned round, and pushed them on through.
- A limb gave way to its single worst contact only. What it could not give was dropped, not passed to its body.
- Poses are worked out afresh every tick, so a stride or a fall put limbs back into what had stopped them.
- Nothing looked for parts that had passed through since the last tick, and there was no contact with goalposts or a player's own limbs.

What it does now (`physics/solid.py`): the force stays as it was. After it, every contact of the tick is settled together by projected Gauss-Seidel on positions, as in implicit time stepping (Stewart and Trinkle; Anitescu and Tasora) and position based dynamics (Mueller et al. 2020). Limbs move first, then backs bend, then hips are held, each by its mass. The side a part was on a tick ago decides which way is out. Bodies only lose the speed they close at, both in full, by equal and opposite impulses.

| 45 collisions | Before | Now |
| --- | --- | --- |
| Deepest trunk in trunk | 22.4 cm | 8.2 cm (flesh allows 7) |
| Deepest of any two parts | 22.4 cm | 15.5 cm |
| Time with anything over 8 cm deep | 5.5 s | 1.8 s |
| Bones that passed through one another | 133 | 10, all arms and legs |
| A player's own limbs in itself | 16.1 cm | 14.7 cm |
| In a goalpost | 17.5 cm | 9.9 cm |
| In the turf (studs go in 1.2) | 2.3 cm | 3.8 cm |
| In the ball | .1 cm | 0 cm |
| Most energy the pushes add in a tick | 78 J | 14 J |
| Fastest part | 162 m/s | 90 m/s |
| Highest one-tick force between players | 14 kN | 68 kN |
| Time per tick, same machine and load | 20 ms | 28-44 ms |

- Two who jump into each other at 6 m/s: hips came within 11 cm and crossed, now 19 cm and they rebound. At 8 m/s 0 cm, now 19.
- Head-on runs at 480 Hz: trunks 7.0 cm deep (22.7 before). At 120 Hz 10.0 (23.0).
- No body is moved, turned or lifted further in a tick than the two came together in it. Without that a trapped arm once slid a body 41 cm sideways in one tick.
- A second knock no longer replaces the hurt a fallen player is holding: that snapped a drawn-up leg straight at 64 m/s.
- Sources for how far flesh gives: thigh 36 +- 8 mm (Mischo et al. 2026), hip 15 +- 6 mm (S0021929021000348), chest 67 +- 20 mm at 200-500 J (IRCOBI 2003). Estimates: arms, shins, feet, hands, neck and head; the share of the body that bends with the back; the arm's mass.

Left:

- Limbs. Legs tangled between legs on the ground, and arms caught between two bodies, still go 8-15 cm deep for a few hundredths of a second, and 10 passed through.
- Peak force is not to be trusted. Bone on bone stops in one tick, so the force depends on the tick (8 m/s head-on: 26, 44 and 150 kN at 120, 240 and 480 Hz) and is above the 7-10 kN measured in back impacts. The impulse is what counts.
- An arm that can fold no further is a stiff prop, so a hit through it is one jolt. Leaning into a push saves 3 cm of ground over 12 starts, where it saved 13; under a steady push nothing changed.
- Most of the fast limbs left are strides and falls that jump on their own, before any contact.
- The turf is not part of this solver: poses keep above it as before. The 3.8 cm is one stumbling player's tipped boot, for a few ticks; `fit_boot` was left alone.
- These contacts have no friction of their own; only the older force has.
- Tried and dropped: holding limbs to the same limit as hips. Twice the bones passed through and the jolts doubled.

### Set for a push from the side

Unfinished, connected body only (off by default). A player pushed from its side, or seeing that coming, sets itself lower with its feet apart along the push, no further than its leg reaches. Knees bend up to 57 degrees, as measured in defenders' cuts (PMC4519200); how far apart the feet go is an estimate. From in front or behind it keeps the stance its steps give: with planted feet limiting every push, the set stance held less there.

Measured on one standing player, against `Mainn` (65c885a):

- Steady push from the side: holds 525 N, fell. From behind: holds 375 N, fell. From in front: falls at 450 N, the same.
- Sudden 2.2 m/s knock from the side: 0 of 4 fall, was 4 of 4.

### One collision response

The contact spring (`push_apart`) and the solver (`physics/solid.py`) both slowed bodies that met. The solver now only holds them apart; what slows them is the spring, fitted to instrumented tackles, and the least steady force that stops them in the room flesh and backs have left (the brakes in `resolve`). Dropped: stopping what closing speed was left in one tick, charging a body with what it took to move a hand aside, and counting a swinging arm's speed as the body's.

32 player-runs shoulder to shoulder at 6 m/s, each closing at 1.3 m/s (90 v 65 kg), medians over .5 s:

| | `Mainn` | solver before | now | now, 480 Hz |
|---|---|---|---|---|
| Impulse, N s | 104 | 122 | 115 | 107 |
| Middle 80% of it takes, ms | 154 | 88 | 229 | 125 |
| Peak in one tick, kN (worst) | 2.1 (3.2) | 6.1 (30.1) | 2.4 (7.1) | 2.4 (13.6) |
| Falls | 1 | 12 | 1 | 0 |

Over `tools/checks/solid.py`, `Mainn`, before and now: deepest trunk in trunk 21.5, 14.2, 11.8 cm (now in a heap of three); bones passed through 168, 19, 16. The impulse follows from the momentum; how fast it comes is what knocks a player over.

Legs: `solve_leg` stopped turning the knee aside once the hip could not reach the foot's target, and could drop the leg straight for a tick. It turns it all the way back now: a lone cut's fastest foot goes from 213 to 18 m/s, a collision at 60 degrees from 156 to 47.

Open:

- Falling out of a jump, a leg can still swap from behind to in front in a tick (250 m/s, one scene of 42): `folded_leg` wraps round once the foot is above and behind the hip.
- The worst single tick still depends on the tick rate, the median no longer does. Contact lasts longer than the .1 s measured in tackles.
- A shoulder has an arm's stiffness in `push_apart` and is part of the trunk in the solver. Giving it the trunk's in both raised falls to 4 of 32, so it is left.

### Friction and turning

- Friction (`rub`) came from the spring's press alone. It now comes from all that presses two bodies together, the solver's share too, and never more than stops them sliding.
- An arm that holds somebody off was moved aside as a loose one is, so it kept losing its hold. It has its chest behind it now (`BENDS`), as a shield's arm does.
- A foot stuck on a foot turned the whole body as if the leg were welded on. What comes through a leg now reaches the body at the hip, and is no more than the hip's muscles hold (`HIP_HOLDS`, an estimate).

Of 138 contact, arm, shape and jump tests 5 fail, 9 before. Bumps at 1.3 m/s: 2 falls of 32 (1 before the friction). A square 1.6 m/s hit turns the one hit .13 rad/s on average over 8 strides (`Mainn` .24), one 20 cm to a side .70 and -.92 (.75 and -.63); single strides still vary far more than on `Mainn` (-1.1 to .7 for the square one).

Still failing: a fall's fastest part (24 m/s, limit 20), a slide seen early (also on `Mainn`) and an overpowered shielder's ground.

The sliding and off-centre tests now average over 8 starts, with the limits they had. Each start (m ahead 1.4 s on; peak turn, rad/s):

- Sliding past, frictionless then real, from (x, y): (19.2, -.25) .52 .17; (19.3, -.25) 1.15 .56; (19.2, -.2) -.08 -.28; (19.3, -.2) .63 -.34; (19.2, .2) .50 -.08; (19.3, .2) -.11 -.18; (19.2, .25) 1.12 .81; (19.3, .25) 1.16 -.09. Mean .61 and .07. Real friction holds it back in all 8, but from two starts it is stuck without any.
- Hit 20 cm to one side: .27 -.95 2.85 -1.27 1.93 1.11 .40 1.23, mean .70: two of 8 turn the wrong way. Square: -1.13 .70 -.29 -.16 -.98 -.18 .66 .33, mean -.13. To the other side: -.92 -.89 -.96 -1.10 -.16 -1.76 -.99 -.59, mean -.92.

`HIP_HOLDS` is 3 N m a kg: 394 professional footballers held 3.0 +- .6 inwards and 2.6 +- .4 outwards (Mosler et al. 2017, doi 10.1016/j.jsams.2016.05.010). Forwards and back it is taken as the same (estimate).

### Feet that are passed over

A planted foot was lifted before the body's midline passed it. That rule (`crosses`) is gone: it stays while its leg reaches. Over 16 movements each way (shuffles, diagonals, backpedalling, cuts, starts, stops, runs) nobody fell and ground covered changed by up to .25 m. Two tests miss: a shuffle's foot goes 20.08 m/s (limit 20), and seeing a hit from behind saves 3.6 cm of ground (5 asked).

Feet still land on their own side. With that dropped too, a shuffle covers 24% more ground, but the legs go up to 9 cm into each other, feet reach 113 m/s and a 45 degree cut fell: a crossover step needs a swing that goes round the standing leg first.

### Arms and obstacles, measured

Both with the bracing below switched in.

- Arms: in none of the 16 movements were both flared alike. Knocked from its side, one arm goes out about 40 degrees and the other 20.
- Going round someone (`yields`) did not work forwards; see "Going round people" below.

### Bracing in every direction, not in yet

Commit 49ec206 (reverted) sets a player for a push from any side: `side` is gone, its own step no longer counts against its stance, the foot the push will be held on goes first, feet that already hold a push are not set again, and one that is holding is not lifted. Holds 450 N from in front and behind (375 before) and 525 from the side; 6 of 60 knocks it sees coming fell it (14 before). Knocks it does not see fell it as often as on `Mainn`.

Not in because players leaning on each other come out worse: the stronger no longer wins a long push, a running shove moves nobody further than a standing one, and one who sees a hit from behind is moved further than one who does not. None of its edits does that alone.

### Stopping and cutting

Measured with the connected body on, the ball far off, 8 starting moments each.

| Stop from 25 km/h | Before | Now |
|---|---|---|
| Rating 50 | 2.25 m/s², 3.07 s, 15.3 m | 3.69 m/s², 1.91 s, 9.0 m |
| Rating 90 | not measured | 4.74 m/s², 1.64 s, 8.6 m |

- What a planted leg gives comes from one solved pose (`leg_gives`): its joints' strength, the grip and the line from foot to body. A runner may tip past its feet as it pushes, a walker or one who stands may not.
- Gentle bends of 10 and 30 degrees at 18 to 30 km/h: no fall in 48. `Mainn` fell in 2 of 24 at 27 to 30 km/h.
- A braking walker took itself to be standing while its back foot was past the end of its stride, so its legs slid apart until it fell. It lifts that foot now.
- Time: 1.45 ms a player a tick for stops and cuts, 1.54 before.

### Getting up

One who sat up from its back had its legs held as the stride has them up to three times over (`held` in `physics/zones.py`), and its knees went through each other: 61 m/s. Now 18 m/s, no faster than the fall itself. Two of three speeds tried still reach 21 to 22 m/s for a tick, during the fall.

### Going round people

Those sent to a place (`yields`: support, shape, cover) keep clear of everyone they have seen. Each picks the velocity nearest the one it wants that takes it past them all, and looks again .3 s later (after Moussaid et al. 2011). One sent at the ball or a man does not. While it steers out of a crash it does not brace for it: set for both, it put its feet behind it and fell.

Falls in 18 runs each (walk, jog, run, 25 km/h, sideways, backwards; 3 offsets):

| | Meaning to go round | Not |
|---|---|---|
| Both, at each other | 0 | 16 |
| Someone standing | 0 | 11 |
| Someone walking across | 1 (sideways) | 4 |
| Two standing side by side | 2 (25 km/h) | 11 |

Moving backwards it still touches whoever stands there: it does not see them. With 22 players on the turf it costs up to 3% (5.09 against 4.96 ms a player a tick; 5.18 against 5.17 in a second run). Matches do not change while the connected body is off.

### Open after this work

- One who is hit while its back foot is in the air gives up about a metre: two of 8 starts for a braced shielder, .27 m on average (`Mainn` .13).
- Strength hardly affects a standing shove.
- Starts are slow (5 m in about 1.6 s at 65) and cuts stand taller than real ones.
- With two bodies in contact a tick costs about half as much again as on `Mainn`, with 22 spread over the turf a quarter more (5.2 against 4.1 ms a player). That is the solver that keeps bodies out of each other, and only runs with the connected body on.
