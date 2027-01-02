def area(box):
    return max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])


def shared(box, other):
    both = [max(box[0], other[0]), max(box[1], other[1]),
            min(box[2], other[2]), min(box[3], other[3])]
    if both[2] <= both[0] or both[3] <= both[1]:
        return 0.0
    return area(both) / max(min(area(box), area(other)), 1e-9)


def tables(boxes, spec):
    found = []
    for place, large in enumerate(boxes):
        apart = []
        for box in boxes:
            if area(box) <= spec["part"] * area(large) \
                    and shared(box, large) >= spec["nested"] \
                    and all(shared(box, b) < spec["twice"] for b in apart):
                apart.append(box)
        if len(apart) >= spec["dishes"]:
            found.append(place)
    return found


def free_share(boxes, place):
    large = area(boxes[place])
    held = sum(area(box) * shared(box, boxes[place])
               for k, box in enumerate(boxes)
               if k != place and area(box) < large)
    return max(1 - held / max(large, 1e-9), 0.1)
