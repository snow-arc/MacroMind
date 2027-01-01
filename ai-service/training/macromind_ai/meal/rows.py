import numpy as np

from macromind_ai.features.store import has_features, load_features
from macromind_ai.meal.album import read_album
from macromind_ai.meal.parts import area_share
from macromind_ai.weighed.manifest import load

MACROS = ("protein", "carbs", "fat")
PHOTO = ("full", "grams", "macros", "kitchen", "label", "pieces", "people")
PART = ("food", "box", "share")
USER = "user"


def take(rows, keep):
    keep = np.nonzero(keep)[0] if keep.dtype == bool else keep
    place = np.full(len(rows["grams"]), -1)
    place[keep] = np.arange(len(keep))
    parts = place[rows["owner"]] >= 0
    out = {key: rows[key][keep] for key in PHOTO}
    out.update({key: rows[key][parts] for key in PART})
    return dict(out, owner=place[rows["owner"][parts]])


def _numbers(rows, keys):
    return np.array([[np.nan if row[key] is None else row[key]
                      for key in keys] for row in rows], dtype=np.float32)


def weighed_rows(cfg):
    album = read_album(cfg)
    if album is None:
        raise SystemExit("no weighed features: run extract_weighed first")
    known = {row["file"]: row for row in
             load(cfg, cfg["weighed"]["manifest"])}
    found = [known.get(name) for name in album["files"]]
    keep = np.array([row is not None for row in found])
    blank = dict.fromkeys(("grams", "pieces", "people") + MACROS)
    found = [row or dict(blank, kitchen="", label="") for row in found]
    return take({
        "full": album["full"].astype(np.float32), "owner": album["owner"],
        "food": album["food"].astype(np.float32), "box": album["box"],
        "share": area_share(album["box"], album["owner"]),
        "grams": _numbers(found, ["grams"])[:, 0],
        "macros": _numbers(found, MACROS),
        "pieces": _numbers(found, ["pieces"])[:, 0],
        "people": _numbers(found, ["people"])[:, 0],
        "label": np.array([row["label"] for row in found]),
        "kitchen": np.array([row["kitchen"] for row in found])}, keep)
