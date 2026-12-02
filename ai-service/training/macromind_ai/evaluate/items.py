import numpy as np


def item_summary(true, pred, files):
    err = np.abs(pred - true)
    dishes = {}
    for name, real, guess in zip(files, true, pred):
        total = dishes.setdefault(name, [0.0, 0.0])
        total[0] += real
        total[1] += guess
    totals = np.array(list(dishes.values()))
    return {"items": len(true), "mae": float(err.mean()),
            "median": float(np.median(err)),
            "per_item": float(100 * np.mean(err / np.maximum(true, 1.0))),
            "dish_mae": float(np.abs(totals[:, 1] - totals[:, 0]).mean())}


def summary_cell(true, pred, files):
    result = item_summary(true, pred, files)
    return "%.1f g / %.1f g" % (result["mae"], result["dish_mae"])
