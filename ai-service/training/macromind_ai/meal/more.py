import numpy as np

from macromind_ai.features.store import has_features, load_features
from macromind_ai.meal.heads import ALBUM
from macromind_ai.meal.rows import USER


def _single(found, first, kitchen, people):
    count = len(found["grams"])
    blank = np.array([""] * count)
    return {"full": found["full"], "food": found["food"],
            "box": found["box"], "grams": found["grams"],
            "share": found.get("share", np.ones(count)),
            "owner": first + np.arange(count),
            "macros": np.full((count, 3), np.nan),
            "pieces": np.full(count, np.nan),
            "people": np.full(count, people),
            "label": found.get("label", blank),
            "kitchen": np.array([kitchen] * count)}


def _join(rows, more):
    return {key: np.concatenate([rows[key], more[key]])
            if rows[key].dtype.kind == "U" else np.concatenate(
                [rows[key], more[key].astype(rows[key].dtype)])
            for key in rows}


def with_more(cfg, rows):
    spec = cfg["meal"]
    for name, kitchen, people in ((spec["items"], ALBUM, 1),
                                  (spec["calibration"], USER, np.nan)):
        if has_features(cfg, spec["backbone"], name):
            found = load_features(cfg, spec["backbone"], name)
            rows = _join(rows, _single(found, len(rows["grams"]), kitchen,
                                       people))
    return rows
