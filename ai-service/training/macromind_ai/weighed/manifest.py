import csv
import math

import numpy as np

from macromind_ai.weighed.guard import refuse_kitchen, refuse_paths, relative
from macromind_ai.weighed.record import EMPTY
from macromind_ai.weighed.registry import reader

VALUES = ("grams", "protein", "carbs", "fat", "pieces", "people")


def _kept(cfg, name, rows):
    settings = cfg["weighed"]
    low = settings[name]["min_grams"]
    high = settings[name].get("max_grams", math.inf)
    kept = []
    for entry in rows:
        if low <= entry["grams"] <= high:
            entry["file"] = relative(settings["root"], entry["file"])
            if name not in settings["macros"]:
                entry.update(zip(VALUES[1:], EMPTY))
            kept.append(entry)
    return kept


def build(cfg):
    settings = cfg["weighed"]
    names = [refuse_kitchen(name) for name in settings["kitchens"]]
    rng = np.random.default_rng(settings["seed"])
    for name in names:
        refuse_paths(settings["root"], settings.get(name, {}))
        try:
            rows = reader(name)(cfg, rng)
        except FileNotFoundError as missing:
            yield name, [], "missing " + str(missing.filename)
            continue
        kept = _kept(cfg, name, rows)
        yield name, kept, "" if kept else "no weighed photos found"


def save(cfg, rows, path):
    columns = cfg["weighed"]["columns"]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(columns.values())
        for entry in rows:
            refuse_kitchen(entry["kitchen"])
            relative(cfg["weighed"]["root"],
                     cfg["weighed"]["root"] + "/" + entry["file"])
            writer.writerow("" if entry.get(key) is None else entry[key]
                            for key in columns)


def load(cfg, path):
    columns = cfg["weighed"]["columns"]
    rows = []
    with open(path, encoding="utf-8", newline="") as fh:
        for cells in csv.DictReader(fh):
            entry = {key: cells.get(name, "")
                     for key, name in columns.items()}
            refuse_kitchen(entry["kitchen"])
            for key in VALUES:
                entry[key] = float(entry[key]) if entry[key] else None
            rows.append(entry)
    return rows
