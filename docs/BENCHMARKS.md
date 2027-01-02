# Benchmarks and current measurements

Use [testing rules](TESTING_STANDARD.md) for acceptance policy, [attribute calibration](ATTRIBUTE_CALIBRATION.md) for rating inputs and sources, and the links below for the exact protocol, limits, results and caveats. A recorded historical pass is not proof of a later branch passing. Do not copy thresholds into a new test or tune the engine to reproduce aggregate numbers.

## Latest verified measurements

Snapshot updated for accepted #185 practice brain on 2 January 2027; other dated checkpoints below remain historical.

| Area | Latest recorded checkpoint | Status / limits |
|---|---|---|
| Practice brain cumulative computing | #185: fixed 66.193s, Mainn 69.823s (105.48%), uncached 72.896s (110.13%), cached 70.576s (106.62%) | Passes fixed 110%; 96 interleaved 25s starts/version. 3.18% whole thinking CPU saving vs uncached. [Evidence](experiments/shooting-uncertainty-bounty/README.md). [Prior #183/#184 gate](experiments/keeper-recovery-bounty/COMBINED-GATE.md). |
| Practice regression | #185: 65/65; 320/320 cached summaries and all recorded parity traces exact | [Sandbox CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53253883532); WASM/browser passed. |
| #186 owner-approved CPU exception (pre-#187 measurements) | 65/65 practice; 320 fresh pairs; 82 learning replays; CPU 112.46%, repeat 108.91%, pooled 110.67% | **Exception approved**; the new combined #186/#187 CPU result is not yet measured. Fixed 110% ceiling remains the target. [Evidence](experiments/attacking-support-timing/README.md). |
| Practice RNG split (#147 merged) | 99.5% of tenth reference; refreshed Mainn 100.3%; 65/65 local practice tests | 110% gate passes; #146 on same split 99.0%, 65/65, held because median judgement unresolved. [Independent evidence](experiments/world-rng-isolation/README.md). |
| Reaffirmed intention (historical pre-merge checkpoint) | 65/65 both variants, CPU 96.5% (refreshed Mainn 97.2%), #146+reaffirm 99.7% | [Full gate and paired evidence](experiments/persistence-reaffirmation/README.md); median scale/forecast and clearance were open at that checkpoint; see the roadmap for current status. |
| Detailed engine | #185: 697 tests, eight existing failures, eight existing errors, seven expected failures; all 13 non-unit jobs passed | Exact base comparison: 0 new/changed, 0 removed, no lost tests. [Engine CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53253883446); [known failures](KNOWN_TEST_FAILURES.md) |
| Physical locomotion | [Phase 1A report](PHASE_1A_LOCOMOTION.md#where-phase-1a-stands) | 5 m split, sandbox braking and turning remain open; body work paused. Earlier B1–B8 results retained [here](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#results-2026-12-23). |
| Practice locomotion | See P1–P6 below (28 Dec checkpoint) | These are measurements of the simplified practice pitch, not the detailed body; subsequent leg judgement changes are in the [movement evidence](history/testing/PASSING_AND_MOVEMENT.md#what-he-believes-about-his-own-legs-practice-pitch-72-83-84). |
| Match statistics and ratings | [Statistics audit](MATCH_STATISTICS_AUDIT.md), [PlayerRank validation](PLAYER_RATING_VALIDATION.md) | Recording evidence is separate from realism; R1–R6 below are the dated external validation, not live rating replacement. |
| Unreal visual contract | [Movement data contract](SANDBOX_GUIDE.md#unreal-visual-layer--movement-data-contract-29-december-2026) | Six independent coordinate tests passed; rig and rendering checks await Unreal. |

The [roadmap](MASTER_ROADMAP.md#current-development-state) owns current development status. Forecast covariance and clearance are merged; goalkeeper D/C and centre-back B are validated and accepted for foundational scope; PR merge gate is separate. See their approval gates.

### Player match ratings on real football

**Research benchmarks**, written on 29 December 2026 **before** any match of the unseen set was opened. Run by
`benchmarks/benchmark_playerank.py`; what each measure means, and the research behind it:
[PLAYER_RATING_VALIDATION.md](PLAYER_RATING_VALIDATION.md). No player ratings are involved: these judge a formula on real men.

- **Tuned on:** Wyscout 2017/18, five leagues, 1,826 matches. V7c was trained on it, so it is not a fair test of V7c either.
- **Unseen:** StatsBomb open data 2015/16, England, Spain, Italy and France, 1,517 matches: another season and
  another data company. Only its list of matches had been looked at. The encoding was set on the 64 matches of World Cup 2018, which both companies cover.
- **Population:** a man's season for one club, ten or more matches of at least 60 minutes, four or more of them in each half of the season's split, set against others of his role and league.
- **Intervals:** 95%, players redrawn 300 times. "Outfield" averages defenders, midfielders and forwards. Every limit is
  **provisional**: no paper gives a pass mark. They come from the tuning season, whose figures are in brackets, except R4's, which is a guess.

| id | Question | Expected on the unseen season | Accept |
|---|---|---|---|
| R1 | Does the candidate know a man's own quality better than V8? (`value_own`, outfield) | +.03 to +.08 (+.04 to +.08) | interval above 0, and no single role's interval wholly below 0 |
| R2 | Does it lose anything for it? (`repeats`, `growth`, `effect`, outfield) | no loss (+.01 to +.05, .00 to +.05, +.01 to +.04) | no interval wholly below 0 |
| R3 | Is it about quality, not style or club? (`value_own_not_style`, outfield) | about .2 (+.17 to +.26) | interval above 0 |
| R4 | Does the rating go with a man to a new club, two seasons on? (outfield) | above .2; not tried before | r of .2 or more |
| R5 | Is a keeper judged on keeping, not on how busy he is? (`style`, `effect`) | style share under .2 (.01, V8 .63); effect above V8 | both |
| R6 | May we say that a system knows good keepers? | no: none does on the tuning season | `value_own` .2 or more **and** `repeats` .3 or more |

If R1 or R2 fails, V8 stays as it is. Passing them allows the candidate to be proposed, not used: replacing the live rating needs the user's yes.

Results, 29 December 2026, first and only run on the unseen season:

| id | Result | Verdict |
|---|---|---|
| R1 | +.03 to +.07; defenders .00 to +.05, midfielders +.01 to +.07, forwards +.05 to +.14 | passes |
| R2 | `repeats` +.01 to +.04, `growth` .00 to +.04, `effect` −.01 to +.02 | passes |
| R3 | +.15 to +.26 | passes |
| R4 | .59 on 206 men | passes, but proves less than hoped: V7c, mostly style, gets .67 |
| R5 | style share .01; `effect` .15 to V8's −.15 (difference +.08 to +.53) | passes |
| R6 | Candidate .14 and .28, V8 .16 and .27, V7c −.01 and .58: no. Legacy .22 and .33 clears both limits | **legacy passes as the rule was written, so the prediction was wrong.** We still don't claim it knows good keepers: it had .12 and .30 on the tuning season, and its `value_own` interval here (−.01 to .43) reaches zero |

The limits were not touched. The candidate is now the opt-in model V8.1, same weights. This season is used up: any later model needs matches nobody has tuned on.

## Benchmarks

Expected values and ratings below were fixed on 2026-12-23 before the runs.

| id | Source and population | Ratings (mass, height) | Expected | Accept | Why this tolerance |
|---|---|---|---|---|---|
| B1 | Loturco 2019, PLoS One 0216806: 49 male professionals, 24 y; indoor track, standing 0.3 m behind the first gate | pace, acceleration, agility, balance, stamina 65; strength 75 (their measured push) (75.4 kg, 1.78 m) | 5 m 1.03 s (from 0-5 m acceleration 4.39 and 4.98 m/s² of its two halves) | 0.98–1.06 | slow side: 5 m repeatability (CV 2.8%); fast side: one SD |
| B2 | Reinhardt 2019, PLoS One 0217782: German club professionals, 20 y, artificial turf, 0.5 m behind the first gate | as B1 (74 kg, 1.80 m) | 10 m 1.75 s, 20 m 3.03 s | 1.67–1.78, 2.93–3.06 | slow side: single-beam error .03 s; fast side: one SD |
| B3 | Lin 2025, Eur J Sport Sci 10.1002/ejsc.70014: 32 male team-sport players, 22 y, standard not stated, stop after a 15 m sprint from 7.05 m/s | all 50 (71.3 kg, 1.80 m) | mean deceleration 4.87 ± 0.70 m/s², peak speed to stop | 4.63–5.57 | low side: radar CV 5%; high side: one SD |
| B4 | Halim et al. 2022, Mal J Med Health Sci 18(5) (read in the original): 24 men, 25.7 y, university engineers and postgraduates, training not reported; two-handed push on a fixed handle at elbow height, feet staggered | strength 30 (73.3 kg, 1.70 m) | peak hand force 233 N (mean; SD 57, range 145–357) | 233–291 | not under the mean; above it at most one SD |
| B5 | Khobkhun 2023, healthy adults turning 180° on the spot | agility, balance, strength 30 | 2–3 steps, foot on the turning side first | as the test states | a pattern |
| B6 | Young adults answering a sideways knock (lateral step, PMC7815571): foot off after .13 s, step of .27 s | balance, strength 30; reaction the model's average (.28) | off .10–.18 s, step .22–.34 s | as before | the spread the test already allowed |
| B7 | Ibrahim 2019, J Sports Sci 10.1080/02640414.2018.1499413 (read in the original): ten male keepers, 18.4 ± 2.6 y, two in the Dutch top division, six in the second, two under-17; as fast as possible from a light to a hung ball, 1.9 m high and .7 m inside the post | all 65 (82.6 kg, 1.86 m) | whole body at take-off, step included: 3.41 m/s sideways, 1.73 up (peak momentum 281.5 and 143 kg·m/s, left and right averaged) | 3.2–4.2 sideways, 1.3–2.2 up | sideways: short side the error of the mean (.25), fast side one SD (.79). Up: one SD (.46) either way, since higher is not better |
| B8 | as B7, low ball, .3 m high (total time 1.23 s) | as B7 | 4.07 m/s sideways, .36 up (peak momentum 336.5 and 29.5 kg·m/s) | 3.9–4.6 sideways, 0–.5 up | as B7; up can hardly be below zero |

Conditions not matched: gate crossings are read at the body's centre, not the
beam; surfaces are the model's dry turf; Lin's deceleration is measured from the
last moment within 1% of approach speed to under 0.7 m/s.

B4's condition was corrected on 2026-12-23, before running it: the study's handle was
fixed, and the test had pushed a free player. It now pushes one held where it stands;
rating and range are as before. Result: 303 N, over the range (inside the men's own
145-357 N), so the test fails. The code before this work gives 319 N under the same
condition: its earlier pass, 275 N, came of stopping the clock at 1.2 s as the push still
rose. Over 2.4 s a rating of 30 averages more than one of 95: how far back its foot
stands sets the push, not its strength.

B7 was corrected later the same day; before that it compared the far leg's share with a
rating of 90.

**How the B7 and B8 ranges are made**, from the paper alone: each speed's between-keeper SD
is the two sides' SDs of peak momentum, pooled, over the mean mass (82.6 kg). Sideways is
a capability, so it takes the rule of B1 (short side the standard error, SD/√10; fast
side one SD). Upward speed is a choice of path, not a capability: one SD each way. High
ball: 3.41 SD .79 and 1.73 SD .46. Low ball: 4.07 SD .50 and .36 SD .16. These SDs include
differences of body mass (± 9.1 kg) and only two dives a side, so they are rough.
**Neither benchmark is blind**: the game's numbers had been seen before these ranges were
written. The upward misses do not depend on the choice (2.59 and 2.02 lie more than 1.8
and 10 SD from the mean). Not matched: the game's ball flies in to arrive at the same
place and time, where the study's hung still; goal width is taken as 7.32 m, the paper
gives only the distance from the post; body mass does not enter the dive.

### The practice pitch's legs

Fixed on 2026-12-28 **before** the change to the practice pitch was run. Not blind: the old legs had been measured, and the sources are those above. Run by
`practice/bodies.py`; one rating for everything unless it says otherwise. The game's own movement is not judged here.

| id | Source | Ratings | Expected | Accept | Why |
|---|---|---|---|---|---|
| P1 | B2 (Reinhardt) | 65 | 10 m 1.75 s, 20 m 3.03 s | as B2: 1.67-1.78, 2.93-3.06 (.005 s for reading a clock 240 times a second) | as B2 |
| P2 | Students and recreational men [31] | 50 | 10 m 1.87 s ± .11 | 1.76-1.98 | one SD |
| P3 | Difference between levels, 10 m: scale above (1.87 at 50, 1.63 at 90) | 50 and 90 | .24 s | .16-.32 | a third either way; 90 is provisional |
| P4 | B3 (Lin), stopping after 15 m | 50 | 4.87 m/s² ± .70 | 4.63-5.57 | as B3 |
| P5 | 505 turn: recreational men [31]; senior professionals [38] | 50; 65 | 2.54 ± .19 s; 2.31 ± .15 s | 2.35-2.73; 2.16-2.46 | one SD. How far short of the line his middle turns (.6 m) is an estimate |
| P6 | Quick starters don't turn better (Loturco 2019); 505 differs between levels far more than 10 m does [33] | 65, one rating changed to 40 and to 95 | acceleration alone changes the 10 m, and stopping not at all; agility alone changes stopping and the 505, and the 10 m not at all | under 1% for "not at all" | software behaviour, not a benchmark: one job for each rating |

**P6 was corrected after its first run.** It let both men brake after 15 m, where the quicker starter is already going faster, so it measured two things (6.5% apart). Both now brake from 6 m/s; the limit is unchanged, and the old legs still fail it.

| id | Old legs | Now | Verdict |
|---|---|---|---|
| P1 | 1.73, 2.93 | 1.73, 2.93 | passes, fast side |
| P2 | 1.92 | 1.84 | passes |
| P3 | .36 | .23 | passes, failed before |
| P4 | 3.95 | 4.83 | passes, failed before |
| P5 | 2.75; 2.48 | 2.55; 2.44 | passes, failed before |
| P6 | acceleration changed stopping by over a third | each has its own job | passes, failed before |

Stopping at 90 comes to 6.5 m/s²; no study at that level was found, so it is provisional.

Known beforehand and accepted: the first 5 m from a gate stays about .08 s slow at 65 (B1). A softer or harder start curve doesn't mend it without spoiling the time from first movement (3.42 s over 20 m), so the two studies can't both be met.


## Case-specific acceptance criteria and measurements

The original criteria and their results are kept together, including failed and provisional checks. Open only the relevant section.

### [Body contacts, balance and shielding](history/testing/BODY_CONTACTS.md)

- [Collisions between players](history/testing/BODY_CONTACTS.md#collisions-between-players) — K1–K12
- [Strength in shielding](history/testing/BODY_CONTACTS.md#strength-in-shielding) — S1–S10
- [Arms sinking into bodies](history/testing/BODY_CONTACTS.md#arms-sinking-into-bodies) — O1–O9

### [Practice pitch foundations (Steps 2–4)](history/testing/BRAIN_FOUNDATIONS.md)

- [What a player expects (practice pitch, step 2)](history/testing/BRAIN_FOUNDATIONS.md#what-a-player-expects-practice-pitch-step-2) — E1–E6, R1–R17
- [Choosing for himself (practice pitch, step 3)](history/testing/BRAIN_FOUNDATIONS.md#choosing-for-himself-practice-pitch-step-3) — C1–C12, R7, U1–U3
- [Defending in twos to fours (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#defending-in-twos-to-fours-practice-pitch-step-4) — D1–D13
- [What teamwork does (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#what-teamwork-does-practice-pitch-step-4) — T1–T7
- [Offering a short pass (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#offering-a-short-pass-practice-pitch-step-4) — O1–O10
- [Marking (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#marking-practice-pitch-step-4) — M1–M9
- [The back line and staying back (practice pitch, step 4)](history/testing/BRAIN_FOUNDATIONS.md#the-back-line-and-staying-back-practice-pitch-step-4) — L1–L6

### [Transitions, recovery and pressure](history/testing/TRANSITIONS_AND_RECOVERY.md)

- [Going forward after winning it deep (practice pitch, a narrow piece of step 5: 8.2, 2.3)](history/testing/TRANSITIONS_AND_RECOVERY.md#going-forward-after-winning-it-deep-practice-pitch-a-narrow-piece-of-step-5-82-23) — F1–F8
- [Getting back together after losing it (practice pitch, step 5, first task: 2.7 with 2.2)](history/testing/TRANSITIONS_AND_RECOVERY.md#getting-back-together-after-losing-it-practice-pitch-step-5-first-task-27-with-22) — G1–G6
- [The first seconds after the ball changes sides (practice pitch, step 5, second task: 2.7 and 2.8)](history/testing/TRANSITIONS_AND_RECOVERY.md#the-first-seconds-after-the-ball-changes-sides-practice-pitch-step-5-second-task-27-and-28) — H1–H7
- [Moving the ball up through midfield (practice pitch, step 5, third task: 2.4)](history/testing/TRANSITIONS_AND_RECOVERY.md#moving-the-ball-up-through-midfield-practice-pitch-step-5-third-task-24) — J1–J8
- [Going to meet a pass (practice pitch, found while looking into patience in midfield: 7.1, 8.5)](history/testing/TRANSITIONS_AND_RECOVERY.md#going-to-meet-a-pass-practice-pitch-found-while-looking-into-patience-in-midfield-71-85) — K1–K5
- [Winning it back high up (practice pitch, step 5: 2.7)](history/testing/TRANSITIONS_AND_RECOVERY.md#winning-it-back-high-up-practice-pitch-step-5-27) — L1–L8
- [Why a lost ball isn't won back more often (practice pitch, step 5: 2.7)](history/testing/TRANSITIONS_AND_RECOVERY.md#why-a-lost-ball-isnt-won-back-more-often-practice-pitch-step-5-27)

### [Ball contact, first-time play and receiving](history/testing/BALL_AND_RECEIVING.md)

- [A ball above the knee meets a body (practice pitch)](history/testing/BALL_AND_RECEIVING.md#a-ball-above-the-knee-meets-a-body-practice-pitch) — N1–N8
- [Playing a ball first time (practice pitch, 8.2)](history/testing/BALL_AND_RECEIVING.md#playing-a-ball-first-time-practice-pitch-82) — S1–S9
- [A body in the ball's way (practice pitch, 8.1, 8.2)](history/testing/BALL_AND_RECEIVING.md#a-body-in-the-balls-way-practice-pitch-81-82) — V1–V7
- [Watching the ball that is coming to you (practice pitch, 6, 8.3)](history/testing/BALL_AND_RECEIVING.md#watching-the-ball-that-is-coming-to-you-practice-pitch-6-83) — W1–W8
- [Balls an opponent can reach (practice pitch, 7.3, 8.1, first touch)](history/testing/BALL_AND_RECEIVING.md#balls-an-opponent-can-reach-practice-pitch-73-81-first-touch)
- [The first touch beside 3,427 real ones (practice pitch, 8.2)](history/testing/BALL_AND_RECEIVING.md#the-first-touch-beside-3427-real-ones-practice-pitch-82)

### [Computing optimisation history](history/testing/COMPUTING_HISTORY.md)

- [Computing cost cut with play unchanged](history/testing/COMPUTING_HISTORY.md#computing-cost-cut-with-play-unchanged)

### [Passing, scanning and movement judgement](history/testing/PASSING_AND_MOVEMENT.md)

- [Arriving with the ball (practice pitch, 8.4 with 3.1)](history/testing/PASSING_AND_MOVEMENT.md#arriving-with-the-ball-practice-pitch-84-with-31) — X1–X9
- [Looking round before the pass (practice pitch, 6)](history/testing/PASSING_AND_MOVEMENT.md#looking-round-before-the-pass-practice-pitch-6)
- [Risky passes (practice pitch, 8.1, 6)](history/testing/PASSING_AND_MOVEMENT.md#risky-passes-practice-pitch-81-6)
- [Safe passes (practice pitch, 6, 8.1)](history/testing/PASSING_AND_MOVEMENT.md#safe-passes-practice-pitch-6-81) — Y1–Y5, Z1–Z4
- [Attacks through midfield (practice pitch, step 5: 2.3, 2.4; 3.1, 8.4)](history/testing/PASSING_AND_MOVEMENT.md#attacks-through-midfield-practice-pitch-step-5-23-24-31-84) — AA1–AA9
- [A runner and the man in front of him (practice pitch, 3.1, 7.2, 8.4)](history/testing/PASSING_AND_MOVEMENT.md#a-runner-and-the-man-in-front-of-him-practice-pitch-31-72-84)
- [What he believes about his own legs (practice pitch, 7.2, 8.3, 8.4)](history/testing/PASSING_AND_MOVEMENT.md#what-he-believes-about-his-own-legs-practice-pitch-72-83-84) — BB1–BB8

### [Step 5: attacking transitions, line height and width](history/testing/TEAM_SHAPE.md)

- [Attacking transitions (practice pitch, 2.8)](history/testing/TEAM_SHAPE.md#attacking-transitions-practice-pitch-28)
- [Defensive line height (practice pitch, step 5: 2.6)](history/testing/TEAM_SHAPE.md#defensive-line-height-practice-pitch-step-5-26)
- [Attacking width and spatial intelligence (practice pitch, 2.1, 2.4, 8.3)](history/testing/TEAM_SHAPE.md#attacking-width-and-spatial-intelligence-practice-pitch-21-24-83)

### [Step 6: movement, intention and preparation](history/testing/MOVEMENT_AND_INTENT.md)

- [Reading movement around the ball (practice pitch, Step 6 opening, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#reading-movement-around-the-ball-practice-pitch-step-6-opening-74)
- [Reading movement before a pass or turnover (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#reading-movement-before-a-pass-or-turnover-practice-pitch-step-6-74)
- [Reading a possible run from the situation (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#reading-a-possible-run-from-the-situation-practice-pitch-step-6-74)
- [Body orientation before a run (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#body-orientation-before-a-run-practice-pitch-step-6-74)
- [Reading a possible pass before release (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#reading-a-possible-pass-before-release-practice-pitch-step-6-74)
- [Private pass plans and observable evidence (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#private-pass-plans-and-observable-evidence-practice-pitch-step-6-74)
- [Observable preparation before release (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#observable-preparation-before-release-practice-pitch-step-6-74)
- [Keeping options open under uncertainty (practice pitch, Step 6, 7.4)](history/testing/MOVEMENT_AND_INTENT.md#keeping-options-open-under-uncertainty-practice-pitch-step-6-74)

### [Step 6: passing and receiving coordination](history/testing/PASS_RECEIVE_COORDINATION.md)

- [Passing into movement (practice pitch, Step 6, 7.4)](history/testing/PASS_RECEIVE_COORDINATION.md#passing-into-movement-practice-pitch-step-6-74)
- [From choice to contact (practice pitch, Step 6, 7.4)](history/testing/PASS_RECEIVE_COORDINATION.md#from-choice-to-contact-practice-pitch-step-6-74)
- [Interception after release (practice pitch, Step 6, 7.4)](history/testing/PASS_RECEIVE_COORDINATION.md#interception-after-release-practice-pitch-step-6-74)

### [Step 6: runner coverage and attacking combinations](history/testing/RUNNER_COVER_AND_COMBINATIONS.md)

- [Sharing responsibility for a runner (practice pitch, Step 6, 3.3)](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#sharing-responsibility-for-a-runner-practice-pitch-step-6-33)
- [Attacking combinations (practice pitch, Step 6, 3.6)](history/testing/RUNNER_COVER_AND_COMBINATIONS.md#attacking-combinations-practice-pitch-step-6-36)

### [Rules, offside and protective instincts](history/testing/RULES_AND_INSTINCTS.md)

- [Who is onside? (practice pitch, 3.4, 8.1, 8.3)](history/testing/RULES_AND_INSTINCTS.md#who-is-onside-practice-pitch-34-81-83) — Q1–Q7
- [Knowing the rules (planned: steps 7 and 8, and the referee)](history/testing/RULES_AND_INSTINCTS.md#knowing-the-rules-planned-steps-7-and-8-and-the-referee) — K1–K4, C1–C4, R1–R3
- [Getting set for a hit (instincts, step 1)](history/testing/RULES_AND_INSTINCTS.md#getting-set-for-a-hit-instincts-step-1)
- [Flinching from a ball (instincts, step 2)](history/testing/RULES_AND_INSTINCTS.md#flinching-from-a-ball-instincts-step-2) — I5–I8
- [Hands up (instincts, step 3)](history/testing/RULES_AND_INSTINCTS.md#hands-up-instincts-step-3) — I8–I20
- [Arms, heads and boots (instincts, step 4)](history/testing/RULES_AND_INSTINCTS.md#arms-heads-and-boots-instincts-step-4) — I11–I28

### [Physical benchmarks: historical measurements and test audit](history/testing/PHYSICAL_BENCHMARK_HISTORY.md)

- [Results (2026-12-23)](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#results-2026-12-23) — B1–B8
- [Phase 1A rerun](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#phase-1a-rerun)
- [Traction and braking follow-up](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#traction-and-braking-follow-up)
- [Driving off from standing](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#driving-off-from-standing)
- [Open failures](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#open-failures)
- [Where the game and the evidence disagree (2026-12-23)](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#where-the-game-and-the-evidence-disagree-2026-12-23)
- [Benchmark ratings to revisit](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#benchmark-ratings-to-revisit)
- [Audit of the existing tests](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#audit-of-the-existing-tests)
- [Not calibrated, and why (provisional)](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#not-calibrated-and-why-provisional)
- [Full run (2026-12-23)](history/testing/PHYSICAL_BENCHMARK_HISTORY.md#full-run-2026-12-23)

### [Step 6: future ball-holder anticipation (Proposal 1)](history/testing/FUTURE_HOLDER.md)

- [Future ball-holder anticipation, Proposal 1 (practice pitch, Step 6, 7.4/8.3)](history/testing/FUTURE_HOLDER.md#future-ball-holder-anticipation-proposal-1-practice-pitch-step-6-7483)
- [Targeted receiver-selection correction (31 December, user approved)](history/testing/FUTURE_HOLDER.md#targeted-receiver-selection-correction-31-december-user-approved)
- [Continuous influence (31 December, one approved experiment)](history/testing/FUTURE_HOLDER.md#continuous-influence-31-december-one-approved-experiment)
- [Independent research and architecture review (31 December)](history/testing/FUTURE_HOLDER.md#independent-research-and-architecture-review-31-december)

### [Step 6: defensive cover (rejected Proposal 2)](history/testing/DEFENSIVE_COVER.md)

- [Credible defensive cover — Proposal 2 investigation (31 December, 3.3/8.4)](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--proposal-2-investigation-31-december-3384)
- [Credible defensive cover — one controlled experiment (31 December)](history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--one-controlled-experiment-31-december)
- [Present protection versus future cover — Proposal 2 follow-up (31 December)](history/testing/DEFENSIVE_COVER.md#present-protection-versus-future-cover--proposal-2-follow-up-31-december)
- [Teammate-only cover timing — approved targeted experiment (31 December)](history/testing/DEFENSIVE_COVER.md#teammate-only-cover-timing--approved-targeted-experiment-31-december)
- [Proposal 2 — adverse replay decision audit (31 December)](history/testing/DEFENSIVE_COVER.md#proposal-2--adverse-replay-decision-audit-31-december)

### [Step 6: positional-price audit (skipped Proposal 3)](history/testing/POSITIONAL_PRICE.md)

- [Personal place price — mandatory architectural audit before Proposal 3 (31 December)](history/testing/POSITIONAL_PRICE.md#personal-place-price--mandatory-architectural-audit-before-proposal-3-31-december)

### [Decision variability and uncertainty audits](history/testing/DECISION_UNCERTAINTY.md)

- [Decision variability and reset-aware leg judgement (31 December)](history/testing/DECISION_UNCERTAINTY.md#decision-variability-and-reset-aware-leg-judgement-31-december)
- [Decision uncertainty: representational sampling versus real uncertainty (31 December)](history/testing/DECISION_UNCERTAINTY.md#decision-uncertainty-representational-sampling-versus-real-uncertainty-31-december)
- [Context-reference calibration — bounded validation (31 December)](history/testing/DECISION_UNCERTAINTY.md#context-reference-calibration--bounded-validation-31-december)
- [Forecast reliability and missing velocity uncertainty (31 December)](history/testing/DECISION_UNCERTAINTY.md#forecast-reliability-and-missing-velocity-uncertainty-31-december)
