import support

from macromind_ai.nutrition.answers import adjust, solve
from macromind_ai.nutrition.total import add_up

SPEC = support.SPEC


def test_a_known_weight_is_kept():
    for dish in support.DISHES.values():
        for more in support.subsets():
            state, used = solve(support.PHOTO, dish, dict(more, grams=275.0),
                                SPEC)
            assert abs(state["grams"] - 275) < 1e-6 and used[-1] == "grams"
    out = adjust(support.PHOTO, None, {"grams": 300.0}, SPEC)[0]
    assert (out["low"], out["high"]) == (285, 315)


def test_eaten_part():
    rows = [{"grams": 400, "kcal": 800, "protein": 20.0, "carbs": 90.0,
             "fat": 40.0, "high": 500}] * 2
    assert add_up(rows, 2)["per_person"]["kcal"] == 800
    assert add_up(rows, 2, 0.5)["per_person"]["kcal"] == 400
    assert add_up(rows, 1, 2)["per_person"]["grams"] == 1600
    assert add_up(rows, 1, 0.5)["kcal"] == 1600


if __name__ == "__main__":
    support.run(globals())
