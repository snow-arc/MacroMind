from macromind_ai.infer.alone import cut_alone
from macromind_ai.infer.crop import cut, own_boxes
from macromind_ai.infer.dino import find_food

WHOLE = [0.0, 0.0, 1.0, 1.0, 1.0]


def area(box):
    return max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])


def shared(box, other):
    both = [max(box[0], other[0]), max(box[1], other[1]),
            min(box[2], other[2]), min(box[3], other[3])]
    if both[2] <= both[0] or both[3] <= both[1]:
        return 0.0
    return area(both) / max(min(area(box), area(other)), 1e-9)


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


def find_foods(detector, image):
    if detector is None:
        return []
    if "side" in detector:
        return own_boxes(detector, image)
    return [[*box, 1.0] for box in split_foods(
        find_food(detector, image), detector["spec"])]


def cut_foods(boxes, image, spec):
    boxes = boxes or [WHOLE]
    largest = max(range(len(boxes)), key=lambda place: area(boxes[place]))
    return boxes, [cut(image, box, spec["margin"]) if place == largest
                   else cut_alone(image, boxes, place, spec["margin"])
                   for place, box in enumerate(boxes)]
