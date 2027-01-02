import math
import random

import numpy as np
from dish_values import RECIPES, SPEC, fill, per100
from support import run

from macromind_ai.inside.parts import MACROS, PARTS, SEEN


def looks(rng):
    for _ in range(40):
        one = np.array([rng.random() ** 4 for _ in SEEN]) + 1e-6
        yield one / one.sum()


def test_fixed_foods_follow_the_table():
    rng = random.Random(1)
    moving = set(SPEC["bases"]) | set(SPEC["moves"])
    fixed = [label for label, row in RECIPES.items()
             if label not in SPEC["topped"] + SPEC["sides"]
             + SPEC["over_rice"]
             and PARTS[int(row.argmax())] not in moving
             and not any(row[PARTS.index(p)] for p in SPEC["moves"])]
    assert {"pineapple", "almonds", "falafel", "labneh", "daheen",
            "kunafah", "french_onion_soup"} <= set(fixed)
    for label in fixed:
        for seen in looks(rng):
            out, told = fill(label, seen), per100(label)
            for key in MACROS:
                assert math.isclose(out[key], told[key], abs_tol=1e-6), label


def test_nothing_impossible():
    rng = random.Random(2)
    for label in RECIPES:
        for seen in looks(rng):
            out = fill(label, seen)
            assert all(out[key] >= 0 for key in MACROS), label
            assert sum(out[key] for key in MACROS) <= 101, label
            assert sum(out["inside"].values()) <= 100.5, label
            assert out["protein"] <= 32, label


if __name__ == "__main__":
    run(globals())
