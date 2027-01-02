# Shared-brain exact-work reuse — source audit (2 January 2027)

Scope: separate from Bounty #3 keeper-lane memo; Mainn after #183/#184. No runtime edits, profiling, test runs or predicted CPU savings. The C++ implementation already has accepted lazy own-loss costs, goal distance arrays, partial Undo and Places conditional coverage reuse; do not duplicate them.

## 1. Identical endpoint geometry for ground and loft variants

In practice/mind/worth.cpp:131–147, 180–215, the four pass options per receiver use the same destination for variants 0/2 and 1/3 (same lead flag); the flight type affects time/spread/control, not that destination. Pure recipient `soon` arrival (`comes`), opponent `room`, both teams' `spare`, goal distance/exp, and own `covers` in_front with zero leave time and endpoint arrival can be evaluated once per pair. Exact inputs are actor x/y/vx/vy, endpoint x/y, ordinary top/accel and, for front coverage, uncertainty and goal. Preserve distinct flight time, arrival races, stops, trajectory screens and `left_to_them` (uses each option's own takes). Both full imagine and partial move must recompute pairs when actor/target changes; Undo retains both entries. Prefer simple pair-local reuse, not global cache.

## 2. Repeated tactical worth calculation in possession

practice/mind/think.cpp:870–879 invokes `a.imagine`, `a.weigh(chance,good,harm)`, scales the external chance array for receiver perception, then `a.worth()` internally re-runs `weigh` on the original unchanged Moment. No option mask filtering occurs until line 901. Aggregate worth from the same **unscaled** arrays before shortlist chance scaling, using the original arithmetic, current on-mask and losses. Do not reuse scaled shortlist odds. `weigh` depends on rush, offside/onside, uncertainty, route rows, timing, W and lazy own-loss costs. Existing cost invalidation stays; harm[HERE] also depends on current good[HERE] and must not be independently cached across opponent moves.

## 3. Exact arrival duplicated in pressure

practice/mind/worth.cpp:180–205, 232, 248, 261–263: `presses(i)` repeats the same `soon` (opponent observed x/y/vx/vy, ball x/y, ordinary top/accel) already in room[i][HERE], because HERE destination equals ball. `opponent` fills that row before both `presses` call sites. Reuse the row value, not a new cache.

## 4. Profiling hypotheses, not proven savings

think.cpp:639–654, 677–680, 741–744 evaluates `go` candidates before deduplication. Count exact clamped x/y/pace repetitions within the same without_it evaluation, same immutable Self/scene/p_without/successor/coverage/tastes; retain offer slots and semantic random draws. Distinct win contexts cannot share. Moment::meets recomputes four ground-route arrival samples used by opponent, but storing them across move/Undo may cost more; exact NOTICE subtraction/order matters. Profile only.

## Acceptance before any separate optimisation

No changed judgement: exact raw float arrays, option worth/aim/slot, all defined Frame/Thought/Event fields, and full menu/uncertainty parity under identical seeds. Include moves/undo, keeper-loss, line-clamped variants, absent/offside, ground/loft, trace/explains on/off. Run affected regression suite, browser and established fixed 110% cumulative gate against 4859ec6 in an isolated interleaved run. Count repeated calls and measure actual wall/CPU saving, never equate local call-count reduction with total engine performance. One exact change at a time, no new weights, global cache or behavior restrictions.

Recommendation: profile route pairing and pressure row reuse first, then raw-array reuse; pursue repeated movement variants only if measured frequency warrants. Await separate approval for implementation.