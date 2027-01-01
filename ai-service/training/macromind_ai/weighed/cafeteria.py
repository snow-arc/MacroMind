import csv
import os

from macromind_ai.weighed.sampled import draw


def _truth(source, columns):
    truth = {}
    for name in source["metadata"]:
        path = os.path.join(source["root"], name)
        with open(path, encoding="utf-8") as fh:
            for cells in csv.reader(fh):
                try:
                    truth[cells[0]] = tuple(float(cells[k]) for k in columns)
                except (ValueError, IndexError):
                    continue
    return truth


def read(cfg, rng):
    spec = cfg["weighed"]["cafeteria"]
    columns = [spec["columns"][key]
               for key in ("grams", "protein", "carbs", "fat")]
    truth = _truth(cfg["sources"][spec["source"]], columns)
    return draw(cfg, "cafeteria", truth, rng)
