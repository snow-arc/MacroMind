import os

import numpy as np
import torch
from torchvision.transforms.functional import pil_to_tensor

from macromind_ai.infer.crop import cut
from macromind_ai.infer.foods import own_boxes
from macromind_ai.infer.predictor import open_image
from macromind_ai.inside.recipe import usual_range
from macromind_ai.inside.rules import CLASSES
from macromind_ai.inside.teach import read_logs

WHOLE = [0.0, 0.0, 1.0, 1.0]


def crop_shares(tools, crops, size):
    head, tower, device = tools
    half = next(tower.parameters()).dtype
    x = torch.stack([pil_to_tensor(crop.resize((size, size), 3))
                     for crop in crops]).to(device)
    with torch.no_grad():
        food = read_logs(head, tower, x.to(half) / 127.5 - 1).exp()[..., 1:]
    share = food.sum(1)
    return torch.cat([share / share.sum(1, keepdim=True), food.mean(
        (1, 2), keepdim=True)[:, 0] * (len(CLASSES) - 1)], 1).cpu().numpy()


def main_crop(path, detector, margin):
    with open(path, "rb") as fh:
        image = open_image(fh.read())
    boxes = own_boxes(detector, image)
    return cut(image, boxes[0] if boxes else WHOLE, margin)


def _picked(world, label, each, rng):
    rows = np.nonzero((world["labels"] == label)
                      & (world["split"] != "test"))[0]
    return rng.permutation(rows)[:each]


def usual_shares(cfg, tools, world, detector):
    spec, out = cfg["inside"]["usual"], {}
    rng = np.random.default_rng(spec["seed"])
    for label, name in enumerate(world["classes"]):
        crops = [main_crop(os.path.join(cfg["sources"][world["source"][
            row]]["root"], world["files"][row]), detector, cfg["crop"][
                "margin"]) for row in _picked(world, label, spec["each"],
                                              rng)]
        out[name] = usual_range(crop_shares(tools, crops, cfg["inside"][
            "segments"]["size"])[:, :-1], spec["most"])
    return out
