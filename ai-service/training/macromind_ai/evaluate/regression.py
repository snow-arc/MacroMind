import numpy as np

TARGETS = ("mass", "kcal")


def regression_summary(true, pred):
    summary = {}
    for col, name in enumerate(TARGETS):
        err = np.abs(pred[:, col] - true[:, col])
        summary[name] = {
            "mae": float(err.mean()),
            "of_mean": float(100 * err.mean() / true[:, col].mean()),
            "per_dish": float(100 * np.mean(
                err / np.maximum(true[:, col], 1.0))),
        }
    return summary
