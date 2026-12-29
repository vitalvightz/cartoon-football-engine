# Frozen V7c feature provenance

How well V7c, V8 and the legacy rating measure real players: [PLAYER_RATING_VALIDATION.md](PLAYER_RATING_VALIDATION.md).

The training cache used soccer_xg's `XGModel.load_model('openplay_xgboost_basic')` and its underlying model's positive-class probability. Inputs were attacking-relative coordinates on a 105 x 68 m pitch: x = Wyscout x * 1.05, y = (100 - Wyscout y) * .68. Body part was "head" for tag 403, otherwise "foot". Distance = hypot(105-x,34-y). Angle = atan2(7.3*(105-x),(105-x)^2+(34-y)^2-3.65^2) for x < 105; at the goal line it was pi within the posts and zero outside.

Penalty xG was overwritten with 0.7554. Direct free-kick xG was overwritten with 1/(1+exp(1.544-.032*degrees(angle)+.084*distance)).

Passing xT uses playerank_xt_grid.json and accurate Wyscout Pass events only, with signed destination minus origin threat. Do not substitute carry xT or a different xG model for these frozen inputs.

The original training cache is not a runtime model. The engine's existing descriptive xG and gameplay probabilities must remain unchanged. Team winner discrimination is not individual rating calibration. The match report shows V7c ratings (`match/__init__.py`).

## Original VPS model fingerprint

- Source revision: `b9489d929e0fa34771267d429256366d0fda27ad`
- Model path: `soccer_xg/models/openplay_xgboost_basic`
- SHA-256: `27225bb5e2e8c8c31726317e56befe4cf0baa0bea816b9c96bf42e6a0607e2d1`
- xgboost: 1.7.6
- scikit-learn: 0.22.2.post1
- pandas: 1.5.3
- numpy: 1.23.5

Fingerprint and versions reported by the original VPS. Runtime model retrieval and prediction parity have not yet been independently verified.

## Portable model verification

On the original VPS, the classifier booster was exported to `/tmp/playerank_xg.json`. Full-precision preprocessing is committed in `stats/playerank_xg_preprocessing.json`. The portable booster with this preprocessing reproduced all 43,078 cached open-play shot predictions with maximum absolute error 0.0 (XGBoost 1.7.6). The booster is in the repository and `stats/playerank_xg.py` runs it.
