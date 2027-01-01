import os

import torch
from torchvision.ops import nms

from macromind_ai.detect.model import find_boxes, load_detector


def load_counter(spec, device):
    if not os.path.exists(spec["model"]):
        return None
    return dict(load_detector(spec["model"], device), spec=spec)


def _area(box):
    return (box[2] - box[0]) * (box[3] - box[1])


def _inside(small, large):
    wide = min(small[2], large[2]) - max(small[0], large[0])
    tall = min(small[3], large[3]) - max(small[1], large[1])
    return max(wide, 0) * max(tall, 0) / max(_area(small), 1e-9)


def single(boxes):
    alone = [b for b in boxes if sum(
        _inside(c, b) > 0.8 and _area(c) < 0.6 * _area(b)
        for c in boxes) < 2]
    return [b for b in alone if not any(
        c is not b and _inside(b, c) > 0.85 and _area(b) < _area(c)
        for c in alone)]


def find_pieces(counter, crop):
    spec = counter["spec"]
    found = [box for box in find_boxes(counter, crop, drinks=True)
             if box[4] >= spec["threshold"]]
    if not found:
        return []
    found = torch.tensor(found)
    kept = nms(found[:, :4], found[:, 4], spec["same"])
    return [box[:4] for box in single(found[kept].tolist())]
