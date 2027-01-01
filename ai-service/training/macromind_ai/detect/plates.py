import json
import os
import random

import torch
from PIL import Image, ImageEnhance
from torch.utils.data import Dataset
from torchvision.transforms.functional import pil_to_tensor

FOOD, DRINK = 0, 1


def read_plates(spec, names):
    rows = []
    for name in names:
        with open(os.path.join(spec["plates"], name + ".json"),
                  encoding="utf-8") as fh:
            rows += json.load(fh)
    return rows


def _colour(image, rng, most):
    for kind in (ImageEnhance.Brightness, ImageEnhance.Contrast,
                 ImageEnhance.Color):
        image = kind(image).enhance(1 + rng.uniform(-most, most))
    return image


def _window(rng, spec):
    size = rng.uniform(*spec["zoom"])
    wide = size * rng.uniform(0.85, 1.15)
    tall = size * rng.uniform(0.85, 1.15)
    spare = [1 - wide, 1 - tall]
    left, top = (rng.uniform(min(0, v), max(0, v)) for v in spare)
    return left, top, left + wide, top + tall


def _moved(box, window):
    left, top, right, low = window
    out = [(box[0] - left) / (right - left), (box[1] - top) / (low - top),
           (box[2] - left) / (right - left), (box[3] - top) / (low - top)]
    clipped = [min(1.0, max(0.0, v)) for v in out]
    whole = (out[2] - out[0]) * (out[3] - out[1])
    seen = (clipped[2] - clipped[0]) * (clipped[3] - clipped[1])
    return clipped if seen > 0.4 * whole else None


class Plates(Dataset):
    def __init__(self, spec, rows, train):
        self.spec, self.rows, self.train = spec, rows, train
        self.drinks = tuple(spec["drinks"])

    def __len__(self):
        return len(self.rows)

    def changed(self, image, boxes, rng):
        window = _window(rng, self.spec)
        image = image.crop([round(v * s) for v, s in zip(
            window, image.size * 2)])
        boxes = [(kind, _moved(box, window)) for kind, box in boxes]
        boxes = [(kind, box) for kind, box in boxes if box]
        if rng.random() < 0.5:
            image = image.transpose(Image.FLIP_LEFT_RIGHT)
            boxes = [(kind, [1 - b[2], b[1], 1 - b[0], b[3]])
                     for kind, b in boxes]
        return _colour(image, rng, self.spec["colour"]), boxes

    def __getitem__(self, place):
        row, side = self.rows[place], self.spec["side"]
        with Image.open(os.path.join(self.spec["plates"], "photos",
                                     row["file"])) as fh:
            image = fh.convert("RGB")
        boxes = [(DRINK if name.startswith(self.drinks) else FOOD, box)
                 for name, *box in row["foods"]]
        if self.train:
            image, boxes = self.changed(image, boxes, random.Random(
                torch.randint(1 << 30, (1,)).item()))
        image = image.resize((side, side), Image.BILINEAR)
        box = torch.tensor([b for _, b in boxes]).reshape(-1, 4)
        return pil_to_tensor(image), {
            "class_labels": torch.tensor([k for k, _ in boxes]).long(),
            "boxes": torch.cat([(box[:, :2] + box[:, 2:]) / 2,
                                box[:, 2:] - box[:, :2]], 1)}


def together(batch):
    return torch.stack([image for image, _ in batch]), [
        label for _, label in batch]
