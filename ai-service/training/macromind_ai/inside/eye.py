import os

import numpy as np
import torch

from macromind_ai.inside.gate import food_chance
from macromind_ai.inside.head import PartsHead, read_parts


def load_inside(path, device):
    if not os.path.exists(path):
        return None
    saved = torch.load(path, map_location=device, weights_only=False)
    head = PartsHead(saved["dim"]).to(device)
    head.load_state_dict(saved["head"])
    return dict(saved, head=head.eval())


def look_inside(inside, foods):
    if inside is None or not foods:
        for food in foods:
            food.update(chance=1.0, seen=None, cells=None)
            food.pop("patches")
        return
    seen, cells = read_parts(inside["head"], torch.stack(
        [food.pop("patches") for food in foods]))
    chance = food_chance(inside["gate"], np.concatenate(
        [food["view"] for food in foods]))
    for food, parts, places, real in zip(foods, seen, cells, chance):
        food.update(seen=parts, cells=places, chance=float(real))
