import collections
import io
import os
import random
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image

from macromind_ai.detect.lvis import read_lvis


def _without_food(url, foods, tables):
    data = read_lvis(url)
    names = {c["id"]: c["name"] for c in data["categories"]}
    seen = collections.defaultdict(set)
    for note in data["annotations"]:
        seen[note["image_id"]].add(names[note["category_id"]])
    for row in data["images"]:
        things = seen[row["id"]]
        if things and not things & foods:
            yield bool(things & tables), row["coco_url"]


def fetch_empty(spec, pieces):
    rng, by = random.Random(spec["seed"]), {True: [], False: []}
    for laid, url in _without_food(spec["list"], set(
            spec["foods"]) | set(pieces), set(spec["tables"])):
        by[laid].append(url)
    picked = rng.sample(by[False], spec["plain"]) \
        + rng.sample(by[True], min(spec["laid"], len(by[True])))
    os.makedirs(spec["root"], exist_ok=True)

    def saved(job):
        place, url = job
        try:
            image = Image.open(io.BytesIO(requests.get(
                url, timeout=20).content)).convert("RGB")
        except (OSError, requests.RequestException):
            return False
        image.thumbnail((spec["photo"], spec["photo"]))
        image.save(os.path.join(spec["root"], "no_%05d.jpg" % place),
                   quality=82)
        return True

    with ThreadPoolExecutor(spec["workers"]) as pool:
        done = sum(pool.map(saved, enumerate(picked)))
    return "%d photos without food in %s" % (done, spec["root"])
