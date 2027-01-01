import json
import os
import re
import zipfile

from macromind_ai.weighed.record import EMPTY, row


def _tasks(spec):
    with zipfile.ZipFile(spec["archive"]) as pack:
        top = pack.namelist()[0]
        return json.loads(pack.read(top + spec["truth"]))


def _task(spec, task):
    text = task["annotations"][0]["result"][0]["value"]["text"][0]
    image = task["data"].get("image") or task.get("file_upload")
    grams = sum(float(found) for food, found
                in re.findall(spec["pattern"], text)
                if not any(d in food.strip().lower() for d in spec["drinks"]))
    return os.path.basename(str(image)).split("-")[-1], grams


def read(cfg, rng):
    spec = cfg["weighed"]["italy"]
    rows = []
    for task in _tasks(spec):
        try:
            name, grams = _task(spec, task)
        except (KeyError, IndexError, ValueError):
            continue
        path = os.path.join(spec["photos"], name)
        if os.path.isfile(path):
            rows.append(row("italy", path, "italy" + name, (grams, *EMPTY)))
    return rows
