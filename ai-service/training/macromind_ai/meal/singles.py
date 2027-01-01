import json
import os

import numpy as np
import torch
from PIL import Image

from macromind_ai.features.extract import SquarePad
from macromind_ai.features.store import feature_path
from macromind_ai.infer.alone import cut_alone
from macromind_ai.meal.parts import area_share
from macromind_ai.runtime import mixed

HALF = ("food", "full")


def _views(tools, image, boxes, places):
    bundle, cfg = tools
    crops = [cut_alone(image, boxes, k, cfg["crop"]["margin"])
             for k in places] + [SquarePad(bundle["transform"])(image)]
    x = torch.stack([crop if torch.is_tensor(crop)
                     else bundle["transform"](crop) for crop in crops])
    with torch.no_grad(), mixed(bundle["device"], cfg):
        seen = bundle["pair"](x.to(bundle["device"]))[1]
    return seen.float().cpu().numpy()


def _rows(tools, row, folder):
    image = Image.open(os.path.join(folder, row["file"])).convert("RGB")
    boxes, foods = row["boxes"], row["foods"]
    share = area_share(np.array(boxes), np.zeros(len(boxes), int))
    views = _views(tools, image, boxes, [f["place"] for f in foods])
    for view, food in zip(views, foods):
        yield {"food": view, "full": views[-1], "box": boxes[food["place"]],
               "share": share[food["place"]], "grams": food["grams"],
               "label": food["label"]}


def extract_singles(cfg, bundle):
    spec, out = cfg["meal"], []
    with open(cfg["weighed"]["singles"], encoding="utf-8") as fh:
        rows = json.load(fh)
    folder = os.path.join(cfg["detector"]["plates"], "photos")
    for row in rows:
        out += _rows((bundle, cfg), row, folder)
    np.savez(feature_path(cfg, spec["backbone"], spec["items"]), **{
        key: np.array([row[key] for row in out],
                      np.float16 if key in HALF else None) for key in out[0]})
    return len(out)
