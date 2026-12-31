# Physical Resistance

Historical evidence migrated from [PHYSICS_AUTHORITY_AUDIT.md](../../PHYSICS_AUTHORITY_AUDIT.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PHYSICS_AUTHORITY_AUDIT.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

## Stage 3 physical resistance: audit so far (2026-12-22, still open)

Runs only with `CONNECTED_LEG_GEOMETRY` on (off by default). Outcomes come from impulses, footing and balance; no attribute is compared with another.

### Contact and balance

| Mechanic | Now | Research | Status |
| --- | --- | --- | --- |
| Trunk contact | spring and damper, equal and opposite, at its own point and height | Seminati et al. 2016: 2.4-3.4 kN, about .1 s | validated against a tackle bag; no football shoulder-charge forces were found |
| Turning | off-centre hits turn a body until its boots stop it | boots 27-59 N m at 580 N | approximate |
| Grip | horizontal push at most .97 of load | .97 ± .19 | measured value |
| Hardest push | 1.8 + 11 x strength N/kg | footballers 10.1, recreational 6.2 (PMC9331346) | fitted to two points; the ratings put on them are estimates |
| Recovery | feet push only from where they stand; steps cover the rest; falls past the measured recovery lean | Cyr & Smeesters 2009, Hof 2010 | approximate |
| Preparation | a collision seen coming has a standing player set a foot | Santos et al. 2010 | direction right, size below the measured 1.6 times |

### Arms

Before: arms only swung or balanced. Shoulder-to-shoulder contact, sustained trunk pressure and balance recovery existed; holding off, pushing, pulling, holding and letting go did not, so heads and chests met first.

Now one mechanism, `Reach(player, push, grip)` per arm (`PhysicalPlayer.arms`), is an intention only. The arm solver poses the arm within its joint limits, and the hand's force acts equally and oppositely on both bodies through the same balance and fall model as any contact.

- Hold off: a small push. Shove: a large push. Hold: grip only. Shirt pull: negative push with grip. Let go: no reach.
- Limits: 250 N push and 400 N pull for average men (Das & Wang 2004), scaled by strength, mass and tiredness; the force builds over about .1 s, falls as the arm shortens faster, and stops at full extension. Nobody means to push harder than their feet and closing momentum hold. A stretched hold pulls until the grip tears. Grip strength, hand friction and the stiffness of a stretched arm and shirt are estimates.

| Scenario | Result |
| --- | --- |
| Shove, both standing | up to 94 N a hand; behind: no ground lost; front: .12 m |
| Shove from 2.5 m/s | up to 430 N a hand; the standing opponent falls. Strength 95: 2.03 m; 40: .74 m and stays up. 95 kg opponent: .68 m and stays up |
| Arm held out against a 1 m/s walk | no less ground lost: .62 m without, .61-.63 m with (72 runs). An earlier single-run figure of .38 m against .74 m was not representative |
| Hold on a player setting off | 289 N a hand; stopped at arm's length; free once let go |
| Shirt pull while sprinting | about 400 N, 1.2 m/s taken |
| Heads | 12-28 cm apart in shoves; 10 cm overlap in chest-to-chest pushing without arms, none with them |

### Sliding tackle

- Was: the whole body tipped flat back with its legs still in mid-stride, so it rested on one bent leg with the hips up and a boot at chest height.
- Now (body module only): it slides on seat and outer thigh, one leg folded under, the other leading. The planner tries both legs, each from the stride that has it in the air, and every moment until the slide stops, and takes the first that puts a foot on the ball. The trunk lies back 30 degrees with the ball close and up to 75 at full stretch, where it also rolls 30 degrees onto the folded leg's side with that forearm or hand to the turf. Angles are read off photos, not measured.
- Rasher slides are the player's choice (`trail`, `drive`): both legs straight ('along', two-footed), a leg either side closing in .35 s ('apart', scissors), and a push off the standing leg for one ground contact. That push adds about .9 m/s from 3 m/s and .4 from 6. Straight locked legs meet a leg with the body's stiffness, not a bending limb's.
- The hips fall freely from the speed the stride gave them (about .4 s), and only then does the turf slow it: it was braked in the air before. Up in .7 s (estimate).
- Getting up (28 December 2026). Was: he stopped dead, then swung up straight as a plank in .7 s, and no shove could fell him meanwhile. Now, from photos of players doing it: he sits up over the hand on his folded side, sets down the foot he led with, comes up off the other shin, bowed over his feet, and steps that foot under. He begins while he still slides his last .2 of stature, which carries him over his feet, so he is up .4 s sooner after the same slide (6.9 m at 23 km/h). Hip height follows from where his legs and seat meet the turf. The order of the limbs and the .7 s are still set, not forces. In the second half of getting up, after a slide or a fall, his feet answer for his balance again: shoved at 10.8 km/h then, he goes down within .1 s from the side or behind, as one standing does; before, he never did.
- What it does to the other: a swept foot now goes along with the body sweeping it and cannot land until that is clear (it was put straight back through the slider). With both legs taken, the hips drop, and a step that lands with them dropping faster than Yang et al. (2011) found recoverable does not hold: speed / sqrt(g stature) over hip height / stature, .25 when balanced, less when not.
- Checked against a standing player at 6 m/s, five lines .1 m apart: ordinary 3 falls, two-footed with a full push 1, scissors with a full push 4; at 3.5 m/s ordinary 2. In each fall both legs were taken. Which line falls depends on where the feet are, so five lines do not rank the kinds.
- Keeping the ball (`keep`): with the ball running the same way, the foot goes round it on the player's own side, turns up to 85 degrees across its path and stays in front. Turf slows the slider (.5 g) more than the ball (.8 m/s2), so the ball settles against the foot and stops with them; nothing holds it there but contact. The outer foot does it toe first, the near one heel first. The plan is played through before it is chosen, and taken only if the ball ends within a body length. In 8 same-way cases at 5 and 6 m/s it kept the ball in 6, .9 to 1.5 m from the hips; the others were played as an ordinary slide.
- Feet and height: the toes point by default, as coaches teach, or come up square to the shin, studs first (`studs`). `leap` sends some of the push upward: 1.5 m/s keeps the whole body off the floor for about .5 s in an ordinary slide, .1 to .3 s in two-footed ones and scissors. The folded leg goes under the seat or out to the side from where the stride left it, the free arm goes out for balance, and the other only props when the body lies far enough back.
- Fixed with it: planning moved the player in steps longer than a tick, so the landing came at the wrong height and the body jumped (up to 160 m/s in one frame). A tick left with only rounding error (1e-17 s) divided by zero in the gait.
- Open: nobody chooses the rash kinds yet, and the referee judges them like any other slide; the slider is not hurt or thrown by its own lunge; the propping arm bears no weight; it keeps most of its speed through the other's legs. A hook takes 3 to 7 s to plan, too slow for matches. The true hurdler's fold, thigh out flat to the side, needs hip rotation the leg does not have. A leg hit gives its whole push in one tick, so its peak force means nothing; compare its impulse.

### Shove

- Was: 161 N after 1.6 s, the pusher upright, the opponent unmoved. The feet went back only for a push already felt, and the push was held to what the feet could give, so each waited for the other.
- Now the feet go where the meant push can come from as the hands reach out, for .5 of the player's hardest push (`ARM_EFFORT`, estimate; Halim et al. 2022 measured 233 N in young men). A hand the body meets on its way counts as on it; before, it had to come within 2 cm of one spot, so the chest arrived first.
- Standing: 380 N by .6 s, 454 N peak, 24 degrees of lean, a foot .4 to .5 m back; the opponent goes .46 m. Real pushers set one foot back and lean about it (Chaffin et al. 1981). Stepping in, single runs of 1.6 s: average pusher moves an equal .81 m, strength 95 1.23 m, strength 35 .20 m; a 95 kg opponent goes .27 m, a 62 kg one 1.11 m.
- From a run at 1 to 2.5 m/s the opponent falls, and the pusher then trips over them if still running on.
- Open: an arm held out still does not keep a side-on shielder up, and a marker holding a runner still falls.

### Friction between bodies

- Was: touching bodies pushed straight apart only, so a player slid round another as if both were oiled.
- Now each pressed contact also resists sliding, by a share of the force pressing it and never by more than stops the slide. It acts at the point of contact, so it turns a body as well as slowing it, and it is equal and opposite. Swinging legs and hands are left out: hands have their own grip.
- Single runs, grip 0 against .5: walking round a shielder's back at 1 m/s, .2 m off centre, the walker got past at 1.38 s, now not within 1.4 s; brushing past at 4 m/s, .45 m off centre, slowest speed 3.34, now 3.16 m/s. Wider or faster runs still get round, a little later.
- `test_a_shoulder_bump_staggers_the_lighter_player_more` now averages ten starts: one bump turns on where in the stride it lands. Over 30 starts the lighter player swayed more on average both without friction (.46 against .35) and with it (.51 against .34).

### Leaning into contact

- Reported at first as making falls worse. That was a mistake in the comparison: the foot had been set towards the defender, not away from them. No code was changed.
- Side-on against a defender who keeps driving, 9 starts each, foot set away: leaning away (.2 rad) gave .65 m of ground in 1 s and 8 of 9 fell in that time; leaning in (.4 rad) gave .18 m and 2 of 9 fell. With the foot towards the defender leaning in also gave less ground (.50 against .79 m) but fell more (6 against 2 of 9 by 1.8 s).
- Those falls came from the fault below, now fixed.

### Giving ground side-on

- Was: a player the push was too much for could only topple. The part of the push its feet could not answer built up as falling speed, and its feet never followed it, so being overpowered and falling were the same thing. It also lifted the propping foot in its turn, or to tidy its stance, with nothing else holding it up.
- Now (`PhysicalPlayer._braced`, `body.step_gait`): what its legs and grip have left over drives it the way it is toppling, so it moves off its spot and topples that much less; and while a body presses on it, it keeps the propping foot down until the other foot holds as well or the body has come over it. No new outcome: ground given, sidesteps and falls all come from the same balance state.
- Research: people pushed for longer than about 1.5 s step at a force of only about a tenth of their weight (Journal of Biomechanics 2018, S0021929018303580), young adults with one sidestep (PMC6501204); lower and wider bodies hold more in a scrum, and players reposition their feet in it (review, PMC7249338).
- A 76 kg defender driving non-stop for 1.8 s, 6 starts each. "Beaten" is the defender getting past to the side:

| Shielder, or defender where named | Held (<.3 m) | Gave ground | Beaten | Fell | Mean ground, m |
| --- | --- | --- | --- | --- | --- |
| Level, low, far foot out, lean .25 | 1 | 3 | 2 | 0 | .62 |
| 65 kg | 0 | 4 | 0 | 2 | 1.13 |
| 90 kg | 5 | 0 | 1 | 0 | .08 |
| Strength 45 | 2 | 2 | 2 | 0 | .40 |
| Strength 95 | 0 | 4 | 2 | 0 | .62 |
| Balance 45 | 1 | 4 | 1 | 0 | .61 |
| Balance 95 | 1 | 3 | 2 | 0 | .59 |
| Tired | 2 | 1 | 1 | 2 | .40 |
| Defender 95 kg, strength 95 | 0 | 5 | 0 | 1 | 1.20 |
| Defender 62 kg, strength 45 | 6 | 0 | 0 | 0 | .02 |
| Leaning in .4 | 4 | 1 | 1 | 0 | .12 |
| Leaning away .2 | 0 | 6 | 0 | 0 | 1.46 |
| Upright, feet level | 0 | 6 | 0 | 0 | 1.87 |

- Run into instead, 6 starts each: at 2 m/s none fell, at 3.5 and 5 m/s all did.
- Mass and posture decide it. The shielder's own strength and balance hardly do: over 10 more starts strength 45, 75 and 95 gave .21, .23 and .23 m. Where the feet are limits the push before the legs do, so extra strength has nothing to push from. Whether that is too little is open.
- Joint resistance is only the leg-force and bracing limits; knees and ankles do not buckle sideways. Samples are small and nearly level starts can go either way.
- The Hazard step and fall counts elsewhere in this file were measured before this change.

### Lateral balance and recovery

- Was: every tested hit above 3.5 m/s put the shielder down; strength was never checked against the joints; the feet answered a knock the moment it came, for everyone; a rescue step swung .2 s in any direction and could land .16 s after the hit; agility and reactions had no part in it.
- Now:
  - `body.leg_gives` (was `leg_bears`): a planted leg pushes only as hard as its hip, knee and ankle can hold, fore-aft and sideways, from published joint strengths (hip 2.3, knee .5 by muscle and 1.3 by its ligaments, ankle .4 N m/kg sideways). Strength and tiredness scale the muscle part.
  - The body topples as a body with its own inertia, a pendulum 1.24 leg lengths long, not as a point (Massen & Kodde 1979, in Hof 2005).
  - `PhysicalPlayer.latency`: a knock not seen coming goes unanswered for .13 s, longer or shorter with the player's reactions (130 +- 20 ms, PMC7815571). One seen coming is answered at once.
  - Rescue steps swing .16 s forwards or back and .27 s sideways (McIlroy & Maki 1996), a tenth more or less for 25 points of agility (estimate). The balance attribute's own range is narrower for it, so nothing is counted twice.
- Two old faults found on the way: a foot jumped as a falling body landed (its hips now ease out), and a limb's speed over a rounding error of time could reach 1e14 m/s (such slivers are now skipped).
- Hardest sideways knock survived (over .1 s, at the centre of mass, 4 stride phases, 24 profiles):

| Player | Standing, m/s | Running 4 m/s | Against the norm |
| --- | --- | --- | --- |
| Norm (75s, 1.80 m, 76 kg) | 1.79 | 1.70 | |
| Balance 45 / 95 | 1.70 / 1.88 | 1.60 / 1.79 | -5% / +5% |
| Strength 45 / 95 | 1.74 / 1.84 | 1.65 / 1.74 | -3% / +3% |
| Agility 45 / 95 | 1.70 / 1.88 | 1.60 / 1.79 | -5% / +5% |
| Reactions .34 / .20 s | 1.70 / 2.02 | 1.55 / 1.88 | -5% / +13% |
| Tired (.85 fresh) | 1.55 | 1.46 | -13% |
| 1.68 m, 66 kg / 1.95 m, 89 kg | 1.74 / 1.88 | 1.74 / 1.79 | -3% / +5% |
| All 45 / all 95 | 1.46 / 2.21 | 1.37 / 2.16 | -18% / +24% |
| Hit at the shoulder / thigh | 1.23 / 2.49 | 1.18 / 2.54 | -31% / +39% |
| Pushed from behind / in front | 2.63 / 1.27 | 2.49 / 3.48 | +47% / -29% standing |

- Mass changes the blow needed, not the speed: 68, 76 and 88 kg go at 122, 136 and 157 N s.
- Steps: standing, always a sidestep with the near foot (what young adults mostly do, Mille et al. 2005). Running, half are sidesteps; when the free foot is on the wrong side it lands narrow or across the other. A crossover does not yet swing round the standing leg.
- Shielder set low, run into (4 starts each, before the reaction and step-time changes): falls at 2, 2.75, 3.5, 4.25 and 5 m/s were 0, 1, 1, 3, 4; at 90 kg 0, 0, 0, 1, 4; at 65 kg 1, 1, 3, 4, 4.
- Drawn from the engine's shapes: the sidestep, shielding, Hazard and late-tackle scenes read right. Falls do not: the body goes over straight, arms at its sides. Bodies also overlap, up to 17 cm (thigh in thigh) while both are up and 22 cm (shin in hip, hip in head) once one is down. Both belong to the falling and non-penetration work.
- Not done: how far results depend on the friction estimates (body on body about .5, boots .97), and the wider Hazard, shielding and tackling counts after these changes.

### Falls, rolling and holding what was hit

- Rolls go along the body, over shoulder and back. A body goes end over end only if a hit lifts it over the end of its own length. No spin is added for show: it comes from the hit, turf friction and momentum. Only one who makes the most of a fall (`theatre`) helps the roll on. A rolling body is no round log: each side it lands on takes a share of its spin (.4 a radian, a hexagonal prism's), so the faster it rolls the more it loses, and the steady hold of the turf is less (.012 of stature for .02) (28 December 2026). Of 18 falls at each speed, 20 km/h went from 1.4 turns on average to 1.2, 25 km/h from 2.1 to 1.4 and 31 km/h from 2.6 to 1.4 (at most 1.9); making the most of it at 29 km/h, 3.8 to 2.4. A higher steady hold alone (.03) stopped a sprinter who falls straight ahead short of the three quarters of a turn the test asks.
- With no foot down, a knock below the middle turns the body over its legs at once. The trunk and head move passively before the muscles answer: about 60-80 ms in rear impacts (O'Driscoll Olive et al. 2019).
- A contact above 3 m/s is felt at the part it struck (9 m/s is the most). Getting up waits, and after a hard one (from 25 km/h, about the hardest third; sooner for one who makes the most of it) both hands go to that part and a hurt leg is drawn up, once it no longer rolls fast. `theatre` lengthens this but nothing sets it yet: it belongs with hidden attributes.
- Slides that brought a sprinter down: from the side at 8 m/s about .6 of a turn, front side at 7.5 m/s about .8, from behind at 7 m/s 1.8 to 5.3 turns over 5 to 9.5 m. He is falling .06-.24 s after the hit (about .6 s before). These were measured before the hop below; a runner who sees the slide may now hop it.
- Reference: 34 match clips downloaded, 25 studied as stills (none is in the project). None clearly shows a mistimed slide at full sprint, so the roll counts at that speed rest on the physics and on written accounts of single falls.

### Hopping a slide seen coming

- A runner who has seen a slide or a fallen body for his reaction time, and is not already off balance, pushes harder off the foot he stands on and draws his feet up. It is the running stride with a higher take-off, limited by how much push that foot has left and how well he jumps. He can still be clipped in the air.
- 27 slides, one runner at 6.5-7 m/s:

| Runner | Hopped | Clear | Clipped, stayed up | Fell |
| --- | --- | --- | --- | --- |
| Reaction .2 s, from the side or front (6) | 6 | 2 | 1 | 3 |
| Reaction .35 s, from the side or front (6) | 2 | 0 | 1 | 5 |
| From behind, either reaction (6) | 0 | 0 | 2 | 4 |
| No hop allowed, all nine | 0 | 0 | 4 | 5 |

- So a hop is no guarantee, and against a slide that would only have clipped him it can cost more than it saves. Young adults stepped over a sudden obstacle about 20% of the time with .2 s of warning and 97% with .45 s (Chen et al. 1994).
- A leg fully taken up with stopping a collapse still drove the body back under its trunk, so a clipped runner sped up from 7.7 to 8.8 m/s while falling. That push now has only what the leg has left, as the running push already did.
- Small knocks at 5 m/s: hits of .5-1 m/s sideways cost 9-26% of the balance limit, 2 m/s about half (a 2 m stumble, stays up), 3 m/s a fall. A player standing still and quite unaware is on the edge at 1.8 m/s (4 of 6 fall; 3 of 6 before the falls were reworked) and never falls at 1.2 m/s.
- Open: it is a reflex, not a choice. A runner clipped at 8 m/s can go on for most of a second with his hips 30-40 cm low, hardly slowing. Letting a bent leg push less (it does: peak squat force falls from 150 to 90 degrees of knee angle, Palmer et al. 2017) ended that but put players down after a 1 m/s knock, so it was taken out. Reference: Pexels photo 37980266, a player striding over an opponent on the turf, arms out.

### Keeping clear of a slide

- One reaction, `PhysicalPlayer.avoids`: once he has seen it for his reaction time, he weighs up small changes of velocity in eight directions (sideways, back, on, and between) and a hop, and takes the smallest that clears where the slide will be. So the same rule steps aside, holds back with shorter steps, speeds past or hops.
- Time and feet decide. A runner steers as a foot lands, to the left off the right foot and to the right off the left one: steering has to be planned a step ahead, stepping over does not (Patla et al. 1991). His own acceleration, braking, turning and jump limit all of it. Arms come from the lean and, in a hop, go out.
- From standing or walking he dips, then drives up off the feet he has down, at 2.3 body weights off two and 1.8 off one (estimates). A 2.2 m/s hop takes .47 s to leave the turf.
- 60 slides, reaction .25 s, crossing his path .65 or .8 s on, 12 at each speed:

| Speed, m/s | Changed course (clear) | Hopped (clear) | Did neither (clear) | Fell |
| --- | --- | --- | --- | --- |
| 0 | 12 (11) | 0 | 0 | 0 |
| 1.5 | 12 (10) | 0 | 0 | 1 |
| 3.5 | 6 (4) | 5 (5) | 1 (0) | 0 |
| 5 | 6 (6) | 5 (4) | 1 (1) | 0 |
| 7 | 6 (5) | 6 (1) | 0 | 1 |

- With .55 s, a standing player rarely gets away. He almost never hops: a step aside costs less. With steps switched off the hop works, but he often comes down on a tackler who has stopped under him.
- Fixed on the way: with both feet down after a hop the foot that had just landed lifted again, and the runner fell with nobody touching him; an arm told to hold itself when it was the part hurt crashed.
- Open: he sees only bodies on the ground, not a standing tackle.

### Avoiding the tackle or taking it

- Three ratings of the mind steer `avoids`; none touches what the body can do, and there is no dice roll.
- Anticipation (`reading`): how much of the slide's slowing down and laying out he allows for. Read badly, it goes on as it is now. It also shortens his reaction, as before.
- Decisions (`judgement`): how many ways out he thinks of, from two (on, back) and a hop to all eight.
- Bravery: the most he changes his velocity by to be spared a hit, from 1.1 of the hit's speed for the most timid to .3 for the bravest (estimates). If the least way out costs more, he takes it. Injury fear and risk-taking do shape contact behaviour (Dane et al. 2023; Patenteu et al. 2023), but no study gives these numbers.
- Bravery already existed but nothing read it, and it was strength plus decisions: a strong player was brave by definition, and decisions counted twice. It is now ambition plus how he takes big matches, with a little for the traits aggressive, blocker and leader. Range 18-99, middle 70.
- Getting set for a hit he sees coming, his arms now come up towards it. That showed that arms changed length by up to 5 mm when thrown out with the trunk leaning; fixed in `connected_arms`.
- 20 slides, .7 s off, reaction .25 s, one rating changed at a time, the others average:

| | Moved | Hopped | Took it | Clear | Clipped | Fell |
| --- | --- | --- | --- | --- | --- | --- |
| Average | 8 | 12 | 0 | 13 | 4 | 3 |
| Anticipation low / high | 5 / 10 | 12 / 10 | 3 / 0 | 11 / 13 | 4 / 4 | 5 / 3 |
| Decisions low / high | 6 / 8 | 12 / 12 | 2 / 0 | 12 / 13 | 3 / 4 | 5 / 3 |
| Bravery low / high | 8 / 3 | 12 / 12 | 0 / 5 | 13 / 6 | 4 / 6 | 3 / 8 |

- Open: bravery only costs him here. What it buys, staying on the ball, needs him to weigh the ball as well. Low and average bravery act alike at this distance; they part only when time is short.

### Limbs that moved too fast

- Measured over 25 scenes of slides, falls, trips and a pile at 240 frames a second, any body part above 20 m/s relative to the body: 292 frames before, the fastest 112 m/s; 72 now, the fastest 49. The earlier figure of 29 m/s here was too low: it came from too few scenes. Plain running at 7 m/s peaks at 16.
- Causes, each fixed where it arose: a hop still held the foot up when it landed; a hurried swing had no limit once both feet were off the turf; a falling body went on following its stride's plan as it slowed and turned, which moved the feet about; the knee and elbow flipped over when a foot or hand passed close to its own hip or shoulder; a shoulder at the edge of its range jumped to another pose.
- Now a falling player's feet stay where they were, or swing on for about .05 s and drop. His hands go round the front of the shoulder, and an arm he lies on tucks in. Hips sinking past the knees are a fall even with a foot down, since the knee is then on the turf.
- Side effect: clipped runners fall more often (table above), because their legs no longer come through faster than legs can to save them. No target was set for that.
- The 49 m/s frame was one of many: the same pile from 20 slightly different starts gave 38 frames above 20 m/s, the fastest 100. Now 11, the fastest 35; the 25 scenes give 65, the fastest 28. Causes: a swinging boot caught again snapped back to the way it pointed when it left the turf; a planted foot the body had left out of reach lifted from its old place instead of where the leg had it; a boot turned the long way round as the body turned past it; a rolling man's hands jumped to each new place they were wanted, and his elbow flipped when that was up behind his back. Hands now travel there at 6 m/s at most, round the front (an estimate), and no further back than straight up (AAOS shoulder range).
- Left: swings of 20-28 m/s after a clip or in a slide, and one 35 m/s foot as a fall starts.

### Running on in a crouch after a clip

- Was: of 24 sprints clipped at 7-9 m/s, 14 caught a leg and stayed up but for one. Six of those ran with the hips over 15 cm low for more than .3 s, the longest .78 s. At 9 m/s a foot is down for about .08 s, so holding the body up already takes about 4.1 of the 4.5 body weights a leg can push.
- Now a runner whose hips are too low keeps each foot down for as long as the leg reaches, pushes off both when both land together, and slows to a speed at which its legs can raise it (`body.rising_speed`). No leg is stronger. After a trip people push up off the support leg and rise over the next steps (Pijnappels et al. 2004; Debelle et al. 2020).
- Two swept legs used to restart their swings together, so the runner drew both knees up like a hop. Now a caught leg comes down on its own beat of the stride, and the other goes ahead of it.
- A leg taken from it brings a runner's arms out .15 s later at .6 of a fall's throw however little it tips, the arm away from a single caught leg furthest: shoulder muscles answer a trip within .1 s, most on the untripped side (Pijnappels et al. 2010), and young adults' arms raise the centre of mass and take up 13% of the rotation (Roos et al. 2007). How far they come out is an estimate from film.
- Same 24: four over .3 s, the longest .40, no falls. Plain running at 3-9 m/s is never slowed. Knocks at .5-2 m/s still fell nobody, and at 3 m/s still do. The pile above now gives 19 frames over 20 m/s rather than 11, the fastest still 34.

### Knowing who is behind

- Was: a player got ready only for what was within 100 degrees of where it faced, and any touch, however light, stopped it getting ready at all.
- Now it keeps in mind whoever it last saw or touched, less and less surely over 2.3 s, the time footballers go between looks round (.44 a second, Jordet et al. 2020; the even fade is an estimate). Neither sight kept in mind nor touch tells it anything sooner than its reaction time. `PhysicalPlayer.notices` lets decisions add a look over the shoulder; nobody chooses one yet.
- Run into from behind at 2.5 m/s, 15 starts each: moved 1.05 m unaware, .81 m having looked just before; falls 5 against 4. At 1.8 m/s no difference: the memory had faded by the hit.
- A hand on the back from a slow marker doubles how braced it is when the body arrives (.6 to 1.2 m/s2) but hardly changes the result. A hand that lands .16 s before a fast barge is too late to help.

### Wetness

- One number a player, `wet`, 0 dry to 1 soaked, moved on once a match minute (`movement.wetness`). It gains from the workload that already tires the player, less as it tires, more with recent sprints and heat; it dries with air and wind. Players come on damp from the warm-up and dry a little at half-time. Rain adds by its rate and the time spent in it.
- Sources: 1.0 l/h in a cool match (BJSM 2011;45:A13); 1.6 times as much at 43 as at 21 C (Mohr et al. 2012); trained players sweat sooner and more (Baker 2017), so stamina adds up to a tenth. What kit holds, drying and the area rain falls on are estimates.
- At 15 C in a match: .32 after the first minute, .70 at 45, .56 after the break, .64 at 90 with substitutes. At 35 C it is soaked by half-time. Rain at 3 mm/h soaks in about 25 minutes, at 10 mm/h in under 10. Matches have no weather set yet, so they use 15 C, still and dry.

| Surface | Dry | Soaked | Basis |
|---|---|---|---|
| Skin on cloth | .42 | .70 | dry measured (Gerhardt et al. 2008); soaked was .91 at light pressure, and wet skin grips less when pressed harder, so .70 is an estimate |
| Cloth on cloth, skin on skin | .45 | .55 | estimates; knits grip more when damp, up to a limit (Oglakcioglu & Marmarali 2008) |
| Hand gripping a shirt | unchanged | unchanged | a closed fist; no measurement found either way |

- Identical scenes, dry, half wet and soaked: standing chest to chest and shoves identical; shoulder to shoulder -.11, -.13, -.13 m; walking round a back .68, .57, .47 m ahead. Brushing past at 4 m/s (12 starts) slowest 3.54, 3.47, 3.38 m/s, with the same 8 of 12 falls.
- "Soaked costs as much as 25 strength points", said here before, was misleading and is withdrawn. Change in the runner's (or shielder's) lead from dry, 9 paired starts, +- standard error, m:

| Scene | Wet .3 | Wet .7 | Soaked | Own strength 50 for 75 |
| --- | --- | --- | --- | --- |
| Brushing past | -.12 +- .04 | -.22 +- .09 | -.33 +- .11 | -.13 +- .04 |
| Round the back | -.01 +- .00 | -.01 +- .02 | +.01 +- .03 | +.02 +- .02 |
| Side-on shielding | -.02 +- .01 | -.02 +- .02 | -.04 +- .03 | -.00 +- .03 |
| Shoulder to shoulder | +.01 +- .00 | +.01 +- .01 | +.02 +- .01 | -.17 +- .04 |

- So no one exchange rate exists. Wetness matters only where bodies slide past each other, strength mostly where they push. Wetness is also shared by both players, while strength is one player's edge. Matches run from about .3 to .7, worth about .1 m in a brush, against .64 m between one start and another. The effect itself stays as it was: proportionate, only wrongly described.
- Rain does not yet wet the ball or the pitch.

### Hazard step and staying on the feet

- Fixed: a step taken for a hit seen coming, or under another body's push, now has a rescue step's speed; before, a ready player was caught with the supporting foot in the air. A foot already planted wide on the side of the push raises the fall limit by what it holds over the .3 s a step takes (Hof et al. 2010). Rescue steps keep their speed from tick to tick, and curves no longer count as falls. The largest single-frame foot jump seen is about 7 cm (.57 m before).
- 24 defenders at 1-4 m/s, the same each time (small samples):

| Shielder | Shielder fell | Defender fell | Shielder still in front |
| --- | --- | --- | --- |
| Waiting, unaware | 18 | 0 | 24 |
| Waiting, not set | 17 | 0 | 24 |
| Waiting, set wide and low | 15 | 0 | 24 |
| Bursting across at 1.5 m/s and into the defender at 1 m/s | 1 | 1 | 3 |
| Bursting across at 3 m/s and into the defender at 1 m/s | 0 | 2 | 3 |

- In the burst (20 runs each), mean peak imbalance: balance 95 .39, 35 .46; strength 95 .41, 35 .44; 90 kg .36, 62 kg .48; tired .55, fresh .42; low hips .44, upright .40.
- Open: a waiting shielder still falls often; the bursting one usually lets the defender past; low hips show no benefit; anticipation has not been tested since the fix; opponents behind are not sensed; the running version is little tested.

### Referee

`physics_clock.arm_contacts` reports what hands gave and took, without judging. `discipline.arm_challenge` judges separately: holding once it has impeded (.3 m/s taken), pushing careless, reckless or excessive at .5, 3 and 5 m/s given. These bands are model assumptions; Law 12 gives none. Neither is called by the engine yet.

### Attributes

| Attribute | Physical path |
| --- | --- |
| Weight, height | momentum, inertia, reach, centre of mass |
| Strength | hardest push, arm push, pull and grip, part of recovery |
| Balance | recovery limit, arm balance |
| Stamina, fitness | freshness scales strength and balance; movement limits |
| Pace, acceleration, agility | movement limits only |
| Anticipation, decisions | reaction time, so how early a player gets ready |
| Bravery | none on the body: whether he takes a hit (above) |
| Aggression, composure, temperament, dirtiness | none, on purpose: they set intentions (below), and are to choose `arms` when football intelligence resumes |

Trunk-only results (24-32 runs a row): mass, momentum, contact height, angle and direction matter most. In an upright shove leg geometry limits the push to about .4 of body weight, so strength 99 gained only .13 m on 30 in 1.6 s; with arms its effect is clear. A taller player of equal mass is steadier, because he topples more slowly.

### Hidden attributes and dirtiness

What was there, read from the live engine:

| Attribute | What it did | Now |
| --- | --- | --- |
| Dirtiness (0-20) | will to foul on purpose, dive and waste time, and also made the referee's cards harsher | will only |
| Professionalism | less will; fewer fouls and milder cards when booked | the same, but no milder card for a foul he meant |
| Temperament | less will; part of composure | sets temper in the will |
| Aggression | nothing read it; the trait `aggressive` was used instead | sets temper in the will |
| Composure | vision, passing, carrying and shooting under pressure | also keeps the risk in mind late in a close match |
| Bravery | nothing read it | whether he takes a hit |
| Leadership, pressure, determination | nothing reads them | unchanged |
| Consistency, important matches, adaptability, ambition, injury proneness | form, big games, substitutions, injuries | unchanged |

So no new attribute was added. `discipline.temptation` replaces the old factor in the detailed engine (the frozen legacy engine keeps it):

- Three separate steps: is he tempted, does he do it, does the referee see it. `discipline.sees` is given only the kind of act and how strict the referee is.
- Acts: tactical trip, shirt pull, holding, obstruction, deliberate handball, simulation, holding off the ball, retaliation, time wasting. `BREACHES` holds what each gains, how visible it is and how much is temper; all estimates.
- Dirtiness and professionalism are the appetite, temperament and aggression the temper. Decisions weigh gain against being caught, dearer on a yellow card or in his own box. Late in a close match the gain grows (fouls and cards rise as matches go on and are most common a goal apart: Zhao et al. 2022), and without composure the risk is forgotten.
- A dive was always caught. Now it may be seen, waved on or, rarely, believed.
- `PhysicalPlayer.theatre`, how much he makes of a fall, now comes from the same will to simulate, so rolling out of pain or momentum stays separate from rolling for effect.
- 8 matches a row, whole teams set alike (small samples):

| | Fouls given | Meant | Of those unseen | Yellow |
| --- | --- | --- | --- | --- |
| Before | 21.8 | not recorded | - | 5.8 |
| Now | 21.4 | 1.25 | .75 | 4.0 |
| Dirtiness 1 | 21.1 | .6 | .4 | 4.3 |
| Dirtiness 20 | 21.8 | 1.25 | .9 | 4.0 |
| Dirtiness 20, hot-headed | 22.8 | 1.75 | .9 | 4.9 |

- Eight other matches gave 5.3 yellows now against 5.8 before. The rate of deliberate fouls given per chance is as before (.08).
- Open: this is the statistical match engine. A foul the referee misses changes nothing yet, because shirt pulls and holds are not carried out by the bodies' own hands, which can already do both. Accidental fouls are still a dice roll there. How often each act happens has no source; deliberate fouls look rare.

### Open

- Arms are used only when told to. Reflex guarding, and choosing when to use arms within the Laws, belong with intentions.
- One and two planted feet gave the same result in the matrix; strength v balance and agility rows differ little.
- Two players driving into each other fall in about a quarter of 2 s shoves.
- In duels, hands reach only trunks, not arms; no vertical contact force or crossover steps. Limbs in a pile: see "Bodies pressed into each other".
- A long light push adds up in the referee's evidence as a short hard one does.
- `test_inside_foot_stays_down_longer_in_a_curve` still fails (.140 against .145), as before this work.
