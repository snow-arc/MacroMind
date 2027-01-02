from macromind_ai.infer.boxes import area, tables
from macromind_ai.infer.closer import inside
from macromind_ai.infer.tidy import apart, tidy


def _whole(box, view, edge):
    return not any(0 < side < 1 and abs(box[k] - side) < edge
                   for k, side in enumerate(view))


def quarters(detector, image):
    spec, found = detector["spec"], []
    far = 1 - spec["quarter"]
    for left in (0.0, far):
        for top in (0.0, far):
            view = [left, top, left + spec["quarter"], top + spec["quarter"]]
            found += [box for box in inside(detector, image, view)
                      if _whole(box, view, spec["edge"])]
    return found


def quarter_boxes(detector, image):
    spec = detector["spec"]
    boxes = [b for b in tidy(quarters(detector, image), spec)
             if area(b) < spec["large"]]
    whole = tables(boxes, spec)
    return [b for k, b in enumerate(boxes) if k not in whole]


def all_boxes(detector, image, raw):
    spec = detector["spec"]
    if len(apart(raw, spec["faint"], spec)) < spec["many"]:
        return raw
    return raw + quarters(detector, image)
