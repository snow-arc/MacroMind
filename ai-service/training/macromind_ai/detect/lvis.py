import collections
import io
import json
import random
import zipfile
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image

from macromind_ai.detect.lists import save_list, save_photo
from macromind_ai.detect.shapes import clusters, cut_out, overlap, union
from macromind_ai.infer.foods import area


def read_lvis(url):
    raw = requests.get(url, timeout=300)
    raw.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(raw.content)) as packed:
        return json.load(packed.open(packed.namelist()[0]))


def _around(boxes, size, margin):
    left, top, right, low = union(boxes)
    wide, tall = margin * (right - left), margin * (low - top)
    return [max(0, left - wide), max(0, top - tall),
            min(size[0], right + wide), min(size[1], low + tall)]


def _groups(data, spec):
    names = {c["id"]: c["name"] for c in data["categories"]}
    images = {i["id"]: i for i in data["images"]}
    found, foods = collections.defaultdict(list), set(spec["foods"])
    for note in data["annotations"]:
        if names[note["category_id"]] in foods:
            left, top, wide, tall = note["bbox"]
            found[note["image_id"], note["category_id"]].append(
                [left, top, left + wide, top + tall])
    for (image, kind), boxes in found.items():
        row = images[image]
        if kind in row["not_exhaustive_category_ids"]:
            continue
        for group in clusters(boxes):
            cut = _around(group, (row["width"], row["height"]),
                          spec["margin"])
            if min(cut[2] - cut[0], cut[3] - cut[1]) >= spec["smallest"]:
                yield names[kind], row["coco_url"], cut, [
                    b for b in boxes if overlap(b, cut) > 0.4 * area(b)]


def _picked(spec):
    rng, by = random.Random(spec["seed"]), collections.defaultdict(list)
    for url in spec["lists"]:
        for row in _groups(read_lvis(url), spec):
            by[row[0]].append(row)
    for _, rows in sorted(by.items()):
        rng.shuffle(rows)
        rows.sort(key=lambda r: rng.random() * (2 if len(r[3]) < 3 else 1))
        yield from rows[:spec["each"]]


def fetch_lvis(detector, spec):
    def saved(job):
        place, (name, url, cut, boxes) = job
        try:
            image = Image.open(io.BytesIO(requests.get(
                url, timeout=20).content)).convert("RGB")
        except (OSError, requests.RequestException):
            return None
        image, boxes = cut_out(image, boxes, cut)
        file = "piece_%05d.jpg" % place
        save_photo(detector, file, image)
        return {"file": file, "foods": [[name, *box] for box in boxes]}
    with ThreadPoolExecutor(spec["workers"]) as pool:
        rows = list(filter(None, pool.map(saved, enumerate(_picked(spec)))))
    return save_list(detector, "pieces", rows)
