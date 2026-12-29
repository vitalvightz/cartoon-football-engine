# Bracing waits until he has noticed: implementation plan

> **For agentic workers:** use superpowers:executing-plans. Steps use checkbox syntax.

**Goal:** a player tenses only for a collision he has had time to notice; an unexpected hit is met by the touch response the engine already has.

**Architecture:** no new perception. `Known{who, since, last}` already records when each rival was first noticed, and `sure_of` already returns 0 until the player's own reaction time has passed. `foresees` overrides that with `if (sees(...)) sure = 1`. The override may only raise a sureness that is already above 0.

**Spec:** [findings and plan](../specs/2026-12-29-neurological-foundations-design.md), step 1. Approved 29 December 2026, step 1 only, with the user's conditions below.

## Constraints

- Reuse perception, awareness and reaction as they are; no new threat tracker, field or constant.
- Tell anticipated contact from unexpected contact; no universal delay; no delay counted twice.
- Body physics, gait and cutting unchanged. No attribute effects (Layer 10).
- Scenes no more than 10% slower.

## Where each delay stands, so none is counted twice

| Case | Delay before he answers | Change |
|---|---|---|
| Rival already noticed | None; lead time as before (`READY + step + .28 - reaction`) | None |
| Rival new to him | His reaction time from first sight, or that lead time, whichever is later; never the sum | **New** |
| Rival out of view but remembered | None; fades over 2.27 s | None |
| Touched before he noticed | The touch response, `latency()`, from the touch; nothing left over from sight | None |
| Man on the ground in his way | `may_avoid` already waits | None |

This replaces the spec's "one new time in the player row": the existing time does the job. The spec's restarting clock for a known rival who suddenly changes course is left out; the validation measures how much that matters.

**Added while building:** a scene that opens with a rival close by (review focus 3) changed far too much: 38 of 73 two-player scenes. So whoever is in front of a player on the first tick his eyes are open is taken as already noticed (`Press::run`, `contacts.cpp`). [Results](../specs/2026-12-29-neurological-foundations-design.md#step-1-results-29-december-2026).

## Review focus

1. Seen, lost from view and seen again within memory: no second wait.
2. A slow reactor: not charged both for reaction and for shorter lead time.
3. A scene or phase that starts with a rival already close.
4. Touched while still noticing: no slower than a hit from behind.
5. In view and noticed: exactly the old push, not the faded one.

## Task 1: the change

**Files:** `native/movement/awareness.cpp` (`foresees`, signature unchanged), `native/physics/contacts.cpp` (`Press::run`), `tests/test_contacts.py`, `tests/body_helpers.py` (wording).

- [x] Tests first, in `PlayerContactTests`: `foresees(still, near)` with `sure=0` is `None`; with `sure=.5` it equals `sure=1`. A rival first in view .35, .25, .15 and .08 s before contact is not braced for before `reaction`, and not at all in the last two. One noticed, lost and seen again is braced for at once. Existing calls that mean "a rival he has noticed" say `sure=1`.
- [x] Run them: they fail.
- [x] `foresees`: being in view makes him certain only of someone he has noticed.
- [x] Run them: they pass. `python3 -m unittest tests.test_contacts`: no failure beyond the five on `Mainn` at `b7b2e75`.

## Task 2: controlled validation

- [x] The same scenarios on the base commit and the change: seen in good time; never seen; first seen at set leads with reactions .18, .28, .38; known man changing course; touched while noticing. Record onset, push, ground given, falls.
- [x] `tools/checks/same.py compare`; explain every difference.
- [x] Affected suites and the time of the affected scenes, before and after.
- [x] Record results in the spec; update the roadmap; commit. Stop before step 2.
