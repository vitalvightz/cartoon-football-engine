# Step 4 To 5 Transitions

Historical evidence migrated from [PLAYER_INTELLIGENCE_ORDER.md](../../PLAYER_INTELLIGENCE_ORDER.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PLAYER_INTELLIGENCE_ORDER.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

## Going forward after winning it deep (8.2, a narrow piece of 2.3)

Approved by the user on 28 December as the next dependency; nothing else of step 5 is. Checks F1 to F8 in `BENCHMARKS.md` (case-specific check index).

**Is the ball really the cause?** We took 286 real moments of winning it 15 to 45 m from our goal and let ours play on from exactly there. 3 s later, where both still have it (144):

| Men behind the ball | |
|---|---|
| Real men, real ball | 5.2 |
| Our men, real ball | 4.7 |
| Real men, our ball | 3.1 |
| Our men, our ball | 2.5 |

So about four fifths of what is missing is where the ball is, one fifth where the men are (they go up 2 m too far). In our own whole matches it is not enough by itself: see what is left.

**What he thought.** With a man within 3 m he took turning back for as good as going on. He pictured that man 3.5 m away once he had turned; in real matches he was 2.5 m away. He believed that everybody carries on as they were going, so turning shook them off.

**Mended:** men near him come along when he goes another way than he was heading, about .5 of that way from 1 m off, .3 from 5, .1 from 14 (`COMES_ALONG`, 16,000 real moments, fitted to four matches, as good on the three kept aside). Nothing tells him to go forward. He turns back in .05 of real passers' spots now, .13 before, and picks the real passer's mate as often as before.

**Tried and left out:** the other wrong belief, that beating men far from goal is worth almost nothing (above). Real sides reach the box from 45 to 90 m out .15 of the time with all ten in the way and .40 with two to four beaten (196 moments); from 80 m he says .0062 and .0064. With it mended, the ball gets as far in 7 s from those 286 moments as real sides take it. But it changes how every man on the pitch values every moment: he picks the real passer's mate no more often, goals double (12.4 a side in 90 minutes, 6.2 without it, real 2.1), and men run 17.4 km. It belongs with attacking through midfield and the defending against it, in the rest of step 5. (Mended in another way since: "Moving the ball up through midfield".)

**What is left:** the ball goes 1.4 m up in 3 s, real 7.2. **In our own matches too few men are still behind it when it is lost deep: 3.1, 3.0 before, real 6.0** (measured for #95; the later figure, 3.3, is in "What remains of step 4"). So the ball explains the gap in the same moments as real men, but going a little further forward doesn't close it. Men goal side stay 3.1, real 5.5: attacks still come too fast through midfield. A man who runs back for a loose ball was seen to glide on for 3 s before he turned. Men run 12% more than before.

## What remains of step 4

Looked over on 29 December 2026, with the offside work in. The question for each: is it a fault in defending itself, or does it come from a layer that isn't finished? **Against real attackers and the real ball, our unfinished attacking can't be to blame. In our own matches it can.**

| What is left | Against real attackers | In our own matches | So it belongs to |
|---|---|---|---|
| **The nearest man isn't between ball and goal** (3.1, 8.4) | **.62, real .78**; somebody in front of the ball within 5 m .24, real .36; the second man .65, real .74 | .53 to .60, real .81 | **Looked into on 29 December, no one cause found: see below.** Again with step 5 |
| Too few men goal side; F3, men behind the ball when it is lost deep (3.7) | 6.4, real 6.8: nearly right | 3.3, real 5.5; F3 3.3, real 6.0 | Mostly step 5: where the ball is lost and how fast attacks come (2.2, 2.3, 2.4, 2.8). F3 stays open |
| The last man hangs back; the line steps up too little (3.4) | .27, real .16; .4 m in a second, real 1.0 | as many stay back as in real sides | Small; with 2.6, step 5 |
| The teamwork rating (10.1) | | **Checked on 29 December: see below.** At 40 he is 3.3 m out about a mate he hasn't seen for 3 s, from 75 up 2.95 | Done for step 4; the rest with 3.3, 3.6 and 7.4 (step 6) |
| Tackling: rating gap (D13), too few won (9.2) | | 13 won, real 26 | Step 8 and the detailed body, as agreed |
| Runs too much; offsides | about right among real men | 15.4 km, real 13.4; 3.3, real 1.7 | See "Knowing the rules" |

### How the nearest man gets on the wrong side: looked for, not found

Chosen by the user on 29 December 2026: count how he gets there first, change one belief only if a clear cause shows, and if none does, close it with that written down. **None did, so the brain is as it was.** 836 real attacks, ours defending against the real attackers and the real ball, and 48 to 64 of our own matches.

**What is really wrong, and what is the measure.** Move the real men smoothly by 3 m each way, and they are goal side .70 of the time, not .79. A real dribble was made to go round somebody else, so played back it goes past whoever stands a little differently. That is about half of our gap in D2 and D3. Two counts don't have that trouble, and show a real fault, the same in both halves of the matches (`practice.replay FOLDER closing` prints them now):

| | Real men | Ours, same attacks | Our own matches |
|---|---|---|---|
| Men within 5 m of the ball on the wrong side of it | .23 to .26 | **.44 to .45** | 1.05 at 15 to 30 m from our goal, real .51 |
| Two of ours within 2.5 m of each other, both within 12 m of the ball | .04 to .07 | **.25 to .27** | .22, real .07 |

**What it isn't:**

| Asked | Answer |
|---|---|
| Which way did he get there? | Every way is up, none by itself: the ball passed beyond him .15 (real .10), run past close by .06 (.03), carried past further off .06 (.02), never goal side .07 (.04), went past it himself .03 (.02) |
| Does one reason send him? Each taken away in turn: hurrying the man, holding him up, winning it, looking after their men; and leaving his place made twice as dear | Nearest goal side stays .59 to .63 |
| Is it seeing late, or the price of running? | .61 and .60 |
| Is being in the ball's way worth too little to him? | About right: .19 thousandths of a goal a metre, real .20 but very unsure (± .37) |
| Does he think two in one place is as good as two apart? | No: 45 to 90 degrees round from his mate is worth clearly more to him |
| Then does he not think of those spots? By the ball he thinks of the same two as everybody | Two more beside the man: no change (.61, side by side .28). Dropped |
| Does he not picture the mate who goes? | Pictured: no change against real attackers (.61, .27), a little less side by side in our own matches (.18, was .22). Dropped, for the second time |

**What it looks like.** Watched, and looked into their heads at 307 such moments: men side by side aren't going to the same spot. Each is making for one about 5 m from where the other will be. They are beaten already and run back the same way. In our own matches they are beaten more often because attacks come faster at fewer men: 30 to 45 m from our goal the ball comes on at 16 km/h, real 9, with 5.5 men goal side, real 7.4. That is a reading, not proven, and it doesn't explain the doubling against real attackers.

**Look at it again** with 2.2, 2.3, 2.4 and 2.8 (step 5), by the two counts above rather than D2 alone. D2 to D4 stay failed and their limits stay as they are.

### Teamwork: what it was, and what it is now

It was only a sense of duty: a man with more of it kept his place a little better and ran more. He understood his mates no better. The understanding was already there, though, and not rated: of a mate he hasn't seen for a while, he thinks of where that mate's job puts him. Seven of ten mates are out of sight for over 3 s, so it matters. **Now teamwork sets how much of that he uses.** Nothing new is given to him, nothing but his own picture changes, and players at 75 and up play exactly as before. Checks T1 to T7 in `BENCHMARKS.md` (case-specific check index).

**What it doesn't do yet:** he covers a mate's gap, and leaves a job to a mate, from what he sees, whatever his teamwork. Reading what a mate is about to do is 3.3, 3.6 and 7.4 (step 6), and a man above 75 has nothing more to gain until then.

**The pieces planned for step 4 are built, but it isn't solved.** These still fail and stay open on purpose: goal side (D2 to D4), men behind the ball when it is lost deep (F3), the tackling gap (D13).

**First two tasks of step 5, approved by the user on 29 December:** getting back together after losing it (2.7 with 2.2), and the first seconds after the ball changes sides (2.7, 2.8), below. The third, moving the ball up through midfield (2.4), approved the same day, comes after those.

## Getting back together after losing it (step 5, first task: 2.7 with 2.2)

Asked by the user on 29 December 2026: first count where the missing men are, whether they see the danger, and why each man's choice doesn't add up to a side that gets back. Then, chosen by the user the same day, what follows from it: the first seconds after losing it. Checks G1 to G6 in `BENCHMARKS.md` (case-specific check index). 14 real halves beside 64 of our own matches.

**Where are they?** Ahead of the ball already when it is lost. Only deep in our own half, 15 to 45 m out: 3.1 behind it, real 6.4 (every loss, own matches of 150 s), the side's middle 39 m from goal, real 30. Lost in midfield (45 to 70 m) it is 6.7, real 7.2; lost up front we have as many as real sides.

**Do they see it?** Yes. .83 know within .3 s and .90 within .6. .63 choose to go back within .3 s, .79 within 1 s, and then they run back at about 14 km/h, real men 6 to 10.

**Do they fear it beforehand?** Each man counts on 8.0 of us being in the way after a deep loss when 4.2 are. In truth it is 3.5 a second later and 2.7 after 3 s. Real sides that start with 4.4 stay at 4.3. He gives the winner 1.5 s to settle it (`SETTLES`) and a mate time to hold him up. That looked like the answer. **It isn't:** how dear the loss feels to him tells what came of real losses as well as anything we tried instead (log loss .340 against .340), and with the 1.5 s taken out 3.1 men are behind the ball, 2.9 with it: chance. Tried again after the mend below: no better, and he loses it more. Left as it is.

**Why it didn't add up: nobody could have seen it coming.** With few men behind him and nobody near, a real man loses the ball within 2 s in 1 or 2 of 100 moments, ours in 3 to 5. About one in three of the balls lost deep had rolled away from the man on it. **That was the pitch, not the brain.** When he turned, his foot sent the ball off as fast as he had been running the other way, and it was gone before he was round (.43 of turns over a quarter). His own idea, that turning takes time but the ball stays with him, was right. `World::dribble` now sends it only as fast as he already goes that way. One line; the brain is unchanged.

| | Real | Before | Now |
|---|---|---|---|
| Of 100 moments on the ball deep: lost within 2 s with 3 or fewer behind it | 2.8 | 4.7 | **2.5** |
| Ball gets away from the man on it, a side in 90 minutes | 10 to 30 | 111 | **29** |

**So being caught short is no longer commoner than in real football.** The average, F3, still is 3.2 and real 6.0, for another reason: real sides have 6 or more behind the ball in .16 of their deep moments, ours in .06. Pinned back like that, they win it, hook it away and lose it again, half of their deep losses within 3 s of winning it. Those losses, with everybody home, make the real average. Ours are seldom pinned back, because attacks on our pitch run through quickly instead of settling in front of a full defence. So F3 can't be mended by men staying behind the ball, and shouldn't be asked to.

**What is left, and what it waits for:**
- **After a loss the other side keeps it too easily.** With 4 to 6 men behind it in both, 3 s later it is still theirs .81 of the time, real .52; it comes 14 m nearer in 4 s, real 3; and of our 4.5 men behind it 1.5 are left, real 4.8 of 5.0. The mend didn't change this. Watched side by side, the men behind it are there in number but not in depth: ours stand in a flat row 5.0 m behind the ball, real men 7.4, the last one 9 and 12 m (55 and 161 moments). One second later the ball has gone past the row. And nobody wins it back or slows it down. Whether the row or the missing challenge comes first wasn't known yet; see the next section. This is 2.7's other half, winning it straight back, with the tackling gap (D13, step 8) as part of it.
- **Our sides seldom defend settled with everyone home** (2.3, 2.4, 2.8: attacking through midfield, and the defending against it). Goal side (D2 to D4) waits for the same.
- What he counts on after a loss is right as a price and wrong as a picture. Look again when 2.2 is built.

**Tried and left out:** no time to settle (`SETTLES` 0), before and after the mend.

## The first seconds after the ball changes sides (step 5, second task: 2.7 and 2.8)

Asked by the user on 29 December 2026: why nobody wins it back or slows it down, and why our defenders stand higher than real ones before the ball is lost. Is it one man's wrong judgement, or a side that can't yet do something together? Checks H1 to H7 in `BENCHMARKS.md` (case-specific check index). **The brain is unchanged.** Two beliefs were tried on a copy and left out.

**They get too high by running up the moment they win it.** At the loss (25 to 45 m out) our back four are 7 m higher than real ones, 31 m from goal and 23. Part of that is which balls get lost: real sides lose many while pinned back. With the ball in the same place for as long, ours are 1 to 4 m higher. From 286 real wins, everybody starting where the real man stood:

| After winning it 15 to 45 m out | Real, 2 s; 3 s | Ours, 2 s; 3 s |
|---|---|---|
| Ball has gone up, m | 4.5; 7.2 | .8; 1.0 |
| Back four have gone up, m | .6; 1.4 | 2.2; 4.2 |
| Men behind the ball (4.4 at the win) | 5.2; 5.3 | 3.7; 3.3 |

A real side sends the ball up and then follows it. Ours run up and the ball stays. That is also the flat row: lose it now and they are level with it.

**What each man thinks.** He goes up for his place alone: it is 11 m further on, and he sees nothing else to gain by it (.00002 goals, his place .002 to .005). Is the place wrong? No: real men make for the same one (share .8 at first, 1.0 from 2 s on). **The hurry is.** While the ball stays put, a real side makes up .22 of the way in 3 s just after winning it and .24 just after losing it, .41 to .47 later on; ours .46 and .47 from the first moment. A side that has just won it still has it 6 s later .63 of the time, .79 once it has had it 12 s. Real men seem to wait and see. Ours take it for certain.

**Given that doubt, on a copy** (his place for if it goes back counts too, by that chance, nothing fitted to where men stand):

| | Before | After winning it | After losing it |
|---|---|---|---|
| Back four go up in 3 s after a win, real 1.4 | 4.2 | **2.9** | |
| Way back made up in 3 s after a loss, real .20 | .30 | | **.22** |
| Ball up 7 s after winning it deep (1,144 starts each), real 17.5 | 8.6 ± .8 | **5.6 ± .8, worse** | 11.4 ± .8 |
| Won back within 5 s in their half, real .45 | .20 | | .19 |
| Shots; offsides, a side in 90 minutes (128 matches) | 39 ± 3; 3.3 | | **48 ± 3; 6.0, worse** |

(The middle column is both halves together, 48 + 48 matches: km 13.3, was 14.9, real 13.4; after a deep loss still theirs 3 s later .71, was .83, real .52. The last is the second half alone.)

**So one man's judgement is wrong, but mending it alone makes the side worse.** Our sides live off running up at once, for the ball isn't played up to men who are already there. Take the hurry away and the attack stops; and with men hurrying back less, nobody is there to win it, so shots come through. The missing piece is the side's: **moving the ball up through midfield, with men near it.** The same shows where it is lost high up:

| Lost 60 to 95 m from our goal | Real | Ours |
|---|---|---|
| Won back within 5 s | .45 | .20 |
| Our men within 10 m of it; second nearest, m | 2.2; 9.0 | 1.4; 12.8 |
| Our men level with it or ahead | 2.8 | 1.7 |

Near our own goal we win it back about as often as real sides, .44 and .48. The nearest man is as close as a real one everywhere. The second and third aren't there, because we attack with too few men around the ball. That isn't a belief about pressing.

**What waits for what.** The doubt about a ball just won came back with the next part. The doubt about one just lost still waits: by itself it let both sides in more easily. The tackling gap (D13) stays with step 8.

## Moving the ball up through midfield (step 5, third task: 2.4)

**What we saw.** From 286 real moments in which a side had just won it deep, real sides had the ball 17.5 m up after 7 s, ours 8. Real first balls go over 5 m forward .56 of the time, ours .31, though mates were free.

**What he got wrong.** In real passers' shoes he knows well how likely each ball is to come off, and what losing it costs. What it *brings* he had wrong: a ball 15 to 30 m up is worth twice as much as one sideways in real matches, and the same to him. He counted every opponent who could still get back in time as in his way, so beating men far from goal hardly mattered.

**What is true.** 6,184 real moments over 35 m from goal: men with 1.5 s or more to spare tell best whether a side gets to the box within 30 s. A man who only just gets back holds it up little. Each one fewer makes it about a tenth likelier.

**Mended, two beliefs:**

- far from goal he counts those men (`IN_GOOD_TIME`, `EACH_MAN` in `worth.cpp`). It fades out towards goal, where the worth by shots counts most: with five in the way and three of them in good time, 1.44 times at 60 m, 1.12 at 20 m;
- a ball just won may go back, so for the first seconds a man's place for that counts too, by its chance (`BACK_AGAIN`, `SURE_BY` in `think.cpp`). This is the doubt left out in the part before. Without the first mend it held the ball back; with it, it stops everybody running up at once.

Nobody is told to play forward, run or stay.

**What came of it** (checks J1 to J8 in `BENCHMARKS.md` (case-specific check index)): the ball is 18 m up after 7 s. First balls go forward .45 of the time and back .14 (real .15). More men are goal side, 3.4 (before 3.1, real 5.5), and 2 s after losing it deep 2.7 men are behind the ball (before 2.0), with no change to defending itself. Shots, goals and offsides are the same within chance.

**What the version left out of #95 did wrong.** It raised the worth for every man beaten, near goal and far, and by his old count. Goals doubled. This one counts who is really beaten, and matters less and less near goal.

**What is left:**

- The back four still go up 3.6 m in the first 3 s (before 4.2, real 1.4).
- In the middle third he now goes forward too much: his balls go 5.8 m up (real 1.7). Looked into the same day: next part.
- Running 15.6 km (before 14.6, real 13.4). Not eagerness: put among real men, ours run no more than before. The ball goes up and down more.
- Goal side (D2 to D4) and F3 stay open. Both moved the right way.

## Why he goes forward too much in midfield (step 5: 2.3, 2.5)

Asked by the user on 29 December 2026. **No one wrong belief found, so his choosing is unchanged. One fault found on the way and mended: how he goes to meet a pass.**

**What we saw.** A man 40 to 65 m up gets the ball in settled play. Real: 942 moments. Ours: carried on from those same moments, and beside it 175 such moments from our own whole matches.

| | Real | Ours, carried on | Ours, whole matches |
|---|---|---|---|
| Plays it after, s | 1.2 | .6 | **1.5** |
| First ball over 5 m up; over 5 m back | .43; .30 | .66; .12 | .85; .04 |
| In the air | .11 | .30 | .41 |
| Still theirs after 6 s | .73 | .53 | .58 |

**So he is not in a hurry; he goes forward and long too often.** (Corrected the same day.) Carried on from a real moment he gets the ball already under control and knows where everybody is, so he plays it at once: with nobody within 12 m .41 of ours had played it after .4 s, .02 of real men. In whole matches nobody of ours does. The "1.0 s (real 1.7)" of the part above came from the same kind of test. Don't read time on the ball from it.

**Why he goes forward: here it pays.** From the same real moments ours get the ball under control in their box within 25 s .38 of the time, real sides .09, and it comes back into our box .08 (real .02). So he isn't wrong about our own matches. **Our sides don't stop an attack through midfield**, which is the team's unfinished defending. Making him more careful would hide that.

**What it is not:**

- *Thinking too much of going forward.* Counting which box the ball is next brought into under control within 30 s, 811 real balls from there, lost ones too: 15 to 30 m up brought about three times as much as sideways, and he puts those same balls about level. (J1 is another count, only what having it is worth once a ball has come off, from everywhere on the pitch: real 2.0 times, his 1.5.)
- *Misjudging chances in real football.* In real passers' shoes he says .91 along the ground and .57 in the air; .94 and .53 came off.
- *His eyes.* Seeing everything, he goes forward as often (.69; as he sees, .66).
- *Mates setting off late.* They set off about as fast as real ones. Counting it changed his choices only a little (.62).

**Also open: balls in the air come off too seldom on our pitch,** .28 forward, real .54. With an opponent nearer as it drops, real mates still end up with it .39 of the time, ours .05: on our pitch the nearest man simply has it. Heading and second balls are step 7. A simple header rule did not mend it when tried in step 3, so this is only partly understood.

**Found on the way: how he meets a pass (7.1, 8.5).** Suspected since step 2. In 3,181 real passes and ours, measured the same way: when a mate has less than .4 s to spare, real ones come off .83 of the time, ours .62. He ran to the first spot he could just reach, so any delay made him miss and the ball rolled past. Real men leave themselves about .35 s. Now he runs to where he is surest to have it, in good time and before any of them, by his own picture and doubt (`chase` in `think.cpp`, no new number). Close passes come off .68; passes in all as often as before (K1 to K5 in `BENCHMARKS.md` (case-specific check index)).

## Winning it back high up (step 5: 2.7)

Asked by the user on 29 December 2026. **Two wrong beliefs found and mended. Our side stands closer to the ball and wins it back more often (.28, before .19, real .44). What is left lies mostly in how a ball is won on our pitch.** Numbers: L1 to L8 in `BENCHMARKS.md` (case-specific check index), third run.

**What we saw before any change**, in a first look that also counts balls their keeper gets (989 real losses in the other half beside 308 of ours; L3 leaves those out): ours again within 5 s .40 and .17. Mates within 10 m of the ball 2.0 and 1.2. Once the ball has been up there for 6 s a real back four stands 13 m behind it, ours 28.

**Two beliefs that were wrong:**

- *Being near the ball brings nothing.* He knew that a lost ball costs less with mates behind it, not that a ball lost with mates beside it is often won straight back: .27 of 1,627 real ones with nobody close, .59 with several. So nobody saw a reason to come up. The one with the ball didn't see either that losing it far from everybody is worse. Now each man who can be there within 2.5 s counts (`left_to_them` in `worth.cpp`). Nobody is told to press or to come close.
- *His place with the ball.* It was the average over every moment, men still running up included. Taken while the ball hardly moves, as was done for the place without it, it is 3 to 6 m further up in the other half.

**Why the first version took the ball up less** (asked by the user, 29 December, 12:51). It was the passer's judgement, not where his mates stood: with the new belief only for men without the ball he went up as before. He **overvalued near support**. A moment's worth adds up all the balls he could play from it, and each of them, even one sure to be lost, was credited with what it is worth to win it back. A ball sideways or back from deep looked twice as good as before, one 15 to 30 m up nearly so (5.7, before 3.0), and a high one no better than before (2.1 and 2.2); what came of 1,875 real ones doesn't bear that out. Now only the ball he has counts as one to win back. His judgement then fits those real balls better than with the fault, and better than before this work in two of the three parts of the pitch, the same in the third.

**What came of it, before and now:** mates within 15 m 1.0 and 1.3 (real 2.1), the back four 28 and 24 m behind the ball (12.8), 7 s after winning it deep the ball 21 and 20 m up (17.5). Given a real passer's place he picks the same mate .38 of the time (before .34).

**What the fault had made look good.** The first version seemed to mend the hurry in midfield as well (first ball forward .59, before .79). Most of that was the fault: now .75. So "why he goes forward too much in midfield" stands as it was. Mates came closer with it too (1.5).

**The price:** 5% more running, all of it from the new place, and about 3 more goals a side. The place is what real sides do. Likely they run to it too soon each time the ball changes sides, which is the doubt that is still missing (2.8). Forward balls of 15 to 30 m are still valued a little too low (J1).

**Left open on purpose, and where each belongs** (user, 29 December: note them, don't tune them away):

| Difference | Now | Real | Looked at again with |
|---|---|---|---|
| Running, km | 17.1 | 13.4 | 2.8, doubt right after the ball changes sides (step 5); then tiredness (10.3, step 8) |
| Goals, a side in 90 minutes | 11 | 1 to 1.5 | defending as a whole team (2.6, 2.7, step 5); then the keeper (4.1, step 7) |
| From midfield, first ball over 5 m up; high | .75; .34 | .43; .11 | 2.3 and 2.5 (step 5), once our sides stop attacks through midfield |

**Why it still isn't won back as often as in real matches.** In .56 of real losses up there nobody clearly has the ball for a while, and .52 of those are won back; on our pitch that is .10. An opponent who cuts a pass out nearly always has it under control at once. On a copy of the pitch where fewer cut-out balls stick, the brain before won back .24 (.20 on the pitch as it is) and the one now .30 (.24). So standing closer does pay, and pays more once balls come loose: **not a wrong belief about winning it back.** What it is instead: [the next part](BALL_AND_MOVEMENT.md#why-a-cut-out-ball-is-under-control-at-once-the-practice-pitch-not-the-brain). Also: .40 of our losses end with their keeper, saved shots and caught crosses, real .10; and the man who won it finds a mate with his next ball .74 of the time, real .51.

**Tried and left out:**

- The new place alone: men stayed 5 to 6 m short of it, for nothing told them that being there was worth it.
- Counting a ball won back as worth as much as having had it all along: it comes back some 15 m further down and is soon lost again, so .4 of that. Counting it in full, men kept the ball for 4 s.
- Counting on winning it back for every ball he could imagine, or for every pass but not for the spots on the ground: near support overvalued, 12 m up after 7 s in both.
- Making cut-out balls come loose with a made-up share: only to test the cause. How often a ball sticks should come from its speed, height and how he meets it, set beside real ones.
