import torch


def find_scored(detector, image, text):
    spec, device = detector["spec"], detector["device"]
    small = image.copy()
    small.thumbnail((spec["max_side"], spec["max_side"]))
    inputs = detector["processor"](
        images=small, text=text, return_tensors="pt",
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
    return [[*(min(1.0, max(0.0, float(v))) for v in box), float(score)]
            for box, score in zip(found["boxes"], found["scores"])]


def find_food(detector, image):
    return [box[:4] for box in find_scored(detector, image,
                                           detector["spec"]["prompt"])]
