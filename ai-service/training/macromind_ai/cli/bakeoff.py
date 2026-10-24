import argparse
import os

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.catalog import list_images, load_phashes
from macromind_ai.data.folds import make_folds, phash_groups
from macromind_ai.evaluate.metrics import summarize, top_confusions
from macromind_ai.evaluate.report import (leaderboard, per_class_table,
                                          write_results)
from macromind_ai.features.store import load_features
from macromind_ai.runtime import new_run_dir
from macromind_ai.train.probe import cross_validate


def build_folds(cfg):
    files, labels = list_images(cfg)
    groups = phash_groups(files, load_phashes(cfg),
                          cfg["folds"]["group_phash_distance"])
    print("%d images, %d visual groups, %d folds"
          % (len(files), len(set(groups)), cfg["folds"]["k"]))
    return files, make_folds(labels, groups, cfg)


def evaluate_backbone(cfg, name, files, folds):
    data = load_features(cfg, name)
    if list(data["files"]) != files:
        raise SystemExit("features for %s are stale: re-run extract" % name)
    pred, prob = cross_validate(data["features"], data["labels"], folds,
                                cfg)
    return summarize(data["labels"], pred, prob, cfg["classes"])


def print_winner(cfg, result):
    print("\n" + per_class_table(result))
    print("\nmost confused (true -> predicted):")
    pairs = top_confusions(result["confusion"], cfg["classes"],
                           cfg["report"]["top_confusions"])
    for count, true, guess in pairs:
        print("  %3d  %-10s -> %s" % (count, true, guess))


def main():
    parser = argparse.ArgumentParser(description="compare backbones")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    files, folds = build_folds(cfg)
    run_dir = new_run_dir(cfg, "bakeoff")
    results = {}
    for name in cfg["features"]["backbones"]:
        results[name] = evaluate_backbone(cfg, name, files, folds)
        write_results(run_dir, name, results[name], cfg["classes"])
    board, winner = leaderboard(results)
    with open(os.path.join(run_dir, "leaderboard.md"), "w") as fh:
        fh.write(board + "\n")
    print("\n" + board + "\n\nwinner: " + winner)
    print_winner(cfg, results[winner])
    print("\nsaved to " + run_dir)


if __name__ == "__main__":
    main()
