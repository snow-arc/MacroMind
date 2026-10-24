import numpy as np
from sklearn.model_selection import StratifiedGroupKFold


def _bits(files, phashes):
    rows = np.zeros((len(files), 64), dtype=np.uint8)
    known = np.zeros(len(files), dtype=bool)
    for i, rel in enumerate(files):
        if rel in phashes:
            value = int(phashes[rel], 16)
            rows[i] = [(value >> b) & 1 for b in range(64)]
            known[i] = True
    return rows, known


def _close_pairs(rows, known, max_dist):
    pairs = []
    for start in range(0, len(rows), 256):
        block = rows[start:start + 256]
        dist = (block[:, None, :] != rows[None, :, :]).sum(axis=2)
        for i, j in zip(*np.nonzero(dist <= max_dist)):
            a = start + i
            if a < j and known[a] and known[j]:
                pairs.append((a, j))
    return pairs


def _union_groups(count, pairs):
    parent = list(range(count))
    for a, b in pairs:
        while parent[a] != a:
            a = parent[a]
        while parent[b] != b:
            b = parent[b]
        parent[a] = b
    roots = []
    for i in range(count):
        r = i
        while parent[r] != r:
            r = parent[r]
        roots.append(r)
    return roots


def phash_groups(files, phashes, max_dist):
    rows, known = _bits(files, phashes)
    return _union_groups(len(files), _close_pairs(rows, known, max_dist))


def make_folds(labels, groups, cfg):
    spec = cfg["folds"]
    splitter = StratifiedGroupKFold(n_splits=spec["k"], shuffle=True,
                                    random_state=spec["seed"])
    return list(splitter.split(np.zeros(len(labels)), labels, groups))
