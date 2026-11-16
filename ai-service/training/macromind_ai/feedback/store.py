import csv
import io
import os
import time
import uuid

import numpy as np

from macromind_ai.features.store import (has_features, load_features,
                                         save_features)
from macromind_ai.infer.predictor import open_image

LOG_FIELDS = ["time", "file", "predicted", "confidence", "label"]


def save_image(cfg, label, image_bytes):
    root = cfg["sources"]["feedback"]["root"]
    rel = label + "/" + time.strftime("%Y%m%d-%H%M%S-") + \
        uuid.uuid4().hex[:6] + ".jpg"
    os.makedirs(os.path.join(root, label), exist_ok=True)
    buf = io.BytesIO()
    open_image(image_bytes).save(buf, "JPEG", quality=95)
    with open(os.path.join(root, rel), "wb") as fh:
        fh.write(buf.getvalue())
    return rel


def append_feature(cfg, backbone, record):
    feats = np.zeros((0, len(record["feature"])), dtype=np.float16)
    files = []
    raw = []
    if has_features(cfg, backbone, "feedback"):
        old = load_features(cfg, backbone, "feedback")
        feats, files, raw = old["features"], list(old["files"]), \
            list(old["raw"])
    feats = np.vstack([feats, record["feature"][None].astype(np.float16)])
    files.append(record["file"])
    raw.append(record["label"])
    save_features(cfg, backbone, "feedback", {
        "features": feats, "files": files, "raw": raw,
        "split": ["feedback"] * len(files)})


def append_log(cfg, record):
    path = cfg["sources"]["feedback"]["log"]
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=LOG_FIELDS)
        if new:
            writer.writeheader()
        writer.writerow(dict(record, time=time.strftime("%Y-%m-%d %H:%M")))


def store_answer(cfg, image_bytes, feature, record):
    rel = save_image(cfg, record["label"], image_bytes)
    append_feature(cfg, cfg["world"]["backbone"], {
        "file": rel, "label": record["label"], "feature": feature})
    append_log(cfg, dict(record, file=rel))
    return rel


def read_log(cfg):
    path = cfg["sources"]["feedback"]["log"]
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))
