# Practice pitch foundations (Steps 2–4)

Historical and case-specific evidence migrated from the testing standard. Dates, pre-registered criteria, results, uncertainties and rejected variants are retained; they are not current status unless the [roadmap](../../MASTER_ROADMAP.md) says so. For numbered scientific sources and rated anchors see [attribute calibration](../../ATTRIBUTE_CALIBRATION.md#sources); for B1–B8, P1–P6 and current measurements see [benchmarks](../../BENCHMARKS.md); for permanent rules see [testing standard](../../TESTING_STANDARD.md).

### What a player expects (practice pitch, step 2)

**Research benchmarks**, written before the brain was changed (28 December 2026). Source: the seven real matches (`practice/convert.py`); sizes set on the first four, judged on the other three. Population: Bundesliga, so everyone is taken for a middling professional (65) with an anticipation of 75; no other rating plays a part. Provisional: seven matches, five pictures a second.
Read with care: real players **chose** these passes, so they are easier than average. E4 is the check for that.

"Wrong by" is the log loss: 0 is perfect, .69 a coin, and more than "only the average" means his guess is worse than none.

| id | What | Before | Expected | Limit |
|---|---|---|---|---|
| E1 | Ball in the air: how much too far he thinks it goes after 1.6 s | 3.1 m | 0 | within 1 m, as the pitch's own ball is (.7) |
| E2 | Air pass before it is struck: wrong by, on the three matches kept aside | 1.63 | .64 (only the average) | under .75 |
| E3 | Along the ground, the same | .28 | no worse | under .28 |
| E4 | Air passes **nobody chose**, on our pitch: what he says beside what comes off | .16 beside .49 | the same | within .15 |
| E5 | Who gets a ball just struck, in the air, kept aside: wrong by | 1.10 (.99 was written here first, by mistake) | .67 (only the average) | under .75 |
| E6 | Whole teams, 120 runs, same seeds | .304 | no worse | under .33, and no more than 10% dearer |

**Results on the final step 2 code** (28 December 2026):

| id | Result | |
|---|---|---|
| E1 | .85 m too far | passes |
| E2 | .616; says .61, really .66 | passes |
| E3 | .217 | passes |
| E4 | in the air says .59, .61 come off; along the ground .60 and .65 | passes |
| E5 | .677 (along the ground .134, was .142). Measured on the race in his head (`think.cpp`, `race`); the older numbers came from a copy of an earlier one, and the real one stood at .865 before it was mended | passes |
| E6 | distance .340 (.341, .358, .327 by batch), step 1 .304; 107% of the tenth version's time over 90 minutes | cost passes, **distance fails** |

**Weighing risk against reward (8.1, the part step 2 needs).** Written before the change, 28 December 2026. Same matches, population and split. A ball is only lost if somebody is there to take it, so his own small errors should weigh by who could punish them. These say nothing about long or short.

| id | What | Before | Expected | Limit |
|---|---|---|---|---|
| R1 | Real passes along the ground that no opponent can get to (he gives them all under .02 together): he says, beside really | .92 beside .99 | the same | within .02 |
| R2 | Real passes along the ground that would cost dear if lost (over .03 of a goal): he says, beside really | .91 beside .996 | the same | within .03 |
| R3 | What he pictures a real pass along the ground to be worth, beside what came of it | -.0027 beside .0051 | the same | within .003 |
| R4 | Along the ground, all, kept aside: wrong by | .278 | under .23 (only the average, .19, is out of reach while he can't know which ones a real player would pick) | under .278 |
| R5 | Real passes along the ground struck on our pitch, everyone starting near his own place: met by nobody within 4 s | .07 | .01 | under .04 |
| R14 | How sure a defender has to be before he goes in for the ball: the odds at which going in and staying are worth the same, with the same costs on both | .10, the least the code allows, every time | it differs with the moment | not at the least in most |
| R15 | Tackles on our pitch: how sure he was when he went in, beside how often he won it | .62 beside .32 | the same | within .1 |
| R16 | Anticipation 95 beside 35: reaction to something he had no sign of | .11 s apart | the same for both | the same |
| R17 | Anticipation 95 beside 35: out about where a rolling ball will be 2 s on, and about where a pass is going from how the kicker shapes | the 95 nearer in both | the 95 nearer in both | still so once reaction no longer counts it |
| R6 | How far out he takes his picture of an opponent to be, 1, 2 and 3.2 s ahead (one way, beside what it really is) | 0 beside .7, 1.9, 3.5 m | the same | within .3 m |
| R7 | Any pass at all, struck on our pitch from real scenes kept aside: the tenth he rates highest in the air, pictured beside what came of it (nobody chose these for him) | .016 beside .007 | the same | within 1.5 times |
| R9 | Real runs with the ball of 4 m or more, 1.4 s, that were kept (1,915): what he pictures the end of it to be worth, beside what it was. Whether he keeps it is his own choice; being tackled is counted apart | .0035 beside .0081 | the same | within a third |
| R10 | 4,218 real runs of 1.4 s: how sure he is of not being tackled, beside really; wrong by, kept aside | .74 beside .89; .40 | the same; .27 | within .03; under .30 |
| R11 | The same man still has it .8 to 2.4 s later (7,370 real moments): how hurried he pictures him, beside really | .39 to .52 beside .25 to .31 | the same | within .1 up to 1.4 s |
| R12 | A scene 2.4 s ahead, given who has the ball where (1,670 real moments): what he pictures it to be worth, beside what it was; and how much of a difference he pictures turns up | .0068 beside .0067; .7 to .9 | the same; 1 | within .001; .8 to 1.25 |
| R13 | Real men in front of the ball while it comes at them, 2.4 s ahead, kept aside: how far out he is about how far they drop, a man running with it / a pass to a mate | 2.6 / 2.5 m, 1.5 / 1.0 m too far up | 1.9 / 2.3 m, right on average | under 2.1 / 2.4 m, average within .4 m |
| R8 | Real passes: how much of a difference he pictures between two passes turns up (1 would be all of it) | .15 | more | no less |

**Results on the final code:**

| id | Result | |
|---|---|---|
| R1, R2 | .997 beside .992; .986 beside .996 | pass |
| R3 | .0026 beside .0056 | right at the limit |
| R4 | .219 | passes |
| R5 | .03 (.02 to .03 over three versions) | passes |
| R6 | the measured law is built in | passes, but it can't fail |
| R7 | .0141 beside .0062, and .0117 beside .0073 on a second draw: 1.9 times | **fails** |
| R8 | .14 | no better: his ranking of two passes is still weak |
| R9 | .0068 beside .0082 | passes |
| R10 | .88 beside .89; .27 | passes |
| R11 | .23 to .30 beside .26 to .31 | passes |
| R12 | .0074 beside .0075 (slope .95) for the same man, .0055 beside .0064 (1.11) for a mate | passes |
| R13 | 1.9 / 2.4 m; not measured again since, but nothing it rests on has changed | passes, only just for a pass |
| R14 | at the least allowed in .35 of moments, was .72 | passes |
| R15 | .46 beside .33, 54 tackles | **fails**, was .62 beside .32 |
| R16, R17 | .23 s for both; ball 2 s on out by .1 and 1.5 m, a 20 m pass by 1.5 and 5.1 m | Historical pass. The pre-kick part of R17 used the chosen target and is open again under [Step 6](MOVEMENT_AND_INTENT.md#private-pass-plans-and-observable-evidence-practice-pitch-step-6-74). |

In whole matches a side of 95 for anticipation still has no sure advantage over one of 35 (ball .53 ± .06), so the rating is checked by its job, not by results.

Balls in the air, switches of side and crosses are **watched, not aimed at**: they may go up, and by how much is for the football to say.

### Choosing for himself (practice pitch, step 3)

Written before the change, 28 December 2026. Seven real Bundesliga matches (Bassek 2025); men's professionals, compared with ours at 75. Fitted on four, checked on the three kept aside. **The user's rule: step 3 is judged by choosing. Whole-team numbers inform it, they don't decide it.** Agreeing with a real player is a check, never something to fit: his choice isn't always the best one.

**His own body.** Real players hardly ever strike a ball while still going the other way, and when they do it comes off .66 of the time, not .91. Getting turned with the ball costs them 3.2 m/s of speed a second (211 cases over 1 s; the quickest tenth 4.8). Ours can on our pitch, and don't know they shouldn't be able to.

| id | What | Real | Before | Expected | Limit |
|---|---|---|---|---|---|
| C1 | Passes struck while going over 1 m/s the wrong way | .024 (3,239; .015 to .042 by match) | .29 (369) | .02 | under .05 |
| C2 | Passes over 90 degrees from how he was moving a second before | .25 | .49 | nearer, about .35 | under .40 |
| C3 | In the spot of a real passer, seeing everyone: the mate he played it to is our man's first pick / in his first three, kept aside | Published models .46 / .79 knowing how he is turned, about .26 / .59 not (Arbues-Sanguesa 2021, 10.1080/02640414.2021.1959176) | .19 / .60; always taking the nearest .25 / .65 | .28 / .68 | better than the nearest |
| C4 | Running over 2.5 m/s the wrong way: s until he strikes it | .6 to .8 (from 3.2 m/s of speed a second) | .4 | .6 | .4 to 1 |
| C5 | R1, R2, R4, R12 and E1 to E5, which rest on the same sums | | pass | the same | still pass |
| C6 | Is what a moment is worth still so 5 s later? Slope, 8,206 real moments | 1 is honest | .79 (aside .77) | the same | no less than .70 |

**Watched, not aimed at:** how often his best is a high ball in those real spots (.42 to .47, real men .11), and passing against keeping it (told apart .56, no idea is .50).

**Added while working.** These came up during the step, so their limits were set after a first look, not before it. The numbers marked *not set* were never used to choose anything.

| id | What | Real | Before | Limit |
|---|---|---|---|---|
| C7 | One of ours among 21 real men and the real ball for 10 s (2,058 runs): how fast he goes | 9.0 km/h | 11.5 | 8.1 to 9.9. **The price of running was set on this** |
| C8 | The same: still going the same way .8 s on, at 4 to 11 km/h (*not set*) | .92 | .79 | over .87 |
| C9 | The same: how far he is from the real man after 2, 5 and 10 s, kept aside (*not set*) | | 4.2, 8.6, 9.4 m | better than before |
| C10 | A man right in the way: the share of looks in which the man behind him is taken in, beside with nobody there (`SeesLikeAMan`) | | | under .8 of it, as it was |
| C11 | 700 real balls lost: what he says losing it costs, beside what it did | .0023 of a goal | .0090 | within 1.5 times |
| C12 | What a picture 2 s ahead says, beside what it was worth, kept aside: wrong by | | .0070 | under .0070 |

**Results on the final code (28 December 2026):**

| id | Result | |
|---|---|---|
| C1 | .006 (363) | passes |
| C2 | .29 | passes |
| C3 | .40 / .75; always the nearest .25 / .65 | passes. Short of the best published model (.46 / .79) |
| C4 | 1.4 s (42), and 1.3 to 1.4 with or without a man within 4 m | **fails**: too slow |
| C5 | R1, R2, R4 and E1 to E3, E5 rest on races and flights, which weren't touched: they stand. R12 likewise. E4 and R7 below | |
| C6 | .77 (aside .76) | passes |
| C7 | 9.0 km/h | passes |
| C8 | .92 | passes |
| C9 | 3.6, 7.3, 9.0 m | passes |
| C10 | taken in .00, with nobody there .73 | passes |
| C11 | .0028 | passes |
| C12 | .0059 | passes |
| R7 | along the ground .0106 beside .0106; **in the air .0155 beside .0076: 2.0 times** | **fails** in the air, as in step 2 (1.9) |

- **C4, looked into again on 28 December.** Its limit (.4 to 1 s) was worked out from how fast real men brake; nobody had timed them. With one stopwatch on both, 5 looks a second: 240 real passes, median **1.2 s** (single matches 1.0 to 1.4), quartiles .8 and 1.6; ours, 59 passes, **1.2 s**, quartiles .9 and 1.8. So the limit was wrong, not the player: real men miss it too. It stays down as failed against the limit written beforehand. **From now on C4 is: the median timed this way lies between 1.0 and 1.4 s, as in single real matches.** This was set after seeing ours, so it proves nothing about step 3; it is for later versions.
- **R7 in the air: still fails, cause only partly known.** It shows in our own matches too: balls over the top, he says .47, .22 come off (123), .12 of them offside. On 110 real ones he says .51 and .50 come off, so his judgement holds for real football. Looked into:
  - *Not* the pass straying, his eyesight, how long the ball is in the air, or giving up on it.
  - *Not the crowd:* over 225 real high balls, counting every defender there judges no better on the matches kept aside than counting the first.
  - *Headers:* our men keep a ball met at head height nearly always; real ones .16 of the time with an opponent within 2 m (79), .31 without (114), and the rest go off the head at .6 of the speed. Tried on our pitch: .18 come off, not .22, so that isn't the cause. Taken out again; the numbers are for the heading piece (step 7, layer 9).
  - *Mates standing still:* his favourite targets do 7 km/h, real ones 14. In the Bundesliga balls to men under 8 km/h came off .23 (22), in the A-League .49 (35): not settled, nothing built on it.
  - *Open:* our man covers 7 m in the 2.8 s the ball is up, though he could be there in 1.9 s.
- **C10 replaced a test that failed.** The old one counted men who seemed to be hidden in ordinary play, 183 of them, and gave .81 against a limit of .8 (.78 over 320 matches; .69 before the change). The code for the eyes was not touched. It moved because everybody runs differently now. The new one is the same opponent in the same spot, with a man in the way or without: that is the law itself, and the limit is the same.
- **He still walks too much and jogs too little:** under 7 km/h .55 of the time (real .44), 7 to 14 .25 (.39), over 20 .075 (.038).

**On matches the brain has never been near** (`practice/README.md`, "The real matches"), written down before anything was measured on them. Only moments where everybody within 25 m of the ball was really tracked, and only passes to a man who was. Other league, other cameras, so a little lower is no surprise.

| id | What | Seven Bundesliga matches | Expected | Limit |
|---|---|---|---|---|
| U1 | C3 again: his first pick is the real one / in his first three | .38 / .75 | .35 / .72 | better than always taking the nearest, on both |
| U2 | The same for step 2's brain | .19 / .60 | | step 3 is better on both |
| U3 | Tells passing from keeping it (.50 is no idea) | .596 | .58 | over .55 |

First on the 7 `learn` matches, then once on the 9 kept unseen, on the code to be merged. Whatever comes out is written here.

| | 7 `learn` matches (857 passes) | **9 unseen matches (1,326 passes)** | |
|---|---|---|---|
| U1, step 3 | .35 / .72 | **.40 / .75** | passes |
| Always the nearest | .24 / .67 | .23 / .66 | |
| U2, step 2 | .17 / .54 | .22 / .60 | passes: step 3 is better on both |
| U3 | .565 | .567 | passes, only just: when to pass is still judged weakly |

Nothing was changed because of them, so the nine still count as unseen for later steps, though a little less each time.

**Ratings, each by its own job** (whole matches of 90 s can't tell them apart: every difference was inside the noise):

| Rating | What it does now | |
|---|---|---|
| Decisions | Takes his very best option .67 of the time at 35, .76 at 75, .82 at 95, and gives away 1.5, .7 and .4 (1/10000 of a goal) a choice, where choosing blindly gives away 48 | Right way round, **too weak**. Studies agree on the direction (Basevitch 2020, 10.1123/jsep.2019-0118: skilled players rank their options better), none gives a size to set it by |
| Passing | 20 m pass off line by .49 m at 35, .26 at 75, .15 at 95 | Right |
| Finishing | From 16 m, aimed a metre inside the post: into that half .42, .61, .76 | Right |
| Positioning, off the ball | **Nothing measurable** on where he goes: the same distances to the real man at 35 and 95 | **No effect** |
| Work rate, teamwork | Among real men 8.2 to 9.6 km/h and 8.5 to 9.2 from 35 to 95; 7.5 at 35 for everything | Right way round, believable sizes |

How much each rating should count is step 8's work (layer 10).

### Defending in twos to fours (practice pitch, step 4)

Written on 28 December 2026, after measuring the brain of step 3 and before finishing any change. Pieces 8.4 with 3.1. The seven Bundesliga matches (Bassek 2025); men's professionals, compared with ours at 75. **Judged by defending; whole-team numbers inform it.**

**Real attackers and the real ball, our eleven defending** (`practice.replay`, attacks). The attackers can't answer, so a difference is the defending alone. Taken every .4 s from 1.6 s after the ball was lost, while an opponent has it. Every second attack is for building; the others are kept for the end.

| id | What | Real | Step 3 | Expected | Limit |
|---|---|---|---|---|---|
| D1 | **Closes down:** nearest man to the ball, m | 5.4 | 6.1 | 5.6 | 4.9 to 6.0 |
| D2 | **Holds:** the nearest man is goal side of the ball | .79 | .63 | .74 | .71 or more |
| D3 | **Holds:** somebody in front of the ball within 5 m | .39 | .21 | .32 | .30 or more |
| D4 | **Covers:** second man from the ball, m, and goal side | 10.0, .75 | 10.5, .66 | 10, .72 | 9 to 11, .70 or more |
| D5 | Men goal side of the ball | 6.7 | 6.5 | 6.7 | 6.4 to 7.2 |
| D6 | Doesn't swarm: men within 5 m of the ball | .77 | .73 | .8 | .6 to .95 |
| D7 | Keeps its shape: how long the side is, m | 32.6 | 29.4 | 31 | 29 to 36 |
| D8 | Attackers in the last 40 m: how far their nearest man is | 5.1 | 5.8 | 5.4 | 5.6 or less |

**Small scenes** (universal, so only which way round): D9 of two defenders one goes to the ball and the other doesn't. D10 one against two, he slows them down and doesn't dive in. D11 with a mate covering behind him he goes in for a tackle no less readily than alone.
**Beliefs:** D12 the chance he gives a tackle, beside how often he wins it: within .10 (step 2: .46 beside .33). **Rating:** D13 tackling (`defend`) 40 against 90, tackles won of those tried: at least .10 apart, the better one higher.
**Cost:** no more than 110% of the tenth version.

**Results on the final code (28 December 2026).** Building half, then the half kept aside, which was opened once the version was chosen. Get them again with `practice.replay FOLDER closing`, and `practice.experiments twos tackles`.

| id | Real | Step 3 | **Step 4** | Verdict |
|---|---|---|---|---|
| D1 closes down, m | 5.4; 5.5 | 6.1; 6.2 | **5.7; 5.7** | passes |
| D2 nearest is goal side | .79; .78 | .63; .59 | **.66; .62** | **fails**, a little better |
| D3 somebody in front within 5 m | .39; .36 | .21; .20 | **.26; .23** | **fails**, a little better |
| D4 second man, m; goal side | 10.0, .75; 10.2, .74 | 10.5, .66; 10.6, .68 | **9.5, .66; 9.5, .66** | distance passes, goal side **fails** |
| D5 men goal side | 6.7; 6.8 | 6.5; 6.5 | **6.5; 6.5** | passes |
| D6 men within 5 m | .77; .75 | .73; .73 | **.94; .92** | passes, near the limit |
| D7 how long, m | 32.6; 33.0 | 29.4; 29.5 | **29.8; 30.0** | passes |
| D8 last 40 m: attackers' nearest man, m | 5.1; 5.0 | 5.8; 5.9 | **6.1; 6.2** | **fails, and worse** |
| D9 two against two | one goes | 4.7 and 9.5 m | **3.9 and 8.6 m**; both within 3 m .04 | passes |
| D10 one against two | slows them | 7.0 km/h, 6.5 with nobody there | **6.6, 6.2** | **can't be judged:** our attackers don't run into open ground (real 10 km/h). He never dived in |
| D11 goes in, alone and with cover | no less with cover | 0, 0 | **0, .02 to .06** | passes, few cases |
| D12 gives a tackle, wins it | within .10 | | **.18, .16** on 49/191 | passes numerically on paired subset; provisional coverage. Previous .14/.18 on 72/193 used stale estimates |
| D13 tackling 40 against 90, won | .10 apart | .37, .41 | .28, .47 originally; **.36, .41** on recheck (105, 86 attempts) | **not met on recheck**, difference .05; accepted provisional for Step 4, revalidate at Step 8/full-body tackling integration; no threshold or outcome changes |
| D2, D3 again, 29 December, brain of #96 | .79, .39; .78, .36 | | .63, .27; .62, .24 | **fail.** Real men moved 3 m would get about .70 and .22, so part of the limits can't be reached in playback. The limits stay |
| Cost | 110% | | 96.6% of tenth, paired 40-minute recheck | **passes on the recheck machine**; earlier 121% by clock, see `PLAYER_INTELLIGENCE_ORDER.md` |

The D12/D13 recheck used `practice.experiments tackles` (all 160 original seeded 120 s runs, same engine logic). D12 counts only the last choice for the actual opponent in the same possession, consumes it at an attempt and ignores a thought recorded at the contact timestamp. The remaining 142 attempts are unmatched, not necessarily unweighed. D13 counts all events independently of pairing; its original pass did not reproduce on this machine. The targeted two-v-two scene (1, 2, 3, 5 m off the carrier; 16 matched seeds each, only tackling changed) produced no first-defender tackle attempts at either rating, so it cannot establish calibrated skill separation. User accepted D13 as provisional on 28 December 2026 for the scoped Step 4 merge. The .10 target stays unmet and must be revisited at Step 8 and on full-body tackle integration. Do not tune the outcomes or increase the rating influence merely to hit it.

One of ours among 21 real men (`practice.replay FOLDER alone`) runs 12.7, 12.4 and 10.5 km/h as the nearest man, the second and one far away (real 11.4, 10.8, 9.9; step 3: 12.5, 11.7, 9.9). That is up to 15% too fast.

### What teamwork does (practice pitch, step 4)

Written on 29 December 2026 after a trial of eight matches to see that the script runs, before the real ones. Piece 10.1 with 3.1. User, 29 December: teamwork must act through how a player understands, expects and fits in with his mates, not as a boost.

**Source.** Knowing what a mate is likely to do, and not needing to be told, is what training together builds (Blaser & Seiler 2019, 10.3389/fpsyg.2019.00077, 46 under-18 and under-21 players in pairs, abstract read; Malone & Lorimer 2020, 10.1080/21520704.2020.1760982, a practice paper). One man presses and the others cover the zone behind him in play that wins the ball (Fernandes and others 2021, 10.3389/fpsyg.2021.798201, 32 World Cup matches, abstract read). **None gives a size for a rating**, so every row is provisional and asks only which way round. Scale: "keeping to the plan, cover given": 1 ignores it, 50 follows it in settled play, 99 adjusts for teammates.

**Setup.** One side's ten at teamwork 40, 75 or 95, all else 75; the other side 75 at everything; 4-3-3 both; 64 seeds, the same for each level, sides swapped every other one; 120 s each. "Clear" is a difference beyond twice its standard error.

| id | Kind | What | Expected, 95 beside 40 |
|---|---|---|---|
| T1 | universal | No boost: the rating is read only where he thinks, never by the pitch, legs, passes or tackles | true in the code |
| T2 | benchmark | **Keeps to the plan:** m from his place beside the others | smaller |
| T3 | benchmark | **Covers:** a centre-back caught 22 m up; how much more the men beside him close the gap (`experiments covering`) | at least as much |
| T4 | benchmark | **Fits in:** two of ours side by side by the ball; men running at a loose ball | no more often |
| T5 | benchmark | **Understands:** how far out he is about where a mate is, when he hasn't seen him for 1.5 s | smaller |
| T6 | benchmark | **No gift:** shots for and against, and running | shots within what such matches differ by chance; running no more than 10% up |
| T7 | software | Everybody at 75: nothing changes; cost no more than 110% of the tenth version | same |

**Results, 29 December 2026.** Before: the rating did one thing, the price of leaving his place. Now it also sets how much he uses what he knows of his mates' jobs, for mates he hasn't seen for a while; from 75 up, all of it.

| id | Before: 40, 75, 95 | Now: 40, 75, 95 | Verdict |
|---|---|---|---|
| T1 no boost | read once, where he thinks | twice, where he thinks | passes |
| T2 m from his place, their ball | 5.62, 5.44, 5.33 (-.29 ± .27) | 5.81, 5.44, 5.33 (-.49 ± .25) | passes, small. With our ball no clear difference |
| T3 gap closed more after 3.9 s, ball 62 and 46 m out | .75, .79, .69; 4.42, 4.31, 3.64 (each ± .4 to 1.1) | 40: .40; 4.36 | **no clear difference**: he covers from what he sees, whatever the rating |
| T4 two side by side by the ball; men running at a loose ball | .15, .15, .14 | .13, .15, .14 (± .03); .69 at 40, .75 at 95 (± .07) | no more often, as expected, and **no less often either** |
| T5 out by, m, about a mate not seen for 1.5 s or more | 2.83 at every rating | 40: 3.12; **75 and up: 2.83** (.29 ± .05) | **passes** |
| T6 shots for, against; km | 42, 49; 13.8 at 40. 46, 49; 15.7 at 95 | 44, 46; 13.7 at 40. 95 as before | shots pass; **running fails: 15% more at 95 than at 40** |
| T7 75 at everything | | bit for bit as before (so is 95), same computing time | passes |

T5 was first measured by changing a whole side: that can't show it, because his mates then move differently too (.01 ± .14). So it was measured on the same man, moment and glimpse, 5,866 mates out of sight over 60 matches. By how long ago he saw him, 40 against 75: under half a second .00 m, up to 1.5 s .03, up to 3 s .05, longer .32 (3.27 against 2.95; rated 1, 3.85). So it changes nothing about a mate in plain sight. A man rated 1 still uses about a quarter (an estimate): the scale's "ignores it" is about keeping to the plan, and even he knows a left back plays on the left. **Checked against real men:** of one not seen for 3 s, the way to his place tells where he is 1.6 s later up to 1.4 m better than carrying on as he was; of one in plain sight, nothing. So the belief is right and only its use is rated.
T6: the running comes from the price of his place, not from the new part. Not tuned: running is looked at with step 5 and tiredness (step 8).

### Offering a short pass (practice pitch, step 4)

Written on 28 December 2026, after building on every second spell and before looking at the others. Piece 3.5, with the beliefs of 8.1 to 8.3 that turned out to be behind it. Seven Bundesliga matches (Bassek 2025); men's professionals beside ours at 75. "Free to pass to": 4 to 20 m off, an open way along the ground, nobody within 2.5 m of him (`real.offers`; the shape of an open way is an estimate, the same for both).

| id | What | Real | Merged step 4 | Expected | Limit |
|---|---|---|---|---|---|
| O1 | One of ours among 21 real men, his side on the ball: m from the ball, all, and as the nearest mate | the man he stands in for | | the same | within 1 m |
| O2 | He is free to pass to | the same man | | the same | within .04 |
| O3 | How fast he goes, km/h | the same man | | up to 10% more | within 15% |
| O4 | Our own matches: mates the man on the ball could play it to | 1.5 | 1.6 | 1.5 | 1.3 to 1.7 |
| O5 | Our own matches: he has nobody | .19 | .12 | .19 | .14 to .24 |
| O6 | Our own matches: mates within 20 m, km/h | 10.4 | 5.7 | 9.0 | 8.5 to 12 |
| O7 | Our own matches: nearest opponent to the ball, m (attackers who move make him work) | 5.7 | 10.1 | 6.5 | 7.5 or less |
| O8 | Belief: he is robbed on a run of 4 or 9 m, three matches kept aside | .034 | .097 | .04 | within .015 |
| O9 | Defending is no worse: D1, D4 (distance), D5, D6, D7 | | pass | pass | their own limits |
| O10 | Cost beside the tenth version | | 97% | 100% | 110% |

O4 and O5 were already about right by standing still in space, so they only guard against a loss; O6 and O7 show the change.

**Results (28 December 2026).** Spells and beliefs: the half kept aside, opened once, no change afterwards. Our own matches: 64 of 2 minutes on seeds from 810001, not used while building. `practice.replay FOLDER offering onball closing`.

| id | Real | Merged step 4 | Now | |
|---|---|---|---|---|
| O1 m from the ball: all; nearest | 22.8; 17.4 | 23.5; 18.4 | **22.9; 17.7** | passes |
| O2 free to pass to: all; nearest | .22; .33 | .20; .36 | **.22; .36** | passes. As the **third** nearest .20 beside .28: not asked beforehand, and out |
| O3 km/h | 9.4 | 9.2 | **10.5** | passes, 12% fast (step 4 was nearer) |
| O4 mates he could play it to | 1.5 | 1.56 | **1.42** | passes |
| O5 nobody | .19 | .13 | **.20** | passes |
| O6 mates within 20 m, km/h | 9.8 to 10.4 | 6.2 | **9.4** | passes |
| O7 nearest opponent, m | 5.7 | 9.9 | **7.0** | passes |
| O8 robbed | .034 | .097 | **.044** | passes |
| O9 defending: nearest; second; goal side; within 5 m; length | 5.5; 10.2; 6.8; .75; 33.0 | 5.7; 9.5; 6.5; .92; 30.0 | **5.5; 9.4; 6.5; .94; 30.5** | passes, .94 only just (limit .95; on the building half it is .97, over it). D2 and D3 fail as before (.60, .24), D8 too (6.2 m) |
| O10 cost, 40 minutes of play | | 96.6% | **105.8%** | passes |

**A fault these checks missed.** In this version men stood on the ball for up to 100 s, about 1,100 s in 90 minutes; found by watching, after the merge. The measures of our own matches leave out a ball that lies still, so O4 to O7 describe only the rest of the play. Mended with marking, below, where O4 to O7 are measured again. The test `GetsOnWithIt` now fails if anybody stands on it for 10 s. How often it happens was counted separately, over 90 minutes: over 4 s, real men 2.7 times, ours .9.

O1 to O3 hardly tell step 4 from now: among 21 real men a mate already stood about right. The gain is in our own matches, where they move and the ball goes forward.

### Marking (practice pitch, step 4)

Written on 28 December 2026, after building on every second attack and before looking at the others. Piece 3.2 with 8.4. The same real attacks as D1 to D8 (`practice.replay FOLDER closing`): attackers other than the man with the ball, by how far they are from the goal, and whoever of the defending side is nearest to each.

| id | What | Real | Before | Expected | Limit |
|---|---|---|---|---|---|
| M1 | How far off the nearest man is, median m: attacker 0 to 25, 25 to 50, 50 to 80 m out | 3.0; 4.9; 6.6 | 4.5; 5.9; 8.3 | 3.1; 4.6; 7.2 | within .7; .7; 1 |
| M2 | He is goal side of him | .71; .70; .76 | .62; .59; .74 | .70; .68; .75 | within .06 |
| M3 | How much of the attacker's way he goes too | .65; .72; .71 | .47; .55; .54 | .50; .61; .60 | within .15; may miss near goal |
| M4 | D8: attackers in the last 40 m, nearest man, m | 5.1 | 6.1 | 4.9 | 4.4 to 5.6 |
| M5 | Closing down is no worse: D1, D4 (distance), D5, D6, D7 | | pass | pass | their own limits |
| M6 | Nobody is given a man: with two of us near one attacker, only one stays with him (universal, which way only) | | | yes | |
| M7 | Marking rating, 40 against 90: the nearest man to attackers 25 to 50 m out | | no effect | 90 closer | the sign only; size at step 8 |
| M8 | Our own matches: men goal side, ball 20-45 m out; O4 to O7 | 5.5 | 3.9; pass | 4.0; pass | 3.8 or more; their own limits |
| M9 | Cost beside the tenth version | | 105.8% | 107% | 110% |

**Results (28 December 2026).** The half kept aside, opened once, no change afterwards.

| id | Real | Now, building; kept aside | |
|---|---|---|---|
| M1 nearest man, m | 2.7; 4.8; 6.5 | 3.0; 4.7; 7.1 / **2.9; 4.7; 6.7** | passes |
| M2 goal side of him | .69; .71; .74 | .69; .66; .75 / **.66; .65; .74** | passes, the middle one only just |
| M3 goes with him | .61; .72; .75 | .53; .63; .63 / **.53; .59; .63** | passes |
| M4 last 40 m, m | 5.0 | 4.9 / **5.0** | passes (D8, which failed before) |
| M5 D1; D4; D5; D6; D7 | 5.5; 10.2; 6.8; .75; 33.0 | 5.5; 9.6; 6.37; .93; 30.8 / **5.5; 9.8; 6.5; .88; 30.6** | passes. D5 is .03 under its limit on the building half |
| M6 one man each | second nearest 9.8 m; two within 4 m of an attacker .06; nobody within 6 m .33 (up to 50 m out) | **10.0 m; .06; .33** | passes, all attacks |
| M7 marking 40, 65, 90 | | **5.1, 4.8, 4.6 m** | passes |
| M8 our own matches, 128 of 2 minutes, with nobody left standing on the ball | 5.5 | men goal side **3.5**. O4 mates he could play it to **1.28**, O5 nobody **.24**, O6 **9.8 km/h**, O7 nearest opponent **6.5 m** | **fails**, by .3; O4 fails by .02; O5 to O7 pass. Batches of 64 swing by .3 |
| M9 cost, 40 minutes of play | | **95.7%** | passes |

D2 (.62, real .78) and D3 (.24, real .36) still fail: they are about the man with the ball, whom marking leaves out.

### The back line and staying back (practice pitch, step 4)

Written on 28 December 2026, after looking at every second attack and at own matches from other seeds, before looking at the others. Pieces 3.4 and 3.7. The brain has not been changed for them: these ask whether what is there already does the job. `practice.replay FOLDER line`. Ours all 75, 4-3-3. "Before" is what the building half gave.

| id | What | Real | Before | Limit |
|---|---|---|---|---|
| L1 | Our second to last man, m from our goal, ball 20-35, 35-50, 50-70 m out | 20.2; 29.4; 38.9 | 20.1; 28.2; 37.5 | within 2 |
| L2 | The line drops as the ball comes and steps up as it goes away, m in 1 s | -3.1; 1.2 | -2.9; .6 | same signs, within .8 |
| L3 | Our last man over 3 m behind the next, playing everyone onside, share | .12 | .27 | .20 or less; expected to fail |
| L4 | With the ball 60-75, 75-90 m from our goal: men who stay with their two highest | 3.7; 3.8 | 3.8; 4.2 | within .8 |
| L5 | After winning it 15-45 m from our goal: where the middle of our side is 0 to 5 s on, m | 37 to 42 | 36 to 40 | within 3 each time |
| L6 | Losing it there: men behind the ball | 6 | 2 to 3 | 5 or more; expected to fail |

**Results (28 December 2026).** L1 to L3 on the half kept aside, opened once; L4 to L6 on 64 own matches of 2 minutes on new seeds, beside all seven real ones.

| id | Real | Ours | |
|---|---|---|---|
| L1 second to last man, m | 19.2; 28.4; 39.3 | 19.7; 27.6; 37.7 | passes |
| L2 drops; steps up, m in 1 s | -3.2; 1.0 | -2.9; .3 | passes, stepping up only just |
| L3 last man hanging back | .16 | .26 | **fails** |
| L4 men staying back | 3.7; 3.8 | 3.8; 4.2 | passes |
| L5 our middle 0, 1, 2, 3, 5 s after winning it, m | 37.0; 36.4; 37.2; 38.5; 41.9 | 36.3; 34.2; 33.9; 35.7; 39.7 | **fails** by .3 at 2 s, passes at the others |
| L6 men behind the ball when it is lost | 6.0 | 2.7 | **fails** |

**Where L6 comes from.** The men are about where real ones are; the ball isn't. 3 s after winning it a real side has it 6 m further up (30.4 to 36.7), ours .7 m further back (26.9 to 26.2), while everybody else goes forward as they should. So it is lost with the side in front of it.
