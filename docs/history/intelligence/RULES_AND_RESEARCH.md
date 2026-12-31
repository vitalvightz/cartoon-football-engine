# Rules And Research

Historical evidence migrated from [PLAYER_INTELLIGENCE_ORDER.md](../../PLAYER_INTELLIGENCE_ORDER.md). Exact source: [pre-reorganisation 46faeff](https://github.com/vitalvightz/cartoon-football-engine/blob/46faeff61b74216804824b700a865401f75e5927/docs/PLAYER_INTELLIGENCE_ORDER.md). Dated results are not current status; see [roadmap](../../MASTER_ROADMAP.md#current-development-state).

## Knowing the rules

Asked by the user on 28 December 2026. The referee and the pitch **enforce** a rule. A player **understands** it when it changes what he thinks something is worth. So this is no module and no new piece of the map: each rule goes into the piece whose judgement it changes.

**What our players know now** (read in `practice/`, 28 December):

| | Pitch enforces it | Player understands it |
|---|---|---|
| Offside | Yes, when the ball is played | Yes, as well as he can see it: who is past the line, how sure he can be, and that he may not touch it if he was. But he believes it at throw-ins and goal kicks too |
| Whose restart it is | Yes | Yes |
| Keeper may not handle a mate's pass or throw-in | Yes, by not letting him, so there is never an offence | No. Nor does he picture that the ball is safe in his hands |
| Fouls, cards, advantage, walls | No: there are none on the practice pitch | No |
| Score and time left | No | No |

The main game has some of it as chances to roll: `discipline.temptation` counts a yellow card, the score and the minute. That is not the brain, and is not to be copied into it.

**Where each goes:**

| Rule | What he has to understand | Piece | Step |
|---|---|---|---|
| Offside: when to play it, when to run | How sure can I be that he is onside? | 8.1, 8.3, 3.4 | 4: done, see below |
| No offside from a throw-in, goal kick or corner | It isn't true now, so I can stand further up | 5.1, 5.2, 5.3 | 7 |
| Goalkeeper handling and back-passes | In my hands it is safe. May I pick this up: who played it, and did he mean it for me? | 4.1, with 8.1, 8.2 for the passer and 8.4 for the man closing down | 7 |
| Free kicks and walls | From here they can score, and we may stand no nearer than 9.15 m: what do our bodies cover? | 5.4 | 7 |
| Fouls and cards | What a foul costs me, what a second yellow costs us: part of the price of a tackle | 8.1, 8.4, with 10.4 | 8, after the practice pitch has fouls |
| Advantage | It isn't over until the whistle. He plays on now until a restart is shown, so mostly there already | 8.6 | 8, with fouls |
| Score and time left | What a goal, either way, is still worth | 1.5 for the manager, 8.1 for the player | 8 |

**The referee is not in this table**, for he is not a player. What he sees and decides comes in Phase 8 of the [master roadmap](../../MASTER_ROADMAP.md#phase-8--human-behaviour-and-match-realism), once physical fouls are reliable evidence. What a player fears a referee will see is his own guess (10.4), never the chance the referee really uses.

The checks for goalkeeper handling, cards and the referee are written down, not run: "Knowing the rules" in `BENCHMARKS.md` (case-specific check index).

**Mistakes** come from what he saw, how well he expects, concentration and judgement, which already differ from man to man. No "knows the rules" rating: professionals know them, and get it wrong because they misjudge. Whether experience needs its own effect is for 10.1, step 8.

**Offside first, because it was going wrong** (29 December). A side was caught about 11 times in 90 minutes, real 1.7: 1.4 when step 4 was merged, 5 after short options, 8 after marking. The pitch's calls were all right (141 judged again). Our sides play to men near the line three to four times as often as at step 4, and that showed three wrong beliefs that were there all along:

1. **The main one.** He pictured every mate who stood past the line as back onside by the time he kicked it. Of real men 1.5 to 3 m past it, all still are .2 s later, .84 after 1 s, .51 after 2.4. Mending this alone took it from 13.6 to 5.6 on the same matches.
2. **A man who had been past the line when it was played ran to the ball all the same** (18 of the 33 left). Now, when a mate plays it, each man judges the chance that he and each mate were past the line, and the race for the ball is worth that much less to him.
3. **The passer took where he thinks men are as certain.** Now a pass to a man close to the line is worth less, by the doubt he already carries: how long since he looked at him, and at the man who makes the line.

No rule tells anybody to stay onside, and nobody is given the real line. Now about 3.3 a side; passes to men near the line are as many as before. Checks Q1 to Q7 in `BENCHMARKS.md` (case-specific check index).

**What is left, and where it belongs.** Real averages are for comparing, not targets, and parts of the game that aren't built yet push both of these numbers. So neither is tuned here (user, 29 December):

| | Now, real | What is known | Look at it again with |
|---|---|---|---|
| Offsides, a side in 90 minutes | 3.3, 1.7 | The calls left are mostly men 1 to 2 m past the line. Nobody has worked on how a runner times his run, or on a whole line stepping up | 3.6 and 8.3 (step 6), 2.6 (step 5). Offside at throw-ins and goal kicks: 5.1 to 5.3 (step 7) |
| Running, km in 90 minutes | 15.4, 13.4 | It grew as the game got faster: 13.7 after marking, 15.0 after forward play, 15.4 now (some of that is chance). Among 21 real men one of ours ran about as they do (8.9 km/h, real 8.7, measured after marking), which points at our whole matches rather than at his own choice; not proven | The game's tempo: 2.2, 2.4, 2.8 (step 5). What tiredness costs him: 10.3 (step 8) |

Small faults in the pitch itself, for step 7: it lets every restart off offside, the kick after an offside and the keeper's throw too, where the law lets off only goal kicks, throw-ins and corners. Opponents aren't kept 9.15 m away. There are no free kicks for fouls yet.

## Research behind it

- **Check a simulation of many deciding agents at several levels at once**, not only the total: Grimm and others 2005, 10.1126/science.1116681 (abstract read).
- **Test skills in situations like the real one:** Pinder and others 2011, 10.1123/jsep.33.1.146 (abstract read).
- **Skilled players use different clues near and far from the ball**, so reading play can't be checked by one test: Roca and others 2013, 10.1123/jsep.35.2.144 (abstract read).

They support the way of working. The order itself rests on our own tests and judgement.

## How sure is this

The passes were **chosen** by real players, so they are easier than average: read across a row, not as pass completion in matches. Everyone was placed as he stood and the pass struck at once. Running directions are real; which way each man faced is a guess.
Goals and offsides swing too much between batches to use. Status letters are a judgement from the code, tests and results, not a score. Play it back with `python3 -m practice.replay`; the first scripts are on branch `claude/replay-tools`.
