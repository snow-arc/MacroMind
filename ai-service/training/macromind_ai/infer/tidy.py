import torch
from torchvision.ops import nms

from macromind_ai.infer.boxes import area, tables


def apart(found, least, spec):
    found = [box for box in found if box[4] >= least]
    if not found:
        return []
    found = torch.tensor(found)
    return found[nms(found[:, :4], found[:, 4], spec["same"])].tolist()


def tidy(found, spec):
    boxes = apart(found, spec["own_threshold"], spec)
    if len(boxes) - len(tables(boxes, spec)) >= spec["crowd"]:
        boxes = apart(found, spec["crowd_threshold"], spec)
    whole = tables(boxes, spec)
    least = spec["smallest"] * max(
        (area(b) for k, b in enumerate(boxes) if k not in whole), default=0)
    dishes = sorted((b for k, b in enumerate(boxes) if k not in whole
                     and area(b) >= least), key=area, reverse=True)
    return [boxes[k] for k in whole] + dishes[:spec["most"]]
