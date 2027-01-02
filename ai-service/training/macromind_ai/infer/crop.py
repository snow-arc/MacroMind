import torch
from torchvision.ops import nms
from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor

from macromind_ai.detect.model import find_boxes
from macromind_ai.detect.model import load_detector as load_own


def load_detector(spec, device):
    if not spec["enabled"]:
        return None
    if spec["model"].endswith(".pt"):
        return dict(load_own(spec["model"], device), spec=spec)
    processor = AutoProcessor.from_pretrained(spec["model"])
    model = AutoModelForZeroShotObjectDetection.from_pretrained(spec["model"])
    return {"processor": processor, "model": model.to(device).eval(),
            "device": device, "spec": spec}


def tidy(found, spec):
    found = [box for box in found if box[4] >= spec["own_threshold"]]
    if not found:
        return []
    found = torch.tensor(found)
    boxes = found[nms(found[:, :4], found[:, 4], spec["same"])].tolist()
    size = [(b[2] - b[0]) * (b[3] - b[1]) for b in boxes]
    least = spec["smallest"] * max(size)
    order = sorted(range(len(boxes)), key=lambda k: -size[k])
    return [boxes[k] for k in order if size[k] >= least][:spec["most"]]


def own_boxes(detector, image):
    return tidy(find_boxes(detector, image, drinks=True), detector["spec"])


def window(box, margin):
    left, top, right, bottom = box[:4]
    pad_x, pad_y = (right - left) * margin, (bottom - top) * margin
    return [max(0, left - pad_x), max(0, top - pad_y),
            min(1, right + pad_x), min(1, bottom + pad_y)]


def cut(image, box, margin):
    left, top, right, bottom = window(box, margin)
    return image.crop((left * image.width, top * image.height,
                       right * image.width, bottom * image.height))
