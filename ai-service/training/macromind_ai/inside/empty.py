import json
import os
import random

from macromind_ai.infer.foods import area
from macromind_ai.inside.things import save_photos


def fetch_empty(rows, spec, pieces):
    foods, tables = set(spec["foods"]) | set(pieces), set(spec["tables"])
    by, rng = {True: [], False: []}, random.Random(spec["seed"])
    for url, things in rows:
        names = {name for name, _ in things}
        if names and not names & foods:
            by[bool(names & tables)].append(url)
    picked = rng.sample(by[False], spec["plain"]) \
        + rng.sample(by[True], min(spec["laid"], len(by[True])))
    saved = save_photos(picked, spec["root"], spec)
    return "%d photos without food in %s" % (
        sum(map(bool, saved)), spec["root"])


def fetch_meals(rows, spec, pieces):
    meals, foods = spec["meals"], set(spec["meals"]["foods"]) | set(pieces)
    found = [(url, [box for name, box in things if name in foods])
             for url, things in rows]
    found = [(url, boxes) for url, boxes in found
             if max(map(area, boxes), default=0) >= meals["least"]]
    picked = random.Random(spec["seed"]).sample(
        found, min(meals["count"], len(found)))
    saved = save_photos([url for url, _ in picked], meals["root"], spec)
    kept = {name: boxes for name, (_, boxes) in zip(saved, picked) if name}
    with open(os.path.join(meals["root"], "boxes.json"), "w",
              encoding="utf-8") as fh:
        json.dump(kept, fh)
    return "%d photos with food in %s" % (len(kept), meals["root"])
