import argparse
import os
import shutil

import numpy as np

from macromind_ai.collect.filter import (duplicates_within, near_duplicates,
                                         text_embeddings, zero_shot_keep)
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.features.store import load_features, save_features
from macromind_ai.runtime import setup_device


def move_rejected(spec, files):
    for rel in files:
        target = os.path.join(spec["rejected"], rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.move(os.path.join(spec["root"], rel), target)


def guard_features(cfg):
    rows = []
    for source in cfg["collect"]["guard"]:
        data = load_features(cfg, cfg["world"]["backbone"], source)
        rows.append(data["features"][data["split"] == "test"])
    return np.concatenate(rows).astype(np.float32)


def reject_masks(cfg, spec, web, feats):
    collect = cfg["collect"]
    classes, labels = np.unique(web["raw"], return_inverse=True)
    masks = {
        "copy of a test photo": near_duplicates(
            feats, guard_features(cfg), collect["duplicate_cosine"],
            collect["chunk"]),
        "repeated photo": duplicates_within(
            feats, labels, collect["self_duplicate_cosine"]),
    }
    if spec["zero_shot"]:
        text = text_embeddings(list(classes), cfg["world"]["backbone"],
                               setup_device(cfg))
        masks["wrong dish"] = ~zero_shot_keep(feats, labels, text,
                                              collect["zero_shot_top"])
    return masks


def main():
    parser = argparse.ArgumentParser(description="filter web photos")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    cfg = load_config(args.config)
    backbone = cfg["world"]["backbone"]
    web = load_features(cfg, backbone, args.source)
    masks = reject_masks(cfg, cfg["sources"][args.source], web,
                         web["features"].astype(np.float32))
    reject = np.logical_or.reduce(list(masks.values()))
    move_rejected(cfg["sources"][args.source], web["files"][reject])
    save_features(cfg, backbone, args.source,
                  {key: rows[~reject] for key, rows in web.items()})
    print("%d photos, kept %d" % (len(reject), int((~reject).sum())))
    for reason, mask in masks.items():
        print("  %-22s %d" % (reason, int(mask.sum())))


if __name__ == "__main__":
    main()
