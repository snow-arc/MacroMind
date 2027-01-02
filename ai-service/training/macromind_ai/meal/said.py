import os

import numpy as np


def save_said(path, rows, scale):
    names, places, vectors = zip(*rows)
    vectors = np.stack(vectors)
    np.savez(path, name=np.array(names), place=np.array(places),
             vector=(vectors / np.linalg.norm(
                 vectors, axis=1, keepdims=True)).astype(np.float32),
             scale=scale)
    return path


def load_said(path):
    if not os.path.exists(path):
        return {}
    pack = np.load(path)
    return {str(name): float(pack["scale"]) * pack["vector"][
        pack["name"] == name] for name in np.unique(pack["name"])}


def told_sizes(said, name, view, spec):
    if name not in said:
        return None
    score = said[name] @ (view / np.linalg.norm(view))
    score = score - score.max()
    return spec["say"] * np.maximum(
        score - np.log(np.exp(score).sum()), -spec["doubt"])
