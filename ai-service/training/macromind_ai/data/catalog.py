import csv
import os


def list_images(cfg):
    root = cfg["paths"]["data_root"]
    files = []
    labels = []
    for idx, cls in enumerate(cfg["classes"]):
        for name in sorted(os.listdir(os.path.join(root, cls))):
            if name.endswith(".jpg"):
                files.append(cls + "/" + name)
                labels.append(idx)
    return files, labels


def load_phashes(cfg):
    table = {}
    with open(cfg["paths"]["manifest"], newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            table[row["class"] + "/" + row["file"]] = row["phash"]
    return table
