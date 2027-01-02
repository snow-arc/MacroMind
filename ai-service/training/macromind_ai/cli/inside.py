import argparse

import numpy as np
import torch

from macromind_ai.backbones.packed import load_vision
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.world import load_world
from macromind_ai.infer.crop import load_detector
from macromind_ai.inside.gate import fit_gate
from macromind_ai.inside.negatives import empty_views
from macromind_ai.inside.plates import plate_weight
from macromind_ai.inside.teach import teach_parts
from macromind_ai.inside.usual import usual_shares
from macromind_ai.meal.album import read_album
from macromind_ai.runtime import setup_device


def _gate(cfg, world, bundle, detector):
    rows = np.nonzero(world["split"] != "test")[0]
    rng = np.random.default_rng(cfg["inside"]["gate"]["seed"])
    picked = rng.permutation(rows)[:cfg["inside"]["gate"]["foods"]]
    food = np.concatenate([world["features"][picked],
                           read_album(cfg)["food"]])
    return fit_gate(food, empty_views(cfg, bundle, detector),
                    cfg["inside"]["gate"])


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
