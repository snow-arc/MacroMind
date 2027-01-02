from dish_values import VALUES, per100, view
from support import DISHES, SPEC, run

from macromind_ai.nutrition.answer_parts import count_meat, with_kind
from macromind_ai.nutrition.answers import adjust
from macromind_ai.nutrition.questions import questions


def test_meat_that_is_not_seen_is_asked_for():
    row = DISHES["mixed"]
    assert count_meat({"chicken": 125, "grain": 200}, row, SPEC) == 1.5
    assert count_meat({"grain": 200}, row, SPEC) == 0
    assert count_meat({"chicken": 125}, DISHES["unit"], SPEC) is None
    seen = questions(row, SPEC, 1.5)[1]
    gone = questions(row, SPEC, 0)[1]
    assert seen["start"] == 1.5 and "لا أرى" not in seen["text"]
    assert "start" not in gone and "لا أرى دجاجاً" in gone["text"]


def test_answers_move_the_meat_itself():
    photo = {"grams": 400.0, "protein": 12.0, "carbs": 80.0, "fat": 10.0,
             "inside": {"grain": 260.0, "vegetables": 140.0}}
    bare = adjust(photo, DISHES["mixed"], {}, SPEC)[0]
    two = adjust(photo, DISHES["mixed"], {"pieces": 2.0}, SPEC)[0]
    none = adjust(photo, DISHES["mixed"], {"pieces": 0.0}, SPEC)[0]
    assert two["inside"]["chicken"] > 100
    assert two["protein"] > bare["protein"] + 25
    assert abs(none["protein"] - bare["protein"]) < 0.01
    assert two["grams"] > bare["grams"]


def test_lamb_or_chicken():
    lamb, hen = (VALUES.fill({"grams": 500.0}, ("mandi", per100(
        "mandi"), ()), view(grain=0.3, **{kind: 0.4}))
        for kind in ("meat", "chicken"))
    assert "meat" in lamb["inside"] and "chicken" not in lamb["inside"]
    assert "chicken" in hen["inside"] and "meat" not in hen["inside"]
    dish = dict(DISHES["mixed"], piece_g=130)
    assert with_kind(dish, lamb["inside"])["protein"] == "meat"
    assert with_kind(dish, {"grain": 9})["protein"] == "chicken"
    assert with_kind(None, {}) is None


def test_stew_on_rice_is_both():
    told = per100("peas_carrot_stew")
    got = VALUES.fill({"grams": 300.0}, ("peas_carrot_stew", told, ()),
                      view(grain=0.7, vegetables=0.1))
    assert 150 < got["inside"]["grain"] < 270 and got["beside"] == ["grain"]
    assert got["carbs"] > 2 * 3 * told["carbs"]
    alone = VALUES.fill({"grams": 300.0}, ("peas_carrot_stew", told, ()),
                        view(vegetables=0.7, meat=0.15))
    assert "grain" not in alone["inside"] and alone["beside"] == []


def test_unknown_food_leaves_the_neighbours_alone():
    seen = view(vegetables=0.5, grain=0.35)
    alone, beside = (VALUES.fill({"grams": 200.0}, ("?", None, taken), seen)
                     for taken in ((), ("grain",)))
    assert "grain" in alone["inside"] and "grain" not in beside["inside"]
    assert beside["carbs"] < alone["carbs"]


if __name__ == "__main__":
    run(globals())
