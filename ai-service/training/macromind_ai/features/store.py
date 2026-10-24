import os

import numpy as np


def feature_path(cfg, backbone, source):
    return os.path.join(cfg["paths"]["features"], backbone, source + ".npz")


def save_features(cfg, backbone, source, payload):
    path = feature_path(cfg, backbone, source)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, **payload)


def has_features(cfg, backbone, source):
    return os.path.exists(feature_path(cfg, backbone, source))


def load_features(cfg, backbone, source):
    path = feature_path(cfg, backbone, source)
    if not os.path.exists(path):
        raise SystemExit("no %s features for %s: run extract first"
                         % (backbone, source))
    with np.load(path, allow_pickle=False) as data:
        return {key: data[key] for key in data.files}
