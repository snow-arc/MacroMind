import torch
from transformers import DFineConfig, DFineForObjectDetection

NAMES = {0: "food", 1: "drink"}


def new_detector(base):
    if base.endswith(".pt"):
        return load_detector(base, torch.device("cpu"))["model"]
    return DFineForObjectDetection.from_pretrained(
        base, num_labels=len(NAMES), id2label=NAMES,
        label2id={name: k for k, name in NAMES.items()},
        ignore_mismatched_sizes=True)


def save_detector(path, model, side):
    torch.save({"config": model.config.to_dict(), "side": side, "state": {
        k: v.half() if v.is_floating_point() else v
        for k, v in model.state_dict().items()}}, path)
    return path


def load_detector(path, device):
    saved = torch.load(path, map_location="cpu")
    model = DFineForObjectDetection(DFineConfig.from_dict(saved["config"]))
    model.load_state_dict(saved["state"])
    return {"model": model.float().to(device).eval(), "side": saved["side"],
            "device": device}


def find_boxes(detector, image, drinks=False):
    side, device = detector["side"], detector["device"]
    small = image.resize((side, side))
    x = torch.frombuffer(bytearray(small.tobytes()), dtype=torch.uint8)
    x = x.reshape(side, side, 3).permute(2, 0, 1)[None].to(device) / 255
    with torch.no_grad(), torch.autocast(device.type, dtype=torch.bfloat16,
                                         enabled=device.type == "cuda"):
        out = detector["model"](x)
    score = out.logits[0].float().sigmoid()
    centre, size = out.pred_boxes[0].float().split(2, -1)
    box = torch.cat([centre - size / 2, centre + size / 2], -1).clamp(0, 1)
    best, kind = score.max(dim=1)
    kept = range(len(box)) if drinks else (kind == 0).nonzero()[:, 0]
    return [[float(v) for v in [*box[k], best[k]]] for k in kept]
