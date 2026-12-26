# Frozen V7c feature provenance

The training cache used soccer_xg's `XGModel.load_model('openplay_xgboost_basic')` and its underlying model's positive-class probability. Inputs were attacking-relative coordinates on a 105 x 68 m pitch: x = Wyscout x * 1.05, y = (100 - Wyscout y) * .68. Body part was "head" for tag 403, otherwise "foot". Distance = hypot(105-x,34-y). Angle = atan2(7.3*(105-x),(105-x)^2+(34-y)^2-3.65^2) for x < 105; at the goal line it was pi within the posts and zero outside.

Penalty xG was overwritten with 0.7554. Direct free-kick xG was overwritten with 1/(1+exp(1.544-.032*degrees(angle)+.084*distance)).

Passing xT uses playerank_xt_grid.json and accurate Wyscout Pass events only, with signed destination minus origin threat. Do not substitute carry xT or a different xG model for these frozen inputs.

The exact serialized open-play model and its dependency versions still need to be identified and verified before live inference. The original training cache is not a runtime model. The engine's existing descriptive xG and gameplay probabilities must remain unchanged. Team winner discrimination is not individual rating calibration. No live engine integration is claimed by this document.
