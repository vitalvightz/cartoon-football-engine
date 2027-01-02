# In what order do we build the brain?

**User-approved nine-step order (28 December 2026).** The [master roadmap](MASTER_ROADMAP.md#current-development-state) is the source of live status and approvals. The [brain map](PLAYER_INTELLIGENCE_MAP.md) defines the pieces. This document owns the order and dependencies, not detailed experiment reports. The full [intelligence history](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/README.md) preserves every prior investigation and rejected hypothesis.

## Before choosing the next step

Read the [roadmap's current approvals and blockers](MASTER_ROADMAP.md#current-development-state), the relevant [brain map](PLAYER_INTELLIGENCE_MAP.md) pieces and the [handoff](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/PLAYER_INTELLIGENCE_HANDOFF.md). The decision architecture, accepted bounded clearance mechanism and deferred rebound refinement, and unfinished Steps 4–6 belong to the roadmap. Find their prior evidence in the links below; do not treat an archived approval or experimental result as permission to resume. Keep reserved datasets locked and detailed physics separate.

## The user's conditions

- What real players can do comes first; preserve the distinction between practice pitch and detailed engine.
- Seeing and memory (6.1–6.3) remain provisional. Check only relevant evidence; do not repeat resolved investigations.
- Ratings are verified with their own capability; preserve skill differences. Design a test before a change and judge the intended intelligence, not a forced tactical statistic.
- Test one player, small scenes and whole-team regressions proportionately. Reuse existing research, mechanisms and tests.
- Keep the 110% cumulative practice-brain budget; maintain baseline failures separately.
- The order may change with evidence of a dependency. Obtain approval before advancing.

## The short answer

Stop finishing one layer at a time. Go from **what one player can do**, to **what he expects**, to **what he chooses**, to **two to four men**, to **the whole team**. Then positions, set pieces and personality.
Layer 2 is not thrown away. It becomes the test we run after every step, and we come back to finish it at step 5.

| Step | What | Pieces | Ratings checked with it |
|---|---|---|---|
| **1** | **Test tools and legs** | 9.1, 11.1 | Pace, acceleration, agility |
| **2** | **Expecting** | 7.1, 7.2, 7.3, 8.5 | Anticipation |
| **3** | **Choosing for himself** | 8.1, 8.2, 8.3, 8.6 | Decisions, positioning, off the ball, passing, finishing |
| **4** | **Two to four men together** | 3.1, 3.2, 3.4, 3.5, 3.7, 8.4, 9.2 | Tackling, marking, teamwork |
| **5** | **The whole team** | 1.1, 1.2, 1.6, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8 | None new |
| **6** | **Harder reading and teamwork** | 3.3, 3.6, 6.4, 7.4, 9.3 | Anticipation again, flair |
| **7** | **Positions and set pieces** | 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 5.1, 5.2, 5.3, 5.4, 5.5 | Keeping, crossing, heading |
| **8** | **What makes players different** | 1.3, 1.4, 1.5, 8.7, 10.1, 10.2, 10.3, 10.4, 10.5 | All of them |
| **9** | **The real game** | 9.4, 11.4, 12.3, 12.4 | – |

6.1 to 6.3, 11.2, 11.3, 12.1 and 12.2 are not in a step: they are good enough to build on. 6.1 to 6.3 only for now: they are looked at again at steps 2 and 3, and whenever real measurements turn up.

## Step 7 positional completion gate

Use the [universal positional intelligence checklist](POSITIONAL_INTELLIGENCE_STANDARD.md) **once** to inventory each new foundational position (4.1–4.8). GK, CB, FB and CDM inventories have already been assessed. Once a position has the foundation, develop its professional football abilities through [shadow-play coaching](POSITIONAL_COACHING.md) without repeating research or demanding match statistics for every individual lesson. The checklist is not a certificate of realistic play. Specialist variants (4.9) follow the foundations; select future positions by value and dependencies rather than number.

## What needs what

- **Legs → expecting.** "Can I get there?" is only right if it fits what his legs do.
- **Expecting → choosing.** A choice is worth its gain times its chance. A wrong chance gives a wrong choice, however clever he is.
- **Choosing → small groups.** Pressing is only wise if a mate can cover, and covering only makes sense if somebody presses. So 8.4 and 3.1 must be built **together**.
- **Small groups → whole team → positions.** A position says what a man values. It needs something that already works to change.
- **It also runs backwards.** Only a real situation shows whether a belief is right. So every step is tested in small scenes **and** in whole-team play.

## Ratings: with their piece, then all together

Until now all ratings waited for layer 10. Better in two parts:
1. **With its piece:** does it do one job, once, the right way, about the right size **alone**? A piece isn't finished until its rating is.
2. **At step 8:** do they still work when they are all different?

Whole-team tests keep everyone at 75, so a rating can't hide a fault in the thinking.

## How we know a step is done

1. What should happen in real football is written down **before** we measure.
2. Its own small scenes pass, and its ratings do their one job.
3. Coach individual positions through observed passages and varied scenarios. Use same-seed whole-team statistical comparisons where a shared-brain, unit or team change needs them; preserve the fixed cumulative 110% CPU ceiling against 4859ec6.
4. What is left is written down by piece. After about 40 minutes stuck on one thing, we stop and talk.
5. The user says yes to the next step.

**This replaces** two older rules: "finish layer 2 before layer 3" and "ratings wait for layer 10". It keeps "build only the smallest piece another one needs".

## Computing budget

The reference is the tenth practice brain (`4859ec6`), not whichever previous branch happens to be faster. The [binding test standard](TESTING_STANDARD.md#regression-and-computing-gates) and [current benchmarks](BENCHMARKS.md#latest-verified-measurements) hold the 110% cumulative gate and latest measured cost (#142: 100.1%). Earlier timing conflicts and explanations are retained in [What it costs so far](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/FOUNDATIONS_AND_ORDER.md#what-it-costs-so-far).

## Knowing the rules

Distinguish enforcement by the pitch/referee from a player's understanding of its consequences. Integrate rule knowledge in the relevant intelligence piece: offside judgement (Step 4); restart exceptions, keeper handling, free kicks/walls (Step 7); fouls/cards/advantage and time/score (Step 8). Do not copy legacy random calls into the brain. The [original rule-to-piece table and evidence](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/RULES_AND_RESEARCH.md#knowing-the-rules) retains the exact plan and measured offside results. Factual physical rules and subjective referee judgement have separate [roadmap gates](MASTER_ROADMAP.md#final-rules-review-and-conditions-to-resume-28-december).

## Find the previous work

- [Original foundations, rationale, dependencies and historical cost](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/FOUNDATIONS_AND_ORDER.md)
- [Steps 2–4: expectation, choosing, defending, support, marking and back line](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/STEPS_2_TO_4.md)
- [Step 4–5: deep progression, recovery, turnovers, midfield and pressing](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/STEP_4_TO_5_TRANSITIONS.md)
- [Ball contact, first-time play, receiving, scanning, passing and leg judgement](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/BALL_AND_MOVEMENT.md)
- [Steps 5–6: width, counter-attack, line, combinations and consolidation](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/STEPS_5_AND_6.md)
- [Knowing the rules and original scientific basis](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/history/intelligence/RULES_AND_RESEARCH.md)
- [Handoff](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/PLAYER_INTELLIGENCE_HANDOFF.md), [test criteria and latest measurements](BENCHMARKS.md), [research index](RESEARCH_INDEX.md).

[Historical section-link directory](https://github.com/vitalvightz/cartoon-football-engine/blob/b878b24d8390a8989bf5ea33683d11ea2273aafc/docs/PLAYER_INTELLIGENCE_ORDER.md) (exact pre-cleanup snapshot).
