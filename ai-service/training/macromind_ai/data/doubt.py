import os

import numpy as np
from sklearn.model_selection import StratifiedKFold

from macromind_ai.train.eyes import fit_head
from macromind_ai.train.head import predict_head


def read_doubtful(cfg):
    path = cfg["doubt"]["list"]
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return fh.read().splitlines()


def write_doubtful(cfg, names):
    with open(cfg["doubt"]["list"], "w", encoding="utf-8") as fh:
        fh.writelines(name + "\n" for name in sorted(names))


def _second_opinion(cfg, world, rows):
    spec = cfg["doubt"]
    count = len(world["classes"])
    rest = np.setdiff1d(np.nonzero(world["split"] != "test")[0], rows)
    prob = np.zeros((len(rows), count), dtype=np.float32)
    folds = StratifiedKFold(spec["folds"], shuffle=True,
                            random_state=spec["seed"])
    for fit, held in folds.split(rows, world["labels"][rows]):
        use = np.concatenate([rows[fit], rest])
        model = fit_head(world["features"][use], world["labels"][use],
                         count, cfg)
        prob[held] = predict_head(model, world["features"][rows[held]], cfg)
    return prob


def find_doubtful(cfg, world):
    spec = cfg["doubt"]
    rows = np.nonzero((world["split"] == "train")
                      & np.isin(world["source"], spec["sources"]))[0]
    labels = world["labels"][rows]
    prob = _second_opinion(cfg, world, rows)
    own = prob[np.arange(len(rows)), labels]
    rank = (prob > own[:, None]).sum(axis=1)
    wrong = prob.argmax(axis=1) != labels
    sure = prob.max(axis=1) > spec["sure"]
    return rows[(rank >= spec["rank"]) | (wrong & sure)]
