import numpy as np
from sklearn.metrics import confusion_matrix


def _top_k(labels, prob, k):
    best = np.argsort(prob, axis=1)[:, -k:]
    return float(np.mean([lab in row for lab, row in zip(labels, best)]))


def summarize(labels, pred, prob, classes):
    labels = np.asarray(labels)
    conf = confusion_matrix(labels, pred, labels=list(range(len(classes))))
    recall = conf.diagonal() / np.maximum(conf.sum(axis=1), 1)
    return {
        "images": int(len(labels)),
        "accuracy": float(np.mean(labels == pred)),
        "balanced_accuracy": float(recall.mean()),
        "top3_accuracy": _top_k(labels, prob, 3),
        "per_class_recall": dict(zip(classes, recall.round(4).tolist())),
        "confusion": conf.tolist(),
    }


def top_confusions(conf, classes, limit):
    pairs = []
    for i, row in enumerate(conf):
        for j, count in enumerate(row):
            if i != j and count:
                pairs.append((int(count), classes[i], classes[j]))
    return sorted(pairs, reverse=True)[:limit]
