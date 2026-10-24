import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer, StandardScaler


def build_probe(cfg):
    spec = cfg["probe"]
    clf = LogisticRegression(C=spec["c"], max_iter=spec["max_iter"],
                             class_weight=spec["class_weight"])
    return make_pipeline(Normalizer(), StandardScaler(), clf)


def cross_validate(features, labels, folds, cfg):
    labels = np.asarray(labels)
    prob = np.zeros((len(labels), int(labels.max()) + 1))
    for train_idx, test_idx in folds:
        probe = build_probe(cfg).fit(features[train_idx], labels[train_idx])
        cols = probe.classes_
        prob[np.ix_(test_idx, cols)] = probe.predict_proba(
            features[test_idx])
    return prob.argmax(axis=1), prob
