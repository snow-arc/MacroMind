import ast
import os
import zlib

from macromind_ai.data.nv_items import read_nvreal


def _class_names(path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("names:"):
                return ast.literal_eval(line.split(":", 1)[1].strip())
    raise SystemExit("no class names in " + path)


def _label_rows(path):
    with open(path, encoding="utf-8") as fh:
        rows = [line.split() for line in fh if line.strip()]
    return [row for row in rows if len(row) == 6]


def _items_in(spec, folder, split, names):
    items = []
    labels = os.path.join(spec["root"], spec["base"], folder, "labels")
    for name in sorted(os.listdir(labels)):
        image = spec["base"] + "/" + folder + "/images/" + name[:-4] + ".jpg"
        if not os.path.exists(os.path.join(spec["root"], image)):
            continue
        for row in _label_rows(os.path.join(labels, name)):
            food, grams = names[int(row[0])], float(row[5])
            portion = ("%s|%.1f" % (food, grams)).encode()
            if grams > 0:
                items.append({"file": image, "food": food, "grams": grams,
                              "box": [float(v) for v in row[1:5]],
                              "split": split,
                              "group": zlib.crc32(portion) % spec["folds"]})
    return items


def read_fpb(spec):
    names = _class_names(os.path.join(spec["root"], spec["base"],
                                      "data.yaml"))
    return [item for folder, split in spec["splits"].items()
            for item in _items_in(spec, folder, split, names)]


ITEM_READERS = {"fpb": read_fpb, "nutritionverse": read_nvreal}
