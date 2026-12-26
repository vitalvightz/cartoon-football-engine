# PlayerRank V7c — frozen release

The 158 coefficients and intercept are copied unchanged from
`playerank_v7_final_comparison.json`, V7c FULL. No new training.

- 1,221/1,460 decisive real matches ranked correctly in leave-one-competition-out evaluation (83.63%).
- 1,247/1,460 correctly ranked on the final model's own training matches (85.41%).
- Neither result establishes individual player rating accuracy or simulator accuracy.
- Post-match only. Existing 3–10 grades, form, physics and RNG are unchanged.

## Usage

Use the existing automatic analytics configuration: `FOOTBALL_XG_COMMAND`
(JSON argv for the isolated Soccer xG environment, running
`-m stats.xg_worker` from the engine directory) and `FOOTBALL_XT_GRID`
(path to Karun Singh's open 12x8 grid). The VPS already has the source grid
at `~/playerank/data/xt_grid.json`; configure the paths for the actual host.
The Python worker uses the basic open-play XGBoost model, plus the existing
penalty and direct free-kick estimates. No new model dependency in the engine.
The worker and grid are not bundled. Without configuration no analytics are
run, and missing shot predictions or pass coordinates are not replaced with
gameplay probabilities.

Read `report.analytics.playerank_v7c.players[PLAYER_ID].score` and
`report.analytics.playerank_v7c.teams[TEAM]`. Status `mapped` means the
supported event adapter completed, not that Wyscout equivalence is proven.
A player's raw score is the sum of general and positional action weights.
The team score adds the intercept once; do not add it per player. Scores are
not calibrated 0–10 ratings or probabilities. Season analytics include
`playerank_v7c_sum`, `playerank_v7c_apps` and `mean_playerank_v7c`,
separated by xG model and grid. Partial mappings are not season-aggregated.
V7c uses net xT from completed passes only, not dribbles or set-piece deliveries.

## Remaining work (not a reason to retrain V7c)

1. C++ migration: bring these reporting fields, action classifications and the
   frozen artifact into the migrated engine; compare same-seed reports before
   switching over. Do not feed ratings into decisions or physics.
2. Dribbling/carry xT: current full-match feed can report identical start and
   end locations on successful dribbles. Record real movement endpoints and
   distinguish controlled carries from take-ons. Report the two separately,
   plus confirmed losses and recoveries. Do not add them to frozen V7c xT.
3. Event mapping: short/forward/backward/switch/cutback/backheel/layoff map to
   simple pass, chipped to high pass, through-ball to smart pass, crosses and
   restarts separately. The simulation does not reproduce Wyscout head/hand
   pass, launch, loose-ball duel, neutral aerial and restart distinctions
   exactly. Press containment/miscontrol are mapped as neutral; fouls are
   counted separately. Key passes and saves use engine counters (definition
   differences remain). Validate against real exported action definitions.
4. xG: verify pre-shot context, model and coordinate/body-part parity, then
   consider advanced xG and validated free-kick/penalty coverage. No result or
   post-shot features in pre-shot xG. Assess actual worker outputs on the VPS.
5. xA and post-shot xG: validate explicit final-pass and shot-to-keeper links;
   post-shot xG requires authoritative shot trajectories and keeper outcomes.
6. Player-facing grade: independently validate individual rankings, minutes,
   positions and calibration before replacing existing 3–10 grades or form.

Validation: 10 local analytics/V7c unit tests and a full seeded simulator
match with synthetic xG/grid, producing 32 player scores. Synthetic fixtures
test wiring, not prediction accuracy. PR #48 and Mainn previously had the same
11 unit failures, two errors and one unexpected success; unrelated existing
engine failures are not repaired by this reporting release.
