from support import DISHES, PHOTO, SPEC, dish, run

from macromind_ai.nutrition.answers import adjust, solve
from macromind_ai.nutrition.questions import questions
from macromind_ai.nutrition.total import add_up

PLATTER = dict(dish("meat", "rice"), portion_g=400)
SEEN = {"grams": 700.0, "protein": 45.0, "carbs": 90.0, "fat": 30.0}


def grams(row, answers):
    return solve(SEEN, row, answers, SPEC)[0]["grams"]


def test_one_person():
    assert grams(PLATTER, {"people": 1}) == 700
    assert abs(grams(PLATTER, {"size": "normal"}) - 700 ** 0.45
               * 400 ** 0.55) < 1e-9
    for size in SPEC["sizes"]:
        both = grams(PLATTER, {"size": size, "people": 1})
        assert both == grams(PLATTER, {"size": size})


def test_two_and_six():
    for people in (2, 6):
        for size in (None, "very_small", "normal", "very_large"):
            answers = {"people": people}
            if size:
                answers["size"] = size
            told = 400 * people * SPEC["sizes"][size or "normal"]
            told = min(max(told, 700 / 4), 700 * 4)
            want = 700 ** 0.25 * told ** 0.75
            assert abs(grams(PLATTER, answers) - want) < 1e-9, answers


def test_family_platter_and_unknown_dish():
    out, used = adjust(SEEN, PLATTER, {"people": 4}, SPEC)
    assert used == ["people"] and out["grams"] > 1000
    each = add_up([out], 4)["per_person"]["grams"]
    assert abs(each - out["grams"] / 4) <= 0.1
    for people in (1, 2, 6):
        assert grams(None, {"people": people}) == 700
        both = grams(None, {"people": people, "size": "large"})
        assert both == grams(None, {"size": "large"})


def test_own_piece_weight():
    shank = dict(DISHES["meat"], piece_g=350)
    own = solve(PHOTO, shank, {"pieces": 1.0}, SPEC)[0]
    usual = solve(PHOTO, DISHES["meat"], {"pieces": 1.0}, SPEC)[0]
    assert own["grams"] > usual["grams"]
    assert "350" in questions(shank, SPEC)[1]["text"]


run(globals())
