# Movement scoring at 110742d

[Match evaluation, regression and correction](RUNS.md) · [Support correction](SUPPORT.md) · [Recovery and pressure](RECOVERY.md) · [High press and 1008](ISOLATION.md) · [Delayed cover](LATE.md)

The accepted pitch is frozen at PR 179. [Six worked decisions](examples.md) use live Notes from both-shadow replays, checked against native Frame, Thought and Event fields. Coordinates are metres with our goal at x=0. Each shadow replaces one player independently. These are simulated thoughts, never attributed to the professional.

```mermaid
flowchart TD
 S[sight.cpp observation and uncertain memory] --> N[guess.cpp and think.cpp Now / races]
 N --> R[side memory and belongs / Places]
 N --> I[holder scenes and optional successor]
 N --> M[previous / drift / role / rings / contest / screen / press]
 M --> W[Way at 0.9 and 1.6 seconds]
 W --> V[Moment move / worth / restore]
 I --> V
 V --> G[expected possession value]
 V --> H[holder delay]
 H --> P[relieved vacancy]
 R --> P
 W --> P
 W --> E[travel and velocity cost]
 G --> Q[gain minus vacancy minus effort]
 P --> Q
 E --> Q
 Q --> C[spread and keyed noise]
 C --> D[doubt versus commitment]
 D --> A[adjacent pace rescore]
 A --> B[world.cpp target and cap / body.cpp physical step]
```

## What is priced

[Follow the exact C++ branches and probability terms](trace.md).

The equations below refer to practice/mind, defaults in mind.hpp. Read alongside [the route investigation](../event-clock/RESULTS.md) and [availability controls](../shared-availability/RESULTS.md).

1. sight.cpp carries noisy position and velocity with covariance and updates from sightings. The agent uses its own perceived holder, ages, playing mask, tactical phase and races. In think.cpp the controlled side gives ownership 0 or 1. Loose ownership p is likely(ours_leads + start, out) times the predicted first teammate's onside probability. Racing includes self and changes both first recipient and p. Ordinary scenes omit our branch at p≤.12 and theirs at p≥.88, races use .05/.95. Remaining mass is not renormalised.
2. For each horizon insert the Way position and velocity and restore the scene after use. On attack the closest marker inside 14m follows a fraction .33 exp(−distance/12) for targets over 2m away. Gain averages p times our worth minus (1−p) times theirs. Late successor replaces a fraction best/(alternatives+other) × completion × trust(.15+flight), including receiver uncertainty. The current holder alone supplies positional relief. A contact later than the horizon advances the scene beyond self. Places uses a separate one-second projection.
3. worth.cpp Moment::weigh uses onside and all ground stop survivals, strongest loft stop, or control/(1+stray²/4) and stops for other routes. Earliest room and combined delay 1−product(1−hold) affect recovery counts, goal access and having_it. Receiver pressure multiplies pass and ground value by 1−.6(1−likely(space−takes−.4)). Harm uses cover, counter value, chance loss persists and tactical loss scale divided by USUALLY_STAYS_LOST. Our scale is (1.7−1.4 risk)(1+fresh(.6−1.2 on_win)), theirs .4+1.2 press plus 2 on_loss fresh when defending. Keeper exposure applies to keeper losses.
4. Route net is completion × good − failure × harm. Keep best positive per receiver and carry, shot above .01. Discount by 1−exp(−nearest better distance²/100), combine by cube norm N. Ground G sums positive nets discounted by exp(−takes/2). With s=stays, h=hurried × s, L=s clamp((1−product near)(.45+1.21(1−best ground exit))−.027,0,.9), safe/no holder suppresses pressure and loss. Worth = exp(−.1 tempo late)(1−.6h)(1−L)/(1−LOST_USUALLY) × [.5s goodHere+(.25+.25(1−s))N+.1G] − L harmHere.
5. Places sums count × (sqrt(1+nearest²/scale²)−1) over formation slots and, defending, goal-side points up to 2m from non-carriers. Slot weights average one, uniform attacking or danger-weighted defending. Marks count .7(.25+marking) × danger/THREAT × likely(ball distance−man distance,BEHIND). Closest projected colleague can count for multiple jobs. Outfield cost is half change from nominal team cover plus half personal deviation with 10m scale. Keeper uses sqrt(1+off²/30)−1. Recent possession mixes defensive cost with weight .21 exp(−(since/7)²) above .02. Average after multiplying each by 1−(1−p)holdHere, then multiply by 4 × .011 × strict × (.5+teamwork), another 2.5 for keeper.
6. Effort = .00045(1.5−work_rate)(1+2 tired) × [late displacement + .5(|direction v−velocity|² + v² if arrived)], v=min(top pace,sqrt(accel distance)). Loose win pays vacancy only on failure to arrive first against both teams. Close tackle inside 1.2s uses .55 steals × (1−.55 other), successful possession times opponent loss scale versus being beaten. Its price reads the previous press's hold array. Neither imagined tackle outcome supplies that array. This is an order dependency even if the two targets coincide.
7. Spread is half top minus half upper median. Felt adds .12(1.5−skill) spread × keyed draw, off_the_ball attacking or positioning defending. Doubt adds positive raw gap to current divided by (spread+.000001), decaying prior subthreshold doubt by exp(−elapsed). Below .6 exp(−commitment age/3) retain current. Changing or reaffirming above threshold clears doubt. Same kind within .5m preserves age. Only the winner tries adjacent gears (.17,.35,.6,1) on raw score. The body enforces braking, facing and speed constraints.

## Consequences and first test

Pressure changes route quality, delay, turnover and vacancy relief. These are correlated, not four independent observations. Relief discounts inherited gaps and even signed improvements. Imagined cover can reuse a colleague without checking the loss elsewhere. See [prior causal controls](../shared-decision-architecture/RESULTS.md). A stationary player can stay via drift, but a moving player's drift target is .4 velocity ahead at jog pace. There is no explicit comparison with braking to rest. Case 156 shows two draws for identical stationary outcomes. In 58 vacancy wins over better gain and cheaper travel. In 68 commitment beats the cheaper vacancy. In 225 two targets have almost identical raw scores. In 1006 noise reverses the raw ranking. In 1008 the inside choice beats a deeper rival mostly on vacancy and effort, despite the wide threat.

First isolate scoring state per candidate. A missed tackle leaves the defender beaten and a won tackle ends the opposing possession. Neither is continued delay by the pressing option. Expect only menus containing tackles to change before divergence. Check full paths, reversals, protection and both backs before promotion. No new tactical weights.

## Implementation and observed decisions

In the accepted #1008 left centre-back shadow (CB2, 4.883 s), a tackle scored −.0093652 − .0019274 − .0079253 = −.0192179. Its forecast success was zero. Isolating the outcome raised the positional cost to .0332134, so the alternative go (31.79,66.62) won at −.0164823. In the following seconds the defender pressed closer but lost depth. By 10 s he was at (32.8,65.0), behind the ball in the wrong direction (31.6,61.6). This isn't evidence that the press was better. The candidate now gives each action its own gain and delay evidence. A Way is created once, used for forecasting and charging movement, and continued to the scene time when access is later.

A separate stopping alternative used the player's own speed and braking limit. This cut #225 CB2 travel by 25.5 m but increased its average discrepancy by 4.61 m, worsened both #156 paths and added a fifth pace. Rejected. The four gears and drift stay. A stationary option can win, but distinct pace slots at the same destination can still be indistinguishable at rest.

The first joint evaluation used the actual conditional scene to place defenders, their marks and the predicted carrier in one coordinate system. It no longer credits a presser at a separate coasting location. It excludes the projected holder from the off-ball list. Conditional loss of cover equals (opposition probability − joint probability of self delaying holder) × positional cost at access. A late successor substitutes its share of both value and protection. The remaining own-possession share retains the remembered tactical prior. #178's clock is reused here because the coverage calculation now depends on those same event positions. Keeping the previous cost until the event instead was worse for both backs in #1008.

A concrete failure motivated the final change. In #1008 CB2's first thought both samples resolve at the same predicted contact, 2.50 s. A candidate toward (30.66,36.90) reaches (33.0,39.3). It receives reductions of .233 and .293 in the weighted vacancy sum at (33.0,31.1) and (33.0,20.1). It is still 19.2 m from the latter slot. Simply being closer than the nearest teammate 21.9 m away was enough. The joint trial pulled CB2 to (17.7,38.0) by nine seconds, against recorded (24.1,66.2).

The first candidate (localgap) treats a defensive formation slot as empty beyond one existing formation interval, GUARDS. This is a modelling assumption about generic space, not a measured ten-metre interception radius. Individual marks, pass stops and the personal role penalty keep their original scales. A single position can cover compatible nearby tasks. No assignments, new weights, decision smoothing or extra thoughts. The candidate still uses expected teammate movement. It cannot infer that a teammate will choose the predicted path, and the valuation still does not solve a joint tactical plan. Uncertainty, persistence, perception, physique and the on-ball model are unchanged.

## First candidate evidence and limits

The [original 320 discovery review](../centre-back/proactive-danger/RESULTS.md) found that narrowing depth error could enable more runners (234/2590 to 331/2670). Hence the focus on pressure, recovery and penetration. The six selected passages have exact native/direct frame, thought and event parity for each build separately. See [raw path comparisons](results.csv). Isolated, braking, joint and timed are diagnostic builds. All archived patches are relative to 110742d and are alternatives, never stacked. The first candidate is commit 1fc2d96. The follow-up is labelled support.

Mean over complete 5 Hz independent CB trajectories in four Bundesliga learning matches, metres. Reversal is total absolute longitudinal travel less net absolute displacement. These are descriptive and include prelude and resolution. The windows overlap in places and are not independent matches.

| Sample | Mean separation from recorded path | Longitudinal travel | Reversal |
|---|---:|---:|---:|
| 152 transition shadows, recorded | 0 | 43.42 | 26.18 |
| Accepted | 7.26 | 55.33 | 37.05 |
| Candidate | 6.25 | 46.97 | 28.69 |
| 44 settled shadows, recorded | 0 | 41.74 | 24.84 |
| Accepted | 7.89 | 49.30 | 32.65 |
| Candidate | 6.83 | 43.50 | 26.23 |

141/196 paths were closer and 128/196 had less reversal. In #1006 both backs were closer but reversed more. In #1008 CB3's mean gap fell 5.91 m but CB2's grew 5.66 m. At 9 s the latter was at (17.8,50.7), too deep and narrow. Matching a professional alone is not acceptance.

In 14 further runs per build all eleven defenders act together against the original opposition and ball. [Frame evidence](pressure.csv) uses only source opponent-controlled frames. Equal passage weighting exaggerates #1015 (only two eligible frames). Across the 267 eligible frames within 35 m of goal, mean nearest outfielder to ball changes 4.055 → 4.173 m, mean nearest outfielder to each of two goal-nearest attackers 3.120 → 2.698 m, goal-side outfield count 4.127 → 4.457. The two attackers can include the carrier. In #25 at 6.2 s the wide player is 9.8 m from the ball instead of 2.1 m. In #1008 at 9 s player 4 is within 1.31 m and the CBs are (19.2,56.5) and (19.2,39.9). These are actual joint movements. Fixed ball paths preclude claims about preventing goals or winning tackles. In the CSV files named shadow or team, columns are case, player, source, mean gap, travel, reversal. Special team rows give inter-CB separation, ball gap and threat gap instead.

The [existing autonomous diagnostics](coaching.csv) cover 36 starts with different attacker motion and sight. The count of carrier frames beyond both CBs increased, especially in support and runner movements. These are diagnostics, distinct from human-designed exercises. [Computing comparison](cost.txt) used the serial 96-start gate against 4859ec6 and measured 102.3% cumulative. This is aggregate thinking time, not per-thought time.

## Reproduction

Use practice/convert.py on the learning-only DFL match information and positional XML from [Figshare 28196177](https://doi.org/10.6084/m9.figshare.28196177) (CC BY 4.0). Only J03WMX, J03WN1, J03WOH and J03WOY are needed. Run bash reproduce.sh CHECKOUT GERMAN_NPZ NEW_OUTPUT for each checkout. Pass the resulting traces directories to examples.py (control only), measure.py and viewer.py (control then candidate), redirecting stdout to Markdown, CSV and HTML respectively. Full synchronized paths are reconstructed tracking, not broadcast video. The star identifies the pre-gear selection.

For the wider cohort run transfer.py OUT.gz shadow or team in the same prepared job directory with the native checkout on PYTHONPATH and OUTDIR set. Use summary.py MODE FILES and pressure.py TEAM_FILES. Run matches.py OUTPUT.csv separately with each checkout on PYTHONPATH and compare via paired.py ACCEPTED.csv CANDIDATE.csv. Use python -m practice.compare 4859ec6 . --cost --all on an otherwise idle machine.

### Additional controls

Pass a fourth argument shadow, team or validation to reproduce.sh with a fresh output folder for each. The validation manifest is frozen. After the run, supply the two compressed files to summary.py with the appropriate mode. To keep its output names distinct, give each generated file a unique basename before summarising. pressure.py accepts team outputs. For the human exercise and historic controls use exercise.sh CHECKOUT NEW_DIRECTORY FULL_PATH_TO_CONTROL_CLEAN_JSON. On the control run supply the path where its own clean.json will be written.

For the side-swapped diagnostic build a temporary copy of the accepted practice folder, apply the two world.cpp tracing patches as in reproduce.sh and use that copy first on PYTHONPATH, followed by the accepted checkout. Get the two native library paths by printing lab.lib()._name in each unmodified checkout. Run cross.py BASE_SO CANDIDATE_SO OUTPUT.csv and crossover_summary.py OUTPUT.csv. The simulator loads two think functions. The first comparison predates the additional behind-line column. The second includes it.
