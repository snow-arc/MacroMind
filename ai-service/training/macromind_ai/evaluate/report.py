import csv
import json
import os

ROW = "| %-11s | %6.1f%% | %6.1f%% | %6.1f%% |"


def write_results(run_dir, name, result, classes):
    with open(os.path.join(run_dir, name + ".json"), "w") as fh:
        json.dump(result, fh, indent=2)
    path = os.path.join(run_dir, name + "_confusion.csv")
    with open(path, "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["true/pred"] + list(classes))
        for cls, row in zip(classes, result["confusion"]):
            writer.writerow([cls] + row)


def leaderboard(results):
    lines = ["| backbone    | bal acc | accuracy |  top-3  |",
             "|-------------|---------|----------|---------|"]
    ranked = sorted(results.items(),
                    key=lambda item: -item[1]["balanced_accuracy"])
    for name, res in ranked:
        lines.append(ROW % (name, 100 * res["balanced_accuracy"],
                            100 * res["accuracy"],
                            100 * res["top3_accuracy"]))
    return "\n".join(lines), ranked[0][0]


def per_class_table(result):
    lines = ["| class      | recall |", "|------------|--------|"]
    for cls, value in result["per_class_recall"].items():
        lines.append("| %-10s | %5.1f%% |" % (cls, 100 * value))
    return "\n".join(lines)


def subset_table(results):
    lines = ["| test set       | images | accuracy | bal acc |  top-3 |",
             "|----------------|--------|----------|---------|--------|"]
    for name, res in results.items():
        lines.append("| %-14s | %6d | %7.1f%% | %6.1f%% | %5.1f%% |"
                     % (name, res["images"], 100 * res["accuracy"],
                        100 * res["balanced_accuracy"],
                        100 * res["top3_accuracy"]))
    return "\n".join(lines)
