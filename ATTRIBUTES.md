# Player attributes

What each attribute should do in the finished game. Matches do not use all of them yet.
Made from `attributes.py`; change it there.

## Headline scores

Worked out from the attributes below, for display only.

| Outfield | Made from |
|---|---|
| **Pace** | Sprint speed 55%, Acceleration 45% |
| **Shooting** | Finishing 45%, Long shots 20%, Shot power 20%, Off the ball 5%, Penalties 5%, Technique 5% |
| **Passing** | Short passing 35%, Vision 20%, Crossing 20%, Long passing 15%, Free kicks 5%, Technique 5% |
| **Dribbling** | Dribbling 50%, First touch 35%, Agility 10%, Balance 5% |
| **Defending** | Tackling 40%, Marking 30%, Anticipation 20%, Heading 10% |
| **Physical** | Strength 50%, Stamina 25%, Aggression 20%, Jumping 5% |

| Goalkeeper | Made from |
|---|---|
| **Diving** | Diving 100% |
| **Handling** | Handling 100% |
| **Kicking** | Kicking 100% |
| **Reflexes** | Reflexes 100% |
| **Speed** | Sprint speed 55%, Acceleration 45% |
| **Positioning** | Keeper positioning 100% |

## Technical (13)

| Attribute | What it should do | In code |
|---|---|---|
| **Finishing** | Putting shots where he wants from inside the box | `finish` |
| **Long shots** | Putting shots where he wants from outside the box | `long_shots` |
| **Short passing** | Accuracy and weight of passes over short distances | `passing` |
| **Long passing** | Accuracy and weight of passes over long distances | `long_passing` |
| **Crossing** | Putting crosses and corners where teammates can attack them | `delivery` |
| **First touch** | Bringing the ball under control when it arrives | `first_touch` |
| **Dribbling** | Keeping the ball close while running and beating opponents | `dribbling` |
| **Technique** | Pulling off the hard things: volleys, curl, outside of the foot | `technique` |
| **Heading** | Directing the ball with the head | `heading` |
| **Tackling** | Timing a challenge to win the ball cleanly | `defend` |
| **Marking** | Staying close to an opponent and following his runs | `marking` |
| **Free kicks** | Accuracy and bend of direct free kicks | `free_kicks` |
| **Penalties** | Accuracy from the penalty spot | `penalty` |

## Mental (14)

| Attribute | What it should do | In code |
|---|---|---|
| **Decisions** | Picking the right option at the right time | `decision` |
| **Vision** | Spotting passes and openings others miss | `vision` |
| **Anticipation** | Reading what happens next: interceptions and loose balls | `anticipation` |
| **Composure** | Staying calm on the ball with an opponent close | `composure` |
| **Concentration** | Staying switched on for 90 minutes, with few late lapses | `concentration` |
| **Positioning** | Being in the right place when defending | `positioning` |
| **Off the ball** | Finding space and timing runs when attacking | `off_the_ball` |
| **Flair** | Trying skills and the unexpected; harder to predict | `flair` |
| **Work rate** | How much running he chooses to do, both ways | `work_rate` |
| **Teamwork** | Sticking to the plan and helping teammates | `teamwork` |
| **Aggression** | How hard he goes into physical battles; not the same as dirty | `aggression` |
| **Bravery** | Putting his body in where it might hurt: blocks, headers, tackles | `bravery` |
| **Determination** | Not giving up when losing or tired; drives training | `determination` |
| **Leadership** | Lifting and steadying teammates; makes a good captain | `leadership` |

## Physical (9)

| Attribute | What it should do | In code |
|---|---|---|
| **Sprint speed** | Fastest running speed | `pace` |
| **Acceleration** | How quickly he reaches that speed | `acceleration` |
| **Agility** | How quickly he turns and changes direction | `agility` |
| **Balance** | Staying on his feet when bumped, turning or stretching | `balance` |
| **Strength** | Holding opponents off and winning shoulder battles | `strength` |
| **Stamina** | How long he keeps going before he tires | `stamina` |
| **Jumping** | How high he gets off the ground | `jumping_reach` |
| **Shot power** | How hard he can strike the ball | `shot_power` |
| **Height** | In metres; helps in the air and changes his stride | `height` |

## Goalkeeping (5)

| Attribute | What it should do | In code |
|---|---|---|
| **Reflexes** | How quickly he reacts to a shot | `gk_reflexes` |
| **Diving** | How far and fast he gets across the goal | `gk_diving` |
| **Handling** | Holding the ball instead of spilling it | `gk_handling` |
| **Keeper positioning** | Standing in the right spot before the shot | `gk_positioning` |
| **Kicking** | Distance and accuracy of goal kicks and clearances | `gk_kicking` |

## Hidden (9)

Not shown to the player; scouts hint at them.

| Attribute | What it should do | In code |
|---|---|---|
| **Consistency** | How often he plays to his level | `consistency` |
| **Big matches** | Raising or losing his level in finals and derbies | `important_matches` |
| **Pressure** | Coping with expectation off the pitch: a big fee, critics, a bad run | `pressure` |
| **Professionalism** | How well he trains and looks after himself; shapes how he develops | `professionalism` |
| **Ambition** | Wanting trophies and bigger clubs; drives transfers and contracts | `ambition` |
| **Temperament** | Keeping his temper when things go against him | `temperament` |
| **Dirtiness** | Willingness to foul, bend the rules and cheat | `dirtiness` |
| **Adaptability** | Settling at a new club and learning new positions | `adaptability` |
| **Injury proneness** | How easily he gets hurt | `injury_proneness` |

## Not shown

Overall scores the match code still uses.

- `aerial`: covers jumping, heading and strength
- `keeping`: covers all the goalkeeping attributes
