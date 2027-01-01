import numpy as np

from macromind_ai.meal.lines import fit_line, fit_switch, group_weights
from macromind_ai.meal.parts import main_parts

ALBUM = "web"


def counted(rows):
    return np.isfinite(rows["pieces"])


def counted_labels(rows):
    return sorted(set(rows["label"][counted(rows)].tolist()))


def fit_pieces(model, x, rows):
    spec, keep = model.spec["pieces"], counted(rows)
    keep &= rows["pieces"] <= spec["most"]
    if keep.any():
        fit_line(model.pieces, x[keep], np.log(rows["pieces"][keep]),
                 (None, spec["ridge"]))


def fit_family(model, x, rows):
    spec, album = model.spec["family"], rows["kitchen"] == ALBUM
    tray = rows["people"] >= spec["people"]
    if not tray.any():
        return
    plate = rows["people"] < spec["people"]
    weight = group_weights([tray, album & plate, ~album])
    used = weight > 0
    fit_switch(model.switch, x[used], tray[used], (weight[used],
                                                   spec["soft"]))
    fit_line(model.family, x[tray], np.log(rows["grams"][tray]),
             (None, spec["ridge"]))


def fit_heads(model, x, rows):
    main = x[main_parts(rows["box"], rows["owner"])]
    fit_pieces(model, main, rows)
    fit_family(model, main, rows)
