import json
import os

import numpy as np
import torch

from macromind_ai.features.extract import SquarePad
from macromind_ai.infer.crop import cut
from macromind_ai.infer.foods import own_boxes
from macromind_ai.infer.foods import area
from macromind_ai.infer.predictor import open_image
from macromind_ai.runtime import mixed


def _open(root, name):
    with open(os.path.join(root, name), "rb") as fh:
        return open_image(fh.read())


def _seen(cfg, bundle, images):
    x = torch.stack([image if torch.is_tensor(image)
                     else bundle["transform"](image) for image in images])
    with torch.no_grad(), mixed(bundle["device"], cfg):
        late = bundle["forward"].layers(x.to(bundle["device"]))[1]
        seen = bundle["forward"].trunk.attn_pool(late)
    return seen.float().cpu().numpy()


def _held(box, foods):
    both = [[max(box[0], f[0]), max(box[1], f[1]), min(box[2], f[2]),
             min(box[3], f[3])] for f in foods]
    return sum(map(area, both)) / max(area(box), 1e-6)


def empty_views(cfg, tools, root):
    bundle, loose = tools
    square, margin = SquarePad(bundle["transform"]), cfg["crop"]["margin"]
    out = []
    for name in sorted(os.listdir(root)):
        image = _open(root, name)
        out.append(_seen(cfg, bundle, [image] + [
            cut(image, box, margin) for box in own_boxes(loose, image)]
            + [square(image)]))
    return np.concatenate(out)


def meal_views(cfg, tools):
    bundle, loose = tools
    spec, out = cfg["inside"]["empty"]["meals"], []
    with open(os.path.join(spec["root"], "boxes.json"),
              encoding="utf-8") as fh:
        rows = json.load(fh)
    for name, foods in sorted(rows.items()):
        image = _open(spec["root"], name)
        boxes = [box for box in own_boxes(loose, image)
                 if _held(box, foods) >= spec["held"]]
        out.append(_seen(cfg, bundle, [
            cut(image, box, cfg["crop"]["margin"])
            for box in boxes + [max(foods, key=area)]]))
    return np.concatenate(out)
