# Perception and physical execution random streams — 31 December

**Independent approved implementation on Mainn 413ff03.** [Expectations](EXPECTATIONS.md) set before changes. [Original audit](https://github.com/vitalvightz/cartoon-football-engine/blob/af0b3b82b9ecaf54666ad03d3500d9f20129f964/docs/experiments/forecast-behaviour/world-rng/README.md) established a causal test-isolation defect, not worse gameplay distributions. Reused the brain/body maps, roadmap, #143, #146, replay and editing tests, and the full engine's existing `match/state.py::Dice` separation. Practice body, detailed engine, calibrated forecast, median and clearance code are untouched.

## Exact change

One additional `Luck sight_luck` in the existing C++ `State` (so rewind/inspection checkpoints already copy it). The current seed formula and execution generator remain; start the sight cursor at the high-bit offset, equivalent to half the 64-bit additive period because the increment is odd. Only `World::look` now uses the sight cursor. No extra random draws, no extra prediction or dependencies, no change to Gaussian/uniform transformations, kick/control/tackle formulas, visual noise correlations, or semantic brain draws. Old-version trajectories need not be identical, but same-version replay must be.

The detailed match already separates randomness by purpose; no production detailed-engine changes. Two streams isolate perception from execution, not every event from every other event. A differing sequence of later physical events can still consume execution randomness differently, and observation branches can still change subsequent sight noise. For exact causal comparisons, preserve frozen inputs.

## Paired native validation

Repeated the actual `World::kick` and `World::touches` controls across the previous 4096 fixed seeds, two skills and two extra-look conditions (32,768 paired event comparisons, reused baseline cases). [Compact results](probe-results.log). Same physical and actor inputs, ordinary extra look consumed 4 or 16 sight uniforms; exact-sight consumed 4.

| Measure | Before split (earlier audit) | After split |
| --- | ---: | ---: |
| Extra look changes physical event velocity | 32,768/32,768 | **0/32,768** |
| First-touch category changes | 24–47% depending on condition/skill | **0%** |
| Pass angle SD at skill 40 / 95 | 1.66° / .56° | 1.655° / .556° |
| Control at skill 40 / 95 (model 37.86% / 85.00%) | 38.40% / 85.64% | 36.28% / 84.79% |

The weak-skill new-sequence count 1486/4096 differs by about 1.6 points from its unchanged formula; descriptive finite-seed variation, no tuning. Stronger passer still has smaller error, stronger receiver still holds far more. All four- and sixteen-draw pairs now have exactly identical velocity/holder/event, no physical cursor advance by a look; native regression also verifies the reverse direction and exact-sight. Unpredictability across seeds remains.

The historical probe and analysis script are linked in the [original audit](https://github.com/vitalvightz/cartoon-football-engine/tree/af0b3b82b9ecaf54666ad03d3500d9f20129f964/docs/experiments/forecast-behaviour/world-rng); apply [probe.patch](probe.patch) and use the original reproduction commands against this unchanged-skill split. No raw repeated sample data committed. The persistent regression extends the existing native chooser check rather than adding a parallel test mechanism.

## Regression and cost

All 65 practice regressions pass independently on split-only (8 targeted + remaining 57) and split-plus-forecast (65). Same-seed, inspect/rewind/edit, sight, private intention, support, contact, skill, and original J8 pass without fixture or threshold changes. [Regression summary](regression.log). Candidate #146 is [assessed independently on the same split streams](forecast-reassessment/README.md); it must not be merged merely because this isolation passes.

Full computing gate (unchanged practice.compare, 96 interleaved 25s starts/version, 40 simulated minutes each, same machine; no other local experiments): [output](cpu.log).

| Version | ms/thought | thoughts/s/player | thinking s/90m | cumulative budget |
| --- | ---: | ---: | ---: | ---: |
| Tenth reference 4859ec6 | .564 | 2.38 | 159.5 | 100.0% |
| Mainn equivalent 7d99264 | .627 | 2.15 | 159.9 | 100.3% |
| Split-only 0e19a5b | .626 | 2.13 | 158.7 | **99.5%** |
| Split + forecast 6aa2708 | .622 | 2.14 | 157.8 | 99.0% |

Both pass the 110% cumulative thinking gate; small differences reflect trajectory/timing variation, not a demonstrated speedup. No extra look draws or runtime abstraction. Independent isolation is recommended for acceptance after review; original #146 stays experimental pending median persistence correction. No merge or clearance/body changes.
