# Do our player ratings measure the player?

Checked on real football, 29 December 2026. Predictions and verdicts: [testing standard](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/BENCHMARKS.md#player-match-ratings-on-real-football).
Code: `benchmarks/benchmark_playerank.py`. **No live rating was changed.**
The candidate below is now the opt-in model **V8.1**; the results are kept as they were measured.

## In short

- **V7c mostly measures how a man plays, not how well.** It is the steadiest rating and the weakest on quality. It is the one shown in match reports today.
- **V8 and the legacy rating are about level.** Legacy leans more on the club: 38–49% of its differences between outfield players follow team results, against 25–37% for V8.
- **A candidate, V8 with three changes, is better than all three for outfield players** on a season nobody had tuned on. The gain is real but modest.
- **No system can yet be said to know good keepers.** V7c rates busy keepers, not good ones.
- **Scores can't be compared between positions** on any of them without a scale for each position.

## What others do

| Source | What we took from it |
|---|---|
| Pappalardo et al. 2019, PlayeRank ([10.1145/3343172](https://doi.org/10.1145/3343172), parts read) | Our V7c follows it. It compares players only within a role, and **leaves goalkeepers out**, saying they need their own analysis. Judged against professional scouts, not only results |
| Revisiting PlayeRank 2024 ([arXiv 2410.20038](https://arxiv.org/abs/2410.20038), parts read; preprint) | Goals had been left in the original training by mistake, so predicting winners looks better than it is |
| Decroos et al. 2019, VAEP ([10.1145/3292500.3330758](https://doi.org/10.1145/3292500.3330758), parts read) | Values an action by how it changes the chance of scoring **and** of conceding. Defenders come out lower than attackers |
| Hvattum & Gelade 2021 ([10.2478/ijcss-2021-0002](https://doi.org/10.2478/ijcss-2021-0002), parts read) | Tests a rating by whether two halves of the data agree, and by forecasts. Plus-minus beat VAEP on both (forecast loss .576 to .590 on 3,604 matches, lower is better) |
| Franks et al. 2016 ([10.1515/jqas-2016-0098](https://doi.org/10.1515/jqas-2016-0098), parts read) | A good measure separates players, is stable, and adds something new |
| Davis et al. 2024 ([10.1007/s10994-024-06585-0](https://doi.org/10.1007/s10994-024-06585-0), abstract only) | Judge the rating itself, apart from the model under it; mind how data is split |
| xGOT for keepers 2025 ([10.3390/bdcc9030064](https://doi.org/10.3390/bdcc9030064), abstract only) | A keeper is judged by the difficulty of the shots he faces, not the number of saves |

## The measures

Every player is compared with others of his role and league. Figures are correlations unless marked as a share.

| Name | Question | Weakness |
|---|---|---|
| `repeats` | Do the two halves of his season agree? | A playing style repeats too, so this alone proves nothing |
| `value` | Does it agree with his market value **before** the season, given age and detailed position? | Value carries club and fame |
| `value_own` | The same, with his club's results and his team-mates' value taken out | Still an opinion, though not made from these matches |
| `growth` | Does it foretell his value a year later, beyond his value before? | Buyers see goals too |
| `value_own_not_style` | `value_own`, with how often he is on the ball, passes and duels taken out | Some style is skill |
| `effect` | Do goals go his side's way while he is on (plus-minus), in the **other** half of the season? It never sees his actions | Noisy; regular team-mates are hard to tell apart |
| `style`, `club` | Share of the rating explained by style, or by his club's results. High is bad | Good players do gather at good clubs |
| two seasons on | Do the same men score well later, at a new club? | Style moves with a man too |

## Results on the unseen season

StatsBomb 2015/16, four leagues, 1,517 matches; final scores are the provider's, and the goals found in the events give the same goal difference in every match (checked once, separately). Outfield, average of three roles, 95% interval:

| | Legacy | V7c | V8 | Candidate |
|---|---|---|---|---|
| `repeats` | .54–.64 | .77–.82 | .46–.57 | .49–.59 |
| `value_own` | .12–.24 | .07–.19 | .15–.27 | **.21–.32** |
| `value_own_not_style` | .06–.18 | .06–.18 | .08–.20 | **.15–.26** |
| `growth` | .26–.37 | .09–.21 | .27–.37 | .29–.40 |
| `effect` | .11–.21 | .02–.11 | .10–.20 | .11–.21 |
| `style`, share | .41–.49 | .41–.50 | .43–.51 | **.37–.45** |
| `club`, share | .38–.49 | **.04–.11** | .25–.37 | .24–.36 |

By role, `value_own` and `effect`:

| Role (player seasons) | Legacy | V7c | V8 | Candidate |
|---|---|---|---|---|
| Goalkeeper (97) | .22, .22 | −.01, −.33 | .16, −.15 | .14, .15 |
| Defender (490) | .14, .17 | .13, .06 | .19, .16 | .21, .16 |
| Midfielder (391) | .16, .17 | .00, .03 | .21, .16 | .25, .15 |
| Forward (283) | .25, .15 | .27, .10 | .23, .15 | .33, .15 |

**Quality, style or club?** All three are in every rating. Quality is there: the candidate still agrees with a man's value after club
and style are removed, and its ratings go with 206 men who changed club (r .59). But V7c scores highest on
that last test (.67) because style moves too. With detailed position and style removed (**looked at afterwards, not predicted**; 161 men): candidate .49, V7c .47,
legacy .42, V8 .35, intervals about ±.15, so they can't be told apart. About 40% of the candidate's differences are still style.

**Against legacy directly** (also looked at afterwards): the candidate is better on `value_own` in both seasons (+.05 to +.11 unseen), much less tied to the club, and
a little less steady (−.08 to −.02).

**Defenders** are rated fairly by V8, legacy and the candidate, but less well than forwards: event data does not see a man who stops a pass by standing in
the right place. More weights won't mend that.

**Keepers.** With about 100 a season, the intervals are ±.2. V7c's keeper scores run *against* how the team does with him on the pitch, in both seasons. Judging him on goals prevented puts that right, but
half a season of it says little about the other half (.28). Legacy did best on the unseen season (.22) and not on the tuning one (.12), so that isn't settled.

**Between positions.** Average score by role, in standard deviations of single-match ratings on the unseen season: V7c keepers +1.04, defenders −.33; candidate keepers −.51, forwards +.39; V8 all within .12, but its keepers were
−.31 on the tuning season. So no fixed offset carries over from one data source to another. The scale has to be set for each position on the engine's own matches.

## The candidate

V8 with three changes, each supported on the tuning season. It is `MODELS["V8.1"]` in `stats/playerank.py`, with the weights that were validated:

```python
from stats.report_playerank import playerank_report
playerank_report(report, "V8.1")        # also "V7c" (the default) and "V8"
```

`ratings(report, baseline, "V8.1")` puts it on the 1-10 scale, but needs a baseline from `reference(reports, "V8.1")` first. None is set, on purpose: see
"Between positions" above and the drift. Nothing in a match asks for V8.1. Own goals aren't charged to the keeper, as in the validation.

1. A chance is worth .10 of its xG even when missed. V8 made it cost .10.
2. An interception counts .005, not about .02. They mostly show how a team plays, and the two data companies count them very differently (about 40 and 10 a side a match).
3. A keeper gets .15 for each goal prevented (xG faced less goals conceded) and nothing for the number of saves.

Tried and dropped: more weight on passing threat (xT), which gained almost nothing.

## Limits

What V8.1 still can't do:

- **Goalkeepers: not proven.** Don't use it to say one keeper is better than another. Half a season says little about the other half, and it never sees how hard a shot was to reach.
- **Between positions: not fair yet.** Keepers come out low and forwards high. Compare players only within a position.
- **Playing style: about 40% of the differences.** A man who sees more of the ball, in a role that shoots and creates, still gains by it.
- **Defenders: only what they do on the ball.** Good positioning is not in the data.

**Rule for any later model:** a new name, predictions written first, and matches that were never tuned on. Wyscout 2017/18 (tuning) and StatsBomb 2015/16 (the check above) are both
used up: they may be used to tune, never again as proof. V7c, V8 and V8.1 stay as they are, so results can be compared.

About the check itself:

- The three changes were chosen from ten variants on one season. The unseen gain (+.03 to +.07) is smaller than the tuning one, as expected.
- Market values come from Transfermarkt's users. 1,875 of 2,176 players had one from before the season; matching was by name, so some may be wrong or missing.
- The two companies define duels, interceptions and key passes differently; `statsbomb()` shows each choice. On 1,104 performances covered by both, scores agreed .65 to .94 by role and system.
- Errors leading to goals and penalties given away aren't in this data, so legacy was judged without them.
- xG faced uses where the shot came from, not where it was going.
- **Nothing here says the ratings work on our own matches.** The engine's match statistics are far from real at the moment ([roadmap](MASTER_ROADMAP.md#known-drift-match-statistics)), and any formula fed with them inherits that.
- StatsBomb open data and Wyscout's published set are not copied into the repository. Their licences have not been checked for use in a game that is sold.

## Next

PlayerRank is **paused** (user, 29 December 2026). When it resumes:

1. The match statistics must be right first (Phase 2).
2. Then set a scale for each position on the engine's own matches.
3. Replace the live rating only after that, with the user's yes.
