import support
from test_scene import SEEN, WHOLE, read

from macromind_ai.infer.faint import (clear_foods, faint_boxes,
                                      is_shared_plate)

CFG = support.SETTINGS_ALL
PLATE = [0.1, 0.1, 0.9, 0.9]
LEFT, RIGHT = [0.15, 0.2, 0.45, 0.7], [0.55, 0.2, 0.85, 0.7]
CUP = [0.92, 0.0, 1.0, 0.1]


def food(box, sure, label="x", chance=0.95):
    return {"box": box, "label": label, "chance": chance, "top": [
        {"confidence": sure, "score": 1.0, "usual": 1.0}]}


def test_only_what_no_clear_food_covers_is_looked_at_again():
    raw = [[*PLATE, 0.9], [*LEFT, 0.3], [*CUP, 0.3], [*RIGHT, 0.1]]
    inside_unsure = faint_boxes(raw, [food(PLATE, 0.3)], CFG)
    assert [round(b[4], 2) for b in inside_unsure] == [0.3, 0.3]
    crumb = [[0.95, 0.5, 0.99, 0.54, 0.45]]
    assert faint_boxes(crumb, [food(PLATE, 0.3)], CFG) == []
    beside_sure = faint_boxes(raw, [food(PLATE, 0.95)], CFG)
    assert len(beside_sure) == 1 and beside_sure[0][1] == 0


def test_a_faint_box_needs_a_clear_name():
    found = [food(LEFT, 0.95), food(RIGHT, 0.4), food(CUP, 0.9, chance=0.1)]
    assert clear_foods(found, [food(PLATE, 0.3)], CFG) == found[:1]
    twice = [food(LEFT, 0.95), food([0.16, 0.2, 0.45, 0.7], 0.9)]
    assert clear_foods(twice, [], CFG) == twice[:1]


def test_a_plate_gives_way_only_to_foods_that_fill_it():
    plate, both = food(PLATE, 0.3), [food(LEFT, 0.9), food(RIGHT, 0.9)]
    assert is_shared_plate(plate, both, CFG)
    assert not is_shared_plate(food(PLATE, 0.95), both, CFG)
    assert not is_shared_plate(plate, both[:1], CFG)
    small = [food([0.2, 0.2, 0.3, 0.3], 0.9), food([0.5, 0.5, 0.6, 0.6], 0.9)]
    assert not is_shared_plate(plate, small, CFG)


def test_foods_that_share_a_plate_are_told_apart():
    halves = [[0.05, 0.1, 0.45, 0.9, 0.3], [0.5, 0.1, 0.95, 0.9, 0.3]]
    sure = {1: 0.2, 2: 0.9, 3: 0.3}
    seen = read([[*WHOLE, 0.9]], [], lambda box, turn: sure[turn], halves)
    assert [len(boxes) for boxes in SEEN] == [1, 2, 1]
    assert [f.get("shared", False) for f in seen["foods"]] == [
        True, False, False]
    seen = read([[*WHOLE, 0.9]], [], lambda box, turn: 0.9, halves)
    assert len(SEEN) == 1 and len(seen["foods"]) == 1


if __name__ == "__main__":
    support.run(globals())
