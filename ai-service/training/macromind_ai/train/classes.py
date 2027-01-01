import numpy as np


def class_centres(features, labels, count):
    out = np.zeros((count, features.shape[1]), dtype=np.float32)
    x = features / np.linalg.norm(features, axis=1, keepdims=True)
    for k in np.unique(labels):
        out[k] = x[labels == k].mean(axis=0)
    size = np.linalg.norm(out, axis=1, keepdims=True)
    return out / np.maximum(size, 1e-6)


def usual_scores(scores, labels, count):
    out = np.full(count, np.inf, dtype=np.float32)
    own = scores[np.arange(len(labels)), labels]
    for k in np.unique(labels):
        out[k] = max(np.median(own[labels == k]), 1.0)
    return out
