import numpy as np

from macromind_ai.data.doubt import read_doubtful
from macromind_ai.data.taxonomy import class_index, target_classes
from macromind_ai.features.store import has_features, load_features


def load_everything(cfg, backbone):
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
        found = target_classes(cfg, source, data)
        keep = np.array([name is not None for name in found])
        feats.append(data["features"][keep])
        names += [name for name in found if name is not None]
        splits += list(data["split"][keep])
        sources += [source] * int(keep.sum())
        files += list(data["files"][keep])
    classes, index = class_index(names)
    return {"features": np.concatenate(feats).astype(np.float32),
            "labels": np.array([index[name] for name in names]),
            "classes": classes, "split": np.array(splits),
            "source": np.array(sources), "files": files}


def load_world(cfg, backbone):
    world = load_everything(cfg, backbone)
    doubtful = set(read_doubtful(cfg))
    keep = np.array([source + "/" + name not in doubtful for source, name
                     in zip(world["source"], world["files"])])
    world["files"] = [name for name, good in zip(world["files"], keep)
                      if good]
    for key in ("features", "labels", "split", "source"):
        world[key] = world[key][keep]
    return world
