import csv
import os

SOURCES = ("fndds", "sr")


def _table(cfg, source, name):
    folder = cfg["nutrition"][source]
    path = os.path.join(cfg["sources"]["usda"]["root"], folder, folder, name)
    with open(path, newline="", encoding="utf-8") as fh:
        yield from csv.DictReader(fh)


def _scan_values(cfg, source, wanted, values):
    codes = {code: key
             for key, code in cfg["nutrition"][source + "_codes"].items()}
    for row in _table(cfg, source, "food_nutrient.csv"):
        if row["fdc_id"] in wanted and row["nutrient_id"] in codes:
            values[row["fdc_id"]][codes[row["nutrient_id"]]] = float(
                row["amount"])


def load_values(cfg, ids):
    wanted = {str(i) for i in ids}
    values = {i: {} for i in wanted}
    for source in SOURCES:
        _scan_values(cfg, source, wanted, values)
    return values


def load_servings(cfg, ids):
    wanted = {str(i) for i in ids}
    servings = {}
    for source in SOURCES:
        for row in _table(cfg, source, "food_portion.csv"):
            grams = float(row["gram_weight"] or 0)
            if row["fdc_id"] not in wanted or grams <= 0:
                continue
            if row["portion_description"] == \
                    cfg["nutrition"]["default_portion"]:
                servings[row["fdc_id"]] = grams
            else:
                servings.setdefault(row["fdc_id"], grams)
    return servings
