import numpy as np
import torch

from macromind_ai.inside.parts import PARTS
from macromind_ai.meal.model import load_meal

OIL, PURE = PARTS.index("oil"), 97


def usual_fat(cfg, world, device):
    net = load_meal(cfg["meal"]["model"], device)["net"]
    rows = np.nonzero(world["split"] != "test")[0]
    with torch.no_grad():
        fat = net.values(net.view("food", torch.tensor(
            world["features"][rows], device=device)))[:, 2].cpu().numpy()
    return {name: float(100 * np.exp(fat[world["labels"][rows] == k].mean()))
            for k, name in enumerate(world["classes"])}


def wanted_fat(fat, guess, usual, spec):
    if usual is None:
        share = spec["fat_share"]
        return np.exp(share * np.log(guess + 1)
                      + (1 - share) * np.log(fat + 1)) - 1
    ratio = np.clip((guess + 1) / (usual + 1), *spec["greasy"])
    return fat * ratio ** spec["fat_power"]


def move_oil(mix, values, target):
    more = max(target - values[2], -PURE * mix[OIL]) / 100
    mix, values = mix.copy(), values.copy()
    mix[OIL] += more
    values[2] += 100 * more
    return mix / (1 + more), values / (1 + more)
