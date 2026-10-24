import argparse
import os

import numpy as np

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.folds import make_folds, phash_groups
from macromind_ai.data.manifest import load_phashes
from macromind_ai.data.sources import list_source
from macromind_ai.evaluate.metrics import summarize, top_confusions
from macromind_ai.evaluate.report import (leaderboard, per_class_table,
                                          write_results)
from macromind_ai.features.store import load_features
from macromind_ai.runtime import new_run_dir
from macromind_ai.train.probe import cross_validate


def build_folds(cfg):
    entries = list_source(cfg, "jordanian")
    files = [entry[0] for entry in entries]
    classes = cfg["sources"]["jordanian"]["classes"]
    labels = np.array([classes.index(entry[1]) for entry in entries])
    groups = phash_groups(files, load_phashes(cfg),
                          cfg["folds"]["group_phash_distance"])
    print("%d images, %d visual groups, %d folds"
          % (len(files), len(set(groups)), cfg["folds"]["k"]))
    return files, labels, make_folds(labels, groups, cfg)


def evaluate_backbone(cfg, name, data_split, folds):
    files, labels = data_split
    data = load_features(cfg, name, "jordanian")
    if list(data["files"]) != files:
        raise SystemExit("features for %s are stale: re-run extract" % name)
    feats = data["features"].astype(np.float32)
    pred, prob = cross_validate(feats, labels, folds, cfg)
    return summarize(labels, pred, prob,
                     cfg["sources"]["jordanian"]["classes"])


def print_winner(cfg, result):
    classes = cfg["sources"]["jordanian"]["classes"]
    print("\n" + per_class_table(result))
    print("\nmost confused (true -> predicted):")
    for count, true, guess in top_confusions(
            result["confusion"], classes, cfg["report"]["top_confusions"]):
        print("  %3d  %-10s -> %s" % (count, true, guess))


def main():
    parser = argparse.ArgumentParser(description="compare backbones")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    files, labels, folds = build_folds(cfg)
    run_dir = new_run_dir(cfg, "bakeoff")
    results = {}
    for name in cfg["features"]["backbones"]:
        results[name] = evaluate_backbone(cfg, name, (files, labels), folds)
        write_results(run_dir, name, results[name],
                      cfg["sources"]["jordanian"]["classes"])
    board, winner = leaderboard(results)
    with open(os.path.join(run_dir, "leaderboard.md"), "w") as fh:
        fh.write(board + "\n")
    print("\n" + board + "\n\nwinner: " + winner)
    print_winner(cfg, results[winner])
    print("\nsaved to " + run_dir)


if __name__ == "__main__":
    main()
