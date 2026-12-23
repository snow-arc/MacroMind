import argparse
import os
import time

import numpy as np
import torch

from macromind_ai.backbones.registry import load_backbone
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.batches import photo_batches
from macromind_ai.data.world import load_world
from macromind_ai.runtime import setup_device
from macromind_ai.train.head import fit_head
from macromind_ai.train.tune import DishScorer, make_optimizer, tune_epoch


def training_photos(cfg):
    world = load_world(cfg, cfg["tune"]["base"])
    rows = np.nonzero(world["split"] != "test")[0]
    head = fit_head(world["features"][rows], world["labels"][rows],
                    len(world["classes"]), cfg)
    paths = [os.path.join(cfg["sources"][world["source"][i]]["root"],
                          world["files"][i]) for i in rows]
    return np.array(paths), world["labels"][rows], head


def save_tail(spec, tail, start):
    state = {name: torch.lerp(start[name], value.cpu(), spec["blend"]).half()
             for name, value in tail.state_dict().items()}
    torch.save({"base": spec["base"], "depth": spec["depth"],
                "state_dict": state}, spec["model"])


def main():
    parser = argparse.ArgumentParser(
        description="train the last layers of the vision model")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    spec = cfg["tune"]
    device = setup_device(cfg)
    paths, labels, head = training_photos(cfg)
    trunk = load_backbone(spec["base"], device)["forward"].trunk
    scorer = DishScorer(trunk.requires_grad_(False), head, spec["depth"])
    start = {k: v.cpu().clone() for k, v in scorer.tail.state_dict().items()}
    opt, rng = make_optimizer(scorer, spec), np.random.default_rng(
        spec["seed"])
    for epoch in range(spec["epochs"]):
        clock = time.time()
        loss = tune_epoch(scorer, opt, photo_batches(paths, labels, rng, cfg),
                          {"trunk": trunk, "spec": spec, "epoch": epoch})
        print("pass %d of %d  loss %.3f  %d s" % (
            epoch + 1, spec["epochs"], loss, time.time() - clock), flush=True)
    save_tail(spec, scorer.tail, start)
    print("saved " + spec["model"])


if __name__ == "__main__":
    main()
