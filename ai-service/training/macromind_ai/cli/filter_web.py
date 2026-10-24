import argparse
import os
import shutil

import numpy as np

from macromind_ai.collect.filter import (duplicates_within, near_duplicates,
                                         text_embeddings, zero_shot_keep)
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.features.store import load_features
from macromind_ai.runtime import setup_device


def move_rejected(cfg, files):
    spec = cfg["sources"]["food101web"]
    for rel in files:
        target = os.path.join(spec["rejected"], rel)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.move(os.path.join(spec["root"], rel), target)


def reject_masks(cfg, web, feats):
    spec = cfg["collect"]
    classes = sorted(set(web["raw"].tolist()))
    labels = [classes.index(raw) for raw in web["raw"]]
    text = text_embeddings(classes, cfg["world"]["backbone"],
                           setup_device(cfg))
    test = load_features(cfg, cfg["world"]["backbone"], "moderntest")
    return {
        "wrong dish": ~zero_shot_keep(feats, labels, text,
                                      spec["zero_shot_top"]),
        "copy of a test photo": near_duplicates(
            feats, test["features"].astype(np.float32),
            spec["duplicate_cosine"]),
        "repeated photo": duplicates_within(feats, labels,
                                            spec["self_duplicate_cosine"]),
    }


def main():
    parser = argparse.ArgumentParser(description="filter modern photos")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    web = load_features(cfg, cfg["world"]["backbone"], "food101web")
    masks = reject_masks(cfg, web, web["features"].astype(np.float32))
    reject = np.logical_or.reduce(list(masks.values()))
    move_rejected(cfg, web["files"][reject])
    print("%d photos, kept %d" % (len(reject), int((~reject).sum())))
    for reason, mask in masks.items():
        print("  %-22s %d" % (reason, int(mask.sum())))


if __name__ == "__main__":
    main()
