import argparse
import os

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.world import load_world
from macromind_ai.evaluate.metrics import summarize, top_confusions
from macromind_ai.evaluate.report import (per_class_table, subset_table,
                                          write_results)
from macromind_ai.evaluate.world_eval import cross_world, subset_rows
from macromind_ai.runtime import new_run_dir, setup_device
from macromind_ai.train.export import save_model
from macromind_ai.train.head import fit_head


def evaluate(cfg, world, run_dir):
    prob = cross_world(cfg, world)
    results = {}
    for name, rows in subset_rows(world).items():
        labels = world["labels"][rows]
        results[name] = summarize(labels, prob[rows].argmax(axis=1),
                                  prob[rows], world["classes"])
        write_results(run_dir, name.replace(" ", "_"), results[name],
                      world["classes"])
    return results


def train_final(cfg, world, run_dir):
    rows = (world["split"] != "test").nonzero()[0]
    model = fit_head(world["features"][rows], world["labels"][rows],
                     len(world["classes"]), cfg)
    model["feedback_count"] = int((world["source"] == "feedback").sum())
    return save_model(os.path.join(run_dir, "model.pt"), model,
                      world["classes"], cfg)


def print_ours(cfg, result, classes):
    print("\n" + per_class_table(result))
    print("\nour dishes most confused with (true -> predicted):")
    for count, true, guess in top_confusions(
            result["confusion"], classes, cfg["report"]["top_confusions"]):
        print("  %3d  %-10s -> %s" % (count, true, guess))


def main():
    parser = argparse.ArgumentParser(description="train the world model")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--backbone")
    parser.add_argument("--sources", nargs="*")
    args = parser.parse_args()
    cfg = load_config(args.config)
    cfg["world"]["backbone"] = args.backbone or cfg["world"]["backbone"]
    cfg["world"]["sources"] = args.sources or cfg["world"]["sources"]
    setup_device(cfg)
    world = load_world(cfg, cfg["world"]["backbone"])
    print("%d images, %d classes" % (len(world["labels"]),
                                     len(world["classes"])))
    run_dir = new_run_dir(cfg, "world")
    results = evaluate(cfg, world, run_dir)
    table = subset_table(results)
    with open(os.path.join(run_dir, "results.md"), "w") as fh:
        fh.write(table + "\n")
    print("\n" + table)
    if "jordanian cv" in results:
        print_ours(cfg, results["jordanian cv"], world["classes"])
    print("\nmodel saved to " + train_final(cfg, world, run_dir))


if __name__ == "__main__":
    main()
