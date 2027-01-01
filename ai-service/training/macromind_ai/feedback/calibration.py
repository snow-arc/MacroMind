import csv
import os
import time
import uuid

import numpy as np

from macromind_ai.features.store import (has_features, load_features,
                                         save_features)

LOG_FIELDS = ["time", "file", "grams", "predicted", "label"]


def _spec(cfg):
    return cfg["sources"][cfg["meal"]["calibration"]]


def _append_feature(cfg, rel, food, grams):
    spec = cfg["meal"]
    new = {"files": np.array([rel]),
           "grams": np.array([grams], dtype=np.float32),
           "box": np.array([food["box"]], dtype=np.float32),
           "food": food["view"].astype(np.float16),
           "full": food["full"].astype(np.float16)}
    if has_features(cfg, spec["backbone"], spec["calibration"]):
        old = load_features(cfg, spec["backbone"], spec["calibration"])
        new = {key: np.concatenate([old[key], new[key]]) for key in new}
    save_features(cfg, spec["backbone"], spec["calibration"], new)


def store_weight(cfg, food, record):
    spec = _spec(cfg)
    rel = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6] + ".jpg"
    os.makedirs(spec["root"], exist_ok=True)
    food["crop"].save(os.path.join(spec["root"], rel), "JPEG", quality=95)
    _append_feature(cfg, rel, food, record["grams"])
    new = not os.path.exists(spec["log"])
    with open(spec["log"], "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=LOG_FIELDS)
        if new:
            writer.writeheader()
        writer.writerow(dict(record, file=rel,
                             time=time.strftime("%Y-%m-%d %H:%M")))
    return rel


def read_weights(cfg):
    path = _spec(cfg)["log"]
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))
