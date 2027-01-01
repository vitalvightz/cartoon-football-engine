# Documentation directory

Start with [AGENTS.md](../AGENTS.md) and the [current development state](MASTER_ROADMAP.md#current-development-state). Choose one matching route below. For active development, search headings or symbols and fetch the matching line range rather than reading every referenced file end to end. Follow links to **specific headings**, searching for the relevant mechanism or check; do not read the whole directory, completed positions or archive by default. Expand only when technical dependencies or evidence require it.

| Task | Read first | Look up only when relevant |
|---|---|---|
| Shared player intelligence | [Brain map](PLAYER_INTELLIGENCE_MAP.md), [development order](PLAYER_INTELLIGENCE_ORDER.md), [practice code guide](../practice/README.md) | [Research index](RESEARCH_INDEX.md), [prior evidence](history/testing/README.md), [detailed design](PLAYER_INTELLIGENCE_DESIGN.md), [team layer](PLAYER_INTELLIGENCE_2_TEAM.md) |
| Individual positional coaching (default after foundation) | [Coaching guide](POSITIONAL_COACHING.md), relevant [brain map](PLAYER_INTELLIGENCE_MAP.md) section and current position specification | [GK](GOALKEEPER_INTELLIGENCE.md), [CB](CENTRE_BACK_INTELLIGENCE.md), [FB](FULL_BACK_INTELLIGENCE.md), [CDM](DEFENSIVE_MIDFIELDER_INTELLIGENCE.md); [shared-brain/unit match-first rules](TESTING_STANDARD.md#shared-brain-unit-and-team-changes-match-first) when required |
| Foundational position | [Positional standard](POSITIONAL_INTELLIGENCE_STANDARD.md), relevant brain-map section, current position checklist | [Goalkeeper](GOALKEEPER_INTELLIGENCE.md), [centre-back](CENTRE_BACK_INTELLIGENCE.md); [full-back](FULL_BACK_INTELLIGENCE.md), [defensive midfielder](DEFENSIVE_MIDFIELDER_INTELLIGENCE.md) — all four assessed; consult only for relevant responsibilities or evidence; follow section links |
| Physics/body/ball | [Physical development guide](agent-guides/PHYSICS.md), relevant [roadmap phase](MASTER_ROADMAP.md#current-development-state) | [Architecture](../README.md), [physical authority](PHYSICS_AUTHORITY_AUDIT.md), [sandbox guide](SANDBOX_GUIDE.md), [locomotion](PHASE_1A_LOCOMOTION.md) |
| Practice pitch UI | [Practice pitch guide](../practice/README.md) | Brain map section only when a displayed field needs interpretation; existing replay/diagnostic contract. Do not change simulation behaviour for a UI task. |
| Testing/attributes | [Testing standard, permanent rules](TESTING_STANDARD.md#three-kinds-of-test) | [Attribute calibration](ATTRIBUTE_CALIBRATION.md) (one relevant rating), [attribute keys](../ATTRIBUTES.md), [benchmarks](BENCHMARKS.md) (relevant check only), [known failures](KNOWN_TEST_FAILURES.md) |
| Rules, statistics, integration, Unreal | [Relevant roadmap phase](MASTER_ROADMAP.md#current-development-state), [architecture](../README.md) | Follow the phase's evidence links; [sandbox guide](SANDBOX_GUIDE.md) for Unreal data contract |
| Research or previous attempts | [Research index](RESEARCH_INDEX.md) | [Topic archives](history/README.md), [historical Step 6 handoff](PLAYER_INTELLIGENCE_HANDOFF.md) only when needed |

## Keep active documents short

- The roadmap owns approvals, status and next gates. The brain map owns capability status. Do not copy historical timelines into either.
- The positional checklist owns acceptance and links to topic-specific evidence. Detailed research, architecture audits and historical checkpoints belong in the position's subdirectory or existing experiment directory, never in the default reading path.
- Reusable test rules stay in the testing standard; results, rejected proposals and diagnostic artefacts stay in their owning evidence files. Preserve legacy links when moving evidence.
- Do not delete validated findings, research sources or failed approaches merely because they are old. Remove duplicate copies and superseded instructions from the active reading path, preserving their historical record.
