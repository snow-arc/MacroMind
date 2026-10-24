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


def embed_images(bundle, files, cfg, device):
    dataset = ImageFiles(cfg["paths"]["data_root"], files,
                         bundle["transform"])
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
