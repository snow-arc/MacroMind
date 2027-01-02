import numpy as np
from scipy.optimize import minimize

from macromind_ai.inside.parts import SEEN


def values_of(shares, weight, facts):
    part = shares * weight
    return part / part.sum(1, keepdims=True) @ facts[:len(SEEN)]


def fit_weight(shares, per100, facts, hold):
    told = np.log(per100 + 1)

    def loss(logs):
        got = np.log(values_of(shares, np.exp(logs), facts) + 1)
        return np.abs(got - told).mean() + hold * (logs ** 2).mean()

    found = minimize(loss, np.zeros(len(SEEN)), method="L-BFGS-B",
                     options={"maxiter": 60})
    return np.exp(found.x)


def whole_plates(album, seen):
    area = (album["box"][:, 2] - album["box"][:, 0]) * (
        album["box"][:, 3] - album["box"][:, 1]) * seen[:, -1]
    shares = np.zeros((len(album["files"]), len(SEEN)))
    np.add.at(shares, album["owner"], seen[:, :-1] * area[:, None])
    return shares / np.maximum(shares.sum(1, keepdims=True), 1e-9)
