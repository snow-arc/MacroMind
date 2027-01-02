import json
import os
import random

import numpy as np
import torch
from PIL import Image, ImageEnhance
from torch.utils.data import Dataset
from torchvision.transforms.functional import pil_to_tensor

from macromind_ai.inside.rules import CLASSES

SKIP, FINE = 255, 6


def part_table(spec):
    table = np.full(256, SKIP, np.uint8)
    table[0] = 0
    for part, numbers in spec["classes"].items():
        table[numbers] = CLASSES.index(part)
    return table


def patch_shares(mask, grid):
    cells = np.asarray(Image.fromarray(mask).resize(
        (grid * FINE, grid * FINE), Image.NEAREST))
    cells = cells.reshape(grid, FINE, grid, FINE).transpose(0, 2, 1, 3)
    cells = cells.reshape(grid * grid, FINE * FINE)
    return np.stack([(cells == k).mean(1) for k in range(len(CLASSES))],
                    1).astype(np.float32)


def food_window(mask, pads):
    ys, xs = np.nonzero((mask != 0) & (mask != SKIP))
    if not len(ys):
        return [0.0, 0.0, 1.0, 1.0]
    low, high = (np.array([v.min() for v in (xs, ys)]) / len(mask),
                 np.array([v.max() + 1 for v in (xs, ys)]) / len(mask))
    size = high - low
    return [*np.maximum(low - size * pads[:2], 0),
            *np.minimum(high + size * pads[2:], 1)]


class Segments(Dataset):
    def __init__(self, root, split, spec):
        with open(os.path.join(root, "rows.json"), encoding="utf-8") as fh:
            self.rows = [row["file"] for row in json.load(fh)
                         if row["split"] == split and not row["odd"]]
        self.root, self.train = root, split == "train"
        self.table, self.spec = part_table(spec), spec

    def __len__(self):
        return len(self.rows)

    def _open(self, kind, name):
        return Image.open(os.path.join(self.root, kind, name))

    def _vary(self, image, mask, rng):
        if rng.random() < 0.5:
            image, mask = image.transpose(Image.FLIP_LEFT_RIGHT), mask[:, ::-1]
        for kind in (ImageEnhance.Brightness, ImageEnhance.Color,
                     ImageEnhance.Contrast):
            image = kind(image).enhance(rng.uniform(0.75, 1.25))
        return image, mask.copy()

    def __getitem__(self, place):
        name = self.rows[place]
        rng = random.Random(torch.randint(1 << 30, (1,)).item())
        mask = self.table[np.asarray(self._open("masks", name + ".png"))]
        pads = np.array([rng.uniform(-0.25, 0.25) if self.train else 0.1
                         for _ in range(4)])
        box, size = food_window(mask, pads), self.spec["size"]
        image = self._open("photos", name + ".jpg").convert("RGB")
        image = image.crop([round(v * s) for v, s in zip(
            box, image.size * 2)]).resize((size, size), Image.BICUBIC)
        edge = [round(v * len(mask)) for v in box]
        mask = mask[edge[1]:edge[3], edge[0]:edge[2]]
        if self.train:
            image, mask = self._vary(image, mask, rng)
        return pil_to_tensor(image), torch.from_numpy(
            patch_shares(mask, self.spec["grid"]))
