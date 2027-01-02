import support

from macromind_ai.config import load_config
from macromind_ai.meal.counted import by_pieces, side_share
from macromind_ai.meal.sizes import best_count
from macromind_ai.nutrition.dishes import load_dishes

CFG = load_config(str(support.SETTINGS))
SPEC, DISHES = CFG["pieces"], load_dishes(CFG)


def weigh(name, pieces, grams, rank=1.0):
    counts = pieces if isinstance(pieces, tuple) else (pieces,)
    count, size = best_count((grams * side_share(rank, SPEC), None),
                             DISHES[name], counts, SPEC)
    return by_pieces(dict(support.PHOTO, pieces=count, grams=grams,
                          family=0.0), size, SPEC)["grams"]


def test_a_few_pieces_are_counted_not_guessed():
    assert weigh("boiled_egg", 3, 300) == 150
    assert weigh("almonds", 10, 30) == 12
    assert weigh("falafel", 6, 90) == 102


def test_a_whole_cake_is_not_one_slice():
    assert weigh("quiche", 1, 700) == 900
    assert weigh("pizza", 1, 230) == 90
    assert DISHES["pizza"]["whole"] == 300 and not DISHES["pizza"]["others"]
    assert weigh("cheesecake", 1, 240) == 125


def test_small_pieces_and_halves():
    assert weigh("watermelon", 12, 330) == 300
    assert 420 <= weigh("shish_tawook", 30, 450) < 430
    assert weigh("shawarma", 2, 200) == 180
    assert weigh("tomato", 2, 84) == 250 and weigh("tomato", 2, 84, 0.1) == 30
    assert weigh("carrots", 4, 88, 0.2) == 32
    assert weigh("tomato", 1, 125, 0.3) == 125


def test_hidden_pieces():
    assert weigh("praline", 1, 90) == 12
    assert weigh("steak", (6, 1), 290) == 180
    assert 60 * 8 < weigh("krichlate", 60, 1200) < 1200


support.run(globals())
