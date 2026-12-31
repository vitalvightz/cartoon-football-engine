# Step 7 — Positional intelligence research standard

**Binding for every foundational position (brain map 4.1–4.8).** The goal is to understand what a footballer knows, values, notices and considers because of his position, not to prescribe how he moves. Programme the brain, not the behaviour.

## Universal checklist

Use the same checklist for every foundational position. Complete all applicable items and record their evidence before moving to another position. Read only relevant sources and reuse established research, calculations and tests.

### 1. Understanding the position

- [ ] Purpose: why does this position exist?
- [ ] Objectives: what is the player trying to achieve?
- [ ] Responsibilities: what is he responsible for personally and collectively?
- [ ] Priorities: what matters most, and when?
- [ ] Trade-offs: what does he sacrifice by pursuing one objective over another?

### 2. Understanding the game

- [ ] Responsibilities when his team has possession.
- [ ] Responsibilities when the opposition has possession.
- [ ] Responsibilities immediately after winning possession.
- [ ] Responsibilities immediately after losing possession.
- [ ] How pitch location influences his judgement.
- [ ] How pressure, space and time influence his judgement.
- [ ] How formations and manager instructions influence his priorities.

### 3. Perception and anticipation

- [ ] What information does he actively look for?
- [ ] Which teammates and opponents matter most?
- [ ] What movements and threats does he anticipate?
- [ ] What information is uncertain or unavailable?
- [ ] What makes him reconsider his expectations?

### 4. Decision-making

- [ ] What decisions are available to him?
- [ ] What makes each decision attractive or dangerous?
- [ ] When is leaving his position worthwhile?
- [ ] When should he commit, hesitate or reconsider?
- [ ] How do his physical capabilities and technical attributes influence his decisions?

### 5. Relationships and coordination

- [ ] How does he understand neighbouring positions?
- [ ] How does he support teammates?
- [ ] How does he understand cover and shared responsibilities?
- [ ] How does another player's movement change his own judgement?

### 6. Research and evidence

- [ ] Consult professional coaches and players (published explanations or existing evidence; no need to contact anyone).
- [ ] Consult governing-body coaching material, e.g. FIFA and UEFA.
- [ ] Consult relevant scientific studies.
- [ ] Examine real match footage and tracking data where useful, keeping reserved datasets locked.
- [ ] Separate measured evidence from coaching opinion, inference and assumptions.
- [ ] Identify differences between ordinary and elite players.

### 7. Architectural audit

- [ ] Read the relevant [brain map](PLAYER_INTELLIGENCE_MAP.md), body development map in the [roadmap](MASTER_ROADMAP.md) and its linked phase documents, and the current roadmap.
- [ ] Trace the actual implementation, its interactions, previous PRs, experiments and regression tests; identify what the brain already understands.
- [ ] Identify reusable shared calculations.
- [ ] Identify genuinely missing intelligence and recurring football problems attributable to it.
- [ ] Identify unfinished physical dependencies.
- [ ] Avoid duplicating mechanisms or introducing scripted behaviour.

### 8. Implementation and validation

- [ ] Make the smallest justified change, if any.
- [ ] Test individual judgement in controlled situations, with expectations stated before changes.
- [ ] Test coordination with neighbouring positions.
- [ ] Compare against real football using relevant evidence.
- [ ] Visually observe the resulting play.
- [ ] Preserve existing intelligence and regression tests.
- [ ] Maintain the [cumulative CPU budget of 110%](TESTING_STANDARD.md#regression-and-computing-gates).
- [ ] Document outstanding limitations and update the brain map and roadmap.

## How everything connects

Purpose (why am I here?) → responsibilities (what am I responsible for?) → perception (what should I pay attention to?) → anticipation (what might happen next?) → judgement (what matters most right now?) → decision (what is my best available action?) → emergent football behaviour.

## Completion gate

- Start with foundational positions, not specialist roles (4.9). A goalkeeper does not need to be a fully developed sweeper keeper before centre-backs can be started. Select the next foundational position by evidence, dependencies and expected gameplay value, not merely numerical order.
- Keep one concise, linked completion record per position in the existing evidence structure. Account for every checklist item using evidence references and a disposition: **already handled/validated**, **corrected and validated**, **deferred** (exact dependency and resumption condition), or **not applicable** (reason). A tick means the item was assessed and resolved within foundational scope, not necessarily that code was added.
- Do not defer a recurring foundational intelligence fault that can be addressed independently merely to pass the gate. Do not force physical work, specialist variants or unprovable changes into Step 7. Document any legitimate dependency or unresolved limitation transparently.
- Before advancing, confirm every item has a documented disposition, independently testable foundational gaps are addressed or explicitly deferred with user approval, applicable validation passes, and the roadmap/map reflect the true status. Obtain approval for the next position under the [development order](PLAYER_INTELLIGENCE_ORDER.md#how-we-know-a-step-is-done).
- Research and validation already completed elsewhere count when relevant and still valid. No new code, duplicate tests, broad research or full-match benchmarks solely to tick boxes. Use the [binding testing standard](TESTING_STANDARD.md), including targeted tests first and proportional regression/performance checks.


## Match-first gate (approved 31 December 2026)

The 46-item checklist records foundational research, architecture and controlled judgement. It does **not** certify realistic ordinary football. Before advancing to another position, separately establish match-level evidence and obtain review; revisit foundational goalkeeper, centre-back, full-back and defensive midfielder in that order before starting a new position. Prior controlled approvals remain valid in their bounded scope, not match-performance approvals.

Use the established Claude workflow: [five-investigation methodology and source PRs](experiments/goalkeeper-match/METHODOLOGY.md). Freeze the actual runtime and use seeded ordinary practice matches against available professional learning data; compare like situations, record denominators and match-level variability, observe actual paths and replay identical real starting conditions using `practice/replay.py`. Test one competing explanation at a time (perception, prediction, option valuation, decision, execution, team/tactic/attribute and pitch limits). Find recurring real football problems first; then controlled experiments isolate a demonstrated cause. Do not invent a new testing system, change code to fit averages, or count passing controlled tests as match validation. For an approved runtime candidate use exact frozen baseline/paired seeds, pre-stated limits, fresh test seeds, existing regressions and cumulative 110% against 4859ec6. Compare wider gameplay and reject damaging changes. Document unresolved dependencies and keep protected datasets locked pending their existing explicit authorisation. No runtime experimentation solely to complete a tick. [Goalkeeper match-first discovery](experiments/goalkeeper-match/RESULTS.md) accepted; [contextual positioning findings](experiments/goalkeeper-match/CONTEXT_RESULTS.md) await independent review before runtime changes.
