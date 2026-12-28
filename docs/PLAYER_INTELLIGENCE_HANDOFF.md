# Player intelligence: carry on from here

Written 28 December 2026 for a new chat. **What we are doing:** building how players think, in 12 layers, tried on a small separate pitch (`practice/`) before the real game gets it.
**Where we are: layer 2, the whole team. Not finished.** The ninth version of the brain is the newest.

## Read, in this order

1. `CLAUDE.md`, `AGENTS.md`, `docs/MASTER_ROADMAP.md` phase 7 (update only the rows our work changes)
2. `docs/PLAYER_INTELLIGENCE_MAP.md`: the 12 layers and 67 pieces, and how far layer 2 has got
3. `docs/PLAYER_INTELLIGENCE_2_TEAM.md`: the agreed design of layer 2 and its status table
4. `practice/README.md`, then the newest version at the top of `practice/RESULTS.md`
5. Only when needed: `docs/PLAYER_INTELLIGENCE_PERCEPTION.md` (closed, leftovers listed by layer), `docs/ATTRIBUTE_AUDIT.md` (for layer 10), `docs/HUMAN_PLAYERS_PLAN.md`, `docs/PLAYER_INTELLIGENCE_DESIGN.md`, `docs/RESEARCH_INDEX.md`

**Pages.** Public sandbox: https://vitalvightz.github.io/cartoon-football-engine/ (rebuilds by itself when `Mainn` changes). The user's private pages: practice pitch https://claude.ai/artifact/GQvnXA7gisdcroUyyYtjTX and
player brain map https://claude.ai/artifact/Dja3GqopCcvnS24Y1JbjBr. Update the first whenever the brain changes and the second whenever a piece's status changes, without being asked. Build the page with
`python3 -m practice.play build OUT/index.html` (needs `ziglang`, version in `.github/workflows/sandbox.yml`).

## Next: too few defenders get back

With the ball 20 to 45 m from their goal, ours have 3.6 defenders between ball and goal; real sides 5.5. It is probably behind most of what is still wrong (shots, goals, the last third). **Probably: not proved.** What is known:

- It got a little worse in the ninth version, as passing got better.
- Six seconds and more after losing the ball it is still 3.7, so it is not only slowness to get back.
- After losing it, the three nearest don't close in (they end 1.3 m further away after 2 s; real 3.3 to 4.4 m, probably because a real side that wins it moves it away from them) and the other seven run back 3.2 m in 4 s (real about 0). So they **do** run back;
  the question is why the ball still ends up past them.
- The nearest defender is goal side of the ball .51 of the time, real .81.

First find the cause with controlled tests: do they not know, not see the point (`lab.moment`: move one man goal side and ask what it is worth), think they can't get there, or choose something else? Then change the brain.

Then the rest of layer 2: rarely switching sides (2.4), .06 against .11 to .22; not wide enough with the ball (2.1), 41 m against 46; height dial too weak (2.6); ball behind the defence valued too high (2.5), pictured .035 against .009 but only
14 cases; offside 10.7 against 1.7; easy passes to free men cut out close to the passer.

## Already tried, don't repeat

- "Having the ball is valued too highly": **no.** On 9,712 real moments the ninth version is slightly better than the eighth.
- "He overrates being through on goal": **no.**
- "Missing cover (3.1) is why defending is bad": tested, **not the main cause.** Covering a gap now works.
- "He plays balls behind the line by bad luck": **no,** by his own sums it is his best choice .96 of the time.
- "Better players win it back sooner" (2.7) can't be judged until layer 10: ratings for choosing are too weak.

## How the user wants it done

- **Programme the brain, not the behaviour.** No scripts, no forced runs, no team brain, no roles before their layer. Players judge from what they perceive.
- **Real football is the reference, not the engine.** Statistics check the work; they are never a target to tune to.
- Prove the cause by a controlled test **before** changing the brain. Write expected values down before measuring. Same seeds for every version.
- Finish layer 2 before layer 3; only the smallest piece of a later layer, and only when a test shows it is needed. Write leftovers down by layer. **Ask before starting the next layer, and say when layer 2 is done.**
- One brain only. Keep the practice pitch small. Don't touch the game engine or the detailed body.
- Over 10% slower: stop and say what it buys. After 40 minutes on one problem: check in.
- Plain words (age 11 to 14), short answers, few questions, speeds in km/h. No pull request without a yes; never merge.

## Tools

```
python3 -m unittest practice.test_practice        # 27 tests, 45 s
python3 -m practice.experiments moments           # layer 2 pieces one at a time beside real ranges, 1 minute
python3 -m practice.experiments defending         # defending beside real matches
python3 -m practice.compare c0cf981 .             # eighth version against now, 1 minute; --all for 120 runs, --cost for speed
```

`c0cf981` is the eighth version. Run `compare --all` before believing a small difference, and **score the final code, not the one before the last tidy-up**: a change that only reorders sums still changes every match. The real matches aren't in the
repo; `practice/convert.py` makes them again from the free download.
