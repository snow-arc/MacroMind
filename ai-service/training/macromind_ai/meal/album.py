import os

import numpy as np
from PIL import Image, ImageOps
from torch.utils.data import DataLoader, Dataset

from macromind_ai.features.store import (feature_path, has_features,
                                         load_features)
from macromind_ai.infer.predictor import embed_foods


class Photos(Dataset):
    def __init__(self, root, names, side):
        self.root = root
        self.names = names
        self.side = side

    def __len__(self):
        return len(self.names)

    def __getitem__(self, place):
        image = Image.open(os.path.join(self.root, self.names[place]))
        image.draft("RGB", (self.side, self.side))
        return ImageOps.exif_transpose(image).convert("RGB")


def read_album(cfg):
    spec = cfg["meal"]
    if not has_features(cfg, spec["backbone"], spec["features"]):
        return None
    return load_features(cfg, spec["backbone"], spec["features"])


def add_photos(cfg, tools, names):
    files, full, owner, food, box = [], [], [], [], []
    bundle, detector = tools
    photos = Photos(cfg["weighed"]["root"], names, cfg["meal"]["decode"])
    loader = DataLoader(photos, batch_size=None,
                        num_workers=cfg["device"]["workers"])
    for name, image in zip(names, loader):
        seen = embed_foods(bundle, image, cfg, detector)
        for part in seen["foods"]:
            owner.append(len(files))
            food.append(part["view"][0])
            box.append(part["box"])
        files.append(name)
        full.append(seen["full"][0])
    return {"files": np.array(files), "owner": np.array(owner, np.int32),
            "full": np.array(full, np.float16),
            "food": np.array(food, np.float16),
            "box": np.array(box, np.float32)}


def join(old, new):
    if old is None:
        return new
    new = dict(new, owner=new["owner"] + len(old["files"]))
    return {key: np.concatenate([old[key], new[key]]) for key in new}


def save_album(cfg, album):
    spec = cfg["meal"]
    path = feature_path(cfg, spec["backbone"], spec["features"])
    np.savez(path + ".part.npz", **album)
    os.replace(path + ".part.npz", path)
