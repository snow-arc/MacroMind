import csv
import os


def read_nutritionverse(spec):
    entries = []
    path = os.path.join(spec["root"], spec["splits"])
    with open(path, encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            name = row["file_name"]
            entries.append((spec["images"] + "/" + name, name.split("_")[1],
                            spec["names"][row["category"]]))
    return entries
