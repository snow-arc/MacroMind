import argparse
import os

import numpy as np
import torch

from macromind_ai.backbones.packed import load_vision
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.world import load_world
from macromind_ai.infer.crop import load_detector
from macromind_ai.inside.gate import fit_gate
from macromind_ai.inside.gate_views import empty_views, meal_views
from macromind_ai.inside.greasy import usual_fat
from macromind_ai.inside.plates import plate_weight
from macromind_ai.inside.teach import teach_parts
from macromind_ai.inside.usual import usual_shares
from macromind_ai.meal.album import read_album
from macromind_ai.runtime import setup_device


def _gate(cfg, world, bundle, detector):
    spec = cfg["inside"]["gate"]
    rows = np.nonzero(world["split"] != "test")[0]
    picked = np.random.default_rng(spec["seed"]).permutation(
        rows)[:spec["foods"]]
    food = np.concatenate([world["features"][picked],
                           read_album(cfg)["food"]])
    loose = dict(detector, spec=dict(
        detector["spec"], own_threshold=spec["threshold"]))
    others = [(empty_views(cfg, (bundle, loose), one["root"]), False,
               one["share"]) for one in spec["others"]
              if os.path.isdir(one["root"])]
    return fit_gate([(food, True, 1 - spec["meals"]), (meal_views(
        cfg, (bundle, loose)), True, spec["meals"])] + others, spec)


def build(cfg):
    device = setup_device(cfg)
    bundle = load_vision(cfg, device)
    detector = load_detector(cfg["crop"], device)
    world, tower = load_world(cfg, cfg["tune"]["base"]), bundle["forward"]
    head = teach_parts(cfg, tower, world, device)
    tools = head, tower, device
    return {"head": head.cpu().state_dict(), "dim": tower.trunk.embed_dim,
            "usual": usual_shares(cfg, (head.to(device), tower, device),
                                  world, detector),
            "weight": plate_weight(cfg, tools),
            "fat": usual_fat(cfg, world, device),
            "gate": _gate(cfg, world, bundle, detector)}


def main():
    parser = argparse.ArgumentParser(description="learn to see what a food "
                                     "is made of, and what is not food")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    torch.save(build(cfg), cfg["inside"]["model"])
    print("saved " + cfg["inside"]["model"])


if __name__ == "__main__":
    main()
