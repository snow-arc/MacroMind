import numpy as np

from macromind_ai.infer.crop import window
from macromind_ai.inside.parts import PARTS, SEEN, read_facts

NOTHING = ""


def _places(side, view, box):
    middle = (np.arange(side) + 0.5) / side
    across = view[0] + middle * (view[2] - view[0])
    down = view[1] + middle * (view[3] - view[1])
    return ((down >= box[1]) & (down <= box[3]))[:, None] \
        & ((across >= box[0]) & (across <= box[2]))[None]


def where_it_is(parts, inside, margin):
    shown, found = {row["part"] for row in inside}, []
    names = [NOTHING] + [part if part in shown else NOTHING for part in SEEN]
    for part in parts:
        if part["cells"] is None:
            continue
        view, side = window(part["box"], margin), round(
            len(part["cells"]) ** 0.5)
        kept = _places(side, view, part["box"]).ravel()
        found.append({"box": [round(edge, 4) for edge in view], "side": side,
                      "cells": [names[place] if inner else NOTHING
                                for place, inner in zip(part["cells"],
                                                        kept)]})
    return found


def _name(part, dish, names):
    starch = dish["starch"] if dish else None
    return names.get(starch, names[part]) if part == "grain" \
        else names[part]


def what_is_inside(estimate, dish, spec):
    found = {part: grams for part, grams in estimate["inside"].items()
             if part in spec["names"] and grams >= 1}
    each = read_facts(spec)[[PARTS.index(part) for part in found], 0]
    protein = np.array(list(found.values())) * each / 100
    real = estimate["protein"] / max(protein.sum(), 1e-9)
    return [{"part": part, "name": _name(part, dish, spec["names"]),
             "grams": round(grams), "protein": round(float(own * real), 1)}
            for (part, grams), own in sorted(
                zip(found.items(), protein), key=lambda row: -row[0][1])]
