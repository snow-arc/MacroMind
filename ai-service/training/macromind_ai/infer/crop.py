import torch
from transformers import AutoModelForZeroShotObjectDetection, AutoProcessor


def load_detector(spec, device):
    if not spec["enabled"]:
        return None
    processor = AutoProcessor.from_pretrained(spec["model"])
    model = AutoModelForZeroShotObjectDetection.from_pretrained(spec["model"])
    return {"processor": processor, "model": model.to(device).eval(),
            "device": device, "spec": spec}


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
