import csv
import json
import os


def _union_boxes(coco):
    cats = {cat["id"]: cat["name"] for cat in coco["categories"]}
    boxes = {}
    for ann in coco["annotations"]:
        x, y, w, h = ann["bbox"]
        key = (ann["image_id"], cats[ann["category_id"]])
        old = boxes.get(key, (x, y, x + w, y + h))
        boxes[key] = (min(old[0], x), min(old[1], y),
                      max(old[2], x + w), max(old[3], y + h))
    return boxes


def _dish_weights(spec):
    weights = {}
    path = os.path.join(spec["root"], spec["metadata"])
    with open(path, encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            weights[row["dish_id"]] = {
                row["food_item_type_%d" % k]:
                    float(row["food_weight_g_%d" % k])
                for k in range(1, spec["max_items"] + 1)
                if row.get("food_item_type_%d" % k)}
    return weights


def _image_splits(spec):
    path = os.path.join(spec["root"], spec["splits"])
    with open(path, encoding="utf-8-sig") as fh:
        return {row["file_name"]: spec["names"][row["category"]]
                for row in csv.DictReader(fh)}


def read_nvreal(spec):
    with open(os.path.join(spec["root"], spec["coco"]),
              encoding="utf-8") as fh:
        coco = json.load(fh)
    images = {image["id"]: image for image in coco["images"]}
    weights, splits = _dish_weights(spec), _image_splits(spec)
    items = []
    for (image_id, food), (x0, y0, x1, y1) in _union_boxes(coco).items():
        image = images[image_id]
        name, wide, high = image["file_name"], image["width"], image["height"]
        grams = weights.get(name.split("_")[1], {}).get(food)
        if grams and name in splits:
            items.append({"file": spec["images"] + "/" + name, "food": food,
                          "box": [(x0 + x1) / 2 / wide, (y0 + y1) / 2 / high,
                                  (x1 - x0) / wide, (y1 - y0) / high],
                          "grams": grams, "split": splits[name],
                          "group": -1})
    return items
