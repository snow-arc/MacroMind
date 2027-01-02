import itertools

from dish_values import CFG, RECIPES, per100
from support import SETTINGS, SPEC, run

from macromind_ai.config import load_config
from macromind_ai.inside.parts import as_grams
from macromind_ai.nutrition.answers import adjust
from macromind_ai.nutrition.dishes import load_dishes

DISHES = load_dishes(load_config(str(SETTINGS)))
ANIMAL = ("meat", "chicken", "fish")
SAID = [dict(zip(("size", "pieces", "cups", "oil", "people"), said))
        for said in itertools.product(
            (None, "very_small", "very_large"), (None, 0.0, 1.0, 6.0),
            (None, 0.0, 2.0), (None, "low", "high"), (None, 4))]


def plates():
    for label, dish in DISHES.items():
        if label in RECIPES and not dish["drink"]:
            grams = float(dish["portion_g"])
            values = {k: v * grams / 100 for k, v in per100(label).items()}
            yield label, dish, dict(values, grams=grams, inside=as_grams(
                RECIPES[label], grams, 0.01))


def test_no_answer_makes_an_impossible_plate():
    for label, dish, photo in plates():
        for said in SAID:
            answers = {k: v for k, v in said.items() if v is not None}
            out = adjust(photo, dish, answers, SPEC)[0]
            whole = out["protein"] + out["carbs"] + out["fat"]
            assert whole <= out["grams"] + 1, (label, answers)
            assert out["protein"] <= 0.34 * out["grams"] + 0.5, label
            assert sum(out["inside"].values()) <= 1.03 * out["grams"] + 1, (
                label, answers)


def test_zero_pieces_leave_no_meat():
    for label, dish, photo in plates():
        if dish["protein"] not in ("meat", "chicken", "fish"):
            continue
        out = adjust(photo, dish, {"pieces": 0.0}, SPEC)[0]
        left = sum(out["inside"].get(part, 0) for part in ANIMAL)
        assert left < 1 and out["protein"] < 0.13 * out["grams"] + 1, label


if __name__ == "__main__":
    assert CFG["answers"] == SPEC
    run(globals())
