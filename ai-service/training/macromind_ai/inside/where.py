import numpy as np

from macromind_ai.infer.crop import window
from macromind_ai.inside.parts import SEEN

NOTHING, MOSTLY = "", 0.6


def _places(side, view, box):
    middle = (np.arange(side) + 0.5) / side
    across = view[0] + middle * (view[2] - view[0])
    down = view[1] + middle * (view[3] - view[1])
    return ((down >= box[1]) & (down <= box[3]))[:, None] \
        & ((across >= box[0]) & (across <= box[2]))[None]


def _names(inside):
    shown = {row["part"] for row in inside}
    whole = sum(row["grams"] for row in inside)
    rest = inside[0]["part"] if inside and inside[0][
        "grams"] >= MOSTLY * whole else NOTHING
    return [NOTHING] + [part if part in shown else rest for part in SEEN]


def where_it_is(parts, inside, margin):
    names, found = _names(inside), []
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
