# Rules, offside and protective instincts

Historical and case-specific evidence migrated from the testing standard. Dates, pre-registered criteria, results, uncertainties and rejected variants are retained; they are not current status unless the [roadmap](../../MASTER_ROADMAP.md) says so. For numbered scientific sources and rated anchors see [attribute calibration](../../ATTRIBUTE_CALIBRATION.md#sources); for B1–B8, P1–P6 and current measurements see [benchmarks](../../BENCHMARKS.md); for permanent rules see [testing standard](../../TESTING_STANDARD.md).

### Who is onside? (practice pitch, 3.4, 8.1, 8.3)

Written on 29 December 2026, before the final run. Software behaviour and beliefs, no rating under test; every outfielder 75. Laws: Law 11 as in `match/passes.py` (`offside_positions`). Real: the seven Bundesliga matches. "Before" is `452dc2c`. The three mends were found on seeds 970001+ and 980001+, so Q3 to Q5 are run on **new seeds**, 128 matches of 2 minutes.

| id | What | Real | Before | Asked |
|---|---|---|---|---|
| Q1 | Every offside call judged again from where everybody was at the kick | | 59 of 59 right | all right |
| Q2 | Belief: a mate past the line, how far out he is about where that man is .2, 1 and 2.4 s on, m, three matches kept aside | 0 | measured with it | less at .2 and 1 s, no worse at 2.4 |
| Q3 | Share of passes to a mate truly over .2 m past the line at the kick | .003, up to .007 with those flagged | .054 (48 matches) | .015 or less |
| Q4 | Offsides, a side in 90 minutes | 1.7 | about 10 | .8 to 3.4 |
| Q5 | He still plays men near the line: share of passes to one 0 to 12 m short of it | .25 | measured with it | no more than .03 less than before |
| Q6 | F2 to F6 and the 46 practice tests | | above | F2 over 1.0 and 6.5; the rest within what F5 and F6 asked |
| Q7 | Cost beside the tenth version | | 103% | 110% or less |

**Results (29 December 2026).** Q1 and Q3 to Q5 on 128 matches of 2 minutes on new seeds, the same ones before and now. Measured again after a fault found in review was mended: he judged who was past the line when he took the kick in, up to .3 s late, not when it was struck. On 32 other matches that brings his mistakes about himself, within 3 m of the line, from .104 to .082 (Brier); about his mates it changes nothing.

| id | Real | Before | Now | |
|---|---|---|---|---|
| Q1 calls right | | 63 of 63 | 19 of 19 | passes |
| Q2 out about a mate past the line, m, .2; 1; 2.4 s on, three matches kept aside | 0 | 1.94; 1.72; 1.88 | **.08; .43; 1.27** | passes |
| Q3 passes to a mate past the line | .003 to .007 | .042 | **.012** | passes |
| Q4 offsides, a side in 90 minutes | 1.7 | 10.5 and 11.6, together 11.1 (two sets of 64) | **4.9 and 1.8, together 3.3** | passes, only just |
| Q5 passes to one 0 to 12 m short of it | .25 | .150 | .156 | passes; still too few |
| Q6 F2 ball 3 s; 7 s later, m further up | 7.2; 17.5 | 1.4; 7.8 | 1.5; 8.9 (one set) | passes |
| Q6 F3 men behind the ball when it is lost deep, 64 matches | 6.0 | 3.11 | 3.26 ± .23 (2.91 ± .24 before the last mend) | over the 3.2 asked, but no gain that can be told from chance: **stays open** |
| Q6 F4 time in our own third, 24 matches | .28 | .44 | .40 | passes |
| Q6 F5 s on it; free mates; nobody; mates km/h; nearest, m; goal side, 128 matches | 1.6; 1.5; .19; 9.8; 5.7; 5.5 | 1.8; 1.38; .23; 10.5; 5.9; 3.2 | 1.8; 1.39; .23; 10.9; 5.7; 3.3 | passes |
| Q6 F6 nearest; men goal side; length; attackers' nearest | 5.5; 6.8; 33.0; 5.0 | 5.49; 6.47; 30.46; 5.04 | 5.52; 6.44; 30.38; 5.13 | passes |
| Q6 a real passer's first pick; first three | | .353; .721 | .360; .726 | passes |
| Q6 the practice tests, 48 with the two new ones | | | all pass | passes |
| Q7 cost | | 103% | **102%** | passes |

The same mends with a plain yes or no for "was I past the line?" gave 1.2 offsides a side. The chance in its place is the version kept: a man can be wrong about it, as real ones are, and it costs some offsides. Watched as well: men past the line walk back and leave the ball to a mate; the calls left are men 1 to 2 m past it who chase one they aren't sure about. Nobody waits longer by a loose ball than before (4.9 s a match before, 5.0 now). Men run 15.4 km in 90 minutes of play (15.0 before on the same 128; real 13.4).

### Knowing the rules (planned: steps 7 and 8, and the referee)

Written on 29 December 2026, before anything is built or run. Where each belongs: "Knowing the rules" in `PLAYER_INTELLIGENCE_ORDER.md`. "Real" for K1 to K4, C1 and C2 is counted from the event files of the seven Bundesliga matches (the set in [practice/README.md](../../../practice/README.md#the-real-matches)), 52.7 minutes of ball in play a match; in brackets the lowest and highest single match. Ours: every outfielder and keeper 75, 4-3-3, 128 matches of 2 minutes on new seeds. "90 minutes" means ball in play. The limits test what comes out. None of these numbers may go into the code as a chance of something happening, for a player or a referee.

**Goalkeeper handling, step 7.** A back-pass here is a completed pass from open play by an outfielder to his own keeper: 344 in the seven matches.

| id | What | Real | Now | Limit |
|---|---|---|---|---|
| K1 | Back-passes, a side in 90 minutes | 42 (25 to 55) | 47 (64 matches) | 25 to 55 |
| K2 | Back-passes he picks up against the law, each pick-up judged by `keeper_illegal_handling` | 0 of 344: no indirect free kick was taken inside a penalty area | can't happen | 1% or less (0 of 344 can't rule out .9%) |
| K3 | What he plays next reaches a mate, share | .78 (.52 to .89) | measured with it | .52 to .89 |
| K4 | From the back-pass being played to his own kick, median s | 3.3 (2.8 to 3.9) | measured with it | 2.8 to 3.9 |

**Fouls and cards, step 8,** after the practice pitch has fouls.

| id | What | Real | Limit |
|---|---|---|---|
| C1 | Fouls given, a side in 90 minutes | 19.5 (14.9 to 29.1); 160 in all | 14.9 to 29.1 |
| C2 | Yellow cards for a foul, a foul given | .14 (23 of 160) | .09 to .21 (what 23 of 160 can't rule out) |
| C3 | Goals lost by a side a man short for the last 30 minutes, beside eleven against eleven | .39 away, .50 at home; 1,826 matches, five top leagues [K-a] | .2 to .7, provisional: we have no home side |
| C4 | A booked man fouls less than the same man in the same moments unbooked | no usable number: 5 of the 160 fouls were by booked men | **provisional**: direction only, until a larger source is found |

**Referee, Phase 8.** Not to be run until physical fouls are reliable evidence: before that a wrong call can't be told from a wrong foul. Each call is judged against what the engine knows happened. The studies count different things, so they are kept apart.

| id | What | Real | Limit |
|---|---|---|---|
| R1 | Fouls he gave that were fouls | .98 of 347, Norway's top league [K-b] | .93 or more, provisional |
| R2 | Offside judgements that are wrong, and which way | .175 of 4,960, Premier League: 773 not flagged, 95 flagged wrongly [K-c] | .10 to .25, more missed than wrongly flagged; provisional |
| R3 | Wrong more often with somebody in the way than with a clear view, from the same distance | direction only: 42 penalty situations [K-d] | same direction; provisional |

No check on distance: Mallo 2012 found fewest errors at 11 to 15 m, Hossner 2019 more wrong whistles at 10 to 15 m, and a controlled study of ten referees no effect on being right [K-e]. Distance is not to be built in as a chance of error.

**How far to trust them.** The seven matches have been looked at, so a finished step is also checked once on `reserved`, with its own limits written first, for whatever that data can show. Two of the seven had a red card. The studies were read as abstracts only; read K-a to K-d in full before the check that rests on them.

[K-a] 10.1007/s10479-022-04733-0. [K-b] 10.1055/a-0958-8608. [K-c] 10.1080/02640410903518184. [K-d] 10.3389/fspor.2020.595703. [K-e] 10.1080/02640414.2012.711485; 10.1080/02640414.2019.1570898; 10.1007/s12662-024-00947-5.

### Getting set for a hit (instincts, step 1)

Software behaviour, no rating. A player gets set for a collision no sooner than his own `reaction` after the rival first comes into view, and not at all if the touch comes first; a rival noticed before, even if lost from view for a moment, costs no second wait. Test: `test_getting_set_for_a_hit_takes_noticing_first`. Scenarios, expected values and [results](../../superpowers/specs/2026-12-29-neurological-foundations-design.md#step-1-results-29-december-2026). The sway benchmark (Santos 2010) was dropped: read in full, its light knock on both outstretched hands has no match here.

### Flinching from a ball (instincts, step 2)

Software behaviour, no rating: the reflex depends on nothing about the player. Fixed 29 December 2026 before running. Connected bodies on, a standing player, the ball struck at his head from 10 m at 50, 80 and 110 km/h.

| Id | Check | Accept |
|---|---|---|
| I5 | From the strike until his head starts to move | .20 s, within a tick; pitchers in real play .202 s (Lyu 2025, 10.1007/s12283-025-00523-6, abstract) |
| I6 | The same with bravery 1 and 99 | identical |
| I7 | A ball 1 m wide; from behind; lofted, 2 s in the air | none; none; none until .6 s before it arrives |
| I8 | A ball he means to head, chest or jump for | leaves exactly as without the reflex |

The size, chin and face 45°, comes from photographs, so it is **provisional** and has no benchmark. Evidence and [results, all met](../../superpowers/specs/2026-12-29-neurological-foundations-design.md#step-2-results-29-december-2026). Test: `tests/test_flinch.py`.

### Hands up (instincts, step 3)

Fixed 29 December 2026 before running. Connected bodies on, `GUARD_FACE` on, a standing player with reaction .28 s (the model's average, as B6), the ball struck at his head and in view from the start. "Guarding" means the middle of a palm is within a ball's radius (.11 m) of the ball's line to his head. No player rating bears on any of it, so the two benchmarks are of ordinary adults.

| Id | Kind | Check | Accept |
|---|---|---|---|
| I8 | Software | A ball he means to head, chest or jump for | leaves exactly as with the hands off |
| I9 | Benchmark, **provisional** | 70 km/h from 16.5 m: from the strike until he is guarding (Robinovitch 2005, 10.1093/gerona/60.12.1553, abstract; 530 ± 60 ms, women 18-35, guarding in a fall) | .53 s; .41-.59 |
| I10 | Software | 50 km/h from 10 m; 110 km/h from 10 m | the ball meets a hand or arm first; it meets the head |
| I12 | Software | Time of a crowd and of the scenes | no more than 10% slower |
| I14 | Benchmark, **provisional** | 76 km/h from 16.5 m: from the hands' first move until the first wrist passes collarbone height (Lipps 2013, 10.1080/02640414.2012.746726, and Eckner 2010, 10.1249/MSS.0b013e3181f1cc51, both read in full; men 143 ± 19 to 182 ± 26 ms, from the hips) | .143-.182 s; .105-.208 (one SD slower, two faster) |
| I15 | Software | 20, 35, 50 and 90 km/h, .8 s away | the hands start on the same tick; go further the faster, but no further at 90 than at 50 (first written with 67 for 50: [corrected](../../superpowers/specs/2026-12-29-neurological-foundations-design.md#step-3-results-29-december-2026)) |
| I16 | Software | From 60° left and right; dropping from above | the nearer side's palm is nearest the line; the hands are at least 5 cm higher than for a level ball |
| I17 | Software | One hand on a rival | that hand stays with him, the other guards |
| I18 | Software | Switched off | identical to step 2 |
| I19 | Software | His own hand in his own head; bravery 1 and 99 | never deeper than 1 cm; identical |
| I20 | Software | 70 km/h from 25 m, in view all the way; the same ball, going wide until 12 m away | hands stay as they were; hands go up |

**Result, 29 December 2026:** all met (I9 .54 s, I14 .20 s); [figures, and what changed after the first run](../../superpowers/specs/2026-12-29-neurological-foundations-design.md#step-3-results-29-december-2026). The size for each speed (I15) and the time limit (I20) are **provisional**: [why](../../superpowers/specs/2026-12-29-neurological-foundations-design.md#what-we-would-be-assuming). Test: `tests/test_guard.py`.

### Arms, heads and boots (instincts, step 4)

Fixed 29 December 2026 before running as tests; a first look at the drawings' scenes had shown which blows the body can make. Connected bodies and `MIND_LIMBS` on, players of reaction .28 s. "Flinch" means his head leaves the way it goes with the reflex off. No study times a footballer's flinch from an elbow, so there is **no benchmark**: the .20 s is the one step 2 measured against pitchers. No rating bears on any of it.

| Id | Kind | Check | Accept |
|---|---|---|---|
| I11 | Software | A rival .6 m away swings his forearm up at the head in .25 s, from 50° to the side and from behind | flinch; none |
| I21 | Software | The same arm in .25 s and in .12 s | he starts no sooner than .20 s after the arm does; the fast one is past before he moves |
| I22 | Software | He jumps for a ball, and he is mid-way through a planned header, as the arm comes; the same with no rival | flinch both times; with no rival the ball leaves exactly as with the reflex off |
| I23 | Software | No blow: a rival running past 1 m away at 18 km/h, two jogging side by side .8 m apart, two leaning on each other, a hand raised to the face slower than 5.4 km/h, an arm swung the other way | no flinch |
| I24 | Software | Two going up for the same header, standing and running (`header`, `header_run`) | nobody flinches; both move exactly as with the reflex off |
| I25 | Software | A man running at him at 14 km/h, in view all the way, hands on | head turned from him, and hands started, before they meet: seeing it early does not switch protection off |
| I26 | Software | A runner's boots by a man on the ground after a slide (first written as "his body cannot answer"; the user asked why, and it can: rewritten before running) | alarmed for at least .20 s; his free hand at least 5 cm nearer his face than with the reflex off and his chin at least 3 cm nearer his chest; the hand he leans on moves no more than 1 cm; no hand or head jumps more than 1 cm further in a tick than with it off |
| I27 | Software | Bravery 1 and 99; a hand on a rival | identical; stays there |
| I28 | Software | Switched off: every scene and 66 passages of play | identical to step 3 |
| I12 | Software | Time of a crowd, pairs and 22 with a ball | no more than 10% slower |

**Result (29 December 2026):** all met; numbers in the [design document](../../superpowers/specs/2026-12-29-neurological-foundations-design.md#step-4-results-29-december-2026). Tests: `tests/test_limbs.py`. Two set-ups were corrected, no accepted range was: from his right side the .25 s arm is in view 12 ms too briefly for a .20 s flinch, so that side uses .35 s; and I22's header first used a plan that ended before any flinch could start.
