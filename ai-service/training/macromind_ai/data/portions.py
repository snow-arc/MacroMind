import csv
import os


def _nutrition5k(spec):
    targets = {}
    for name in spec["metadata"]:
        with open(os.path.join(spec["root"], name), encoding="utf-8") as fh:
            for row in csv.reader(fh):
                targets[row[0]] = (float(row[2]), float(row[1]))
    return targets


def _nutritionverse(spec):
    targets = {}
    path = os.path.join(spec["root"], spec["metadata"])
    with open(path, encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            targets[row["dish_id"]] = (float(row["total_food_weight"]),
                                       float(row["total_calories"]))
    return targets


TARGETS = {"nutrition5k": _nutrition5k, "nutritionverse": _nutritionverse}


def load_targets(spec):
    return TARGETS[spec["layout"]](spec)
