# Ball contact, first-time play and receiving

Historical and case-specific evidence migrated from the testing standard. Dates, pre-registered criteria, results, uncertainties and rejected variants are retained; they are not current status unless the [roadmap](../../MASTER_ROADMAP.md) says so. For numbered scientific sources and rated anchors see [attribute calibration](../../ATTRIBUTE_CALIBRATION.md#sources); for B1–B8, P1–P6 and current measurements see [benchmarks](../../BENCHMARKS.md); for permanent rules see [testing standard](../../TESTING_STANDARD.md).

### A ball above the knee meets a body (practice pitch)

Asked by the user on 29 December 2026: why a cut-out ball is under control at once so often. **Fixed before the run that counts** (seeds 3500001+; tried out on others). Along the ground the pitch and the detailed engine agree, so nothing changes there. Out of the air they don't: on our pitch a man could take a head-high ball from .9 m away and keep it, in the detailed engine it bounces off him. Now it meets thigh, chest or head, with the detailed engine's own numbers: restitution .55, friction .2, the masses in `native/ball/contact.cpp`, the errors in `ball.strikes.touch_spread`. No share of balls is set anywhere.

| id | Kind | What | Beside it | Asked |
|---|---|---|---|---|
| N1 | software | Balls that leave a man faster than they came, above the knee | | none |
| N2 | software | Closing at 10 to 14 m/s, rating 75: speed off chest or thigh; off the head, m/s | detailed engine 2.4 to 4.4; 5.0 | 1.2 to 5.5; 4.0 to 6.5: half to twice for the chest, whose timing the detailed engine hasn't finished |
| N3 | software | Speed off chest or thigh at first touch 40, 75 and 95 | | falls in that order |
| N4 | benchmark | High passes from real moments that come off, within 7 s | real .65; he expects .61 | .55 to .75 (210 passes: two standard errors are .07, and .03 for reading real ones) |
| N5 | software | Ground passes from real moments that come off | | within .02 of before |
| N6 | benchmark | Lost in the other half: the first of them to touch it has it at once | real .29 | told. **Hardly any change expected**: few of our lost balls are met high up |
| N7 | software | 128 whole matches, both on the same seeds: goals; offsides; won back in the other half; km | | none worse than chance allows (two standard errors); km no more than 3% over |
| N8 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Results, 29 December 2026** (matches 3500001 to 3500128; N2 and N3 on 24 matches a rating):

| id | Before | Now | |
|---|---|---|---|
| N1 | | 0 of 192 | passes |
| N2 | | chest or thigh 1.7 (3 balls only); head 5.5 (9) | passes, on few balls |
| N3 | | 1.68; 1.37; .91 (15, 26 and 18 balls) | passes; one step is within chance, 40 against 95 only just not |
| N4 | .71 | .62 | passes |
| N5 | .90 | .90 | passes |
| N6 | .85 (140) | .80 (157) | told: no more than chance, as expected |
| N7 goals; offsides | 8.6; 3.9 | 11.3; 2.1 | passes: +2.6 with a standard error of 1.7. On 128 more matches (3600001+) 7.9 and 9.0; over all 256 +1.9 with a standard error of 1.1, so probably a little more, not proven |
| N7 won back in the other half; km | .190 (589); 16.9 | .220 (639); 16.8 | passes |
| N8 practice tests; cost | all 51 pass; 114.3% | all 52 pass; 115.2%, then 118.1% | tests pass, **the cost fails**. It failed before this mend too: the brain merged in #112 takes 114.3% in the same count (107.1% when it was merged, so that count was on the lucky side). The mend adds no work of the mind: counted in instructions, a thought costs the same with and without it (3.12 million both on seed 21, 3.07 on 22) |

A test guards it: `MeetsAHighBall`. The old pitch fails it (17 of 17 kept at head height), this one keeps 0 of 8.

### Playing a ball first time (practice pitch, 8.2)

Asked by the user on 29 December 2026. **Fixed before the run that counts** (seeds 3820001+; tried out on others). Until now a man on the practice pitch brought every ball under control first. Now, while it is on its way, he pictures the moment it reaches him: what he could do with it there and then, less cleanly the faster it comes and the worse his touch, beside having it under control .45 s later (.25 for the touch, .2 for the leg to go back, the pitch's own times). It takes the same doubt to change his mind as anything else does. No share is set anywhere, nor any distance at which he should do it.

**The strike:** the pitch's own pass, cross or shot, plus what his foot doesn't take off a ball coming at him: the same share, .05 + .35 × (1 − first touch), and direction that a first touch leaves on it. So a ball crossing him turns his pass, one straight at him only changes how hard it goes. He can't do it with a ball above the knee (volleys and headers: step 7), that he made up his mind about less than .2 s before, that somebody has touched since, that is to go more than 1.3 rad from where he faces, or while he still runs the other way at over .64 m/s.

**What real players do** (14 real halves, 7,057 times a man met the ball; position data, read as: gone at over 6 m/s within .4 s, so a poor touch or a block counts too; our old pitch, where nobody could choose it, reads .18 the same way): .31 are played first time, .21 of those from a mate, .51 of those from the other side. For a low ball by how near the nearest opponent is, under 1.5, 1.5 to 3, 3 to 5, 5 to 8 and over 8 m: **.43, .48, .32, .17, .04**; which third of the pitch it is makes no difference (.24, .23, .25). They reach a mate .54 of the time. 60 Bundesliga matches: about .28 of ball actions are without control ([Link and Hoernig 2017](https://doi.org/10.1371/journal.pone.0179953)). A side-foot pass over 20 m with the ball on the move is .18 m less accurate on average than with a still one, 1.00 beside .82 ([Carlsson et al. 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC5844211/), 23 Swedish first league women; the speed of the ball isn't given).

| id | Kind | What | Beside it | Asked |
|---|---|---|---|---|
| S1 | software | How far a first-time pass leaves from where he aimed, at first touch 40, 75 and 95, balls at 8 m/s or more | under control .017 rad at passing 75 | falls in that order, and more than under control at 40 and 75 |
| S2 | benchmark | The same at first touch 75 for slow balls (under 4 m/s), what the moving ball adds | Carlsson: .036 rad (.063 beside .051) | .018 to .072: half to twice, for the speed isn't given |
| S3 | benchmark | Share he plays first time, by choice, by the five distances | real falls from .45 to .04 | with a man within 3 m at least twice as often as with nobody within 5 m. The level is told, not asked: the real numbers hold blocks and poor touches |
| S4 | benchmark | The same from a mate and from the other side | .21; .51 | more often from the other side |
| S5 | benchmark | First-time passes that reach a mate | real .54, low balls, clearances and all | told |
| S6 | software | What he expects of them less what comes of them, beside the same for passes he had under control | | no more than .10 further out |
| S7 | benchmark | The first to touch a ball cut out in the other half has it at once (N6) | real .29; ours .80 | told: lower than before expected |
| S8 | software | 128 whole matches, both on the same seeds: goals; offsides; won back in the other half; km | | none worse than chance allows (two standard errors); km no more than 3% over |
| S9 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Results, 29 December 2026.** The run that counts is 128 matches, 3820001 to 3820128. Because S3 came out just short, every other match played with this same version is told too: 3840001 to 3840064 and 3860001 to 3860128, 320 in all, each beside the version before on the same seed. S1 with first touch 40 and 95: 40 matches each (3830001+).

| id | The run that counts | All 320 matches | Verdict |
|---|---|---|---|
| S1 | .133; .060; .045 rad (24, 167 and 49 balls); under control .033 | | passes |
| S2 | nothing that can be seen (31 slow balls) | .021 rad (84 slow balls) | **not shown**: read from the moving ball, a pass he had under control is .033 off as well, twice what the pitch gives it, and that hides the effect. With so few balls .021 proves little either. The pitch's own sum gives .02 to .04 |
| S3 | under 1.5 m .096, then .155, .128, .106, over 8 m .038. Within 3 m .131, beyond 5 m .072: **1.8 times** | .123, .147, .134, .098, .045. .137 and .072: 1.9 times (95% of chance: 1.6 to 2.2) | **fails**: the right way round, not twice |
| S4 | .082 from a mate, .161 from them | .089; .149 | passes |
| S5 | .71 | .69 | told (real .54, clearances and all) |
| S6 | .19 out, .16 for passes under control | .21; .165 | passes. **Both are far out**: he is too sure of his passes in our own matches, most with a man on him (see below) |
| S7 | .77 to .69 | .77 to .72 (690 and 693 balls); nobody clearly has it for 1.6 s .12 to .17 (real .56) | told: lower, as expected; one standard error of the change is .023 |
| S8 goals; offsides | 10.6 to 7.6; 2.6 to 2.6 | 10.6 to 10.0; 2.6 to 1.8 | passes: none beyond chance the wrong way. The first 128 alone showed 3.0 goals fewer, and that was mostly chance |
| S8, told as well: shots | 55.2 to 55.7 | 55.0 to 55.6 | not asked for beforehand; the same within chance (standard error 2.2) |
| S8 won back in the other half; km | .31 to .25; 16.9 to 16.7 | .29 to .27; 16.8 to 16.7 | passes, within chance |
| S9 | all 53 tests pass; 99.8% | | passes |

Read the way the real numbers are read, he now plays .20 first time, .16 before (real .31); for a low ball by distance .32, .25, .22, .18, .09 (real .43, .48, .32, .17, .04).

**The same pass, only the marker moved** (tried out, 96 times each): an 18 m pass along the ground to a man facing it. With one of theirs 1 m behind him he plays it first time 67 times, 2 m 26 times, at 3, 5 and 15 m never. `PlaysItAsItComes` guards 1 m against 15 m.

**Changed after the count:** a ball struck first time now starts to roll at 5/7 of the speed it really leaves with, as every other pass does; before, what his touch left on it was forgotten there. On the first 64 matches again: first time within 3 m .141 (.125), beyond 5 m .071 (.071), goals 9.1 (8.4), offsides 2.5 (1.8), 16.6 km (16.7). The same within chance, so the count above stands.

**Tried and dropped:** one more look just before he commits (on the same 128 matches 1.9 times with it, 2.3 without: chance); counting a man right in front of him as in the way of a pass (no change); picturing the ball under control 1.1 s later, when half of real men have played it, not .45 (then men left alone play it first time as often as men who are marked); thinking a whole second choice through for that later moment (112% cost, no better).

### A body in the ball's way (practice pitch, 8.1, 8.2)

Asked by the user on 29 December 2026: why is he too sure of a pass with a man on him? **Written before the run that counts** (seeds 3950001+; tried out on others). A first count, 3930001 to 3930128, showed a hole: he now chipped a third more balls, and 11% of them hit the man in front, 4% before, for he took a high ball to clear anybody. The same question now holds for high balls over their first 4 m, and those matches became trials. No rating under test; every outfielder 75. "Before" is `72413b2`.

**What real passes do.** So far they were read from positions alone, and that leaves out every pass stopped within 6 m. The event data of the same seven matches has them all: 2,432 low passes from open play that could be found in the positions (some 3,000 of 5,226 passes could be, high ones too; the clocks differ by up to 2 s and were lined up by where the ball was). By how near the nearest opponent was at the kick:

| | under 1.5 m | 1.5 to 3 | 3 to 5 | 5 to 8 | over 8 |
|---|---|---|---|---|---|
| Really came off (163, 585, 571, 491, 622) | .70 | .86 | .90 | .96 | .99 |
| Those he would think of (104, 415, 415, 389, 506): came off | .64 | .85 | .90 | .96 | .99 |
| He expected, before | .80 | .88 | .90 | .95 | .96 |

So real passes fail under pressure too, and he knew it, but for the nearest men. With somebody within .8 m of the ball's way and 2 m of the ball, .42 of 31 came off and he expected .76; on our own pitch .45 of 87 and .91.

**The wrong belief:** he only reckoned with men who could *get to* a ball, and with each of those for .30 at most, for it has to be read. A man who already stands where it is going has nothing to read: it hits him. **Mended:** he also asks whether somebody will be standing within .3 m of its way when it comes by, as far as he can tell. That is sure for a man at arm's length and hardly anything for one far off. It uses the doubt he already has about where men are. The pitch itself is as it was.

| id | Kind | What | Beside it | Asked |
|---|---|---|---|---|
| V1 | benchmark | The same real passes: what he expects less what came of them, by the five distances. Seen before this was written | .16, .03, .00, -.01, -.03 | told |
| V2 | software | 128 of our own matches: ground passes lost within .3 s of the kick with a man within 2 m, a match | before, same seeds | fewer, by more than two standard errors |
| V2b | software | High passes that hit one of theirs within .35 s of the kick, share of them | before .04; first count .11 | no higher than before, by more than chance (two standard errors) |
| V3 | benchmark | The same: how much too sure he is of a ground pass with a man within 1.5 m | before, same seeds; first count .30 to .26, too little to prove | less, by more than two standard errors. What is left is told |
| V4 | benchmark | The mate the real passer chose is his first pick; in his first three (C3) | before | no more than .02 lower |
| V5 | benchmark | Playing it first time (S3): with a man within 3 m beside nobody within 5 m | before; real about 5 times as often | told; 2 was asked |
| V6 | software | Goals; offsides; km; won back in the other half; a ball run with instead of passed | before, same seeds | none worse than chance allows (two standard errors); km no more than 3% over |
| V7 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Results, 29 December 2026** (3950001 to 3950128, both versions on the same seeds):

| id | Before | Now | Verdict |
|---|---|---|---|
| V1 | .16, .03, .00, -.01, -.03 | .07, -.02, -.01, -.02, -.03 | told |
| V2 | .54 a match | .22; change -.32, standard error .08 | passes |
| V2b | .058 of 417 | .065 of 540; standard error of the change .016 | passes |
| V3 | .273 | .232; standard error of the change .034 | **fails**: the right way, too small to prove. In the first count .295 to .255 |
| V4 | .383; .752 | .381; .729 | **fails** by a little on his first three (.023, asked .020). These real passes are the ones read from positions, so none that a man in front stopped is among them |
| V5 | 2.4 times (95% of chance: 1.9 to 3.0); .152 with a man within 3 m | 1.6 times (1.2 to 2.1); .119 | told: **worse**. He now sees what can go wrong with a pass past the man on him, and nothing yet makes bringing it down there look as risky as it is |
| V6 goals; offsides; km | 7.2; 1.8; 16.7 | 8.8 (standard error 1.3); 2.1 (.8); 16.6 (.2) | passes |
| V6 won back; run with it | .27; 9.1 m and 2.3 s a time, tackled .036 of them | .24 (.04); 9.4 m and 2.5 s, .048 (.16 a match on .19) | passes, within chance |
| V7 | | all 54 tests pass; 97.6% | passes |

Told as well: of all ground passes .82 come off, .78 before (real .91). High balls are .17 of his passes, .12 before; with a man within 1.5 m .21, before .12, over 8 m .12 and .10. Real passes: .42 and .14. So he goes the real way there, not far enough.

**What is left of it (V3).** Of his own passes with a man within 1.5 m, .05 now go to that man, .16 are lost near the mate, and .05 run out. With the nearest man 3 to 5 m off .13 are lost near the mate as well, with nobody within 5 m .05. So the rest is not about the man on him: it is who gets to a pass at its other end. That is the next thing to look at.

`SeesABodyInTheWay` guards it; the version before fails it (it expected 1.00 of a pass straight at a man).

**Cost:** asked of everybody it came to 111.4%. Further than 10 m off nobody can say where a man will be well enough for it to matter, so there he doesn't ask.

**Watched:** eight passes with a man within 1.5 m. They go away from him, or over him. One hit a mate who stood in front: he doesn't see his own men in the way yet.

### Watching the ball that is coming to you (practice pitch, 6, 8.3)

Asked by the user on 29 December 2026: why do opponents beat his mate to so many passes? **Written before the run that counts** (seeds 3980001+; found and tried out on 3970001+, 3971001+ and 3972001+). No rating under test; every outfielder 75. "Before" is `1252951`.

**What the comparison says.** 2,003 real ground passes of the same seven matches, stopped ones too, beside ours, put through the same sums:

- **The passer** aims about as real ones do.
- **The receiver:** where no opponent was near enough to be first, .973 of the real passes came off and .887 of ours. With everybody seeing perfectly ours came off as often as real ones do on the same legs and the same way of choosing where to run. So it is what he knows about the ball, not his body.
- **The opponent** who can be first loses the ball for the side .6 to .8 of the time, in real matches .25 to .39.

**Corrected the same evening.** Those real figures took the kick from the event clock, and in some of the real passes the passer still had the ball then, so the ball looked slow and an opponent looked in time. With the kick taken, for real and ours alike, as the last look with the ball at the passer's feet (1,787 real passes, 869 of ours after the mend): an opponent could be first at .044 of real passes and .083 of ours, and then .41 and .67 are lost; no opponent near enough, .98 and .92 come off. So the receiver's gap stands, the opponent's is smaller than it looked, and our passers play **twice as many** balls an opponent can reach.

**The wrong belief:** how much the ball mattered to a man's eyes went by how far off it was *now*. So with a pass on its way to him from 20 m he looked at men instead, and had his eyes on the ball a third of the time. (Corrected on 30 December: these two studies count a look differently, see "Looking round before the pass".) Real players look away for about .44 s about .44 times a second as they wait for the ball (Jordet 2020, 10.3389/fpsyg.2020.553813; Aksum 2021, 10.1371/journal.pone.0244118), so about a fifth of the time, and people who watch a ball longer catch more (10.1371/journal.pone.0119445). **Mended:** a free ball that he reckons he will meet before his mates matters to him as much as one at his feet. No new number.

| id | Kind | What | Beside it | Asked |
|---|---|---|---|---|
| W1 | benchmark | Share of the time a ground pass is on its way, from .3 s after the kick, that the mate who gets it has his eyes within 10 degrees of it; within 41 | trials .37 and .64, now .63 and .82; real about .8 (over 41 degrees is away) | within 41: .7 to .9 |
| W2 | benchmark | Over his last 10 s before he gets it: looks away a second | real .44, before .33 | told; he must still look round: at least .25 |
| W3 | benchmark | Ground passes no opponent could be first to: share that come off | before, same seeds; real .973 | more, by over two standard errors |
| W4 | benchmark | All ground passes: share that come off | before; real .91 | told |
| W5 | benchmark | In a real passer's shoes (C3): first pick; first three | before | no more than .02 lower |
| W6 | software | Goals; offsides; km; won back | before, same seeds | none worse than chance allows (two standard errors); km no more than 3% over |
| W7 | benchmark | Playing it first time (S3), and how sure he is with a man within 1.5 m (V3) | before | told |
| W8 | software | All practice tests; the cost | | pass; 110% of the tenth version or less |

**Counted twice.** The review of #120 found a mistake in the first version: a ball he could not reach at all counted as one he was going to meet. Mended, and counted again on the same matches; and because the gain on W3 shrank, W3 and W6 also on 256 fresh ones (3985001 to 3985256), both versions. The table below is the **first** version, the one after it the version that is kept.

**First version, 29 December 2026** (3980001 to 3980128, both versions on the same seeds; W1 and W2 on the first 32):

| id | Before | Now | Verdict |
|---|---|---|---|
| W1 | within 10 degrees .41; within 41 .67 | .65; .82 | passes |
| W2 | .36 looks away a second, .51 s each | .27, .53 s each | passes the lower limit, but it moves **away** from the real .44 |
| W3 | .887 of 1,813 | .907 of 1,856; change +.019, standard error .0105 | **fails** by a hair: 1.8 standard errors, 2 asked. Two trials before went the same way (.887 to .908 on their seeds) but don't count |
| W4 | .820 | .840; standard error .013 | told |
| W5 | .381; .729 | the same | passes, but says little: he is given everyone's place there |
| W6 goals; offsides; km | 9.1; 1.6; 16.6 | 8.6 (standard error 1.7); 1.1 (.7); 17.0 (.2) | passes: km 2.7% over, 3 allowed. That rise is more than chance |
| W6 won back | .23 | .29 (.03) | passes |
| W7 first time with a man within 3 m | .128; 2.2 times as often as in the open | .091 (.015); 1.6 times | told: **worse**, and more than chance |
| W7 too sure within 1.5 m | .286 | .224; standard error of the change .033 | told: better, not proven |
| W8 | | 55 tests pass; 102.4% | passes |

**The version that is kept:**

| id | Before | Now | Verdict |
|---|---|---|---|
| W1 | within 10 degrees .41; within 41 .67 | .67; .85 | passes |
| W2 | .36 looks away a second | .29 | passes the lower limit; further from the real .44 |
| W3 | .887 on the first 128; .893 on the 256 fresh | .897 (+.009, standard error .010); .907 (+.013, standard error .007) | **fails** where it was to be counted. On all 384 together +.012, 2.2 standard errors: a small gain, most likely real |
| W4 | .825 on the 256 fresh | .844; standard error .008 | told |
| W6 goals; offsides; km | 9.1; 1.6; 16.6 on the first 128. 9.6; 2.2; 16.9 on the fresh | 7.6 (1.5); 1.1 (.6); 17.1 (.2). 10.3 (1.2); 1.7 (.6); 16.8 (.1) | km 3.4% over on the first, 3 allowed: **fails**; .7% **under** on twice as many fresh ones, so he doesn't run more |
| W6 won back | .23 | .23 | passes |
| W7 first time within 3 m; too sure within 1.5 m | .128; .286 | .103; .256 | told, both within chance |

**What the looking costs.** When the ball reaches him he is 2.3 m out about mates within 25 m, 2.0 before, and 2.1 about opponents within 10 m, 1.8 before (96 matches, standard errors .04 and .1). So it is a real trade. He doesn't pay for it afterwards: he loses the ball within 2 s in .011 of cases (.015 before), and his next ground pass comes off .815 (.809). All of the drop in looking round is while the ball is on its way to him: .55 a second before, .34 now, real about .44 over the last 10 s. **Before** the kick it is .27, before and now: that is where real men look round more, and this mend has nothing to do with it.

**The drop in first-time play** (first version) isn't because he no longer sees the man on him: as the ball arrives he is .92 m out about an opponent within 3 m, .99 before (halfway value, 93 and 73 cases). Why he does it less isn't found. It belongs with what he thinks a touch under pressure risks, which stays open.

**What is left at the receiver's end:** .903 over 384 matches beside the real .973. With everybody seeing perfectly nearly all of that goes, so it is mostly knowing where ball and men are. On trial seeds, with the first version, seeing the ball perfectly on top of it gave .918, and men too .951. Two smaller things, seen in single moments and not counted: he thinks he turns and runs back quicker than he does (up to .35 s), and after just missing a ball he sometimes gives it up.

`test_he_watches_a_ball_that_is_coming_to_him` guards against the old fault only, at 10 degrees (the version before gives .48, over .58 asked); W1 itself is counted, not tested.

**Watched:** twelve ground passes before and now. His eyes go to the ball and he runs to its way; he still glances round. Three of twelve went to an opponent, each time a man who got to a long ball first.

### Balls an opponent can reach (practice pitch, 7.3, 8.1, first touch)

Asked by the user on 29 December 2026: why do opponents turn reachable passes into possession so often? Keep expecting, deciding, contact and first touch apart. Looked into only, **nothing changed**, so there are no checks with a limit. Real: 1,787 ground passes of the seven matches, the kick taken as the last look with the ball at the passer's feet. Ours: 869 (64 matches), read the same way, 5 looks a second. "Can be first": by his own sums (`soon`) he is on the ball's way in time, and before any mate.

| Step | Real | Ours | Read as |
|---|---|---|---|
| Passes where an opponent can be first | .044 (78) | .083 (72) | **twice as many are played** |
| He gets within 1.5 m of the ball before a mate | .47 | .58 | the same within chance (standard error .06 each): expecting and deciding to go are about right |
| Then the ball is lost | .81 (36) | .95 (42) | ours lose more |
| Then his side has it 1 s later | .67 | .93 | first read as a touch that is too clean (standard errors .08, .04). **Not borne out** by 430 real balls cut out: see [below](#the-first-touch-beside-3427-real-ones-practice-pitch-82) |
| He doesn't get there; lost all the same | .05 (41) | .27 (30) | the receiver's end |
| All of them: lost | .41 | .67 | |

**Expecting isn't too good.** Opponents read a pass from how the passer shapes. Real players hardly can .4 s before the kick (55 to 64% right between two sides, 80 to 90% at contact; 10.3390/sports6030073). Ours know it before the kick in .40 of passes, over .4 s before in .16. But passes given away long before are lost no more often than those settled on .2 s before (.15 and .13 of 108 and 538), so that isn't it.

**First touch.** On the practice pitch every first touch of a ground ball, 1,691 of them, came with the ball .84 to .9 m from the man's middle: he has it the moment it is within a leg's reach. With a first touch of 75 a ball coming at him slower than about 53 km/h never just comes off him. Opponents kept .79 of the balls they cut out and played .21 first time. This was first taken for a fault that hands opponents the ball; the next part tests that and finds it isn't.

**Why twice as many are played.** In a real passer's shoes, seeing everybody, he judges these very balls right: he expects .58, .62 came off. In our own matches he expects .83 and .41 come off. Put at the same spots with everybody where they truly are he would expect .71. So about a quarter of the gap is not seeing the men right, and the rest comes after the kick: a kick that strays, and the mate's own misses.

### The first touch beside 3,427 real ones (practice pitch, 8.2)

Asked by the user on 29 December 2026: make the first touch at full stretch more real if the detailed engine, research and physical tests support a small change; if not, write it down and look at the risk of taking a touch under pressure. Looked into only, **nothing changed**, so there are no checks with a limit.

**How it was read.** Every first touch of a ball on the ground coming at over 5 m/s, in all seven real matches at 25 looks a second (the raw positions, not the 5 a second used elsewhere), and 124 of our own matches read the same way at 24 (3996001 to 3996064, 3997001 to 3997060). A touch is a change of the ball's velocity, speed and direction taken together as the length of the difference, of over 3 m/s from .16 s before to .16 s after, with a man within 2.2 m; a ball at 5 m/s that only turns does so from 35 degrees on. "Stays on it": the ball's speed beside his, .16 s later, middle value. "Kept": it doesn't leave at over 8 m/s. Real speeds are smoothed, and a real man often pushes the ball where he wants it, so what stays on it isn't all error. ± is one standard error.

| | Real | Ours |
|---|---|---|
| Ball from his middle at the touch, 10th, 50th and 90th in 100 | .22, .54, .78 m | .84, .90, 1.04 m |
| Free, ball would pass under .4 m from him: stays on it, m/s; theirs 1 s on | 1.9; .02 | 1.1; .02 |
| .4 to .7 m | 1.6; .03 | 1.2; .03 |
| **.7 to 1.1 m, at a stretch** | **1.5 ±.1; .05 ±.02** (138) | 1.2; .01 (95) |
| Free, standing; coming to it; across; running away from it | 1.6; 1.8; 1.9; 1.8 | 1.2; 2.0; 1.5; .8 |
| Free, closing at 3 to 6, 6 to 9, 9 to 12, over 12 m/s | 1.7; 1.7; 1.7; 1.9 | .7; 1.1; 1.6; 2.4 |
| **Opponent within 1.5 m; 1.5 to 3 m; over 5 m: stays on it** | **3.3 ±.3; 2.5 ±.2; 1.7** | 1.5; 1.2; 1.1 |
| Kept with an opponent within 3 m: theirs 1 s on | .18 ±.02 (258) | .13 ±.02 (225) |
| The same, 3 to 5 m | .09 ±.02 | .04 ±.01 |
| **Cut out: his side has it 1 s on; the other side** | **.60 ±.02; .10** (430) | **.65 ±.03; .10** (297) |
| Leaves at over 8 m/s with an opponent within 3 m; 3 to 5 m; over 5 m | .52; .37; .11 | .20; .15; .06 |

**A stretch costs real men almost nothing.** Nor does the way they run, and the speed of the ball hardly does. Of real balls that would have gone by .8 to .9 m from a man's middle .88 are touched, 1 to 1.2 m .71, 1.2 to 1.5 m .46 (.96 and more under .8 m). So a leg's reach of .9 m isn't too long either.

**The detailed engine says the same about speed, rating and body direction. Full stretch it doesn't test.** Run with `ball/strikes.py` (`touch_spread`, composure 75) on the body of `native/physics/receiving.cpp`, a ball along the ground .15 m aside of a standing man; the scripts were for this once and aren't kept, so take it as provisional. The share of a ball's speed that stays on it, middle value of 40 tries at 6 and 11 m/s: first touch 40, .21; 75, .08 to .09; 95, .04. The practice pitch: .17, .09, .05. Turning the man by 45, 90, 135 or 180 degrees leaves it at .07 to .10. It has no cushion at full stretch to copy: a man there receives only a ball that comes onto his body, up to about .3 m aside. So what a stretch costs rests on the 138 real touches alone. A touch made worse by stretch or by body direction would have been made up.

**So the earlier reading was wrong.** It rested on 36 real and 42 of our own balls (.67 and .93). With 430 and 297 the gap is gone.

**A man close by is what costs,** and the detailed engine has a term for it that the practice pitch leaves out: up to a quarter more spread at composure 75. Tried on a copy: with an opponent within 3 m the ball is theirs within 1 s as often as before (.14 of 203 beside .13 of 187, the same 40 matches). Twice the spread, a made-up size, changes that no more (.14 of 196). Left out: it would add code whose effect nobody could check.

**Told:** our men take the ball .36 m earlier than real ones, who let it come unless they are hurried. With nobody near it costs nothing.

**The risk of a touch under pressure.** About right from 1.5 m on. Under 1.5 m he may be a little too sure (.06, two standard errors), which these numbers can't settle; it stays open and nothing is taught:

| Opponent, m | He expects to have it still .45 s on | He has (64 matches) |
|---|---|---|
| under 1.5 | .91 | .85 ±.03 |
| 1.5 to 3 | .94 | .95 ±.02 |
| 3 to 5 | .96 | 1.00 |
| over 5 | .99 | 1.00 |

Afterwards he is too sure of his pass, but as much so when he plays it first time (within 1.5 m: expects .94 and .69 come off under control, .89 and .55 first time, 22 balls). So that doesn't tip him towards the touch. Making him fear it more than it costs would be a false belief put in to reach a share. **Playing it first time under pressure stays open**, and neither the touch nor its risk is the cause.

**Found on the way: our men don't arrive with the ball.** At the moment of the touch, of opponents within 5 m .65 of real ones close at over 3 m/s, ours .34 (1,120 and 705 cases); within 3 m they come at 3.2 ±.1 and 2.0 ±.2 m/s on average. That isn't why ours seldom play it first time: they do so .22 of the time when a man within 3 m comes that fast and .20 when he hardly moves. Not looked into yet (8.4, 3.1).
