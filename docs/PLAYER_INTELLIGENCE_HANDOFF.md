# Player intelligence: carry on from here

Written 28 December 2026 for a new chat. **What we are doing:** building how players think, in 12 layers, tried on a small separate pitch (`practice/`) before the real game gets it.
**Where we are: layer 2, the whole team. Not finished.** The twelfth version (expecting, and weighing risk) is the newest, merged in #84.

## Read, in this order

1. `CLAUDE.md`, `AGENTS.md`, `docs/MASTER_ROADMAP.md` phase 7 (update only the rows our work changes)
2. `docs/PLAYER_INTELLIGENCE_MAP.md`: the 12 layers and 67 pieces, and how far layer 2 has got
3. `docs/PLAYER_INTELLIGENCE_2_TEAM.md`: the agreed design of layer 2 and its status table
4. `practice/README.md`, then the newest version at the top of `practice/RESULTS.md`
5. Only when needed: `docs/PLAYER_INTELLIGENCE_PERCEPTION.md` (closed, leftovers listed by layer), `docs/ATTRIBUTE_AUDIT.md` (for layer 10), `docs/HUMAN_PLAYERS_PLAN.md`, `docs/PLAYER_INTELLIGENCE_DESIGN.md`, `docs/RESEARCH_INDEX.md`

**Pages.** Public sandbox: https://vitalvightz.github.io/cartoon-football-engine/ (rebuilds by itself when `Mainn` changes). The user's private pages: practice pitch https://claude.ai/artifact/GQvnXA7gisdcroUyyYtjTX and
player brain map https://claude.ai/artifact/Dja3GqopCcvnS24Y1JbjBr. Update the first whenever the brain changes and the second whenever a piece's status changes, without being asked. Build the page with
`python3 -m practice.play build OUT/index.html` (needs `ziglang`, version in `.github/workflows/sandbox.yml`).

## First: the order

The order of work is now the nine steps in `PLAYER_INTELLIGENCE_ORDER.md`, agreed by the user on 28 December, with their conditions at the top. How far we are is in `MASTER_ROADMAP.md`, "In hand". Step 3's checks are C1 to C12 and U1 to U3 in `TESTING_STANDARD.md`; what it hands on is in the step 3 part of that page. Step 4's are D1 to D13; what it tried, dropped and hands on is in its part of that page. **Of step 5 only the first task (getting back together after losing it, 2.7 with 2.2) and what follows from it, the first seconds after the ball changes sides (2.7, 2.8), were approved (user, 29 December); both are done. Moving the ball up through midfield (2.4) is merged. Why he goes forward too much in midfield is looked into (29 December): his choosing is unchanged, how he meets a pass is mended in #106 (merged). Why a cut-out ball is under control at once (the pitch, 29 December) is worked out and merged in #115, N1 to N8: a ball above the knee now comes off a body, brain unchanged. The computing cost and playing a ball first time (8.2, S1 to S9), a body in the ball's way (8.1, V1 to V7) and watching a ball that is coming to him (6, 8.3, W1 to W8): their status is in `MASTER_ROADMAP.md`. Winning the ball back in the other half (2.7) is in #112, merged, approved by the user (L1 to L8). Subsequent work approved on 30 December includes #127 (midfield delay), #129 (running belief), #130 (attacking width, findings only), and the 2.8 attacking-transition review. Current status and gates are in the master roadmap. Ask before any other task.**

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
python3 -m unittest practice.test_practice        # 35 tests, a minute; the classes can run side by side
python3 -m practice.experiments moments           # layer 2 pieces one at a time beside real ranges, 1 minute
python3 -m practice.experiments defending         # defending beside real matches
python3 -m practice.compare c0cf981 .             # eighth version against now, 1 minute; --all for 120 runs, --cost for speed
```

`c0cf981` is the eighth version. Run `compare --all` before believing a small difference, and **score the final code, not the one before the last tidy-up**: a change that only reorders sums still changes every match. The real matches aren't in the
repo; `practice/convert.py` makes them again from the free download (three minutes in all). **Playing real attacks back against our defenders** was the test that settled the last question: scratch work, not in the repo.
