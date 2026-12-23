import numpy as np
import torch
from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision.transforms import InterpolationMode, v2


def varied_view(spec):
    return v2.Compose([
        v2.RandomResizedCrop(spec["size"], scale=spec["scale"],
                             ratio=spec["ratio"],
                             interpolation=InterpolationMode.BICUBIC),
        v2.RandomHorizontalFlip(),
        v2.ColorJitter(*spec["jitter"]),
        v2.ToImage(),
        v2.ToDtype(torch.float32, scale=True),
        v2.Normalize([0.5] * 3, [0.5] * 3)])


class LabelledPhotos(Dataset):
    def __init__(self, paths, labels, spec):
        self.paths = paths
        self.labels = labels
        self.view = varied_view(spec)
        self.decode = (spec["decode"], spec["decode"])

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        image = Image.open(self.paths[idx])
        image.draft("RGB", self.decode)
        return self.view(image.convert("RGB")), int(self.labels[idx])


def balanced_draw(labels, spec, rng):
    picked = []
    for label in np.unique(labels):
        pool = np.nonzero(labels == label)[0]
        want = min(spec["per_class"], spec["repeat"] * len(pool))
        turns = [rng.permutation(pool) for _ in range(1 + want // len(pool))]
        picked.append(np.concatenate(turns)[:want])
    return rng.permutation(np.concatenate(picked))


def photo_batches(paths, labels, rng, cfg):
    spec = cfg["tune"]
    order = balanced_draw(labels, spec, rng)
    return DataLoader(LabelledPhotos(paths[order], labels[order], spec),
                      batch_size=spec["batch_size"], drop_last=True,
                      num_workers=cfg["device"]["workers"], pin_memory=True)
