import csv
import os

from macromind_ai.weighed.sampled import draw


def _truth(source, spec):
    truth = {}
    path = os.path.join(source["root"], source["metadata"])
    columns = [spec["columns"][key]
               for key in ("grams", "protein", "carbs", "fat")]
    with open(path, encoding="utf-8-sig") as fh:
        for cells in csv.DictReader(fh):
            try:
                values = tuple(float(cells[name]) for name in columns)
            except (ValueError, TypeError):
                continue
            truth[cells[spec["dish"]]] = values
    return truth


def read(cfg, rng):
    spec = cfg["weighed"]["phone"]
    truth = _truth(cfg["sources"][spec["source"]], spec)
    return draw(cfg, "phone", truth, rng)
