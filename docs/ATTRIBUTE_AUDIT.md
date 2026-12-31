# Attribute audit

24 December 2026 (main-engine column rechecked on 28 December). What every rating stands for is in `ATTRIBUTES.md`. This says what each one **does today**, whether that is realistic, and what it waits for.
Full attribute work is layer 10 of `PLAYER_INTELLIGENCE_MAP.md`. **Nothing here was changed.**

## The short answer

**No fault has to be fixed before layer 2 goes on.** Layer 2 is tested with everyone at 75, so how strong a rating is can't tilt those tests. Two kinds of test do lean on ratings
and **can't be trusted yet**: "better players win it back sooner" (2.7) and "tired sides do it worse" (2.2).

Five things for layer 10, biggest first:
1. **Acceleration was far too strong** beside everything else. **Mended 28 December 2026** (step 1 of the new order): it no longer decides stopping and turning too. New numbers under the table.
2. **Decisions, positioning and off the ball hardly change what a player chooses.** Someone rated 5 chooses nearly as well as someone rated 99.
3. **Tackling does nothing on the practice pitch.** It makes a tackle less exact, equally early and late, so good and bad cancel out.
4. ~~Anticipation is counted twice~~ **Mended on the practice pitch in step 2:** reaction time is the same for everybody (.23 s), so anticipation and decisions each keep only their own jobs. The game still has both in reaction time.
5. **Five ratings are read by no match code:** marking, long shots, determination, leadership, keeper kicking. They stay: the finished game needs them.

## How it was measured

- **In matches:** one side 95 at one rating, the other 35, all the rest 75. 128 matches of about a minute each, both ways round, same seeds for every rating. About 200 comparisons were made, so only a difference over 3 standard errors is called
  real, and "nothing seen" means nothing big, not nothing.
- **One skill alone:** a shot or a duel set up 300 times at 5, 35, 65 and 95.
- **Choices:** how often he takes what he himself thinks is best.
- **Speed:** against the scales in [ATTRIBUTE_CALIBRATION.md](ATTRIBUTE_CALIBRATION.md).

Practice-pitch numbers are evidence about the pitch, not the finished game. The main engine was read, not measured.

## What each one does

"Pitch" is `practice/`, "Engine" is the match code. **Real?** covers the pitch only.

| Rating | Does on the pitch | Seen (95 against 35) | Real? | Waits for |
|---|---|---|---|---|
| **Acceleration** | How fast he starts | Ball 57 to 43%, passes off .79 to .61, shots 1.1 to .1 in a minute | **Too strong.** At 50, 5 m takes 1.23 s; real 1.09 ±.08 | 10.1 |
| **Pace** | Top speed | Nothing sure | Speed is right (32.1 km/h at 65, real 32.9); **the effect is too small** | 2.8, 3.6: space to run into |
| **Agility** | Turning, sideways, stopping | Nothing sure | Turning is slow: 505 test 2.48 s at 65, real 2.31 ±.15 | 10.1 |
| **Balance** | Stopping, lean, aim of shots | Shots in the scene: .24 go in at 5, .38 at 95 | Reasonable | 9.4 |
| **Stamina** | Tiring | Nothing in a minute, as expected | Needs whole matches | 10.3 |
| **Strength** | Who is pushed when two bump | Nothing | Circles can't show it | The full body |
| **Anticipation** | Reading the ball, and where a kicker shapes to pass | Nothing sure in whole matches (.53 ± .06 of the ball, 95 against 35). By its job: out by .1 m at 95 and 1.5 m at 35 for a rolling ball 2 s on | Counted once since step 2 | 7 |
| **Decisions** | How well he picks | Nothing sure. Takes his best option 30, 48, 50, 56% at 5, 50, 75, 99 | **Too weak:** at 5 he should be near random | 8 |
| **Vision** | How much he takes in | Nothing sure | Direction right, amount not known | 6 |
| **Concentration** | How often his mind wanders | Nothing sure in a minute; he is worse at knowing where people are | Reasonable, small | 10.3 |
| **Composure** | Attention, and aim, with a man close | Nothing sure | Two effects, two mechanisms: fine | 10.3 |
| **Positioning** | How well he picks a place without the ball | More tackles (+3.5) | **Too weak**, as decisions | 3, 4 |
| **Off the ball** | The same with it | Nothing | **Too weak** | 3.5, 3.6 |
| **Teamwork** | What leaving his place costs him. Since 29 December also how much he uses what he knows of the jobs of mates he hasn't just seen (matches in this row are from before that) | **Less** of the ball: 42 to 58% | Doubtful: staying put too much loses the ball | 3.1 |
| **Work rate** | What a run costs him | Sprints 396 m to 239 | Right | |
| **Passing** | Aim, and what he thinks he can hit | **Less** of the ball: 45 to 55% (2.8, not sure) | Doubtful: he may take on harder passes. Look again after the ninth version | 8.2 |
| **Dribbling** | Speed and touch with it | Nothing sure | Too weak | 9 |
| **Finishing** | Aim, and which shots he takes on | Shoots 220 times in 300 at 95, 8 at 5 | **He knows his own ability too well** | 8.2 |
| **Technique** | Aim of shots | .23 go in at 5, .39 at 95 | Shares one mechanism with finishing and balance | 10.1 |
| **Shot power** | Speed of shots | .21 at 5, .42 at 95 | Strong for one rating | 10.1 |
| **First touch** | Run-off, hard balls | Nothing sure | Direction right | 9 |
| **Tackling** (`defend`) | How exactly he times it | **Nothing** | **Ineffective** | 8.4, the full body |
| **Keeping** | Reach, and holding on | .42 go in at 5, .37 at 95 | **Too weak** | 4.1; the keeper is a stand-in |

**After step 3** decisions, passing, finishing, positioning, off the ball, work rate and teamwork were looked at again, each by its own job: [Choosing for himself](history/testing/BRAIN_FOUNDATIONS.md#choosing-for-himself-practice-pitch-step-3).

**After step 1.** Same method but only 48 matches, so nothing small can be seen. One side at 95, the other at 35; before is the tenth version on the same seeds:

| Rating | Shots a minute, before | Shots a minute, now | |
|---|---|---|---|
| Acceleration | 1.33 to .08 | .85 to .33 (±.38 on the gap) | Its advantage is less than half what it was |
| Agility | .40 to .56 | .73 to .38 (±.31) | Now seems to help; only just clear of chance |
| Pace | .44 to .40 | .94 to .33 (±.42) | Now seems to help |
| Balance | .67 to .88 | .48 to .35 (±.30) | Nothing sure |

Tackles and beaten men show nothing sure for any of them.

**Not on the pitch yet**

| Rating | Engine reads it | Waits for |
|---|---|---|
| Long passing, crossing, heading, jumping, bravery, flair, free kicks, penalties | yes | 3.6, 5, 8.2, 8.4 (long passes and crosses go by "passing" on the pitch) |
| Aggression, dirtiness, temperament, professionalism | yes, for fouls and cards | 10.4 |
| Marking | **no** | 3.2 |
| Long shots | **no** | 8.2 |
| Determination, leadership | **no** | 10.4 |
| Concentration | **no** (pitch only) | 10.3 |
| Four keeper ratings | yes | 4.1 |
| Keeper kicking | **no** | 5.1 |
| Consistency, big matches, adaptability, injury proneness, ambition | yes, outside single choices | 10 |
| Pressure | **no**, by design | The game around the matches |

## Counted twice

`HUMAN_PLAYERS_PLAN.md`, "One effect per mechanism", is still right and holds the full list. In the game, anticipation and decisions are both in reaction time as well as in their own jobs; on the pitch no longer, since step 2. Two overall scores, `aerial` and `keeping`, stand beside
the ratings they are made of; code should read one or the other.

Many mental ratings that weren't set by hand are worked out from decisions, passing and tackling (`players.py`), so in made-up players they rise and fall together. That hides what each one does.
