import argparse
import os

import numpy as np

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.evaluate.items import summary_cell
from macromind_ai.features.store import load_features
from macromind_ai.runtime import new_run_dir, setup_device
from macromind_ai.train.regress import fit_regressor, predict_regressor


def load_items(cfg, backbone, source):
    data = load_features(cfg, backbone, source + "_items")
    if cfg["items"]["mode"] == "portion" and data["groups"].max() >= 0:
        data["split"] = np.where(data["groups"] == 0, "test", "train")
    feats = data["features"].astype(np.float32)
    feats /= np.linalg.norm(feats, axis=1, keepdims=True)
    w, h = data["boxes"][:, 2], data["boxes"][:, 3]
    geo = np.stack([np.sqrt(w * h), w, h], axis=1)
    return np.hstack([feats, geo * cfg["items"]["geometry_scale"]]), data


def stack(cfg, backbone, sources, split):
    parts = [load_items(cfg, backbone, source) for source in sources]
    masks = [data["split"] == split for _, data in parts]
    x = np.concatenate([part[0][m] for part, m in zip(parts, masks)])
    data = {key: np.concatenate([part[1][key][m]
                                 for part, m in zip(parts, masks)])
            for key in ("grams", "raw", "files")}
    return x, data


def guesses(train, test):
    overall = train["grams"].mean()
    means = {food: train["grams"][train["raw"] == food].mean()
             for food in set(train["raw"])}
    return [np.full(len(test["grams"]), overall),
            np.array([means.get(food, overall) for food in test["raw"]])]


def evaluate(cfg, run, source):
    cfg = dict(cfg, items=dict(cfg["items"], mode=run["split"]))
    spec = cfg["items"]
    _, train = stack(cfg, spec["backbones"][0], run["train"], "train")
    _, test = stack(cfg, spec["backbones"][0], [source], "test")
    cells = [summary_cell(test["grams"], pred, test["files"])
             for pred in guesses(train, test)]
    for backbone in spec["backbones"]:
        x, train = stack(cfg, backbone, run["train"], "train")
        tx, test = stack(cfg, backbone, [source], "test")
        for hidden in spec["hidden"]:
            model = fit_regressor(x, train["grams"][:, None], hidden, cfg)
            cells.append(summary_cell(test["grams"], predict_regressor(
                model, tx, cfg)[:, 0], test["files"]))
    return "| %s | %s | %s | %d | %s |" % (
        "+".join(run["train"]), source, run["split"], len(test["grams"]),
        " | ".join(cells))


def main():
    parser = argparse.ArgumentParser(description="estimate item weights")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    setup_device(cfg)
    spec = cfg["items"]
    heads = ["%s %s" % (b, "mlp %d" % h if h else "linear")
             for b in spec["backbones"] for h in spec["hidden"]]
    names = ["train", "test", "split", "items", "mean of all",
             "mean of food"] + heads
    lines = ["| " + " | ".join(names) + " |",
             "|" + "---|" * len(names)]
    for run in spec["runs"]:
        lines += [evaluate(cfg, run, source) for source in run["test"]]
    text = "\n".join(lines)
    with open(os.path.join(new_run_dir(cfg, "items"), "results.md"),
              "w") as fh:
        fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
