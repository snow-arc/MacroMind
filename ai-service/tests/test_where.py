import numpy as np
from support import SETTINGS_ALL, run

from macromind_ai.inside.parts import SEEN
from macromind_ai.inside.show import full_name, what_is_inside
from macromind_ai.inside.where import where_it_is

SPEC = SETTINGS_ALL["inside"]
RICE = {"starch": "rice"}


def test_map_shows_only_what_is_listed():
    cells = np.zeros(256, int)
    cells[:] = 1 + SEEN.index("grain")
    cells[120] = 1 + SEEN.index("chicken")
    cells[121] = 1 + SEEN.index("fruit")
    inside = [{"part": "grain", "grams": 200},
              {"part": "chicken", "grams": 180}]
    got = where_it_is([{"cells": cells, "box": [0.2, 0.2, 0.8, 0.8]}],
                      inside, 0.15)[0]
    assert got["side"] == 16 and len(got["cells"]) == 256
    assert got["cells"][120] == "chicken" and got["cells"][121] == ""
    assert got["cells"][0] == "" and got["cells"][119] == "grain"
    assert np.allclose(got["box"], [0.11, 0.11, 0.89, 0.89])
    assert where_it_is([{"cells": None, "box": [0, 0, 1, 1]}], [], 0) == []


def test_a_food_of_one_part_is_coloured_as_that_part():
    cells = np.full(256, 1 + SEEN.index("meat"))
    got = where_it_is([{"cells": cells, "box": [0, 0, 1, 1]}], [
        {"part": "legumes", "grams": 90}, {"part": "oil", "grams": 10}], 0)
    assert set(got[0]["cells"]) == {"legumes"}


def test_list_adds_up_to_the_protein():
    got = what_is_inside({"protein": 30.0, "inside": {
        "grain": 200.0, "chicken": 90.0, "water": 50.0, "oil": 0.4}},
        RICE, SPEC)
    assert [row["part"] for row in got] == ["grain", "chicken"]
    assert got[0]["name"] == "أرز"
    assert abs(sum(row["protein"] for row in got) - 30) < 0.2


def test_name_says_what_lies_on_top():
    assert full_name("أرز", ["chicken"], SPEC) == "أرز مع دجاج"
    assert full_name("بامية", ["grain"], SPEC) == "بامية مع أرز"
    assert full_name("منسف", [], SPEC) == "منسف"


if __name__ == "__main__":
    run(globals())
