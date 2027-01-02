from macromind_ai.infer.alone import cut_alone
from macromind_ai.infer.boxes import area, shared
from macromind_ai.infer.crop import cut, is_own, raw_boxes
from macromind_ai.infer.dino import find_food
from macromind_ai.infer.tidy import tidy

WHOLE = [0.0, 0.0, 1.0, 1.0, 1.0]


def split_foods(boxes, spec):
    foods = []
    for box in sorted(boxes, key=area, reverse=True):
        home = next((f for f in foods if shared(f, box) >= spec["joined"]),
                    None)
        if home is None:
            foods.append(list(box))
        else:
            home[:] = [min(home[0], box[0]), min(home[1], box[1]),
                       max(home[2], box[2]), max(home[3], box[3])]
    least = spec["smallest"] * area(foods[0]) if foods else 0
    return [f for f in foods if area(f) >= least][:spec["most"]]


def own_boxes(detector, image):
    return tidy(raw_boxes(detector, image), detector["spec"])


def find_foods(detector, image, raw):
    if detector is None:
        return []
    if is_own(detector):
        return tidy(raw, detector["spec"])
    return [[*box, 1.0] for box in split_foods(
        find_food(detector, image), detector["spec"])]


def cut_foods(boxes, image, spec):
    boxes = boxes or [WHOLE]
    largest = max(range(len(boxes)), key=lambda place: area(boxes[place]))
    return boxes, [cut(image, box, spec["margin"]) if place == largest
                   else cut_alone(image, boxes, place, spec["margin"])
                   for place, box in enumerate(boxes)]
