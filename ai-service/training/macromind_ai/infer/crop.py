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
    spec = detector["spec"]
    small = image.copy()
    small.thumbnail((spec["max_side"], spec["max_side"]))
    inputs = detector["processor"](images=small, text=spec["prompt"],
                                   return_tensors="pt")
    with torch.no_grad():
        out = detector["model"](**{k: v.to(detector["device"])
                                   for k, v in inputs.items()})
    found = detector["processor"].post_process_grounded_object_detection(
        out, inputs["input_ids"], threshold=spec["threshold"],
        text_threshold=spec["text_threshold"],
        target_sizes=[small.size[::-1]])[0]
    scale = image.width / small.width
    order = found["scores"].argsort(descending=True)
    return [[float(v) * scale for v in found["boxes"][i]] for i in order]


def cut(image, box, margin):
    width, height = image.size
    left, top, right, bottom = [float(v) for v in box]
    pad_x, pad_y = (right - left) * margin, (bottom - top) * margin
    return image.crop((max(0, left - pad_x), max(0, top - pad_y),
                       min(width, right + pad_x), min(height, bottom + pad_y)))


def area(image, box):
    left, top, right, bottom = [float(v) for v in box]
    return (right - left) * (bottom - top) / (image.width * image.height)


def crop_food(detector, image):
    boxes = find_food(detector, image) if detector else []
    if not boxes:
        return image, None
    box = boxes[0] if detector["spec"]["join"] == "top" else [
        min(b[0] for b in boxes), min(b[1] for b in boxes),
        max(b[2] for b in boxes), max(b[3] for b in boxes)]
    place = [min(1.0, max(0.0, v / side))
             for v, side in zip(box, image.size * 2)]
    if area(image, box) >= detector["spec"]["full_area"]:
        return image, place
    return cut(image, box, detector["spec"]["margin"]), place
