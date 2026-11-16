import argparse
import os

import numpy as np

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.portions import load_targets
from macromind_ai.evaluate.regression import regression_summary
from macromind_ai.features.store import load_features
from macromind_ai.runtime import new_run_dir, setup_device
from macromind_ai.train.regress import fit_regressor, predict_regressor

HEADER = ("| train | test | backbone | head | images | weight MAE | of mean "
          "| mean guess | kcal MAE | of mean | mean guess |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|")
ROW = ("| %s | %s | %s | %s | %d | %.1f g | %.1f%% | %.1f g "
       "| %.1f | %.1f%% | %.1f |")


def load_rows(cfg, backbone, source):
    data = load_features(cfg, backbone, source)
    targets = load_targets(cfg["sources"][source])
    y = np.array([targets[str(d)] for d in data["raw"]], dtype=np.float32)
    return data["features"].astype(np.float32), y, data["split"]


def stack(cfg, backbone, sources, split):
    parts = [load_rows(cfg, backbone, source) for source in sources]
    return (np.concatenate([x[s == split] for x, _, s in parts]),
            np.concatenate([y[s == split] for _, y, s in parts]))


def evaluate(cfg, run, backbone, hidden):
    x, y = stack(cfg, backbone, run["train"], "train")
    model = fit_regressor(x, y, hidden, cfg)
    head = "mlp %d" % hidden if hidden else "linear"
    lines = []
    for source in run["test"]:
        tx, ty = stack(cfg, backbone, [source], "test")
        got = regression_summary(ty, predict_regressor(model, tx, cfg))
        guess = regression_summary(ty, np.tile(y.mean(axis=0), (len(ty), 1)))
        lines.append(ROW % ("+".join(run["train"]), source, backbone, head,
                            len(ty), got["mass"]["mae"],
                            got["mass"]["of_mean"], guess["mass"]["mae"],
                            got["kcal"]["mae"], got["kcal"]["of_mean"],
                            guess["kcal"]["mae"]))
    return lines


def main():
    parser = argparse.ArgumentParser(description="estimate dish weight")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    setup_device(cfg)
    spec = cfg["portion"]
    lines = [HEADER]
    for run in spec["runs"]:
        for backbone in spec["backbones"]:
            for hidden in spec["hidden"]:
                lines += evaluate(cfg, run, backbone, hidden)
    text = "\n".join(lines)
    with open(os.path.join(new_run_dir(cfg, "portion"), "results.md"),
              "w") as fh:
        fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
