# Layer 2 on the practice pitch: results

## Sixteenth version (newest): marking

28 December 2026. What was wrong, the numbers and what it hands on are in `docs/PLAYER_INTELLIGENCE_ORDER.md`, "Step 4, continued: marking"; the checks are in `docs/BENCHMARKS.md` (case-specific check index), M1 to M9.

**In short:** against real attackers the nearest man is about as close as a real one everywhere, and one goes while the others leave it. Also mended: since the fifteenth version men sometimes stood on the ball for up to 100 s. **Still wrong:** in our own matches only 3.5 men are goal side (real 5.5).

## Fifteenth version: short options

28 December 2026. Step 4 of the order, continued. What was wrong in his head, the numbers and what it hands on are in `docs/PLAYER_INTELLIGENCE_ORDER.md`, "Step 4, continued"; the checks are in `docs/BENCHMARKS.md` (case-specific check index), O1 to O10.

**In short:** mates move for the man on the ball and the game goes forward, so in our own matches the ball is closed down more (nearest man 7.0 m, was 9.9, real 5.7). **Worse:** fewer men are goal side (3.9, was 4.4, real 5.5).

## Fourteenth version: closing down

28 December 2026. Step 4 of the order. What changed and why, and what it hands on, is in `docs/PLAYER_INTELLIGENCE_ORDER.md`, "Step 4"; every check is in `docs/BENCHMARKS.md` (case-specific check index), D1 to D13.

**In short:** against real attackers our men now **close the ball down about as real ones do**, and one goes while the other covers. They **still don't stay between the ball and the goal** often enough, and leave men in the last 40 m a little freer. In our own matches the ball is still not closed down.

Whole teams, 120 runs each, same seeds: distance from real **.379** (thirteenth .408). For information.
**Better:** goals 4.5 (6.0, real 2.1), beaten 15 (29, real 13), the ball comes on 1.8 km/h with a man in front (-1.0, real 1.3), a man running with the ball has a defender 4.6 m off (6.2, real 4.6).
**About the same:** nearest defender 10.1 m (10.3, real 5.7), seconds on the ball 2.95 (3.02, real 1.62), men goal side 4.4 (4.5, real 5.5).
**Worse:** km over 20 km/h 2.05 a man (1.42, real 1.45), balls behind the defence 6.9 (8.3, real 15.9).

**The 19 questions:** 3 in the real range, 5 near, 11 outside (thirteenth 7, 1, 11). All six defending checks fail. Covering a caught centre-back still works: 2.5 m.
**Tackles:** recorded D13 was 28% (40) vs 47% (90); on the same 160-seed rerun, 36% of 105 vs 41% of 86, below the 10-point target. Corrected D12: 18% expected, 16% won on 49/191 matched attempts; no complete calibration claim. No behavioural change made in review.

**Time:** earlier about 121% of the tenth by the clock. Paired 40-minute recheck on another machine: 141.7 vs 146.6 s of projected 90-minute thinking time (96.6%); all eight blocks under 110%. See the [cost method](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/FOUNDATIONS_AND_ORDER.md#what-it-costs-so-far); the earlier discrepancy remains machine-dependent.

## Thirteenth version: choosing for himself

28 December 2026. Step 3 of the order. What changed and why, and what it hands on, is in `docs/PLAYER_INTELLIGENCE_ORDER.md`, "Step 3"; every check is in `docs/BENCHMARKS.md` (case-specific check index), C1 to C12.

**In short:** he **chooses much more like a real player**: put in a real passer's shoes, his first pick is the real one .40 of the time (.19 before). Among real men he runs like one. **The whole game got slower**, because nobody closes the ball down: step 4.

Whole teams, 120 runs each, same seeds: distance from real **.408** (twelfth .340). For information; the user judges this step by choosing.
**Worse:** seconds on the ball 3.02 (1.83, real 1.62), nearest defender 10.3 m (8.1, real 5.7), 9.5 km a man (14.8, real 13.4), balls behind the defence 8.3 (14.0, real 15.9).
**Better:** goals 6.0 (13.6, real 2.1), beaten 29 (49, real 13), men goal side 4.5 (3.8, real 5.5), shots 28 (42, real 20).

**The 19 questions:** 7 in the real range, 1 near, 11 outside. **Time:** 103% of the tenth version.

## Twelfth version: what he expects, and what he risks

28 December 2026. Step 2 of the order. What changed, and why, is one table in `docs/PLAYER_INTELLIGENCE_ORDER.md`, "Step 2"; every check is in `docs/BENCHMARKS.md` (case-specific check index), E1 to E6 and R1 to R17.

**In short:** he now expects races, high balls and the next seconds about as they turn out in seven real matches, and a ball counts as lost only if somebody is there to take it. He **attacks more like a real player and defends worse** than the eleventh.

Whole teams, 120 runs each, same seeds: distance from real **.340** (eleventh .304; limit .33, so **not met**). It was .419 before he weighed risk. Passes in the air .20 (real .13); that was never aimed at.
**Worse:** goals 13.6 (7.6, real 2.1), beaten 49 (28, real 13), tackles won 38 (26, real 26), men goal side 3.8 (4.4, real 5.5).
**Better:** balls got behind the defence 14.0 (10.2, real 15.9), out of play 50 (64, real 45), seconds on the ball 1.83 (1.98, real 1.62).

**The 19 questions:** 5 in the real range, 7 near, 7 outside (eleventh: 8, 3, 8). All six defending checks fail. Covering a caught centre-back still works.
**Time:** 107% of the tenth version over 90 minutes.

## Eleventh version: legs like real players

28 December 2026. Step 1 of the new order (`docs/PLAYER_INTELLIGENCE_ORDER.md`). Nothing in how they think was changed, apart from one thing he knows about himself: how hard he can stop.

**The fault:** one rating, acceleration, decided how he starts, stops **and** turns. In real players those are separate. So acceleration was far too strong and agility did next to nothing.
**Now** acceleration starts him, and agility and balance stop and turn him, each set against measured players. The law of running is the same as the game's.

| | Real | Before | **Now** |
|---|---|---|---|
| 10 m at 50, s | 1.87 ±.11 | 1.92 | **1.84** |
| 10 m, gap between 50 and 90, s | .24 | .36 | **.23** |
| Stopping at 50, m/s² | 4.87 ±.70 | 3.95 | **4.83** |
| 505 turn at 50 and 65, s | 2.54, 2.31 | 2.75, 2.48 | **2.55, 2.44** |

**Whole teams,** 120 runs each, same seeds:

| | Real | Tenth | **Eleventh** |
|---|---|---|---|
| Distance from real football | | .314 | **.304**, too close to call |
| Tackles won | 26 | 32 | **26** |
| Beaten | 13 | 33 | **28** |
| Passes that come off | .78 | .72 | .71 |
| Goals | 2.1 | 6.9 | 7.6 |
| Offside | 1.7 | 2.6 | .7 |
| Defenders goal side, ball 20-45 m out | 5.5 | 4.6 | 4.4, a little **worse** |
| Ball comes on with a man in front within 5 m, km/h | 1.3 | 3.6 | 4.6, **worse** |

**The 19 questions:** 8 in the real range, 3 within the noise, 8 outside (tenth: 8, 4, 7). All six defending checks still fail. So layer 2 is about where it was: this step was for right legs, not better football.
**Real attacks played back:** 5.13 men goal side from 6 s on, real 5.06. **Real passes struck again:** along the ground .79 come off (real .95), in the air .55 (real .65), where he expects only .18. That is step 2.
**Cost:** none (.332 against .353 ms a thought, 2.35 against 2.36 thoughts a second).

**A test that measured two things.** The check that each rating does one job first let both men stop after 15 m, when the quicker starter was already going faster. They now stop from the same 21.6 km/h. The limit was not changed.

## Tenth version: why too few defenders got back

28 December 2026. With the ball 20 to 45 m out ours had 3.6 men goal side, real sides 5.5.

**The cause: they took their late mates for proof that all was well.** Each man worked out his place half from the ball and half from the mates he saw. When all are late, each tells the others that being late is right.

**How it was found.** Real attacks were played back, the real attackers and the real ball, against our defenders starting where the real ones stood (836 attacks, seven matches). So any difference is the defending alone.

| 215 of the attacks that got there, one thing changed at a time | Men goal side | Real |
|---|---|---|
| As it was | 4.35 | 5.16 |
| Sees everything | 4.46 | |
| Changes his mind easily | 4.46 | |
| Running costs nothing | 4.86 | |
| **Place from the ball and pitch, not from mates** (6 to 1) | **4.91** | |

Two things follow. Only about .8 of the 2.1 missing men was how they defend; the rest was how fast the ball got there. And it was not eyesight.

**What real men do.** Where does a man without the ball go in the next 2 and 4 s: where the ball puts him, or where his mates' places say? The ball. The share for the ball was .8 to 1.9 in each of seven matches (1.25 and 1.02 for the first four and the other three over 2 s,
1.46 and 1.20 over 4 s; more than 1 means mates count slightly the other way, as they do when one covers for another). The brain had one half. So without the ball mates no longer count for his place. This takes something out of the brain; no number was set. He still covers for a mate who has left a gap: that is a separate judgement.

On the played-back attacks: **5.08 men goal side, real 5.16.** They now stand about 2 m deeper than the real men did.

120 runs each, the same seeds as before, better in all three batches of 40:

| | Real | Ninth | **Tenth** |
|---|---|---|---|
| Distance from real football | | .372 | **.314** |
| Defenders goal side, ball 20-45 m out | 5.5 | 3.6 | **4.6** |
| The same, 6 s and more after losing it | 5.5 | 3.7 | **5.1** |
| Offside | 1.7 | 10.7 | **2.6** |
| Got it behind the defence | 16 | 23 | **12** |
| Passes that come off | .78 | .66 | **.72** |
| Changes of side an hour | 268 | 320 | 274 |
| Shots | 20 | 67 | 52 |
| Goals | 2.1 | 6.1 | 6.9, no better |
| Nearest defender is goal side | .81 | .51 | .54 |
| Passes | 680 | 698 | 629, **worse** |
| Km over 20 km/h | 1.4 | 2.2 | 2.9, **worse** |

Cost: about 10% less a thought (.28 against .31 ms).

**The 19 questions: 8 in the real range, 4 within the noise, 7 outside** (ninth: 7, 8, 4). So on these it is **not** better. Newly outside: they win the ball with few men behind it too often (.25, real .08 to .17), break less after winning it with many behind (.09, real .18 to .24),
and get over halfway from the back less (.13, real .24 to .45). And one that was out is further out: after losing it, the other seven run back 6.6 m in 4 s (ninth 3.2, real about 0). All six defending checks still fail; the one for 6 s and more after losing it only just (4.88, real 4.9 to 6.2).

**What is left of the gap is not running back.** Attacks that start past 45 m now take 6 to 14 s to arrive (real 9 to 21) and meet 4.4 to 4.8 men (real 3.6 to 5.1). But 63% of the moments with the ball 20 to 45 m out come from balls lost there (real 41%):

| Last touched 20-45 m from his own goal, then lost | Real | Ours |
|---|---|---|
| The ball had gone, m | 21 | 10 |
| Over 20 m | .47 | .16 |
| Men behind the ball when lost | 6.8 | 4.3 |

Real sides lose it far up the pitch, past their own men. Ours have it cut out close to the passer. That is the next thing.

**Tried and left out: the same with the ball.** Real sides do it there too (share 1.0 to 1.2), but ours then ran 18.5 km a man (real 13.4) and scored .386 against .319 (40 runs). Something else in how they stand with the ball must be wrong first.

## Ninth version: is that pass on, and what would it lead to?

28 December 2026. Back to layer 2. Five of its pieces had never been watched by themselves, so `real.phases` now asks the same 19 questions of seven real matches and of the pitch (`python3 -m practice.experiments moments`).
The real ranges were written down before the pitch was measured.

**What was wrong: at the back, a free man ran backwards with the ball.** 20 to 35 m from his own goal with nobody near, real players pass 22 m and 97% come off. Ours carried it 4 m back, then passed 9 m, and 71% came off. His mates were free: the
safest 15 to 30 m pass was as safe as in real matches (.84 against .90). He just didn't believe it.

**Two beliefs were wrong. Each was measured in four real matches and checked on three others.**

**1. Being near a pass is not cutting it out.** Of the opponents with time to reach the ball's path:

| Time to spare | Really cut it out | Our pitch | He believed |
|---|---|---|---|
| under .2 s | 11% | 13% | 38% |
| .4 to .6 s | 19% | 13% | 72% |
| 1.2 to 2 s | 33% | 29% | 94% |

The pitch was right and the brain was wrong. On the matches kept aside the old belief did worse than taking every opponent for the same (47.5 against 41.5, lower is better); the new one gives 20.0. A ball into space also ends in a race with
his mate, so that is judged as a race. Caution: these are passes real players **chose**, and they avoid some lanes. It also held on the riskier passes ours play.

**2. Beaten men run back.** For a pass along the ground to a mate in front of the defence his picture of what came next was right (worth .0076, turned out .0070). For one behind it he pictured 1.2 defenders goal side; there were 4.8. In real matches a man
just beaten makes up about .3 m times the square of the seconds, .6 if he is left far behind, half as much if he was the wrong side already. This takes the place of a rougher guess. He also pictured his mate on the ball before he could be there.

**The 19 questions**

| | In the real range | Within the noise | Outside |
|---|---|---|---|
| Eighth | 7 | 3 | 9 |
| **Ninth** | **7** | **8** | **4** |

So the gain is five fewer clearly wrong, not more clearly right. The same brain before a last tidy-up for speed scored 10, 4 and 5: with 96 runs a line or two either way is luck.

Still outside: they hardly switch sides (.06, real .11 to .22), have 2.3 opponents to beat in the last third (real 3.9 to 4.4), and after losing it nobody runs about as real sides do (two of the 19). Only just inside the noise: losing it
in the middle third (.48 in 5 s, real .30 to .47).

120 runs each, the same seeds as before:

| | Real | Eighth | **Ninth** |
|---|---|---|---|
| Passes | 680 | 432 | **698** |
| Seconds on the ball | 1.6 | 2.5 | **1.9** |
| Runs of over 25 m with the ball, an hour | 4.9 | 10.0 | **5.8** |
| Changes of side an hour | 268 | 196 | 320 |
| Passes that come off | .78 | .71 | .66, **worse** |
| Offside | 1.7 | 3.9 | 10.7, **worse** |
| Shots | 20 | 52 | 67, **worse** |
| Goals | 2.1 | 8.4 | 6.1 |
| Defenders goal side, ball 20-45 m out | 5.5 | 3.9 | 3.6, **worse** |
| Nearest defender is goal side | .81 | .57 | .51, **worse** |
| Distance from real football | | .361 | .372, no clear difference |

**So: with the ball much better, without it no better.** Better passers punish weak defending more. That is the next thing to look at.

**Cost: about 14% more a thought** (seven timings gave 3 to 24%), over the 10% limit, and 22% more thoughts, since everyone thinks again when the ball moves and it moves more. Together about 40% more. It buys the table above. The user agreed to it on 28 December 2026.

**Looked at and left alone:** what having the ball is worth. It was suspected of being too high now; on 9,712 real moments it is a little more accurate than before.

**Still wrong:** when he does choose a ball behind them he expects too much of it (pictured .035, turned out .009; only 14 cases), partly because his mate comes to meet it instead of running on.

## Eighth version: looking round against watching the danger

24 December 2026. Four questions about the seventh version, each answered by changing one thing at a time.

**1. New information against danger.** He used to count only what a look would tell him, never what he would miss meanwhile. So with the ball at his feet, a mate 15 m off could draw his eyes from a man about to tackle him.
Now he weighs both, and on the ball a man counts more the sooner he could take it off him. Off the ball, men he could pass to count only as far as the ball is likely to come to him next.

**2. Why do forwards look round most?** Two causes. One was ours: every player was told that everybody where goals come from matters, and the striker stands among them. That is fixed: in open play he now looks round as often as a midfielder (.25 and .25 a second; before, .48 against .39).
The other is his place: he faces his own goal to see the ball, so most players are out of his view. **In the last 10 s before he gets the ball he still looks round most (.58 against .43), and real forwards least.** Not solved.
Jordet's authors suggest a close defender is felt, not seen, and that a look away with a man on your back is a risk. Ours feel only a man within 1.5 m, and don't yet know a bad touch is likelier if they looked away. We added nothing special for strikers.

**3. Why did concentration do nothing?** It only counted when tired, and "worn out" is only .2 on the scale it was multiplied by. Now a player's mind wanders and comes back, over about 10 s, and concentration is how much that costs him.

| Wrong about where a man is, m | Concentration 5 | 95 |
|---|---|---|
| Fresh | 1.87 | 1.73 |
| Worn out | 1.96 | 1.62 |

A third or more of his attention is gone 29% of the time at 5, 13% at 50, never at 75 (38, 23 and 11% worn out).

**4. Why do fewer passes come off?** One thing made as good as can be at a time, for both sides, 96 runs each, all ±.03:

| | Passes that come off |
|---|---|
| As they are | .73 |
| **See everything** | **.85** |
| Anticipation 99 | .75 |
| First touch 99 | .72 |
| Decision 99 | .72 |
| Vision, composure and concentration 99 | .71 |
| Passing 99 | .71 (as good along the ground, but he tries twice as many in the air) |

So it is **what they know, not how they kick, and we can't show it is how they choose**. They expect .72 of their passes to come off, and .74 do, so they judge the risk fairly.
The passes that get cut out are cut out by men they had lost track of: a third to a half of those men had not been seen properly for over 2 s, against 1 to 10% for passes that came off.
Real players manage .78 with human eyes, so ours still miss something real ones have. The best guess is reading where an unseen man will be, which is layer 7 (anticipation). We did not sharpen their eyes to hide it.

**Looking round now** (`python3 -m practice.experiments seeing`), counted the way Jordet did. The seventh version's own table, further down, counted it another way, so its figures differ from the ones here.

**Corrected on 30 December 2026:** "the way Jordet did" was wrong. These count looks of over 41 degrees; Jordet counted any turn of the face away from the ball. The command now shows 20, 30 and 41 degrees (`docs/BENCHMARKS.md` (case-specific check index), "Looking round before the pass").

| | Real | Seventh | **Eighth** |
|---|---|---|---|
| Looks away, last 10 s before getting the ball (ours: over 41 degrees; real: any turn) | .44 a second | .51 | .45 |
| How long each lasts | .40 s | .50 s | .62 s, **worse** |
| Centre-backs, wingers | about level | .57, .53 | .48, .44 |
| Full-backs | few | .39 | .36 |
| Central midfield | most | .54 | .48 |
| Striker | fewest | .66 | .58, **still wrong** |
| Opponent within 1 m | fewest | .55 | .43, but only 14 cases: can't say |

**Is the football worse for it?** 120 runs each, same seeds:

| | Real | Sixth | Seventh | **Eighth** |
|---|---|---|---|---|
| Distance from real football | | .365 | .368 | .361, no different |
| Passes that come off | .78 | .76 | .71 | .71 |
| Passes | 680 | 489 | 441 | 432 |
| Forward carries over 25 m, a side an hour | 4.9 | 5.6 | 7.1 | 10.0, **worse** |
| Goals | 2.1 | 8.9 | 7.5 | 8.4 |
| Got it behind the defence | 16 | 29 | 24 | 22 |
| Beaten | 13 | 32 | 32 | 30 |
| Defenders goal side, ball 20 to 45 m out | 5.5 | 3.7 | 3.7 | 3.9 |

Cost: no more than before (.40 against .43 ms a thought). Of the six defending checks, five still fail.

**What went wrong on the way.** The first try let more men get beaten (41 against 32), because defenders watched the ball less closely when near it. To win it you need to know exactly where it is, as you do to play it.

## Seventh version: what each player really knows

24 December 2026. Players used to be handed fairly good positions, looked round on a timer and saw through each other. Now each has his own doubt about everyone, and looks where the doubt that matters would shrink most.
How it works, and which parts are only estimates: `docs/PLAYER_INTELLIGENCE_PERCEPTION.md`.

**Looking round comes out by itself** (`python3 -m practice.experiments seeing`). Real figures: Jordet 2020, Aksum 2021.

| | Real | Ours |
|---|---|---|
| Looks away, last 10 s before getting the ball | .44 a second | .52 |
| How long each lasts | .40 s | .56 s |
| Longer while the pass is on its way than while a mate has it | .44 against .35 s | .63 against .35 s |
| Opponent within 1 m, against nobody within 4 m | fewer | **more: .70 against .50, wrong** |
| Forwards, against midfield and centre-backs | fewest | **more: .62 against .54, wrong** |

Only the first line had a number set by it. The rest are free.

**How wrong they are about where a man is:** 1.7 m usually, and one time in ten over 5.9. Within 12 m of the ball 1.1, over 30 m from it 2.7. It was 1.3 and 4.3 in the sixth version. Nobody has measured this in real players, so there is nothing to compare it with.
Vision 40 against 95: 1.85 against 1.65 m. **Concentration hardly shows (1.60 against 1.61, worn out).**

**Is the football worse for it?** 120 runs each, same seeds:

| | Real | Sixth | **Seventh** |
|---|---|---|---|
| Distance from real football | | .365 | .368, no different |
| Passes that come off | .78 | .76 | .71, **worse** |
| Passes | 680 | 489 | 441, **worse** |
| Forward carries over 25 m, a side an hour | 4.9 | 5.6 | 7.1, **worse** |
| Goals | 2.1 | 8.9 | 7.5 |
| Got it behind the defence | 16 | 29 | 24 |
| Km a man | 13.4 | 13.7 | 13.1 |
| Km over 20 km/h | 1.4 | 2.6 | 2.4 |
| Nearest defender, defenders goal side | 5.7, 5.5 | 6.9, 3.7 | 7.1, 3.7 |

Cost: no more than before (.49 against .50 ms a thought, timed one after the other).

**What went wrong on the way.** The first try was much worse (.389; passes .68, men beaten 45 against 32).
- He picked from about 40 options with shaky positions as if they were certain, so the winner was often just the biggest mistake. Now his doubt goes into how sure he is of each race.
- The man on the ball didn't look at the men his choice hung on. Now they matter to him.
- Speeds far away were too shaky; the eye judges speed on its own, about as well anywhere.

**One old test was wrong.** "Holding the ball up makes the gap behind him cheaper" came out right half the time over 24 starts, in the sixth version too: it passed by luck. It now tests the judgement itself.

**Still wrong:** the two lines above marked wrong, concentration doing next to nothing, and passes: the man on the ball still misses more than a real one.

## Sixth version: goal side, covering and balls in behind

24 December 2026. The question: do defenders understand the danger of an opponent getting between them and their goal?

**Mostly yes. They were heading for the wrong place.** Each brain carries where the side belongs for where the ball is. That line was fitted to every moment of real matches, most of them with men still running back. So ours took
being late for being right. While the ball hardly moves, real sides settle at .60 m up for each metre of the ball's, plus 8 (`real.settles`; .60 on four matches, .59 on the three kept aside). It was .46 and 17.7.

| Ball 5 s in one spot, 35 m out | Real | Before |
|---|---|---|
| Middle of the side, against the old line | 4.6 m deeper | 2.4 m higher |
| Men goal side | 7.7 | 4.9 |

**What was looked at and cleared**

| Suspect | What was found |
|---|---|
| Reaction | On a fast attack ours turn and run back as soon, and as fast, as real sides. They start 3.5 m higher |
| Dropping off before the pass | Back four 18.6 m behind the ball; real 18.7 |
| Judging a ball in behind | Players gave ground balls .41 and .43 came off; lofted .24 and .28 |
| The keeper | Gets 38% of balls in behind down the middle; real 36% |
| Shape before the pass | Gaps, width and distance to the forwards within about 3 m of real |

**Whose ball is it?** The 3 m guess is gone. It is still his if he would be first to it again, by how he, everyone else and the ball are moving. On 27,385 loose moments of real matches (the next man to touch it is the answer):

| Rule | Right | Of his own balls, how many it finds |
|---|---|---|
| Nothing over 1.4 m is his | 86.2% | 0 |
| Within 3 m, and moving much as he does | 96.1% | 85% |
| **First to it** | **97.7%** | 90% |

It left play about the same. It is kept because it is truer and drops a guess.

**Covering works already; the test was wrong.** It started the side 12 m or so too deep, so everyone was busy stepping up. Put where real sides settle, with a centre-back 22 m up the pitch, the gap either side of him closes from 22 to 13 m (ball 46 m out)
and to 18 m (ball 62 m out). The brain before this one did it too. Real gaps are 12 to 13 m with him 5 m or more up. What is missing is the other half: real centre-backs are 5 m or more out of line 11% of the time, ours 1%.

160 runs each, in two sets of 80. The second set was used for nothing before:

| | Real | Fifth | **Sixth** |
|---|---|---|---|
| Distance from real football | | .398, .396 | **.375, .354** |
| Got it behind the defence | 16 | 42, 41 | **28, 26** |
| Defenders goal side, ball 20-45 m out | 5.5 | 2.8, 2.6 | **3.7, 3.7** |
| Nearest defender, m | 5.7 | 7.6, 7.5 | 6.8, 6.8 |
| Passes | 680 | 465, 457 | 480, 519 |
| Km a man | 13.4 | 12.9, 13.0 | 13.8, 13.8 |
| Goals | 2.1 | 9.7, 11.9 | 8.7, 8.3 |
| Wide and long without the ball, m | 37, 33 | 34, 32 | 34, 32 |
| Shots | 20 | 48, 50 | 64, 53, **worse** |
| Km over 20 km/h | 1.4 | 2.1, 2.2 | 2.7, 2.6, **worse** |
| Men beaten | 13 | 26, 28 | 34, 35, **worse** |

Cost: no more than before (.49 against .55 ms a thought, timed one after the other).

**Tried and left out**
- **The same correction with the ball.** Offsides went from 6 to 20.
- **Packing tighter near goal,** as real sides do (8.5 m of spread, not 10.5): .387 against .363 without it.
- **Seeing himself as far ahead as everyone else.** While a ball is on its way he pictures the others at its landing and himself only 2.4 s on. That is a real fault. Mending it alone brought more running (13.9 km against 12.8) and nobody goal side. To come back to.
- **A man chasing from the wrong side is worth less than one already goal side.** The brain counts both the same. In real matches it is like being about .6 s further away, on the three matches kept aside too. Adding it gave .382 against .375. True, but not what holds them back.

**Still wrong.** All six defending checks fail (64 runs): 3.3 men goal side against 5.3 at least. Covering passes. Twice as many attacks as in real football arrive at a rush: with the ball 20 to 35 m out it was coming fast 49% of the time in the fifth version, real 29%.
That, and centre-backs who never step out, are the next things to look at.

## Fifth version: why the man on the ball was left alone

24 December 2026. Asked with the mind inspector and one change at a time, same seeds. 5.7 m was only looked at afterwards; nothing was set by it.

**The 10 m was two things.** Defenders always stand further off when the ball is far from their goal. Ours spent 40 to 47% of the time with the ball in the other side's last 25 m; real sides 13%. With the real mix of places
the gap was 7.1 m, not 10. The rest: ours closed at 4 to 6 km/h, real ones at 8 to 10.

**What it was not** (10 runs each)

| Suspect | Test | Nearest, m | Closing, km/h |
|---|---|---|---|
| | as it was | 9.2 | 5.8 |
| Not seeing properly | perfect sight | 10.7 | 3.9 |
| Running is dear | running free | 9.2 | 5.9 |
| Looks too short a time ahead | 3.6 s, not 2.4 | 10.5 | 4.3 |
| Every place counts the same | weighed by danger | 9.6 | 6.2 |
| Can only picture a sprint | a jog as well | 9.6 | 4.6 |
| Manager's orders | pressing at full | 7.1 | 7.5 |
| **Leaving his place is dear** | half price | **7.3** | **8.4** |

Taking that price away altogether pulls the side apart (55 m long, real 33). So it stands for something real, but in the wrong place.

**The cause: he didn't know that holding the ball up buys time.** In seven real matches (28,578 moments, a fraction of a second apart, so far fewer independent ones):
- With a man within 3 m the attack was worth less some seconds later than with the nearest 6 to 10 m off, in every part of the pitch. That includes whatever he left behind him. It is a link, not proof.
- The man nearest the ball is 9 m from his usual place on average. Per unit of the brain's own measure that costs .07 ± .30 goals per 100 after 10 s. The brain charged up to 2.9.

**Two changes to what he understands.** No price, weight or distance was changed.
1. So far as he gets in front of the man with the ball, the gap behind him costs less, since everyone has time to fill it. It uses the chance of being in front that the brain already works out.
2. A man running with the ball still has it between touches. Before, defenders took it for loose a third of the time an opponent had had it for over half a second. Now 15%. (3 m is an estimate.)

80 runs each, the same fresh seeds as every version:

| | Real | Fourth | First change | **Both** |
|---|---|---|---|---|
| Distance from real football | | .418 | .399 | **.398** |
| Nearest defender, m | 5.7 | 10.0 | 7.4 | 7.6 |
| Passes | 680 | 360 | 463 | 465 |
| Km a man | 13.4 | 11.5 | 13.1 | 12.9 |
| Ball comes on with a man in front, km/h | 1.3 | 6.9 | 3.9 | 2.5 |
| Runs of over 25 m with the ball, an hour | 4.9 | 7.0 | 7.4 | 4.1 |
| Wide and long without the ball, m | 37, 33 | 34, 31 | 34, 32 | 34, 32 |
| Wide and long with the ball, m | 46, 36 | 43, 36 | 43, 35 | 43, 35 |
| Shots | 20 | 42 | 50 | **48, no better** |
| Got it behind the defence | 16 | 32 | 40 | **42, worse** |
| Defenders goal side, ball 20-45 m out | 5.5 | 2.6 | 2.7 | 2.8 |

The two halves of the seeds differ by about as much as the whole gain in the score, so the score alone proves little. The measures of pressing moved clearly. Cost: the same (.37 against .38 ms a thought).

**Still wrong.** Five of the six defending checks fail (64 runs); how fast the ball comes on with nobody in front now passes, 10.2 km/h, real 8.4 to 12.1. The covering check fails too (run on the first change only). Too few men stay goal side, and more balls now get in behind. The ball also still spends too long deep.

## Fewer men (a first look, not a benchmark)

Two equal sides (75, 4-3-3), 24 minutes of play for each row, the same seeds. Home kicks off every time.

| Home plays without | Home has the ball | Away shots a minute | Home shots a minute |
|---|---|---|---|
| nobody | 66% | .54 | .12 |
| a forward | 71% | .17 | .08 |
| a defender | 65% | .50 | .29 |
| a defender, a midfielder and a forward | 62% | .96 | .08 |

Three men short clearly hurts. One man short does not show in a sample this small, and the row without a forward even looks better than eleven men. Real sides with ten men do worse, so this needs a larger test before it is trusted.

## Fourth version: better than the last two, still not finished

80 runs of two minutes for each version, same fresh seeds (200001 on), nothing set by them. Everything counted per 90 minutes of **live** play. The older tables below counted dead time
too, so their passes, shots and goals are too low: use this table instead. The distance is over 36 measures, not the 22 used below, so don't compare the two scores.

| | Real | First | Second | Third | **Fourth** |
|---|---|---|---|---|---|
| Distance from real football (lower is closer) | | .400 | .491 | .474 | **.418** |
| Goals a side | 2.1 | 10.9 | 17.4 | 11.0 | 8.7 |
| Shots | 20 | 37 | 71 | 43 | 42 |
| Got it behind the defence | 16 | 5 | 65 | 48 | 32 |
| Out of play | 45 | 39 | 128 | 171 | 67 |
| Men beaten | 13 | 105 | 62 | 49 | 27 |
| Passes | 680 | 701 | 588 | 556 | **360, worse** |
| Passes that come off | .78 | .77 | .75 | .67 | .72 |
| Nearest defender to the ball, m | 5.7 | 5.0 | 6.4 | 7.1 | **10.0, worse** |
| Seconds on the ball | 1.6 | 1.5 | 2.2 | 2.3 | **2.7, worse** |

The two halves of the seeds gave the fourth .38 and .46, so small gaps in the score mean little. The first version still scores as well. **All six defending checks fail**, and covering still does.

**Is missing cover the cause? Mostly not.** In a controlled test some players were moved like puppets (32 runs of the third version, same seeds). Forcing a presser and a covering man gave more shots (35 against
27) and fewer men goal side late in an attack (1.3 against 2.1, real 5.5). So the older guess below, that a covering mate is the likely answer, is wrong as the main cause.

- **Too few passes:** nobody closes the man on the ball, so he keeps it. Forcing one presser took passes from 394 to 552, two to 640 (24 to 32 runs).
- **Too many goals:** nine in ten shots are from inside 17 m, with fewer than one defender goal side on average (126 shots). The chances are too good.
- **Open:** closing a man down is now worth about what it is in real matches, but he thinks leaving his place and running cost as much. Those two costs are guesses. Lowering them brings
  pressing and passes back, and opens the space behind. They were left alone, because setting them by the statistics would be tuning, not understanding.

**New in the brain:** beaten men run back while the ball travels (measured, 3,247 real passes); a ball winner needs time to settle (fitted); a free team-mate makes pressure less dangerous (fitted, checked
on three matches kept aside); runs are timed to stay onside; the man on the ball leaves room to stop before the line; a man who has been beaten is left behind (estimate).

**Cost:** .37 ms a thought against .35 for the second version, about 5% more on a noisy machine and inside the 10% limit. The speed-up gives exactly the same football.

# Older results: the third version

24 December 2026, third version. Two sides of eleven, 4-3-3, everyone rated 75, unless a row says otherwise. Simple bodies, so this is **evidence
about thinking, not proof about the finished game**. ± is twice the standard error. Shots, goals and km are scaled to 90 minutes with the ball always in play.

## The short version

**Defending is better, not fixed, and the pitch as a whole is no nearer real football than before.** With new defending knowledge in the brain (delay, pressure, not diving in; see 2.2 in
`docs/PLAYER_INTELLIGENCE_2_TEAM.md`) there are a third to a half fewer shots. But **five of the six defending checks still fail**, and passing got slightly worse.

One overall score of the distance from real football (lower is closer), 32 runs of two minutes each, on seeds no version was set by:

| Seeds from | First version | Second | This, the third |
|---|---|---|---|
| 180001 | .308 | .314 | .353 |
| 190001 | .287 | .360 | .336 |

One better, one worse than the second: no clear change. The first still scores best. The score is a plain average over 22 measures, chosen by hand, and a game that
has stalled can score well, so it is a guide only. The versions are commits `0b16ddd` and `ccf8458`, and this one.

## The defending checks

The ranges are the lowest and highest of seven real matches, written in `experiments.py` before the final run. 64 runs on fresh seeds.

| | Real | Second version | This version | |
|---|---|---|---|---|
| Nearest defender is goal side of the ball | .77 to .85 | .56 | .61 ±.04 | **no** |
| Somebody within 5 m in front, ball 15 to 35 m out | .54 to .61 | .26 | .25 ±.04 | **no** |
| Ball comes on with somebody in front, km/h | .4 to 3.3 | 10.5 | 6.7 ±5.0 | **no** |
| Ball comes on with nobody in front, km/h | 8.4 to 12.1 | 13.8 | 8.9 ±2.2 | yes |
| Defenders goal side, ball 20 to 45 m out | 5.3 to 5.9 | 3.0 | 3.0 ±.3 | **no** |
| The same, 6 s and more after losing it | 4.9 to 6.2 | 1.9 | 2.4 ±.1 | **no** |

## Beside real football

Real: seven German first and second division matches (`real.py`). 96 fresh runs of each version, same seeds.

| | Real | Second version | This version |
|---|---|---|---|
| **Closer now** | | | |
| Shots / goals a side | 20 / 2.1 | 51 / 10.3 | 27 / 6.6 |
| Men beaten (real: 13) | | 51 | 38 |
| Wide with the ball, m | 46.0 | 42.0 | 42.9 |
| Back line, ball in the middle third, m | 36.0 | 39.8 | 38.6 |
| **Further away now** | | | |
| Passes a side | 680 | 501 | 439 |
| Passes that come off | .78 | .72 | .70 |
| Nearest defender to the ball, m | 5.7 | 6.1 | 7.9 |
| Changes of side an hour | 268 | 230 | 195 |
| Long without the ball, m | 32.7 | 33.0 | 31.6 |
| **About the same, still wrong** | | | |
| Km over 20 km/h | 1.45 | 2.6 | 2.6 |
| Carries over 25 m, an hour | 4.9 | 12.1 | 10.2 |

**The shape rows are not proof.** The places players are told to aim for were set from these same seven matches. With the ball they were made a little wider than real lines are.

## What was wrong with the defending, and what still is

- **Fixed: the pull of a man's place grew with the danger,** so when he was needed most he was held hardest. My mistake in the second version. Now it is priced by an ordinary attack.
- **Fixed: a lunge was judged over a shorter time than a run,** so diving in looked cheap.
- **Fixed: standing in front of a man, or closing him, was worth almost nothing** to a defender. Both are now worth what they did in real matches.
- **Open: the man on the ball is still free too often.** Turning down the pull of his place makes the nearest man close him at a real speed, but the shape goes.
  The likely answer is a mate who covers behind him (3.1). Not proved.

## The experiments

What each should show was written in `experiments.py` before it ran, and has not been changed.

| Expected | Came out | |
|---|---|---|
| Slides over .2 m for each metre of the ball | .30 (real .41) | yes |
| No drift, turning or stretching in ten minutes | turned 0 then .3 degrees, size 1.13 and 1.13, likeness .97 and .98 | yes |
| 27 to 41 m long without the ball | 32.3 ±.9 | yes |
| Higher dial, higher back line | 35.8, 38.6, 43.0 m (±2 to 3) | yes, but high even for a deep block |
| All-out highest and widest | 44.1 m and 44.8 m wide, against 41.6 and 43.9 for keep-ball | yes, within the noise |
| Counter defends deepest | 34.4 ±2.5 against 39.9 for balanced | yes |
| Keep-ball passes most and shortest | 462 passes; all-out 505 | **no** |
| Fewest shots against a deep block | 35, 33, 32 (±13 to 19) from deep to high | **no** clear difference |
| About 40 m wide without the ball, 52 with | 36 and 41. Real is 37 and 46, so the expectation was too wide | **no** |
| Covering: neighbours close the gap by over 1 m | 22.3 ±.4 with him gone, 22.3 ±.5 with him there | **no** |
| Runs go away from the ball, more when a marker will follow | .27 ±.03 with that belief, .32 ±.03 without | **no** |
| Markers are pulled along | .44 ±.06 of the way | yes |
| Seeing everything helps | passes .74 ±.06 against .64 ±.06 | probably, inside the noise |
| Losing your voice hurts | .65 against .64 | **no** |
| Tired sides cover less ground, slide less, keep shape worse | 12.2 km against 15.0; the rest the same | partly |
| A new system spoils the shape | 41 m wide against 36, 38 m long against 32 | yes |
| Better players keep it more, win it back sooner, score more | 85s: 51 shots against 15, passes .72 against .64; the ball .48; back in 14.1 s against 13.7 | partly |
| Equal sides share the ball | .50 ±.04 | yes |
| About 12 shots and 1.4 goals a side | **38 ±8 and 9.9 ±4.2** | **no** |

**On covering:** the same question was asked of the real matches, with a centre-back 6 to 10 m ahead of the men either side of him. Their gap changed by
+.7 m ±2.9. That is only eight sides, too few to say whether real defenders close it or not. The 1 m was my guess, not a finding. It stays failed and open.

## Where each part comes from

| Part | Standing |
|---|---|
| Ball in the air and on the grass; ratings, formations, tiredness | the game's own, tested beside it |
| Running, stopping, turning | set against the real scales in `docs/ATTRIBUTE_CALIBRATION.md` and `docs/BENCHMARKS.md`. At 65 the 10 m, 20 m, stopping and top speed are within the usual spread. **Slow side:** the first 5 m (1.11 s against 1.03 ±.05), the 505 (2.48 against 2.31 ±.15), and stopping at 50 (3.95 against 4.87 ±.70) |
| Worth of having the ball, risk of losing it, shots, pass timing, how stale a glance gets, the keeper's place, the side's places | fitted to the seven matches, so those matches can't prove them |
| Doubt that eases the longer he waits (urgency) | from research (Cisek and others 2009, doi 10.1523/jneurosci.1844-09.2009); the 3 s is an estimate |
| Every weight in `mind.hpp`; how fast the nearest man may come (7 km/h faster than now) | estimates |
| Tackles, first touches, saves | stand-ins, for this pitch only. The brain is never told the outcome |

Settings were tried on seeds from 5001 (about 20, second version) and 82001 (third). That is why only the fresh seeds are used to judge it.

## Cost

22 players, 2.2 thoughts a second each, .35 ms a thought: **93 s of thinking for 90 minutes** on one core. The second version took 72 s, so this is about 30% more (50% in
one busier measurement). That is over the 10% limit. It buys delay and pressure, which look at every defender in every option. Not made faster yet.

## Faults found on the way, and what fixed them

- The keeper stood on one spot, about 3.7 m off the line from ball to goal. Now he stands where real ones do.
- A man on the ball with nobody near could wait for ever: he thought waiting was free and that nobody would come. Now waiting is worth what he could do next, less the
  time lost; others may come faster than they are coming now; and doubt eases with time. The longest spell without a touch fell from about 100 s to 15 s.
- Players aimed for the average place of real sides, which includes the time real sides are still on their way. Now it is where they settle.
- Nobody met passes: each left it to somebody else. Now the nearest knows the others can see it is his.
- Old shouts of "mine!" were still believed for the next ball. A shout is now only about the ball it was for.
- Players about to pass didn't turn to face it, stood still and got tackled. Passes finding a team-mate went from about 65% to 80% in the same test.
- Small, steady reasons to move never won. Doubt now builds up beside how much is at stake, not in goals.
