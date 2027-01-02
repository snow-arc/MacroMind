import os

import numpy as np
import torch

from macromind_ai.features.extract import SquarePad
from macromind_ai.infer.crop import cut, own_boxes
from macromind_ai.infer.predictor import open_image
from macromind_ai.runtime import mixed


def empty_views(cfg, bundle, detector):
    root, out = cfg["inside"]["empty"]["root"], []
    square = SquarePad(bundle["transform"])
    loose = dict(detector, spec=dict(
        detector["spec"], own_threshold=cfg["inside"]["empty"]["threshold"]))
    for name in sorted(os.listdir(root)):
        with open(os.path.join(root, name), "rb") as fh:
            image = open_image(fh.read())
        crops = [image] + [cut(image, box, cfg["crop"]["margin"])
                           for box in own_boxes(loose, image)]
        x = torch.stack([bundle["transform"](crop) for crop in crops]
                        + [square(image)]).to(bundle["device"])
        with torch.no_grad(), mixed(bundle["device"], cfg):
            late = bundle["forward"].layers(x)[1]
            out.append(bundle["forward"].trunk.attn_pool(
                late).float().cpu().numpy())
    return np.concatenate(out)
