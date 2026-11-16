import csv
import os


def load_targets(spec):
    targets = {}
    for name in spec["metadata"]:
        with open(os.path.join(spec["root"], name), encoding="utf-8") as fh:
            for row in csv.reader(fh):
                targets[row[0]] = (float(row[2]), float(row[1]))
    return targets
