"""Shot-quality xG: fit to observed goals, never to existing xG labels.

Offline model only. The match simulator's outcome probabilities and physics are
not changed by this module.
"""
import math
import pickle
from pathlib import Path


FEATURES = ("distance", "angle", "header", "free_kick", "nearest_defender",
            "blocking_defenders", "keeper_distance", "keeper_offset")


def features(shot, players=()):
    """Shot and visible defender positions, all in metres on a 105 x 68 pitch.

    shot: {"x": ..., "y": ..., "header": bool, "free_kick": bool}.
    Defenders: {"x": ..., "y": ..., "keeper": bool}.
    Both sides attack towards x=105.
    """
    x, y = shot["x"], shot["y"]
    dx = 105 - x
    distance = math.hypot(dx, 34 - y)
    angle = abs(math.atan2(3.66 - (y-34), dx) - math.atan2(-3.66 - (y-34), dx))
    rivals = [p for p in players if not p.get("keeper")]
    keeper = next((p for p in players if p.get("keeper")), None)
    nearest = min((math.hypot(p["x"]-x, p["y"]-y) for p in rivals), default=20.)
    # Defenders within the triangular shooting lane to the goalmouth.
    blockers = sum(x < p["x"] < 105 and abs(p["y"]-(y+(34-y)*(p["x"]-x)/max(dx, 0.01))) <
                   3.66*(p["x"]-x)/max(dx, 0.01) for p in rivals)
    return (distance, angle, float(shot.get("header", False)),
            float(shot.get("free_kick", False)), nearest, float(blockers),
            math.hypot(105-keeper["x"], 34-keeper["y"]) if keeper else 0.,
            abs(keeper["y"]-34) if keeper else 0.)


def train(rows, output):
    """Fit logistic regression on match-separated shot records.

    rows: iterable of (match_id, feature_vector, goal).
    Return held-out Brier score and write a reusable model to output.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import brier_score_loss, log_loss
    from sklearn.model_selection import GroupShuffleSplit
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    rows = list(rows)
    if not rows:
        raise ValueError("No training shots")
    match_ids, vectors, goals = zip(*rows)
    train_ids, test_ids = next(GroupShuffleSplit(n_splits=1, test_size=.2,
                                                random_state=42).split(vectors, goals, match_ids))
    if len(set(goals[i] for i in train_ids)) < 2:
        raise ValueError("Training split must contain goals and misses")
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit([vectors[i] for i in train_ids], [goals[i] for i in train_ids])
    prediction = model.predict_proba([vectors[i] for i in test_ids])[:, 1]
    truth = [goals[i] for i in test_ids]
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    with open(output, "wb") as file:
        pickle.dump(model, file)
    return {"shots": len(rows), "test_shots": len(test_ids),
            "brier": float(brier_score_loss(truth, prediction)),
            "log_loss": float(log_loss(truth, prediction, labels=[0, 1]))}


def predict(model, shot, players=()):
    """Return a descriptive xG probability, not a gameplay outcome."""
    return float(model.predict_proba([features(shot, players)])[0, 1])
