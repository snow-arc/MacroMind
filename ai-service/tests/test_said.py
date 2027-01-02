import os
import tomllib

import numpy as np
import support

from macromind_ai.config import CONFIG_DIR, load_config
from macromind_ai.meal.counted import at_least, by_pieces
from macromind_ai.meal.said import heaped, told_sizes
from macromind_ai.meal.sizes import best_count
from macromind_ai.nutrition.dishes import load_dishes

CFG = load_config(str(support.SETTINGS))
SPEC, DISHES = CFG["pieces"], load_dishes(CFG)
PIECE, WHOLE = np.array([0.0, -1.0]), np.array([-1.0, 0.0])


def test_every_size_has_its_words():
    with open(os.path.join(CONFIG_DIR, CFG["words"]["texts"]), "rb") as fh:
        said = tomllib.load(fh)["said"]
    assert set(said) == {name for name, dish in DISHES.items()
                         if dish["others"]} | {"pizza"}
    assert DISHES["warak_enab"]["whole"] and "warak_enab" not in said
    for name, sizes in said.items():
        dish = DISHES[name]
        assert len(sizes) == 1 + len(dish["others"]) + (
            dish["whole"] is not None), name
        assert all(sizes) and dish["unit"], name


def test_a_far_pizza_is_not_one_slice():
    pizza = DISHES["pizza"]
    assert best_count((230, WHOLE), pizza, (1,), SPEC) == (1, 300)
    assert best_count((230, PIECE), pizza, (1,), SPEC) == (1, 90)
    assert best_count((410, PIECE), pizza, (2,), SPEC) == (2, 90)
    assert best_count((720, WHOLE), pizza, (3,), SPEC) == (1, 720)
    photo = at_least(dict(support.PHOTO), 2 * support.PHOTO["grams"])
    assert abs(photo["protein"] - 2 * support.PHOTO["protein"]) < 1e-9


def test_words_choose_between_near_sizes():
    tomato = DISHES["tomato"]
    assert best_count((45, WHOLE), tomato, (1,), SPEC)[1] == 15
    assert best_count((45, PIECE), tomato, (1,), SPEC)[1] == 125
    assert best_count((15, PIECE), tomato, (1,), SPEC)[1] == 15


def test_what_the_photo_tells():
    said = {"tomato": 50.0 * np.eye(4)[:2]}
    told = told_sizes(said, "tomato", np.array([3.0, 0.0, 1.0, 0.0]), SPEC)
    assert told[0] > -1e-6 and told[1] == -SPEC["say"] * SPEC["doubt"]
    even = told_sizes(said, "tomato", np.array([1.0, 1.0, 0.0, 0.0]), SPEC)
    assert np.allclose(even, SPEC["say"] * np.log(0.5))
    assert told_sizes(said, "cucumber", np.ones(4), SPEC) is None


def test_a_heap_is_not_one_piece():
    said = {"heap/falafel": 50.0 * np.eye(4)[:2]}
    one, many = ({"label": "falafel", "view": [view]} for view in np.eye(
        4)[:2])
    assert heaped(said, one, 1, SPEC) == 0
    assert heaped(said, many, 1, SPEC) == 1
    assert heaped(said, many, 9, SPEC) == SPEC["heaps"][2]
    assert heaped(said, dict(many, label="almonds"), 1, SPEC) == 0
    photo = dict(support.PHOTO, grams=600.0, pieces=1, family=0.0)
    assert by_pieces(dict(photo, heap=1.0), 90, SPEC)["grams"] == 600
    assert by_pieces(dict(photo, heap=0.0), 90, SPEC)["grams"] == 90


if __name__ == "__main__":
    support.run(globals())
