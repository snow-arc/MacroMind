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


def own_boxes(detector, image):
    spec = detector["spec"]
    found = [box for box in find_boxes(detector, image)
             if box[4] >= spec["own_threshold"]]
    if not found:
        return []
    found = torch.tensor(found)
    kept = nms(found[:, :4], found[:, 4], spec["same"])
    boxes = found[kept, :4].tolist()
    size = [(b[2] - b[0]) * (b[3] - b[1]) for b in boxes]
    least = spec["smallest"] * max(size)
    order = sorted(range(len(boxes)), key=lambda k: -size[k])
    return [boxes[k] for k in order if size[k] >= least][:spec["most"]]


def find_food(detector, image):
    spec, device = detector["spec"], detector["device"]
    small = image.copy()
    small.thumbnail((spec["max_side"], spec["max_side"]))
    inputs = detector["processor"](
        images=small, text=spec["prompt"], return_tensors="pt",
        size={"shortest_edge": spec["min_side"],
              "longest_edge": spec["max_side"]})
    with torch.no_grad(), torch.autocast(device.type, dtype=torch.bfloat16,
                                         enabled=device.type == "cuda"):
        out = detector["model"](**{k: v.to(device)
                                   for k, v in inputs.items()})
    out.logits, out.pred_boxes = out.logits.float(), out.pred_boxes.float()
    found = detector["processor"].post_process_grounded_object_detection(
        out, inputs["input_ids"], threshold=spec["threshold"],
        text_threshold=spec["text_threshold"], target_sizes=[(1, 1)])[0]
    return [[min(1.0, max(0.0, float(v))) for v in box]
            for box in found["boxes"]]


def cut(image, box, margin):
    left, top, right, bottom = box
    pad_x, pad_y = (right - left) * margin, (bottom - top) * margin
    return image.crop((max(0, left - pad_x) * image.width,
                       max(0, top - pad_y) * image.height,
                       min(1, right + pad_x) * image.width,
                       min(1, bottom + pad_y) * image.height))
