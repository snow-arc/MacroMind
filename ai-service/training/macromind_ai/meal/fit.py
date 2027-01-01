import numpy as np

from macromind_ai.meal.heads import (ALBUM, counted, counted_labels,
                                     fit_heads)
from macromind_ai.meal.lines import fit_line
from macromind_ai.meal.model import MealModel
from macromind_ai.meal.net import fit_nets
from macromind_ai.meal.parts import split_total, tensors
from macromind_ai.meal.rows import USER, take


def row_weights(kitchen, album_share, spec):
    count = {k: (kitchen == k).sum() for k in np.unique(kitchen)}
    weight = np.array([count[k] ** -spec["balance"] for k in kitchen])
    album = kitchen == ALBUM
    if album.any() and not album.all():
        weight[album] *= album_share / (1 - album_share) \
            * weight[~album].sum() / weight[album].sum()
    weight *= len(weight) / weight.sum()
    mine = kitchen == USER
    if mine.any():
        copies = spec["user"]["rows"] / mine.sum()
        weight[mine] = np.clip(copies, spec["user"]["least"],
                               spec["user"]["most"])
    return weight


def fit_grams(model, x, rows, spec):
    owner, flat = rows["owner"], x.cpu().numpy()
    count = np.bincount(owner)[owner]
    weight = row_weights(rows["kitchen"], spec["album"]["grams"],
                         spec)[owner] / count
    alone, target = count == 1, rows["grams"][owner]
    line = fit_line(model.line, flat[alone], np.log(target[alone]),
                    (weight[alone], spec["ridge"]))
    for _ in range(spec["rounds"]):
        target = split_total(np.exp(line.predict(flat)), rows["grams"],
                             owner)
        line = fit_line(model.line, flat, np.log(target),
                        (weight, spec["ridge"]))
    fit_nets(model, x, np.log(target), weight)
    return line


def fit_values(model, x, rows, grams):
    spec, owner = model.spec, rows["owner"]
    known = np.isfinite(rows["macros"]).all(axis=1)
    keep, soft = known[owner], spec["soft"]
    flat, count = x.cpu().numpy()[keep], np.bincount(owner)[owner][keep]
    weight = np.zeros(len(known))
    weight[known] = row_weights(rows["kitchen"][known],
                                spec["album"]["macros"], spec)
    weight = weight[owner][keep] / count
    job, each = (weight, spec["ridge"]), grams[keep, None] + soft["grams"]
    total, place = rows["macros"], owner[keep]
    share = grams[keep, None] / rows["grams"][place, None]
    target = total[place] * share
    for _ in range(spec["rounds"]):
        line = fit_line(model.values, flat, np.log(
            (target + soft["macros"]) / each), job)
        guess = np.maximum(np.exp(line.predict(flat)) * each, 1e-3)
        target = np.stack([split_total(guess[:, k], np.nan_to_num(
            total[:, k]), place) for k in range(3)], axis=1)


def fit_meal(rows, spec, device):
    spec = dict(spec, counted=counted_labels(rows))
    model = MealModel(rows["food"].shape[1], spec).to(device)
    food, full, share = tensors(rows, device)
    model.learn_scale("food", food)
    model.learn_scale("full", full)
    x = model.inputs(food, full, share)
    plain, flat = ~counted(rows), x.cpu().numpy()
    line = fit_grams(model, x[plain[rows["owner"]]], take(rows, plain), spec)
    fit_heads(model, flat, rows)
    grams = split_total(np.exp(line.predict(flat)), rows["grams"],
                        rows["owner"])
    fit_values(model, x[:, :food.shape[1]], rows, grams)
    return model.eval()
