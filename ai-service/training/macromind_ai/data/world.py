import numpy as np

from macromind_ai.data.taxonomy import class_index, target_class
from macromind_ai.features.store import has_features, load_features


def load_world(cfg, backbone):
    feats = []
    names = []
    splits = []
    sources = []
    files = []
    for source in cfg["world"]["sources"]:
        if source in cfg["world"]["optional"] and not has_features(
                cfg, backbone, source):
            continue
        data = load_features(cfg, backbone, source)
        feats.append(data["features"])
        names += [target_class(cfg, source, raw) for raw in data["raw"]]
        splits += list(data["split"])
        sources += [source] * len(data["raw"])
        files += list(data["files"])
    classes, index = class_index(names)
    return {"features": np.concatenate(feats).astype(np.float32),
            "labels": np.array([index[name] for name in names]),
            "classes": classes, "split": np.array(splits),
            "source": np.array(sources), "files": files}
