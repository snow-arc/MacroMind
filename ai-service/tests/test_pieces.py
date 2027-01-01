import support

from macromind_ai.meal.pieces import add_up_parts, gather

DISHES = {"falafel": support.dish(unit=17), "mansaf": support.dish(
    "meat", "rice"), "tea": dict(support.dish(unit=200), drink=True)}


def food(label, left, grams=20.0):
    return {"label": label, "box": [left, 0.0, left + 0.1, 0.1], "photo": {
        "grams": grams, "protein": 1.0, "carbs": 2.0, "fat": 3.0,
        "pieces": 1.2, "family": left}}


def test_scattered_pieces_are_one_food():
    foods = gather([food("falafel", 0.1), food("mansaf", 0.3),
                    food("falafel", 0.5), food("falafel", 0.8)], DISHES)
    assert [f["label"] for f in foods] == ["falafel", "mansaf"]
    assert len(foods[0]["boxes"]) == 3 and foods[0]["box"][0] == 0.1
    photo = add_up_parts(foods[0]["parts"])
    assert photo["grams"] == 60 and abs(photo["pieces"] - 3.6) < 1e-9
    assert photo["fat"] == 9 and photo["family"] == 0.8


def test_two_plates_stay_two_foods():
    foods = gather([food("mansaf", 0.1), food("mansaf", 0.6),
                    food("unknown", 0.3), food("unknown", 0.8)], DISHES)
    assert len(foods) == 4 and all(len(f["parts"]) == 1 for f in foods)
    assert gather([], DISHES) == []


def test_two_cups_of_tea():
    foods = gather([food("tea", 0.1, 200.0), food("tea", 0.4, 200.0)],
                   DISHES)
    assert len(foods) == 1
    assert add_up_parts(foods[0]["parts"])["grams"] == 400


if __name__ == "__main__":
    support.run(globals())
