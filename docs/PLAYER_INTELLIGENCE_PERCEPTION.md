# What a player knows

Pieces 6.1 to 6.3 of `PLAYER_INTELLIGENCE_MAP.md`, built on the practice pitch: `practice/mind/sight.*`, `practice/look.cpp`. Results: `practice/RESULTS.md`, eighth version.

## The idea

One thing runs through all of it: **doubt**, how many metres out he may be about where somebody is.

1. **Time adds doubt.** A man he isn't watching carries on as he was in his head, and could be further from there every moment.
2. **Looking takes doubt away.** A good look takes a lot, a glimpse out of the corner of his eye a little.
3. **His eyes go where the doubt that matters would shrink most.** That is all scanning is. Nothing says when to look round, how often, or how many players he may see.
   Looking somewhere means not looking anywhere else, so he weighs what he would lose track of during a glance (.4 s) against what he would learn.
4. **He judges with his doubt.** The less he knows where a man is, the less certain he is about a race with him.

So seeing, understanding and remembering are three separate things:

| | In the code | On the page |
|---|---|---|
| **Seeing** | Is the man in view, or hidden behind somebody? Did he get enough of a look? | Taken in / in view but not taken in / hidden / out of view |
| **Seeing the point of it** | How much that man's place counts for what he may do next (`matters`) | "Matters to him" |
| **Remembering** | Where he thinks the man is, and his doubt about it | The dashed circle, and how far out he really is |

He can have a man in full view and miss him, know a man matters and be wrong about him, or be sure and wrong.

## What each part rests on

**Measured** = from our seven real matches. **Research** = a published number, though often from a laboratory. **Estimate** = a sensible guess nobody has checked. An estimate is not evidence.

| Part | What it does | Rests on |
|---|---|---|
| Eyes' field | Notices things up to 100° each side | Already in the game (`movement/traits.py`) |
| How far he can turn to look | 105° from his chest | Neck 70° already in the game; 35° more for the eyes: **estimate** |
| How fast his gaze swings | 400°/s | **Estimate.** Heads alone pass 125 to 300°/s in a scan [1] |
| Judging distance | 1% out straight ahead, 4% out 10° to the side, worse beyond | **Research** to 10°, outdoors, 3 to 30 m [2]. Beyond 10°: **estimate** |
| Judging direction | .4% of the distance straight ahead, worse to the side | **Estimate**; most of the error comes from the eyes having moved [3] |
| Judging speed | To 6%, about as well anywhere in view | **Research**, laboratory [4] |
| How long a glance keeps his eyes off the rest | .4 s | **Research**: .40 s on average [12]. Eyes going by doubt times what is at stake: **research**, outside football [13, 14] |
| A good look | .25 s | **Research**: 242 ms for footballers [5] |
| Attention | One amount, shared by everything in view, more to what matters and is in doubt. More to follow means less of each. No limit on how many | The kind of thing it is: **research** [6, 7, 8]. The amount: **estimate** |
| Blocked view | A man hides what is behind his shoulders (.5 m wide); a ball always shows a little | Width: ordinary. The ball: **estimate** |
| Memory going stale | Doubt grows with time, faster near the ball | **Measured**: 3 s on, men are 5.5 m from where they were heading near the ball, 2.8 m far from it (`real.strays`) |
| Filling in what he can't see | Leans on where the team's shape would put a man, more as doubt grows | How far men stray from it is **measured** (6 m). The leaning: **estimate** |
| Surprise | Something far from where it could have been makes him drop what he thought, and think again | **Estimate** |
| What matters: danger | Near the ball, near him, and opponents where goals come from. On the ball: whoever could take it off him, the sooner the more | **Estimate** |
| What matters: chances | Men he could pass to and whoever could cut that out, as far as the ball is his or likely to come to him next | **Estimate** |
| His mind wandering | Attention comes and goes by itself over about 10 s | That it does, over 10 to 20 s: **research**, laboratory [15, 16]. That it is worse when tired: **research**, football referees [17]. How much: **estimate** |
| How much the ball draws his eyes | One number (4), up to six times that at his feet | The 4 is **set by us** so that the overall amount of looking is about real: the only number set that way. The six: **estimate** |

## The player's attributes

Each does one job here, so nothing is counted twice. How big each job is: **estimate**.

| Attribute | Job |
|---|---|
| Vision | How much he can take in at once |
| Composure | How much of that he loses with somebody on top of him |
| Concentration | How much of it he loses when his mind wanders, which it does more when tired |
| Dribbling | How much the ball at his feet takes |
| Anticipation | Guessing what happens next from what he saw. Not what he sees |
| Decision | Choosing well from what he believes. Not what he sees |

We did not make better players remember better. The research we have says footballers' memory is no more exact than other people's; they are better at guessing the rest (`HUMAN_PLAYERS_PLAN.md`).

## How much rests on the guesses

Each one halved, then doubled, everything else the same (24 matches each). As it is: .40 looks a second, .77 s each, wrong by 1.78 m. Two runs of the same thing differ by about .03 looks and .04 m.

| Estimate | Halved: looks, wrong by | Doubled: looks, wrong by | So |
|---|---|---|---|
| **Attention** (4) | .36, **2.12 m** | .40, **1.51 m** | **Matters a lot** for how much he knows |
| **Near** (12 m) | .34, **2.12 m** | **.53**, 1.56 m | **Matters a lot** |
| **Gaze speed** (400°/s) | **.21**, 1.83 m | **.63**, 1.66 m | **Matters a lot** for how often he looks |
| How much the ball draws him (4) | .50, 1.63 m | .27, 1.86 m | Matters; this is the one we set |
| Judging distance to the side | .39, 1.57 m | .43, 2.09 m | Matters for how much he knows |
| Judging direction | .39, 1.67 m | .43, 2.04 m | Same |
| Ball at his feet (5), pass reach (25 m), danger (5), what his choice hangs on (3) | .36 to .45, 1.70 to 1.78 m | .40 to .44, 1.74 to 1.77 m | Hardly matters |
| How far he can turn, mind wandering (3 numbers), body width, how many ways he plays it out | .38 to .43, 1.74 to 1.76 m | .37 to .44, 1.74 to 1.87 m | Hardly matters |

**Attention, the amount.** We could not find it measured in football. In the laboratory people follow 3 or 4 fast things or about 8 slow ones at once [6, 8], so 4 is the low end of a known range, not a football fact.
It isn't a limit: with twice as many men to follow he gets half as much of each. Nobody has measured how far out real players are about each other, so we can't check the 1.8 m either.

## Closed for now: what is left, and which layer it belongs to

The user closed this work on 24 December 2026. None of these stops layer 2.

| Still wrong or not known | Belongs to |
|---|---|
| A striker looks round most just before he gets the ball (.58 a second against .43); real forwards least | 4.8, 9.4: a close man is felt, and a bad touch is likelier if he looked away |
| Each look lasts .62 s; real .40 | 6.2 |
| Passes lost because he didn't know: .85 come off if he sees everything | 7.2: guessing where unseen men will be |
| How much he can follow at once, "near" and how fast eyes move are guesses that matter a lot | 6.1, once somebody has measured them |
| He never mixes people up | 6.3 |
| Tightly marked players: only 14 cases | 11.2 |
| Shouts | 6.4 |

## Left out

- He always knows **who** a man is. Real players mix people up, and lose who is who before where [9].
- Things crowding each other in the corner of the eye, kit colours, light, rain and sound (apart from shouts).
- Half of people judge long distances outdoors too short [10]. Ours are wrong either way equally.
- Missing something in plain sight because he is set on something else [11] comes only from sharing attention.

## Sources

1. 10.3389/fpsyg.2026.1785026 (head speeds that count as a scan). 2. 10.1167/18.4.12. 3. 10.1523/jneurosci.2311-07.2007. 4. McKee and Nakayama 1983, 10.21236/ada127949.
5. Aksum 2020, 10.3389/fpsyg.2020.562995. 6. Howard and Holcombe 2008, 10.1016/j.visres.2008.01.023 (PubMed). 7. 10.3758/app.72.7.1765. 8. Alvarez and Franconeri 2007, 10.58088/26fk-nd44.
9. 10.1016/j.cognition.2015.10.016. 10. 10.1038/s41598-024-53835-1. 11. 10.1123/jsep.29.3.365. 12. Aksum 2021, below.
13. Sullivan 2012, 10.1167/12.13.19. 14. Tong 2017, 10.1167/17.1.28. 15. Esterman-type task, 10.3758/s13414-012-0413-x. 16. 10.1038/s41598-026-73046-0. 17. 10.3389/fpsyg.2019.02014.

To compare with: scans in the last 10 s before the ball, Jordet 2020, 10.3389/fpsyg.2020.553813 (27 Premier League players; any turn of the face away from the ball, no angle given); how long each lasts, Aksum 2021, 10.1371/journal.pone.0244118 (four midfielders; the ball more than about 41 degrees off).
