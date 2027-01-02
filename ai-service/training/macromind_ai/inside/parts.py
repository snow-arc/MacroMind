import os
import tomllib

import numpy as np

from macromind_ai.config import CONFIG_DIR

SEEN = ("grain", "bread", "pasta", "potato", "meat", "chicken", "fish",
        "egg", "dairy", "legumes", "vegetables", "fruit", "nuts", "sweets",
        "sauce", "drink")
MIXED_IN = ("sugar", "oil", "water")
PARTS = SEEN + MIXED_IN
ANIMAL = [PARTS.index(part) for part in ("meat", "chicken", "fish")]
MACROS = ("protein", "carbs", "fat")


def read_facts(spec):
    return np.array([spec["facts"][part] for part in PARTS], float)


def read_recipes(spec):
    with open(os.path.join(CONFIG_DIR, spec["recipes"]), "rb") as fh:
        rows = tomllib.load(fh)["inside"]
    return {label: np.array([row.get(part, 0.0) for part in PARTS])
            / sum(row.values()) for label, row in rows.items()}


def as_grams(shares, grams, least):
    found = {part: float(share * grams)
             for part, share in zip(PARTS, shares) if share >= least}
    return dict(sorted(found.items(), key=lambda pair: -pair[1]))
