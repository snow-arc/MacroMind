import os
from functools import partial

import timm
import torch
from torch import nn
from torchvision import transforms

from macromind_ai.backbones.tuned import TunedTower, read_patches

ARCH = "vit_so400m_patch14_siglip_224"
SIZE, MIDDLE = 224, [0.5, 0.5, 0.5]


class Vision(nn.Module):
    def __init__(self, weights, half):
        super().__init__()
        with torch.device("meta"):
            self.trunk = timm.create_model(ARCH, num_classes=0,
                                           global_pool="map")
        self.trunk.load_state_dict({
            name: value if half else value.float()
            for name, value in weights.items()}, assign=True)


def pack_vision(tower, path):
    half = [{name: value.half() for name, value in part.state_dict().items()}
            for part in (tower.trunk, *tower.tails)]
    torch.save({"depth": tower.depth, "trunk": half[0], "tails": half[1:]},
               path)
    return path


def load_packed(path, device):
    saved = torch.load(path, map_location="cpu", mmap=True)
    tower = TunedTower(Vision(saved["trunk"], device.type == "cuda"), saved)
    tower.to(device).eval()
    return {"name": "siglip2_food", "device": device, "forward": tower,
            "pair": tower.pair, "deep": partial(read_patches, tower),
            "transform": transforms.Compose([
                transforms.Resize((SIZE, SIZE),
                                  transforms.InterpolationMode.BICUBIC),
                transforms.ToTensor(),
                transforms.Normalize(MIDDLE, MIDDLE)])}


def load_vision(cfg, device):
    spec = cfg["tune"]
    if not os.path.exists(spec["model"]):
        return load_packed(spec["packed"], device)
    from macromind_ai.backbones.registry import load_backbone
    return load_backbone(cfg["world"]["backbone"], device, spec["model"])
