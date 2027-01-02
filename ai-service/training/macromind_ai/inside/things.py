import collections
import io
import os
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image

from macromind_ai.detect.lvis import read_lvis


def read_things(url):
    data, seen = read_lvis(url), collections.defaultdict(list)
    names = {c["id"]: c["name"] for c in data["categories"]}
    sizes = {i["id"]: (i["width"], i["height"]) for i in data["images"]}
    for note in data["annotations"]:
        left, top, wide, tall = note["bbox"]
        x, y = sizes[note["image_id"]]
        seen[note["image_id"]].append((names[note["category_id"]], [
            left / x, top / y, (left + wide) / x, (top + tall) / y]))
    return [(row["coco_url"], seen[row["id"]]) for row in data["images"]]


def _save(job):
    url, path, side = job
    try:
        image = Image.open(io.BytesIO(requests.get(
            url, timeout=20).content)).convert("RGB")
    except (OSError, requests.RequestException):
        return False
    image.thumbnail((side, side))
    image.save(path, quality=82)
    return True


def save_photos(urls, root, spec):
    os.makedirs(root, exist_ok=True)
    names = ["photo_%05d.jpg" % place for place in range(len(urls))]
    with ThreadPoolExecutor(spec["workers"]) as pool:
        done = list(pool.map(_save, [
            (url, os.path.join(root, name), spec["photo"])
            for url, name in zip(urls, names)]))
    return [name if ok else None for name, ok in zip(names, done)]
