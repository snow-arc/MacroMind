import os

import numpy as np


def feature_path(cfg, name):
    return os.path.join(cfg["paths"]["features"], name + ".npz")


def save_features(cfg, name, payload):
    os.makedirs(cfg["paths"]["features"], exist_ok=True)
    np.savez_compressed(feature_path(cfg, name), **payload)


def load_features(cfg, name):
    path = feature_path(cfg, name)
    if not os.path.exists(path):
        raise SystemExit("no features for %s: run extract first" % name)
    with np.load(path, allow_pickle=False) as data:
        return {key: data[key] for key in data.files}
