import os

import numpy as np
import torch
from PIL import Image
from torch.utils.data import DataLoader, Dataset


class ImageFiles(Dataset):
    def __init__(self, root, files, transform):
        self.root = root
        self.files = files
        self.transform = transform

    def __len__(self):
        return len(self.files)

    def __getitem__(self, idx):
        path = os.path.join(self.root, self.files[idx])
        return self.transform(Image.open(path).convert("RGB"))


class SquarePad:
    def __init__(self, transform):
        self.transform = transform

    def __call__(self, image):
        side = max(image.size)
        canvas = Image.new("RGB", (side, side))
        canvas.paste(image, ((side - image.width) // 2,
                             (side - image.height) // 2))
        return self.transform(canvas)


def _pixel_box(box, size, pad):
    x, y, w, h = box
    half_w, half_h = w * (0.5 + pad), h * (0.5 + pad)
    return (max(0.0, (x - half_w) * size[0]), max(0.0, (y - half_h) * size[1]),
            min(size[0], (x + half_w) * size[0]),
            min(size[1], (y + half_h) * size[1]))


class CropFiles(Dataset):
    def __init__(self, root, items, transform, spec):
        self.root = root
        self.items = items
        self.transform = transform
        self.spec = spec

    def __len__(self):
        return len(self.items)

    def __getitem__(self, idx):
        item = self.items[idx]
        image = Image.open(os.path.join(self.root, item["file"]))
        image.draft("RGB", (self.spec["decode"], self.spec["decode"]))
        image = image.convert("RGB")
        box = _pixel_box(item["box"], image.size, self.spec["pad"])
        return self.transform(image.crop(box))


def embed_crops(bundle, root, items, cfg):
    crops = CropFiles(root, items, SquarePad(bundle["transform"]),
                      cfg["items"])
    return _embed(bundle, crops, cfg)


def embed_images(bundle, root, files, cfg):
    return _embed(bundle, ImageFiles(root, files, bundle["transform"]), cfg)


def _embed(bundle, dataset, cfg):
    device = bundle["device"]
    loader = DataLoader(dataset, batch_size=cfg["features"]["batch_size"],
                        num_workers=cfg["device"]["workers"],
                        pin_memory=True)
    amp = cfg["device"]["amp"]
    out = []
    for batch in loader:
        batch = batch.to(device, non_blocking=True)
        with torch.no_grad(), torch.autocast(device.type, enabled=amp):
            out.append(bundle["forward"](batch).float().cpu().numpy())
    return np.concatenate(out)
