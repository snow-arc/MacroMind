import math

import torch
from torch import nn

from macromind_ai.backbones.tuned import first_layers, last_layers


class DishScorer(nn.Module):
    def __init__(self, trunk, model, depth):
        super().__init__()
        self.tail = last_layers(trunk, depth).float().requires_grad_(True)
        self.head = model["head"]
        self.mean, self.std = model["stats"]

    def forward(self, tokens):
        with torch.autocast(tokens.device.type, dtype=torch.bfloat16):
            x = self.tail(tokens)
        x = nn.functional.normalize(x.float(), dim=1)
        return self.head((x - self.mean) / self.std)


def make_optimizer(scorer, spec):
    groups = [{"params": list(scorer.head.parameters()),
               "peak": spec["head_lr"], "weight_decay": spec["weight_decay"]}]
    for back, layer in enumerate(reversed(list(scorer.tail))):
        peak = spec["lr"] * spec["decay"] ** max(0, back - 2)
        for param in layer.parameters():
            groups.append({
                "params": [param], "peak": peak,
                "weight_decay": spec["weight_decay"] if param.ndim > 1
                else 0.0})
    return torch.optim.AdamW(groups, fused=True)


def set_rate(opt, share, warmup):
    scale = share / warmup if share < warmup else 0.5 * (
        1 + math.cos(math.pi * (share - warmup) / (1 - warmup)))
    for group in opt.param_groups:
        group["lr"] = group["peak"] * scale


def train_step(scorer, trunk, batch, spec):
    photos, labels = (part.to(scorer.mean.device) for part in batch)
    loss_fn = nn.CrossEntropyLoss(label_smoothing=spec["smoothing"])
    total = 0.0
    for x, y in zip(photos.split(spec["micro"]), labels.split(spec["micro"])):
        with torch.no_grad(), torch.autocast(x.device.type):
            tokens = first_layers(trunk, spec["depth"], x)
        loss = loss_fn(scorer(tokens), y) * len(y) / len(labels)
        loss.backward()
        total += loss.item()
    return total


def tune_epoch(scorer, opt, batches, job):
    total = 0.0
    params = [p for group in opt.param_groups for p in group["params"]]
    for k, batch in enumerate(batches):
        set_rate(opt, (job["epoch"] + (k + 1) / len(batches))
                 / job["spec"]["epochs"], job["spec"]["warmup"])
        total += train_step(scorer, job["trunk"], batch, job["spec"])
        nn.utils.clip_grad_norm_(params, job["spec"]["clip"])
        opt.step()
        opt.zero_grad(set_to_none=True)
    return total / len(batches)
