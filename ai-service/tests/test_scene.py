import support
from PIL import Image

from macromind_ai.infer import scene

CFG = support.SETTINGS_ALL
WHOLE = [0.0, 0.0, 1.0, 1.0]
BOWLS = [[0.05, 0.05, 0.25, 0.25], [0.7, 0.05, 0.9, 0.25],
         [0.05, 0.7, 0.25, 0.9], [0.7, 0.7, 0.9, 0.9]]
SEEN = []


def fake_named(eyes, image, job, cuts):
    SEEN.append([box[:4] for box in cuts[0]])
    foods = [{"box": box[:4], "score": box[4], "chance": 0.95, "cells": None,
              "label": "x", "top": [{"confidence": eyes["sure"](box, len(
                  SEEN)), "score": 1.0, "usual": 1.0}]} for box in cuts[0]]
    return {"full": 0, "foods": foods}


def read(first, quarters, sure, faint=()):
    SEEN.clear()
    scene._named = fake_named
    scene.raw_boxes = lambda finder, image: first + list(faint)
    scene.find_foods = lambda finder, image, raw: first
    scene.quarter_boxes = lambda finder, image: quarters
    eyes = {"detector": {"side": 640, "spec": CFG["crop"]}, "sure": sure}
    return scene.read_scene(eyes, Image.new("RGB", (80, 80)), (CFG, ()))


def test_a_table_seen_as_one_box_is_looked_at_in_quarters():
    bowls = [[*box, 0.6] for box in BOWLS]
    seen = read([[*WHOLE, 0.9]], bowls, lambda box, turn: 0.2)
    assert [len(boxes) for boxes in SEEN] == [1, 5, 1]
    assert len(seen["foods"]) == 5 and seen["foods"][0]["free"] < 0.9
    read([[*WHOLE, 0.9]], bowls[:2], lambda box, turn: 0.2)
    assert [len(boxes) for boxes in SEEN] == [1]


def test_a_sure_dish_is_left_alone():
    seen = read([[*WHOLE, 0.9]], [[*b, 0.6] for b in BOWLS],
                lambda box, turn: 0.9)
    assert len(SEEN) == 1 and "free" not in seen["foods"][0]


if __name__ == "__main__":
    support.run(globals())
