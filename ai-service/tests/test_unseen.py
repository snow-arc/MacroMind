from support import DISHES, SPEC, run

from macromind_ai.nutrition.answer_parts import count_meat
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


if __name__ == "__main__":
    run(globals())
