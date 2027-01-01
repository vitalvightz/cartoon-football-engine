# Capability 2 — possible receiver screen
**Recommendation: reject this extra search option and retain capability 1.** The experiment demonstrates that the option can be valued safely, but adds a search candidate which the existing brain already covers adequately in the professional learning contexts tested. No evidence of sufficient additional benefit for its cost; do not tune or force behaviour. Mainn `a6ec17a70b211e424f6e5d2638ad7447981a0f53` (#159 merged after relevant CI, exact known detailed failures); frozen accepted #159 runtime. [Criteria](EXPECTATIONS.md); [rejected patch](REJECTED.patch).

## Change and controls
One additional optional goal-side endpoint 2m from the already imagined opponent reception point, using the same existing carrier screen geometry, leg/movement candidate evaluation, current and late successor values, effort and role/coverage price. No new scenario, score, time threshold or assignment. Shared outfield-only candidate; GK unchanged. The option is added after the existing choice-spread calculation, so equivalent options have no duplicate draw and existing raw/felt values stay fixed. Existing physical tackle eligibility is unchanged; this is a movement alternative, not another tackle system. The extra endpoint does not itself create new knowledge or change the accepted successor forecast.
 
- All 48 original A matched initial observations, successor and existing options (identity, raw gain/price/effort, felt worth) exactly identical, including when optional screen is not chosen. An extra option appeared 48/48; 12 exceeded existing maximum raw value, 21 selected, of which nine were raw best. Largest raw advantage .00495, largest raw disadvantage among selected −.00333 model goals. Human variability remains; don't interpret selected lower raw values as certain errors.
- A0 open/screened: option selected 3/8 and 6/8; raw best 2/8 and 6/8. A1 open/screened: selected 3/8 and 0/8, raw best 0/8 both. A2 open/screened: selected 5/8 and 4/8, raw best 4/8 and 0/8. A0 screened still has positive successor confidence; initial lane is less credible, not wholly shut. Useful existing ring options often already reach nearly the same place. [Visual paths](CONTROL_PATHS.png) include a strongest raw gain and a lower-ranked option selected through human variability; they are remarkably similar motions, not a new tactical pattern.
- 16 tracked closure controls preserved observed inputs and capability 1 revision; 20 negative initial controls exact: eight farther-out CB starts with no possible future shooter, 12 GK starts where successor exists. [Causal summary](CAUSAL_SUMMARY.json.gz).

## 320 paired ordinary matches
Fresh seeds 8960001–8960320, 120s, balanced 4-3-3, both level and keeping 75, ordinary imperfect sight. 320 per version; 640 simulated minutes each, live proxy 515.46→514.12 min. A cloud interruption after 160 candidate starts resumed only missing seeds with the same source; no duplication. 114/320 whole frame arrays exact. 2,000 paired seed-block resamples; all intervals include zero.

| Measure | Accepted baseline | Experimental | 95% difference interval |
|---|---:|---:|---:|
| Shots | 618 | 605 | −.153 to +.072/game |
| Goals | 107 | 123 | −.009 to +.113/game |
| Pass retention | 5249/6979 75.21% | 5208/6958 74.85% | −1.32 to +.56 pp |
| Progress per retained pass | 4.710m | 4.636m | −.316 to +.169m |
| Threatening ground passes | 356 | 336 | −.169 to +.041/game |
| Threatening received | 235/356 66.01% | 218/336 64.88% | −5.54 to +3.10 pp |
| Shot within 5s of completed threatening reception | 137/224 61.16% | 122/209 58.37% | −9.20 to +3.69 pp |
| Open nearby dangerous outlets | 1585/3641 43.53% | 1537/3512 43.76% | −1.35 to +1.84 pp |
| Goal-side central backs per dangerous sample | 1.171 | 1.146 | −.061 to +.011 |
| Tackles | 254 | 265 | −.050 to +.119/game |
| Offsides | 21 | 22 | −.019 to +.025/game |
| Clearances | 232 | 229 | −.091 to +.071/game |

Same event/geometry definitions as capability 1; censor 11→9 incomplete five-second reception follow-ups. Threat-shot episodes can share a shot; do not interpret as independent unique shots. Goals worsened at point estimate despite fewer shots; differences inconclusive, not evidence of regression or benefit. [Per-seed summary](SUMMARY.json.gz).
 
Two actual opposite-direction seed examples, original recorded frames/events verified in exact replay. At 20.292s in 8960060 (CB 13), same perceived positions/holder and options; optional screen raw −.02411 vs baseline selected −.03289; much of the difference is positional price, not tactical gain. Candidate selects new endpoint; baseline pass and reception, candidate later shot and keeper catch, threatening shot episodes 1→0 over full game (not causal proof). At 30.683s in 8960068 (CB 14), same state, candidate adds new option −.07004 vs baseline selected −.07228, chooses closer screen; opponent tackled later at 33.72 instead of 33.36, episodes 0→2 over full game after later divergence. Both illustrate new action actually available, not forced, not evidence it alone caused future outcomes. [Trace](LIVE_TRACE.json.gz).

## Professional learning validation
Same seven authorised German matches and 64 actual receiving clips as #159. Same 21 players and ball imposed, one central back substituted. All 192 sampled original matched thoughts (same timestamp and CB position) retained exact original option values and choices. The option was offered in 66 sampled thoughts; **zero raw best, zero selected**. One of 64 actual paths changed slightly (maximum .158m, seed 8955010); sampled choices unchanged and actual arrival distance unchanged. Mean CB-to-receiver distance 15.329→15.329m, goal-side at reception 73.44→73.44%, mean path error vs real 3.06039→3.06031m. The tested professional procedures already find adequate alternative endpoints; no new information or sufficient real sample evidence for the extra choice. [Compact replay findings](LEARNING_SUMMARY.json.gz).
 
## Gate and disposition
65/65 regressions passed (722.702s). Full interleaved 96×25s fixed CPU gate on seeds 91001–91096, reference 4859ec6 172.88s/90min =100%; accepted #159 176.79s=102.26%, candidate 182.90s=105.80%. Passes 110% ceiling but adds 3.53 percentage points in same session; do not treat separate-session ratios as savings. [CPU](CPU.json), [regressions](REGRESSIONS.log). 
**Reject/revert** the candidate runtime; accepted forecast and all existing primary alternatives preserved byte-for-byte. The controlled improvements are option search refinements, not an independently valuable addition to football intelligence based on this evidence. No further correction or tuning; archive evidence and return for independent review. The next user-requested capability, coordinated defensive depth, is distinct and remains open for its own experiment.
