import csv
import os
import time
import uuid

import numpy as np

from macromind_ai.features.store import (has_features, load_features,
                                         save_features)
from macromind_ai.infer.predictor import open_image

LOG_FIELDS = ["time", "file", "grams", "predicted", "label"]


def _spec(cfg):
    return cfg["sources"][cfg["weight"]["calibration"]]


def _append_feature(cfg, rel, feature, grams):
    spec = cfg["weight"]
    feats = np.zeros((0, len(feature)), dtype=np.float16)
    files, weights = [], []
    if has_features(cfg, spec["backbone"], spec["calibration"]):
        old = load_features(cfg, spec["backbone"], spec["calibration"])
        feats, files = old["features"], list(old["raw"])
        weights = list(old["grams"])
    save_features(cfg, spec["backbone"], spec["calibration"], {
        "features": np.vstack([feats, feature[None].astype(np.float16)]),
        "raw": files + [rel],
        "grams": np.array(weights + [grams], dtype=np.float32),
        "split": ["train"] * (len(files) + 1)})


def store_weight(cfg, image_bytes, feature, record):
    spec = _spec(cfg)
    rel = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:6] + ".jpg"
    os.makedirs(spec["root"], exist_ok=True)
    open_image(image_bytes).save(os.path.join(spec["root"], rel), "JPEG",
                                 quality=95)
    _append_feature(cfg, rel, feature, record["grams"])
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
