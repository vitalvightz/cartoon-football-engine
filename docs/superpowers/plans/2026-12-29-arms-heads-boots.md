# Flinching from rivals' arms, heads and boots: implementation plan

> **For agentic workers:** use superpowers:executing-plans. Steps use checkbox syntax.

**Goal:** the flinch and the guard answer a rival's elbow, hand, head or boot as they answer a ball.

**Done, from the broadcast camera:** an elbow comes up at a man's head in a duel. If he can see it and there is time, his head turns from it, and with more time his hands start up, even as he jumps for the ball. From behind it simply hits him. Two men going up for a header look as they do now.

**Architecture:** one more source for the estimate the ball already gives (when, where, how fast). The neck and arms do not know which it was, except that wanting the ball excuses only the ball.

**Spec:** [findings and design](../specs/2026-12-29-neurological-foundations-design.md), "Step 4 results". Approved 29 December 2026.

## Constraints

- Body physics, gait, cutting and contacts unchanged; `practice/` untouched; no attribute effects; no pose, sequence or named state.
- Off in matches (`physics.settings.MIND_LIMBS`).

## Review focus

1. Flinching in ordinary jostling. 2. Header duels. 3. A hand and the elbow behind it counted as two scares. 4. A man on the ground. 5. Cost in a crowd.

## Task 1

**Files:** `native/physics/hands.cpp` (`swung_at_head`, `scares`, `use_neck`), `arms.cpp`, `zones.cpp`, `press.hpp`, `person.hpp`; `native/body/trunk.cpp`; `movement/player.py`, `player_row.py`, `native/movement/player.hpp` (`swung`); `physics/settings.py`, `play.py`; `tools/viz/scenes.py`; `tests/test_limbs.py`.

- [x] Checks I11 and I21 to I27 in `tests/test_limbs.py`.
- [x] Build; run them.
- [x] A man on the ground: reuse the neck and arm targets.

## Task 2: validation

- [x] Every scene and 66 passages against `ac6e8c4`, switch off (identical) and on; false alarms counted in play; affected suites; time on an idle machine.
- [x] Drawings beside the photographs. Results, dependencies, roadmap; commit; push.
