import itertools
import os

import numpy as np
import torch
from torch.utils.data import DataLoader

from macromind_ai.backbones.tuned import patches_of
from macromind_ai.data.batches import photo_batches
from macromind_ai.inside.head import PartsHead
from macromind_ai.inside.rules import read_rules
from macromind_ai.inside.segments import Segments


def read_logs(head, tower, x):
    with torch.no_grad():
        patches = patches_of(*tower.layers(x))
    return head(patches).log_softmax(-1)


def named_loss(logs, allowed, main, push):
    free = torch.logsumexp(logs + (allowed[:, None] + 1e-6).log(), -1)
    chance, only = logs.exp(), main >= 0
    if not only.any():
        return -free.mean()
    food = (1 - chance[only, :, 0]).sum(1)
    share = chance[only, :, main[only]].sum(1) / food
    return -free.mean() - push * (share + 1e-3).log().mean()


def _pairs(cfg, world, rng):
    spec = cfg["inside"]["teach"]
    rows = np.nonzero(world["split"] != "test")[0]
    paths = np.array([os.path.join(cfg["sources"][world["source"][i]][
        "root"], world["files"][i]) for i in rows])
    named = photo_batches(paths, world["labels"][rows], rng, dict(
        cfg, tune={**cfg["tune"], **spec["named"]}))
    drawn = DataLoader(Segments(
        cfg["inside"]["segments"]["root"], "train", cfg["inside"][
            "segments"]), spec["batch"], shuffle=True, drop_last=True,
        num_workers=cfg["device"]["workers"] // 2)
    endless = itertools.chain.from_iterable(itertools.repeat(drawn))
    return len(named), zip(endless, named)


def _step(tools, pair, rules, spec):
    head, tower, device = tools
    (images, want), (named, label) = pair
    half = next(tower.parameters()).dtype
    x = torch.cat([images.to(device).to(half) / 127.5 - 1,
                   named.to(device).to(half)])
    logs, want = read_logs(head, tower, x), want.to(device)
    told = -(want * logs[:len(images)]).sum() / want.sum().clamp_min(1)
    allowed, main = (rule[label.to(device)] for rule in rules)
    return told + spec["weight"] * named_loss(
        logs[len(images):], allowed, main, spec["push"])


def teach_parts(cfg, tower, world, device):
    spec, rng = cfg["inside"]["teach"], np.random.default_rng(
        cfg["inside"]["teach"]["seed"])
    head = PartsHead(tower.trunk.embed_dim).to(device)
    rules = [torch.tensor(rule, device=device)
             for rule in read_rules(cfg, world["classes"])]
    optimizer = torch.optim.AdamW(head.parameters(), spec["lr"],
                                  weight_decay=spec["decay"])
    steps, _ = _pairs(cfg, world, rng)
    pace = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, spec["lr"], spec["passes"] * steps, pct_start=0.1)
    for _ in range(spec["passes"]):
        for pair in _pairs(cfg, world, rng)[1]:
            loss = _step((head, tower, device), pair, rules, spec)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            pace.step()
    return head.eval()
