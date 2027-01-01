> Archived Step 6 handoff. Historical instructions and checkpoint statuses are not current approvals. Use the [current roadmap](../../MASTER_ROADMAP.md#current-development-state) and [development order](../../PLAYER_INTELLIGENCE_ORDER.md).

# Player intelligence: carry on from here

The practice pitch tests how players think before the brain goes into the full game. See the [master roadmap](../../MASTER_ROADMAP.md#current-development-state) for the branch, approvals and next step.

## Read, in this order

1. `AGENTS.md`, `CLAUDE.md`, then the master roadmap’s current state and Phase 7
2. `docs/PLAYER_INTELLIGENCE_MAP.md`: the 12 layers and 67 pieces, and how far layer 2 has got
3. `docs/PLAYER_INTELLIGENCE_2_TEAM.md`: the agreed design of layer 2 and its status table
4. `practice/README.md`, then the newest version at the top of `practice/RESULTS.md`
5. Only when needed: `docs/PLAYER_INTELLIGENCE_PERCEPTION.md` (closed, leftovers listed by layer), `docs/ATTRIBUTE_AUDIT.md` (for layer 10), `docs/HUMAN_PLAYERS_PLAN.md`, `docs/PLAYER_INTELLIGENCE_DESIGN.md`, `docs/RESEARCH_INDEX.md`

**Pages.** Public sandbox: https://vitalvightz.github.io/cartoon-football-engine/ (rebuilds by itself when `Mainn` changes). The user's private pages: practice pitch https://claude.ai/artifact/GQvnXA7gisdcroUyyYtjTX and
player brain map https://claude.ai/artifact/Dja3GqopCcvnS24Y1JbjBr. Update the first whenever the brain changes and the second whenever a piece's status changes, without being asked. Build the page with
`python3 -m practice.play build OUT/index.html` (needs `ziglang`, version in `.github/workflows/sandbox.yml`).

## First: the order

Use the [nine-step order](../../PLAYER_INTELLIGENCE_ORDER.md). The validated runtime in #129 corrected what players expect of their own legs. #130 merged the width investigation without changing that runtime. The [2.8 evidence](../../history/testing/TEAM_SHAPE.md#attacking-transitions-practice-pitch-28) carries forward #131’s transition checkpoint. Early progression after a deep regain remains open. Claude’s branch-only `2fb67a2` checks slow balls going out after #129 and has no runtime changes or line-height findings.

For defensive line height, start with the [2.6 evidence](../../history/testing/TEAM_SHAPE.md#defensive-line-height-practice-pitch-step-5-26). It compares the manager's height settings on the same seeds, and one practice defender against the full practice defence in the same real clips. Keep the main sequence and the approval gate in the roadmap.

For the Step 6 opening check (7.4), use `python -m practice.replay GERMAN_FOLDER movement`. It starts from information already available to the observer and compares his actual forecast with where teammates and opponents go. The [movement evidence](../../history/testing/MOVEMENT_AND_INTENT.md#reading-movement-around-the-ball-practice-pitch-step-6-opening-74) explains which steady possessions were counted and how to check a cue before a pass or turnover next. Keep the Step 5 replay cases for checking what the new movement reading changes.

For runs before passes and losses, use `python -m practice.replay GERMAN_FOLDER changes`. The [follow-up check](../../history/testing/MOVEMENT_AND_INTENT.md#reading-movement-before-a-pass-or-turnover-practice-pitch-step-6-74) found shorter position errors with recent acceleration but mixed results on who gets nearer the space. Keep the current forecast until a cue improves that judgment too.

For cues about intentions, use `python -m practice.replay GERMAN_FOLDER intent`. The [intent check](../../history/testing/MOVEMENT_AND_INTENT.md#reading-a-possible-run-from-the-situation-practice-pitch-step-6-74) reuses existing pass values and normal perception. It separates seeing an opportunity from knowing whether a player will take it. The controlled cue works for the scene tested. The tracking sample does not justify changing the forecast.

For body orientation, use `python -m practice.movement_orientation`. The [orientation check](../../history/testing/MOVEMENT_AND_INTENT.md#body-orientation-before-a-run-practice-pitch-step-6-74) keeps the same standing pass opportunity and only turns the prospective runner. It separates the runner's physical start from what the passer or defender knows. Use the live replay thoughts where the observation must follow the prescribed external track.

Use `python -m practice.pass_intention` for the [private-plan boundary](../../history/testing/MOVEMENT_AND_INTENT.md#private-pass-plans-and-observable-evidence-practice-pitch-step-6-74). The carrier’s selected aim has been removed from the observer’s picture. The paired fixture tests real ball observations after follow-through, holding possession and a late opposite release. Keep the older preparation audit pinned to its original checkpoint.

Use the [professional men's footage pilot](../../history/testing/MOVEMENT_AND_INTENT.md#observable-preparation-before-release-practice-pitch-step-6-74) for preparation, holding and late changes. Compare outcomes in continuous possessions and time the visible preparation, any supported early read and physical movement independently. The college camera check is separate. Use public training footage or footage authorised for the project.

Use [the options check](../../history/testing/MOVEMENT_AND_INTENT.md#keeping-options-open-under-uncertainty-practice-pitch-step-6-74) to separate early positioning from the passer’s aim. In the same setup a pass to a moving player's feet and the existing near ground-pass target can give very different outcomes.

[Live passing into movement](../../history/testing/PASS_RECEIVE_COORDINATION.md#passing-into-movement-practice-pitch-step-6-74) compares 3,193 real exchanges, 24 short practice matches and 83 paired German restarts. Use `python -m practice.receiving_sample GERMAN_FOLDER LEARN_FOLDER` and `python -m practice.moving_receiver`. [Choice to contact](../../history/testing/PASS_RECEIVE_COORDINATION.md#from-choice-to-contact-practice-pitch-step-6-74) links actual kicks, including failed attempts. Use `python -m practice.pass_contact GERMAN_FOLDER LEARN_FOLDER RAW_FOLDER`. [Interception after release](../../history/testing/PASS_RECEIVE_COORDINATION.md#interception-after-release-practice-pitch-step-6-74) matches ordinary thoughts strictly before release and uses the touch event to recognise first-time play. [Runner coverage evidence](../../history/testing/RUNNER_COVER_AND_COMBINATIONS.md#sharing-responsibility-for-a-runner-practice-pitch-step-6-33) reuses the line-height setup and records when the lane stays covered without following a runner. The quiet-ball shortfall remains open. [Attacking combinations](../../history/testing/RUNNER_COVER_AND_COMBINATIONS.md#attacking-combinations-practice-pitch-step-6-36) checks 910 real exchange proxies, 32 practice games and matched replays with no production change. Use `python -m practice.combination_sample GERMAN_FOLDER LEARN_FOLDER`, `--second-only` for the live second-choice restarts and `--controls` alone for controlled geometry. Check whether a future receiver can exploit a clearly distinct route with visible cues and whether a committed runner reacts when that route shuts; do not treat a real pass as the only correct choice. See the roadmap for approval/status. Keep width, deep transitions and line height open.

## An older finding: the ball is lost too near home (worked on since in step 5, not the next task)

Defenders getting back is **solved** (tenth version): on the same real attacks ours have 5.1 men goal side, real sides 5.2. In whole matches it is still 4.6 against 5.5, because 63% of those moments come from balls lost 20 to 45 m from their own goal (real 41%).
Real sides lose them 21 m on, past their own men; ours 10 m on, close to the passer (over 20 m: .16, real .47). Find out why first: does he not see the man who cuts it out, misjudge him, or have nobody free further up?

Then, newly seen in the tenth version: after losing it the other seven run back 6.6 m in 4 s, real sides about 0. And real sides go by the ball and pitch for their places **with** the ball too, but that made ours run 18.5 km: how they stand with the ball needs looking at first.

Then the rest of layer 2: rarely switching sides (2.4), .04 against .11 to .22; not wide enough with the ball (2.1), 41 m against 46; height dial too weak (2.6); ball behind the defence valued too high (2.5), pictured .035 against .009 but only
14 cases; offside is nearly right now (2.6, real 1.7); too few passes over halfway from the back.

## Already tried, don't repeat

- "Having the ball is valued too highly": **no.** On 9,712 real moments the ninth version is slightly better than the eighth.
- "He overrates being through on goal": **no.**
- "Missing cover (3.1) is why defending is bad": tested, **not the main cause.** Covering a gap now works.
- "He plays balls behind the line by bad luck": **no,** by his own sums it is his best choice .96 of the time.
- "They don't see well enough to get back": **no.** With perfect sight 4.46 men, not 4.35.
- "Better players win it back sooner" (2.7) can't be judged until layer 10: ratings for choosing are too weak.

## How the user wants it done

- **Programme the brain, not the behaviour.** No scripts, no forced runs, no team brain, no roles before their layer. Players judge from what they perceive.
- **Real football is the reference, not the engine.** Statistics check the work; they are never a target to tune to.
- Prove the cause by a controlled test **before** changing the brain. Write expected values down before measuring. Same seeds for every version.
- Follow the nine steps; only the smallest piece of a later step, and only when a test shows it is needed. Write leftovers down by piece. **Ask before starting the next step, and say when a step is done.**
- One brain only. Keep the practice pitch small. Don't touch the game engine or the detailed body.
- Over 10% slower: stop and say what it buys. After 40 minutes on one problem: check in.
- Plain words (age 11 to 14), short answers, few questions, speeds in km/h. No pull request without a yes; never merge.

## Tools

```
python3 -m unittest practice.test_practice        # practice-pitch test suite
python3 -m practice.experiments moments           # layer 2 pieces one at a time beside real ranges, 1 minute
python3 -m practice.experiments defending         # defending beside real matches
python3 -m practice.compare c0cf981 .             # eighth version against now, 1 minute; --all for 120 runs, --cost for speed
```

For exact paired comparisons use the commits and seeds in the evidence. The cumulative cost reference is `4859ec6`. Use `python3 -m practice.replay FOLDER line` for the existing back-line benchmark and `practice.replay.defend(..., only=k)` for a single practice defender among real teammates. Rebuild local datasets with [the converter](../../../practice/README.md#the-real-matches). Use the German matches for the whole defensive line and only observed near-ball positions from SkillCorner `learn`. Leave protected matches closed until a finished step has written expectations.


**Proposal 1 checkpoint (31 Dec):** [Future-holder experiment](../../history/testing/FUTURE_HOLDER.md#future-ball-holder-anticipation-proposal-1-practice-pitch-step-6-7483) reverted after both the original and the approved selection correction failed to activate the extra scene. The correction distinguishes open from blocked relay candidates, but the original confidence gate still excludes them. Those gated variants remain archived; the subsequent continuous variant supersedes them. Proposals 2 and 3 remain paused.

**Continuous influence checkpoint (31 Dec):** [Approved controlled experiment](../../history/testing/FUTURE_HOLDER.md#continuous-influence-31-december-one-approved-experiment) removes only the extra cutoff. Same confidence, 64 active scenes and larger credible judgement effects; no changed controlled paths. [Independent evidence review and full gate](../../history/testing/FUTURE_HOLDER.md#independent-research-and-architecture-review-31-december) completed, 97.2% of reference against 110%. User approved [#140](https://github.com/vitalvightz/cartoon-football-engine/pull/140) for Mainn as a validated judgement mechanism only. No further tuning, no proven match improvement, and no work on proposals 2/3 before independent review and approval.

**Proposal 2 investigation (31 Dec):** [measurement and recommendation](../../history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--proposal-2-investigation-31-december-3384) documents projected proximity vs existing `soon`, common-horizon controls, 86 usable starts from #139 and the unresolved intent/alternate-threat distinction. User approved one experiment, [completed](../../history/testing/DEFENSIVE_COVER.md#credible-defensive-cover--one-controlled-experiment-31-december): 128 controlled starts, 96 paired replays, 31/31 tests; 95.3% of tenth reference vs 93.3% refreshed base (110% limit, passes). Direction judgement improved in isolation; aggregate runner danger unchanged and a common-screen case was overcharged. Runtime retained at #140; patch archived. Await review of evidence, not further tuning. Proposal 3 remains paused.

**Proposal 2 follow-up (31 Dec):** [present vs future protection](../../history/testing/DEFENSIVE_COVER.md#present-protection-versus-future-cover--proposal-2-follow-up-31-december) found existing lane/arrival judgement already handles shared protection; the failed trial additionally charged the observer for braking/returning to each threat. Recommend a narrower teammate-only timing correction; no implementation approved, Proposal 3 paused.

**Proposal 2 targeted teammate-only experiment (31 Dec):** [results](../../history/testing/DEFENSIVE_COVER.md#teammate-only-cover-timing--approved-targeted-experiment-31-december), 192 controls including 64 moving/disappearing screens, 31/31 tests; 100.4% of tenth reference vs 98.5% refreshed base (110% limit, passes). Initial gain/effort and choices unchanged, stationary shared/free/busy prices exact. 96 danger proxy 30.79%→31.25% (1 better, 4 worse, 91 unchanged). Recommend provisional controlled judgement only; awaits approval, no tuning, Proposal 3 paused.

**Proposal 2 decision audit (31 Dec):** [same-state evidence](../../history/testing/DEFENSIVE_COVER.md#proposal-2--adverse-replay-decision-audit-31-december) found two adverse choices changed through existing choice-noise spread despite unchanged raw preference, and two direct rank changes with fresh sight; neither is proof of intent error. Hold PR #141 for user review; no runtime changes. Separate inspection-buffer lifetime issue verified in diagnostic copies, original control results rechecked.

**User decision and Proposal 3 audit (31 Dec):** both rejected Proposal 2 patches archived; runtime restored exactly to #140, no further corrections. [Mandatory architecture audit](../../history/testing/POSITIONAL_PRICE.md#personal-place-price--mandatory-architectural-audit-before-proposal-3-31-december) finds team coverage-sensitive relief already implemented, personal cost contribution to width but no directly evidenced recurring conditional-relief fault. Recommend skipping the standalone proposal; situational roles remain in their approved stages. No simulation or implementation.
