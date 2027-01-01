import json
import os

import numpy as np

from macromind_ai.assistant.intent import features


def read_phrases(path):
    with open(path, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    return [row["text"] for row in rows], [row["intent"] for row in rows]


def fit_intents(texts, intents, index, spec):
    x, want = features(texts, index, spec), np.array(intents)
    kinds, place, seen = np.unique(want, return_inverse=True,
                                   return_counts=True)
    weight = 1.0 / seen[place]
    gram = (x @ x.T).toarray()
    gram[np.diag_indices(len(want))] += spec["ridge"] * weight.mean() / weight
    goal = np.where(want[:, None] == kinds[None], 1.0, -1.0 / len(kinds))
    return kinds.tolist(), np.asarray(x.T @ np.linalg.solve(gram, goal))


def save_intents(path, kinds, weight):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, labels=np.array(kinds),
                        weight=weight.astype(np.float16))
    return path
