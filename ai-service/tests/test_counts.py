import support

from macromind_ai.meal.estimate import by_pieces
from macromind_ai.nutrition.answers import solve
from macromind_ai.nutrition.named import count_pieces, guess_people
from macromind_ai.nutrition.questions import meal_questions, questions

SPEC, UNIT = support.SPEC, support.DISHES["unit"]
SEEN = dict(support.PHOTO, pieces=8.0, family=0.0)


def test_the_count_gives_the_weight():
    photo = by_pieces(SEEN, 17)
    assert photo["grams"] == 8 * 17
    assert photo["protein"] == SEEN["protein"] * 136 / SEEN["grams"]


def test_a_heap_is_heavier_than_its_visible_pieces():
    assert by_pieces(dict(SEEN, family=1.0), 17)["grams"] == SEEN["grams"]
    assert by_pieces(dict(SEEN, family=1.0, grams=50.0), 17)["grams"] == 136


def test_the_user_counts_better():
    photo = by_pieces(SEEN, 17)
    for told in (0.5, 3.0, 20.0):
        state, used = solve(photo, UNIT, {"pieces": told}, SPEC)
        assert used == ["pieces"]
        assert abs(state["grams"] - max(told * 17, SPEC["minimum"])) < 1e-6
    assert count_pieces(136, UNIT) == 8
    assert count_pieces(136, UNIT, 9.0) == 9.0


def test_guesses_are_shown():
    asked = questions(UNIT, SPEC, 8)[0]
    assert asked["field"] == "pieces" and asked["start"] == 8
    assert "start" not in questions(support.DISHES["mixed"], SPEC, None)[1]
    assert "start" not in meal_questions(SPEC)[0]
    assert meal_questions(SPEC, 5)[0]["start"] == 5


def test_people_of_a_tray():
    def food(grams, family, dish=UNIT):
        return {"photo": {"grams": grams, "family": family}, "dish": dish}
    assert guess_people([food(400, 0.1)], SPEC) is None
    assert guess_people([food(2100, 0.9)], SPEC) == 6
    assert guess_people([food(300, 0.9)], SPEC) == 2
    assert guess_people([food(300, 0.9, None)], SPEC) == 4
    assert guess_people([food(90000, 1.0)], SPEC) == SPEC["limits"]["people"]


if __name__ == "__main__":
    support.run(globals())
