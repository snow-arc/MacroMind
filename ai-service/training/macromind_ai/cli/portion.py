import argparse
import os

import numpy as np

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.portions import load_targets
from macromind_ai.evaluate.regression import regression_summary
from macromind_ai.features.store import load_features
from macromind_ai.runtime import new_run_dir, setup_device
from macromind_ai.train.regress import fit_regressor, predict_regressor

HEADER = ("| backbone | head | mass MAE | of mean | per dish "
          "| kcal MAE | of mean | per dish |\n"
          "|---|---|---|---|---|---|---|---|")
ROW = "| %s | %s | %.1f g | %.1f%% | %.1f%% | %.1f | %.1f%% | %.1f%% |"


def load_rows(cfg, backbone):
    source = cfg["portion"]["source"]
    data = load_features(cfg, backbone, source)
    targets = load_targets(cfg["sources"][source])
    y = np.array([targets[str(d)] for d in data["raw"]], dtype=np.float32)
    return data["features"].astype(np.float32), y, data["split"]


def baseline(cfg):
    _, y, split = load_rows(cfg, cfg["portion"]["backbones"][0])
    test = split == "test"
    mean = y[split == "train"].mean(axis=0)
    return regression_summary(y[test], np.tile(mean, (int(test.sum()), 1)))


def evaluate(cfg, backbone, hidden):
    x, y, split = load_rows(cfg, backbone)
    train, test = split == "train", split == "test"
    model = fit_regressor(x[train], y[train], hidden, cfg)
    return regression_summary(y[test], predict_regressor(model, x[test],
                                                         cfg))


def line(name, head, result):
    mass, kcal = result["mass"], result["kcal"]
    return ROW % (name, head, mass["mae"], mass["of_mean"], mass["per_dish"],
                  kcal["mae"], kcal["of_mean"], kcal["per_dish"])


def main():
    parser = argparse.ArgumentParser(description="estimate dish weight")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    setup_device(cfg)
    lines = [HEADER, line("mean of train", "none", baseline(cfg))]
    for backbone in cfg["portion"]["backbones"]:
        for hidden in cfg["portion"]["hidden"]:
            head = "mlp %d" % hidden if hidden else "linear"
            lines.append(line(backbone, head,
                              evaluate(cfg, backbone, hidden)))
    text = "\n".join(lines)
    with open(os.path.join(new_run_dir(cfg, "portion"), "results.md"),
              "w") as fh:
        fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
