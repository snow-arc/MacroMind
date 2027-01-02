import numpy as np
from dish_values import CFG, RECIPES, SPEC, per100, view
from support import run

from macromind_ai.inside.greasy import OIL, move_oil, wanted_fat
from macromind_ai.inside.parts import SEEN
from macromind_ai.inside.values import Values

VALUES = Values(CFG, {"usual": {}, "weight": np.ones(len(SEEN)),
                      "fat": {"maqluba": 8.0, "pineapple": 1.0}})


def fat(label, guess):
    return VALUES.fill({"grams": 100.0, "fat": guess}, (
        label, per100(label), ()), view(grain=1.0))


def test_a_greasier_plate_has_more_oil():
    dry, usual, wet = (fat("maqluba", guess) for guess in (3.0, 8.0, 18.0))
    assert dry["fat"] < usual["fat"] < wet["fat"]
    assert abs(usual["fat"] - per100("maqluba")["fat"]) < 1e-6
    assert dry["inside"].get("oil", 0) < usual["inside"]["oil"] \
        < wet["inside"]["oil"]
    assert wet["fat"] < 1.7 * usual["fat"]


def test_food_without_oil_never_gets_greasy():
    assert fat("pineapple", 30.0)["fat"] == per100("pineapple")["fat"]


def test_oil_never_goes_below_zero():
    mix, values = RECIPES["maqluba"], np.array([8.0, 17.0, 9.0])
    less, left = move_oil(mix, values, 0.0)
    assert less[OIL] >= -1e-9 and left[2] > 0
    assert abs(less.sum() - 1) < 1e-9
    assert 5 < wanted_fat(5.0, 12.0, None, SPEC) < 12


if __name__ == "__main__":
    run(globals())
