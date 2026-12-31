# Ball And Movement

Historical evidence migrated from [PLAYER_INTELLIGENCE_ORDER.md](../../PLAYER_INTELLIGENCE_ORDER.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PLAYER_INTELLIGENCE_ORDER.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

## Why a cut-out ball is under control at once (the practice pitch, not the brain)

Asked by the user on 29 December 2026, with one condition: no made-up share of balls that come loose. **Three causes. One is a fault in the pitch and is mended; the other two are skills not built yet.** Checks N1 to N8 in `BENCHMARKS.md` (case-specific check index). The brain is unchanged.

The other side's first touch of a ball we lose in the other half (776 real, by position data 5 times a second):

| | Real | Before | Now |
|---|---|---|---|
| Has it under control at once | .29 | .85 | .80 |
| Meets it over .5 m up; over 1.5 m | .50; .34 | .23; .10 | .25; .09 |
| Over 1.5 m up: under control at once (14 of ours) | .00 | .71 | .64 |
| On the ground all the way: under control at once | .46 | .87 | .80 |
| Ball leaves him faster than 6 m/s | .64 | .31 | .32 |

1. **Out of the air: a fault in the pitch, mended.** He could take a ball at head height from .9 m away and keep it. In the detailed engine it comes off his head, chest or thigh (0 of 144 kept at once). Now a ball above the knee has to come to him, and leaves by the detailed engine's own numbers. A chest or thigh can give with it, better with a better first touch; a head can't.
2. **Along the ground: no fault.** At 7 to 13 m/s the detailed engine too has the ball under control at once .83 to 1.0 of the time at first touch 75, .58 to .83 at 40. In .58 of the real cases the ball leaves the man at over 6 m/s straight away, faster than a poor touch gives. The likely reading is that he clears it or passes it on first time; position data can't show what he meant. Our man can't picture that: every ball he gets he first brings under control. **An option missing in his head (8.2).** A share of failed touches would have hidden it.
3. **We lose fewer balls in the air.** Real men jump and head it away (.27 of first touches over 1.9 m up). Ours can't jump or aim a header yet (step 7), and play fewer high balls that are contested.

All 64 matches of ours give only 140 and 157 such balls, so before and now differ by no more than chance. The few over 1.5 m that he still has at once drop beside him off his chest or head, where he can reach them.

**So the mend alone hardly moves the .56 "nobody clearly has it"**, as foreseen in N6. That number should come closer when 2 and 3 are built, not before.

**What the mend did change, before and now:** at his head he kept 17 of 17 high balls, now 0 of 8, at chest or thigh 12 of 12. High passes from real moments come off .71 and .62 of the time (real .65, he expects .61): he used to be better on our pitch than in his own head. Goals 8.3 and 10.1 a side over 256 matches, within chance (one standard error 1.1), but the wrong way; offsides 2.9 and 1.9. A likely reason for the goals, not checked: nobody can head a ball away from goal yet, so what comes off a body there stays there.

**Computing cost was over the limit** when this was merged (#115): 115% to 118% of the tenth version, limit 110%. It was the brain already merged, not this mend. Brought down to 99.5% afterwards with play exactly the same: `BENCHMARKS.md` (case-specific check index), "Computing cost cut with play unchanged".

**Still open:** when it comes off one of ours, the other side gets it more often than we do. Nobody yet reads where a ball will drop off a body.

## Playing a ball first time (8.2)

Approved by the user on 29 December 2026. Checks S1 to S9: `BENCHMARKS.md` (case-specific check index), "Playing a ball first time".

**The gap:** real men play about .31 of their balls away as they come, .45 of the low ones with a man within 3 m and .04 with nobody within 8. Ours had to bring every ball under control before they could think of anything else.

**What he can do now.** While a ball is on its way to him he pictures the moment it arrives: what he could do with it there and then, beside having it under control .45 s later with everybody that much nearer. He knows he will be less exact, the more so the faster it comes and the worse his first touch. He leans towards bringing it down, and it takes the usual doubt to change his mind. When he means to play it, he sets his feet for it. Nothing tells him when he should.

**What came of it:**
- With the same pass, a man 1 m behind him makes him play it first time 67 times of 96; with nobody near he never does.
- In whole matches the slope is right but too flat: 1.9 times as often with a man within 3 m as with nobody within 5. We asked for 2 (S3 fails), and real men are nearer 5.
- The better his first touch, the truer the pass, and with a rating of 40 he does it less (.07 of his balls, .10 at 75).
- Cut-out balls are under control at once a little less often: .72, before .77, real .29. Most of that gap is heading and clearing, so step 7.

**What it brought to light: he is too sure of his passes with a man on him.** In our own matches, with a man within 1.5 m he expects .92 of his ground passes to come off, and .62 do; at 1.5 to 3 m .93 and .78; with nobody within 8 m .98 and .91 (6,551 passes under control, 320 matches). The version before had it too (.94 and .66 within 1.5 m), so first-time play did not bring it in. In real passers' shoes he is about right (.91 and .94), so it is not how he judges a pass in general. It makes bringing the ball down under pressure look safer than it is, which may be why S3 is too flat; that is not proven. Not mended here: it belongs to every pass, not only to first-time ones. Looked into next, below.

**Not built:** clearing it anywhere to be rid of it, volleys, headers (step 7).

## A body in the ball's way (8.1, 8.2)

Approved by the user on 29 December 2026: why is he too sure of a pass with a man on him? Checks V1 to V7: `BENCHMARKS.md` (case-specific check index), "A body in the ball's way".

**Real passes fail under pressure too.** Counting every pass, also those stopped at once: .70 come off with a man within 1.5 m, .99 with nobody within 8. In those real spots our man was right at every distance but the nearest, where he expected .80 of passes of which .64 came off.

**The wrong belief:** he only thought of men who could get *to* the ball. One who already stands where it is going didn't bother him, so he hit it straight at men a metre away. Now he asks whether somebody will be standing there when it comes by, as far as he can tell, for low balls and for the first 4 m of high ones.

**What came of it:** passes that hit a man at once .54 to .22 a match; low passes that come off .78 to .82 (real .91). Under pressure he plays more high balls, as real men do.

**Not solved:** with a man on him he is still .23 too sure, .27 before, too small a change to prove (V3 fails). The rest is lost at the other end: an opponent beats his mate to the ball, nearly as often when the nearest man to the passer is 3 to 5 m off. He also plays it first time less under pressure than before (V5: 1.6 times, 2.4 before), and the mate a real passer chose is a little less often among his first three (.73, .75 before; V4 fails by a hair).

**Not built:** own mates in the way. **A shortcut:** *when* the ball comes by a man is worked out from where he stands now; *where* he will be by then does count his running. In 10,867 real cases that comes to the same on average (.087, exactly .084), but it is over .1 out in one of ten.

## Why opponents beat his mate to the ball (6, 8.3)

Approved by the user on 29 December 2026: keep the passer's judgement apart from the receiver's intelligence and his body, and don't chase the real share of passes. Checks W1 to W8: `BENCHMARKS.md` (case-specific check index), "Watching the ball that is coming to you".

**Three men, three answers** (2,003 real ground passes beside ours):

- **The passer** aims about as real ones do, but plays twice as many balls an opponent could be first to: .083 of them, real .044. That is the next question.
- **The receiver** is the biggest part. Where no opponent could be first, .973 of real passes came off and .887 of ours, before the mend. His legs, and how he picks where to run, are good enough: when everybody sees perfectly, passes come off as often as real ones.
- **The opponent** who can be first gets the ball .67 of the time, in real matches .41. (First written as .6 to .8 beside .25 to .39: the real kicks were timed wrong.)

**The wrong belief:** he looked at a ball for how near it was *now*. With a pass on its way from 20 m he looked at other men instead. Now a free ball that he reckons he will meet before his mates matters to him as much as one at his feet. No new number, and the same for a man who is going to cut it out.

**What came of it:** his eyes are within 41 degrees of a pass coming to him .85 of the time, before .67 (real about .8). Passes no opponent could be first to come off .903, before .891, over 384 matches: small, and W3 fails on the 128 it was to be counted on. All ground passes .84, before .82, real .91.

**What it costs:** he knows less well where the others are when the ball comes (mates 2.3 m out, 2.0 before), because he looks round less while it is on its way. That is a real trade and he doesn't lose by it: his next pass comes off as often. Before the kick he looks round .27 a second whatever we do here; real men more. Playing it first time under pressure stays open until he understands what a touch under pressure risks.

**Tried, no use alone:** knowing the ball's speed and direction exactly.

**Not solved:** he thinks he runs backwards quicker than he does; after a near miss he sometimes gives the ball up.

## Why opponents win so many balls they can reach (7.3, 8.1, first touch)

Approved by the user on 29 December 2026. Looked into, nothing changed. Numbers: `BENCHMARKS.md` (case-specific check index), "Balls an opponent can reach".

- **Expecting and deciding to go:** about right. Our opponents get within 1.5 m of such a ball before a mate does .58 of the time, real ones .47, within chance.
- **Contact and first touch:** first read as too clean (.67 of 36 real cases beside .93 of 42). **Wrong:** in 430 real and 297 of our own balls cut out his side has it 1 s later .60 and .65 of the time. See the next part.
- **The passer:** plays twice as many of these balls as real ones do. His judgement is right when he sees everybody (expects .58, .62 came off); about a quarter of what he is too sure of is men he doesn't see right.
- **Tried and dropped:** opponents reading the pass too early from the passer's body. Passes given away long before are lost no more often.

**Before the kick our players look round .27 a second, real ones about .44.** Looked into since: those two were not counted alike. See "Looking round before the pass".

## The first touch, and its risk under pressure (8.2)

Approved by the user on 29 December 2026. Looked into, **nothing changed**. Numbers: `BENCHMARKS.md` (case-specific check index), "The first touch beside 3,427 real ones".

- **Stretching and body direction** cost real men almost no control. Body direction costs none in the detailed engine either; full stretch can't be tested there. Speed and first touch already count, about as much as there. So there is nothing sound to add.
- **An opponent close by** does cost: about half as much again to twice as much speed stays on a real ball. The detailed engine's own term for it is small and changes nothing that can be counted here.
- **The risk of a touch under pressure:** he judges it about right with a man 1.5 m off or more. Closer than that he may be a little too sure (expects .91, .85 ±.03): not settled, left open.
- **Playing it first time under pressure stays open:** the cause isn't the touch, its risk, or how fast the man on him comes.

**Next lead (8.4, 3.1): our men don't arrive with the ball.** As it is touched, .65 of real opponents within 5 m come at over 3 m/s, ours .34. See the next part.

## Arriving with the ball (8.4 with 3.1)

Approved by the user on 29 December 2026: do our defenders underestimate the danger, react too late, or misjudge where the receiver will meet the ball? Numbers: `BENCHMARKS.md` (case-specific check index), X1 to X9.

- **None of the three as such.** They set off as soon as real ones, know the receiver in .82 to .89 of cases and the spot to about 1 m. But going to the receiver was only among the things a man weighs once the receiver had the ball. While it travelled he compared standing, his place, and steps round him, never that.
- **Mended:** if he expects to be there no later than any mate, he weighs being on the receiver, or 2 m goal side of him, as the ball arrives. No reward or push: running, his place and the men he looks after count as always, and in .70 of passes he still doesn't come fast.
- **Result:** among 21 real men and the real ball he comes fast in .30 of passes (before .21, real .35), and more so when the real man did. In our own matches .23 (before .17, real .38). Goals and shots the same over 300 matches.
- **Open:** two at once from within 10 m .18 of passes (before .17, real .13; X6 just fails). The user, 30 December: this waits for step 6, coordination between mates, unless a fault is found that can be checked by itself. Also open: the rest of the gap in our own matches.
- **Tried and dropped:** the option for everybody (two at once .29); picturing himself later (no change).

## Looking round before the pass (6)

Approved by the user on 30 December 2026: do our players undervalue information, overvalue watching the ball, or misunderstand what they need to know? Looked into, **brain unchanged**. Numbers: `BENCHMARKS.md` (case-specific check index), "Looking round before the pass".

- **The gap was mostly our own counting.** We counted looks of over 41 degrees from the ball; the real .44 a second is any turn of the face away. Counted from 20 degrees ours is .43, from 30 .36. With a man closer or further off it changes as with real players.
- **Undervalue information:** no sign of it. Sides that look round half as often again or nearly twice as often play no better, and at nearly twice they cut out fewer passes (480 matches beside 160 with both alike).
- **Misunderstand what to know:** no. He already looks most to the men his choice will hang on, and is not caught out by the ball coming to him.
- **Overvalue the ball:** a little. He fears it will be 16 to 28% further off after up to 1 s unwatched than it is in real matches. Putting that right moves almost nothing (.30 to .31), so it was left.
- **What would help is a better look, not more looks.** With everybody seen perfectly he plays it after .7 s, not 1.9, and .77 come off, not .71. How much one look teaches is an estimate (6.1); no evidence yet that it is wrong.
- **Open:** strikers look round more than most, real forwards least: the user, 30 December, leaves differences between positions until player roles are developed (step 7). Each look lasts .5 s, real .4.

## Risky passes (8.1, 6)

Approved by the user on 30 December 2026: do our players misjudge opponents' reach, make too little of what they don't know, overvalue the reward, or lack better passes? Looked into, **brain unchanged**. Numbers: `BENCHMARKS.md` (case-specific check index), "Risky passes".

- **The cause is mostly that he sees some men wrong.** An opponent can be first to .081 of our ground passes, .044 of real ones. When our players see everybody perfectly it is .048, with nothing else changed.
- **Reach:** what he believes fits real matches. On our pitch opponents cut out more of the balls they can reach than real ones do, so there he is too hopeful. The belief was left; the pitch's side of it stays open.
- **What he doesn't know:** he allows for it about right, a little too little for opponents not seen for a while. But he picks the pass that looks best, and that is often the one his mistakes flatter. Counting his doubt more would not pick out the bad ones.
- **Reward:** no clear sign that he overvalues it. Seeing everybody he takes about as many risks as real passers; in their own places a little more (.067 ±.008).
- **Better passes:** he has as many safe mates as real passers, or more. In about half of the risky ones no safe pass forward was on.
- **Which kind:** of 9.1 risky ones in 100, 1.7 are calculated risks, 3.3 he knew about but something clearly better was on, 4.0 he didn't know about.
- **Waits for teamwork (step 6):** mates who tell him about a man he can't see, and who show for the ball in time.
- **Next lead: safe passes.** Two thirds of what our passes lose beyond real ones is lost on balls that looked safe: .892 come off, real .966 (the open target W3, counted another way). With everybody seen perfectly .949.

## Safe passes (6, 8.1)

Approved by the user on 30 December 2026: why do passes that look safe fail more often than in real football? Keep errors of seeing, anticipating, striking, receiving and the pitch apart; don't improve his sight; document what waits for unfinished parts. Numbers: `BENCHMARKS.md` (case-specific check index), "Safe passes".

- **How it was sorted:** 1,452 safe passes, each replayed from the kick with one thing changed, and once with everything seen right and the mends together.
- **Striking and the first touch:** nothing is lost there.
- **Seeing:** the biggest part. If the receiver's side saw the ball exactly, .028 more would come off. People do misjudge a ball, so it stays.
- **Anticipating:** two faults that no human has, both in how he goes for a loose ball. His aim jumped between spots, so he set off slowly; and he kept backing off with a slow ball, because every spot further on looked a little surer. Mended, no new number.
- **The pitch:** after a goal everybody was put back, but nobody knew it, so the ball could lie untouched for seconds. Mended: they have a look round first. The first kick after a goal now always reached a mate (135 of 135).
- **What it did for the share:** almost nothing. Safe passes .916 to .918, real .977. The mends are right because the old behaviour was wrong, not because the number moved.
- **Still open (W3):** with everything seen right .951 come off. The rest is mostly opponents who get to more balls on our pitch than real ones do. That was looked into twice before. It waits for the body (legs, reach, contact) and for teamwork (step 6), so it isn't dug into again here.

## Attacks through midfield (2.3, 2.4; 3.1, 8.4)

Asked for by the user on 30 December 2026: why do our sides let attacks run through midfield? From 942 real moments in midfield ours reach the box within 25 s .39 of the time, real sides .09. Checks AA1 to AA9 are in the [benchmark evidence](../../BENCHMARKS.md#case-specific-acceptance-criteria-and-measurements). **One wrong belief mended, on the side with the ball. One check fails. The defending side stays open.**

- **What we saw:** ours run straight at a man in front of them (2.2 m/s towards goal with him 2 to 4 m off; real players stand off, about 0).
- **Why:** near goal he knew that a man in front gives the others time to get back. Far from goal he left it out. In real matches it cuts the chance of reaching the box by about half or more. Now he counts it there too, with the numbers he already had.
- **What it does:** 6 s on the ball is 59 m up (was 70, real 56) with 6.2 men goal side (4.4, real 7.5). The box is reached .33 of the time (was .39). More passes come off (.860 to .885, real .95), running drops from 17.1 to 15.7 km (real 13.4), shots drop by an eighth, goals stay the same.
- **What fails (AA6):** from real moments of winning it deep, the ball is up only 10 m after 7 s (was 18, real 17.5). In their own matches it is 14 m (real 17). The belief holds there too, so real players must go past that man in another way, likely with a pass or a run that ours don't see yet. That is a lead, not a finding.
- **Tried and left out:** everybody thinks he gets away much faster than his legs can (on average over play he thinks 3.9 m in .9 s and gets 2.9; from standing it is 3.5 to 4.4 and 2.3). True, but mending it alone adds 1.5 km of running, because the cost of running was fitted with the old belief. Its own step.
- **Still open, the defending side:** the man facing a runner hardly holds him up. Against the same real attackers somebody is in front within 9 m .26 of the time (real .40). When run at he thinks he will still be in front .9 s later .72 of the time, and is .36. And he wins the ball within a second .03 to .04 of the time, real .16. He weighs a tackle only against where the ball is now, not that it is coming to him. This is where most of what is left of the .33 against .09 is likely to come from; the tackling rating (D13, step 8) is not to be tuned for it.

## Why a runner gets past our defenders (3.1, 7.2, 8.4)

Asked for by the user on 30 December 2026: tell apart where they stand, what they expect, when they go in, and what the pitch lets them do. **Looked into, brain unchanged.** Numbers: `BENCHMARKS.md` (case-specific check index), "A runner and the man in front of him".

A man runs at over 3 m/s with an opponent within 2.5 m in front of him. 1.2 s later he is past him .60 of the time on our pitch, .23 in real matches. He has lost the ball .05 of the time, real .17.

- **Seeing:** not it. With perfect sight he is past just as often (.65).
- **Where he stands and what he expects:** half of it. Real men are already going back with the runner at 2.1 m/s when he is still 3 m off; ours at .9. One known reason: everybody overrates how fast he gets away, so there always seems to be time. Made to go with him (a trial, not a mend), he is passed .38 of the time. But the runner doesn't slow down, and the ball isn't won more often.
- **When he goes in:** he hardly does. Two reasons. He judges a tackle by where the ball is now, not that it is coming to him: he gives it .05, and made to go in he wins it in .14 of these meetings. And he counts the full price of leaving his place for it.
- **What the pitch lets him do:** made to go in, he wins the ball about as often as real men in these meetings. But in all his tackles he wins under half, real men two of three, and a miss leaves him standing for half a second. That is the simple stand-in for contact.
- **Tried without those two beliefs:** he goes in by himself, and the ball is lost .13 of the time (real .17). But he dives in all over the pitch: 94 won and 212 missed in 90 minutes, real 26 and 13. Not kept. With only the first belief mended nothing gets better and more tackles are missed.
- **Does it matter for attacks through midfield?** Little. From the 942 real moments the box is reached .33 now, .34 when made to go back with him, .30 when made to go in, .29 with both (each ±.02), real .09. So duels are a small part of it.

**What waits for what:** when to go in can only be judged well once a tackle comes off as often as in real football (step 8 with D13, the detailed body). Don't mend the two tackling beliefs before that. **What can be done now:** the belief about his own legs. It is wrong, it is needed to go back in time, and with it mended the box is reached .29 of the time. It needs the cost of running fitted again. Done, next section.

## What he believes about his own legs (7.2, 8.3, 8.4)

Asked for by the user on 30 December 2026. **Merged as #129 with the user's yes.** Numbers: `BENCHMARKS.md` (case-specific check index), "What he believes about his own legs".

- **What was wrong:** everybody thought he would be 3.9 m on after .9 s, and got 2.9. Most wrong from standing still and when he had to turn back. So there always seemed to be time left.
- **The mend:** he adds up what his own legs do: stop first, then gain speed, less and less. His legs are his own attributes, so a quick man and a slow man each judge their own.
- **The price of running** was set with the wrong belief, so it was set again the same way: one of ours among 21 real men should run about as fast as the man he stands in for. .0003 became .00045.
- **What it brings:** in our own matches 14.4 km a man in 90 minutes, was 15.6 (real 13.4). Goals, shots and passes hold up. Among real men he runs as they do, with the ball and without. Our defence is as long as a real one.
- **What it doesn't bring:** a runner gets past the man in front about as often (.64, was .68, real .23), and attacks from midfield reach the box as often (.32, real .09). So this belief was a small part of that.
- **Open:** a mate walks into the short pass at a kick-off (5 of 98; step 7). A few more slow balls run out of play.
