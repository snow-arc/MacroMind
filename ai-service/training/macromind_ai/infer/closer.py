import torch
from torchvision.ops import nms

from macromind_ai.detect.model import find_boxes
from macromind_ai.infer.crop import cut, window
from macromind_ai.infer.tidy import tidy


def _glimpses(detector, image):
    spec = detector["spec"]
    found = torch.tensor(find_boxes(detector, image, drinks=True))
    found = found[found[:, 4] >= spec["glimpse"]]
    keep = nms(found[:, :4], found[:, 4], spec["same"])
    return found[keep][:spec["glimpses"]].tolist()


def inside(detector, image, view):
    left, top, right, low = view
    wide, tall = right - left, low - top
    return [[left + b[0] * wide, top + b[1] * tall, left + b[2] * wide,
             top + b[3] * tall, b[4]] for b in find_boxes(
                 detector, cut(image, view, 0), drinks=True)]


def closer_boxes(detector, image):
    spec = detector["spec"]
    return tidy([near for box in _glimpses(detector, image) for near in
                 inside(detector, image, window(box, spec["zoom"]))], spec)
