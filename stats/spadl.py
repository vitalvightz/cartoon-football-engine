"""Lossless action export for optional offline Soccer xG scoring.

No model is loaded during matches. Unknown action details remain missing.
"""


def action_events(report):
    """Return the unified time-ordered action view without duplicating events on disk."""
    if "action_events" in report:
        return report["action_events"]
    return sorted(
        (dict(event=e, kind=kind)
         for kind, events in (
             ("pass", report.get("pass_events", ())),
             ("dribble", report.get("dribble_events", ())),
             ("shot", report.get("shot_events", ())))
         for e in events if "time_s" in e),
        key=lambda a: (a["event"]["time_s"], a["event"].get("action_order", float("inf"))))


def action_rows(report):
    """Return observed SPADL-like actions and identifiers of incomplete events."""
    rows, skipped = [], []
    for item in action_events(report):
        event, kind = item["event"], item["kind"]
        start = event.get("shot_xy" if kind == "shot" else "start_xy")
        end = event.get("end_xy")
        order = event.get("action_order")
        if (kind not in ("pass", "dribble", "shot") or start is None
                or (kind != "shot" and end is None)
                or event.get("time_s") is None or event.get("team") is None
                or order is None):
            skipped.append(order)
            continue
        if kind == "shot":
            type_name = {"penalty": "shot_penalty",
                         "direct_free_kick": "shot_freekick"}.get(
                             event.get("type"), "shot")
            result = "success" if event.get("outcome") == "goal" else "fail"
            bodypart = event.get("body_part")
        elif kind == "pass":
            type_name = ("throw_in" if event.get("technique") == "throw_in"
                         else "cross" if event.get("stage") == "cross" else "pass")
            result = "success" if event.get("completed") else "fail"
            bodypart = event.get("body_part")
        else:
            type_name = "take_on"
            result = "success" if event.get("completed") else "fail"
            bodypart = event.get("body_part")
        rows.append(dict(action_order=order, time_seconds=event["time_s"],
                         team=event["team"], player_id=event.get("player_id", event.get("player")),
                         start_x=start[0], start_y=start[1],
                         end_x=None if end is None else end[0],
                         end_y=None if end is None else end[1],
                         type_name=type_name, result_name=result, bodypart_name=bodypart))
    rows.sort(key=lambda r: (r["time_seconds"], r["action_order"]))
    return rows, skipped


def set_piece_predictions(report):
    """Reporting-only penalty and direct free-kick estimates."""
    from math import atan2, degrees, exp, hypot

    predictions = []
    for shot in report.get("shot_events", ()):
        kind = shot.get("type")
        order = shot.get("action_order")
        if order is None:
            continue
        if kind == "penalty":
            xg = 0.7554
        elif kind == "direct_free_kick":
            xy = shot.get("shot_xy")
            side = shot.get("attacking_side")
            if xy is None or side not in (0, 1):
                continue
            d = 105 - xy[0] if side == 0 else xy[0]
            y = xy[1] - 34
            if d <= 0:
                continue
            angle = degrees(atan2(7.32*d, d*d+y*y-3.66**2))
            # Liverpool thesis (2022), Table 4.4; metric geometry assumption.
            # https://livrepository.liverpool.ac.uk/3165982/
            xg = 1/(1+exp(1.544-0.032*angle+0.084*hypot(d,y)))
        else:
            continue
        predictions.append(dict(action_order=order, xg=xg))
    return predictions


def predict_report(report, model_name="openplay_xgboost_basic"):
    """Post-match predictions only; fall back to basic if advanced context is incomplete."""
    import pandas as pd
    from socceraction.spadl import config
    from soccer_xg import utils
    from soccer_xg.xg import XGModel, OpenplayXGModel, _compute_features_game

    rows, skipped = action_rows(report)
    teams = {report["home"]: 0, report["away"]: 1}
    unknown = [r for r in rows if r["team"] not in teams]
    if unknown:
        raise ValueError("Unknown action team; cannot safely assign SPADL direction")
    # The current event feed omits restarts, recoveries and other SPADL actions.
    # Only use the context-dependent advanced model with a separately verified full feed.
    advanced_ok = (report.get("complete_spadl_actions", False) and not skipped
                   and all(r["bodypart_name"] is not None for r in rows))
    if "advanced" in model_name and not advanced_ok:
        model_name = "openplay_xgboost_basic"

    data = pd.DataFrame(rows)
    if data.empty:
        return dict(model=model_name, predictions=set_piece_predictions(report), skipped=skipped)
    data["team_id"] = data["team"].map(teams)
    for name in ("type", "result", "bodypart"):
        data[name + "_id"] = data[name + "_name"].map(
            {v: i for i, v in enumerate((config.actiontypes if name == "type" else getattr(config, name + "s")))})
    data["period_id"] = data["time_seconds"].apply(lambda t: 1 if t < 2700 else 2)
    data["action_id"] = range(len(data))
    game = pd.Series({"home_team_id": 0})
    actions = utils.enhance_actions(data.drop(columns=["type_name", "result_name", "bodypart_name"]))
    x = _compute_features_game(
        game, actions, shotfilter=OpenplayXGModel.filter_shots)
    if x.empty:
        return dict(model=model_name, predictions=set_piece_predictions(report), skipped=skipped)
    model = XGModel.load_model(model_name)
    estimates = model.estimate(x)
    return dict(model=model_name,
                predictions=[dict(action_order=int(data.loc[idx, "action_order"]),
                                  xg=float(estimates.loc[idx, "xG"]))
                             for idx in estimates.index] + set_piece_predictions(report),
                skipped=skipped)
