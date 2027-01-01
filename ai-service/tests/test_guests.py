from support import DISHES, SPEC, dish, run

from macromind_ai.nutrition.named import guess_people

MEAL = dict(dish("meat", "rice"), portion_g=350)


def food(grams, family, row=MEAL):
    return {"photo": {"grams": grams, "family": family}, "dish": row}


def test_people_of_a_tray():
    assert guess_people([food(400, 0.1)], SPEC) is None
    assert guess_people([food(2100, 0.9)], SPEC) == 6
    assert guess_people([food(300, 0.9)], SPEC) == 2
    assert guess_people([food(300, 0.9, None)], SPEC) == 4
    assert guess_people([food(900, 0.9, DISHES["unit"])], SPEC) == 4
    assert guess_people([food(90000, 1.0)], SPEC) == SPEC["most_guessed"]


def test_a_bowl_of_dates_does_not_decide():
    dates = dict(DISHES["unit"], portion_g=40)
    nuts = dict(DISHES["plain"], portion_g=30)
    table = [food(1310, 0.9), food(924, 0.9, dates), food(700, 0.9, nuts)]
    assert guess_people(table, SPEC) == 4


run(globals())
