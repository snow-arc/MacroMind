import os

import numpy as np

from macromind_ai.infer.crop import cut
from macromind_ai.infer.predictor import open_image
from macromind_ai.inside.amount import fit_weight, whole_plates
from macromind_ai.inside.parts import MACROS, read_facts
from macromind_ai.inside.usual import crop_shares
from macromind_ai.meal.album import read_album
from macromind_ai.weighed.manifest import load

LEAST = 20


def _seen(cfg, tools, album):
    size, root = cfg["inside"]["segments"]["size"], cfg["weighed"]["root"]
    out = [None] * len(album["owner"])
    for place, name in enumerate(album["files"]):
        parts = np.nonzero(album["owner"] == place)[0]
        with open(os.path.join(root, str(name)), "rb") as fh:
            image = open_image(fh.read())
        crops = [cut(image, album["box"][part], cfg["crop"]["margin"])
                 for part in parts]
        for part, row in zip(parts, crop_shares(tools, crops, size)):
            out[part] = row
    return np.stack(out)


def plate_weight(cfg, tools):
    album, spec = read_album(cfg), cfg["inside"]
    told = {row["file"]: row for row in load(
        cfg, cfg["weighed"]["manifest"]) if row["protein"] is not None
        and row["grams"] > LEAST}
    keep = np.array([str(name) in told for name in album["files"]])
    places = np.cumsum(keep) - 1
    parts = keep[album["owner"]]
    album = {"files": album["files"][keep], "box": album["box"][parts],
             "owner": places[album["owner"][parts]]}
    per100 = np.array([[100 * told[str(name)][key] / told[str(name)]["grams"]
                        for key in MACROS] for name in album["files"]])
    return fit_weight(whole_plates(album, _seen(cfg, tools, album)), per100,
                      read_facts(spec), spec["hold"])
