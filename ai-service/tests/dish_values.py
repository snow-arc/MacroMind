import numpy as np
import support

from macromind_ai.inside.parts import (MACROS, SEEN, read_facts,
                                       read_recipes)
from macromind_ai.inside.recipe import usual_range
from macromind_ai.inside.values import Values

CFG = support.SETTINGS_ALL
SPEC = CFG["inside"]
RECIPES, FACTS = read_recipes(SPEC), read_facts(SPEC)


def looks_usual(label):
    row = np.maximum(RECIPES[label][:len(SEEN)], 0.001)
    return row / row.sum()


VALUES = Values(CFG, {"weight": np.ones(len(SEEN)), "usual": {
    label: usual_range(looks_usual(label)[None] * [[0.8], [1.2]], 90)
    for label in RECIPES}})


def per100(label):
    made = RECIPES[label] @ FACTS
    return {key: float(value) for key, value in zip(MACROS, made)}


def fill(label, seen, grams=100.0, taken=()):
    return VALUES.fill({"grams": grams}, (label, per100(label), taken), seen)


def view(**parts):
    seen = np.full(len(SEEN), 0.002)
    for part, share in parts.items():
        seen[SEEN.index(part)] = share
    return seen / seen.sum()
