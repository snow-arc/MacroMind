import csv


def load_phashes(cfg):
    table = {}
    path = cfg["sources"]["jordanian"]["manifest"]
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            table[row["class"] + "/" + row["file"]] = row["phash"]
    return table
