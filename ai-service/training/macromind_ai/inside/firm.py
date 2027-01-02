import numpy as np

from macromind_ai.inside.parts import ANIMAL, PARTS, SEEN

GROUPS = {"meat": ANIMAL, "egg": [PARTS.index("egg")]}


def is_filled(food, spec):
    cells = food["cells"]
    full = 1.0 if cells is None else float((cells > 0).mean())
    return food["chance"] >= spec["filled"] and full >= spec["covered"]


def firm_parts(seen, cells, least):
    if seen is None or not (cells > 0).any():
        return seen
    food = cells[cells > 0] - 1
    count = np.bincount(food, minlength=len(SEEN)) / len(food)
    firm = np.array(seen, float)
    for name, places in GROUPS.items():
        firm[places] = count[places] * (count[places].sum() >= least[name])
    return firm / max(firm.sum(), 1e-9)
