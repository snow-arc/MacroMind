import json
import os

from macromind_ai.weighed.record import EMPTY, row

KEYS = ("protein", "carbs", "fat")
SEEN = ("label", "pieces", "people")


def _load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _grams(said):
    try:
        return float(said[0])
    except (TypeError, ValueError, IndexError):
        return None


def read(cfg, rng):
    spec = cfg["weighed"]["web"]
    said, table = _load(spec["weights"]), _load(cfg["nutrition"]["table"])
    rows = []
    for photo in _load(spec["photos"]):
        path = photo.get("file", "")
        grams = _grams(said.get(path))
        if grams is None or not os.path.isfile(path):
            continue
        entry = table.get(photo.get("label"))
        macros = EMPTY if entry is None else [
            grams * entry["per100"][key] / 100 for key in KEYS]
        rows.append(dict(
            row("web", path, photo["group"], (grams, *macros)),
            **{key: photo.get(key) for key in SEEN}))
    return rows
