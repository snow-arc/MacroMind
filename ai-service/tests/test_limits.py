import math

from support import ALL, DISHES, NUMBERS, PHOTO, SPEC, run

from macromind_ai.nutrition.answers import adjust
from macromind_ai.nutrition.total import add_up

TOL = {"kcal": 1.0, "grams": 0.1, "protein": 0.1, "carbs": 0.1, "fat": 0.1}


def sane(out):
    assert all(math.isfinite(out[k]) and out[k] >= 0 for k in NUMBERS)
    assert out["low"] <= out["grams"] <= out["high"]
    macro = 4 * out["protein"] + 4 * out["carbs"] + 9 * out["fat"]
    assert abs(macro - out["kcal"]) <= 2


def test_tiny_huge_and_empty_macros():
    for grams in (0.0, 0.001, 1.0, 10.0, 5000.0, 1e7):
        for share in (0.0, 0.3):
            photo = {"grams": grams, "protein": grams * share,
                     "carbs": grams * share, "fat": grams * share}
            for row in DISHES.values():
                for extra in ({}, ALL, dict(ALL, pieces=0.0, cups=0.0)):
                    out = adjust(photo, row, extra, SPEC)[0]
                    sane(out)
                    assert out["grams"] >= 10


def test_total_and_per_person_1_to_20():
    for people in range(1, 21):
        parts = [adjust(PHOTO, row, dict(ALL, people=people), SPEC)[0]
                 for row in DISHES.values()]
        out = add_up(parts, people)
        for key, tol in TOL.items():
            assert abs(out[key] - sum(p[key] for p in parts)) <= tol
            diff = out["per_person"][key] - out[key] / people
            assert abs(diff) <= tol, (people, key)
        assert sum(p["low"] for p in parts) <= out["low"]
        assert out["low"] <= out["grams"] <= out["high"]
    assert add_up([], 1) is None


def test_spreads():
    mixed = DISHES["mixed"]
    for answers, spread in (({}, 0.45), ({"oil": "low"}, 0.38), (ALL, 0.32)):
        out = adjust(PHOTO, mixed, answers, SPEC)[0]
        low = out["low"] / out["grams"]
        assert abs(1 - low - spread) < 0.01, (answers, low)


run(globals())
