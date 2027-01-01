import numpy as np
import torch
from sklearn.linear_model import LogisticRegression, Ridge


def group_weights(groups):
    weight = np.zeros(len(groups[0]))
    for group in groups:
        weight[group] = 1 / max(group.sum(), 1)
    return weight * (weight > 0).sum() / weight.sum()


def put(layer, found):
    with torch.no_grad():
        layer.weight.copy_(torch.tensor(np.atleast_2d(found.coef_)))
        layer.bias.copy_(torch.tensor(np.atleast_1d(found.intercept_)))
    return found


def fit_line(layer, x, y, job):
    weight, strength = job
    return put(layer, Ridge(strength).fit(x, y, sample_weight=weight))


def fit_switch(layer, x, y, job):
    weight, soft = job
    return put(layer, LogisticRegression(C=soft, max_iter=400).fit(
        x, y, sample_weight=weight))
