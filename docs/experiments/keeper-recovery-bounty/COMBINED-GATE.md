# Combined gate after merging Bounty #1

Bounty #1 #184 merged runtime commit 136c1d1f13d619bd0f9f7d4f0ee559cc549e3a86; later Mainn e04c8a02be46bed139b0ef9880889a2d8bded7c2 adds only evidence. The historical #183 head was bb02ee7f2f335d22287df36d6facc8c6bab0bde6. Its exact patch applied cleanly to the merged #184 runtime. No change to either correction; exact combined candidate Git blob IDs `practice/mind/think.cpp` 417ec447e2a44568106df294cbed57c4a1a62ee0 and `practice/test_choice.cc` cb2a24ab381ab180386bb889b15ea4b0bde9fba2.

Full 96 interleaved 25-second ordinary practice simulations per revision, 2,400 simulated seconds each, pinned to CPU6, fixed reference 4859ec6. Existing `practice.compare.timed/think` measures total thought CPU seconds. An earlier interrupted run was discarded; no partial results used for acceptance.

| Build | CPU seconds | Thoughts | ms/thought | fixed baseline |
| --- | ---: | ---: | ---: | ---: |
| 4859ec6 | 69.127872 | 125614 | .550320 | 100.000% |
| Mainn #184 | 73.111009 | 112353 | .650726 | 105.762% |
| exact #184 + #183 | 74.482375 | 112763 | .660521 | **107.746%** |

Increment 1.984 percentage points vs fixed reference, or 1.876% more total thought CPU than same-session #184. **Pass** fixed 110% ceiling. Remaining headroom 2.254 percentage points for this run. Prior separate benchmark sessions are not added together.

The independent #183 ordinary 320-pair study isolated #183 against its original base; this new test is a combined CPU/regression gate, not independent proof of interaction-free combined match behaviour. No PR merge or runtime change authorized by this evidence alone. The shot covariance omission is separately documented in the [Bounty #3 evidence checkpoint](https://github.com/vitalvightz/cartoon-football-engine/blob/5db408b853a383bfff29595db4e2452fff1ab3d6/docs/experiments/shooting-uncertainty-bounty/README.md); it is not a reason to restore goalkeeper teleportation or tune shot rates.

See raw gate output and existing timing driver next to this file.

## Combined sandbox regressions

`python -m unittest practice.test_practice`: **65/65 passed** (238.461 s). This includes both the keeper recovery and corrected tackle consequence native probes, covariance, independent random streams, leg controls, physical laws and existing decision invariants. Earlier individual candidate CI/regression results remain recorded in RESULTS.md; no claim that the combined build has independently rerun all detailed-engine CI or the 320-match study.

## Completion — merged runtime

Owner approved #183 and it merged 2 January 2027 at `5e0ea92b3efbe0ed0fcc08c9ae937c83843d6b38`. Verified exact runtime blob IDs above against Mainn. Refreshed [sandbox CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53249064846) passed; [engine CI](https://github.com/vitalvightz/cartoon-football-engine/actions/runs/53249064716) 697 run, eight known failures/eight known errors, seven expected failures; all 13 non-unit jobs passed. Exact base comparison: 16 baseline, zero new/changed, zero no longer reported, zero removed/added/new skips or changed expected failures. Bounty #3 stays separate and unmerged.
