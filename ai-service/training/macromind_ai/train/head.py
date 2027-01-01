import math

import numpy as np
import torch
from torch import nn

from macromind_ai.train.classes import class_centres


def _class_weights(labels, count, device):
    freq = np.bincount(labels, minlength=count).astype(np.float32)
    weights = freq.sum() / (np.maximum(freq, 1.0) * count)
    return torch.tensor(weights, device=device)


def prepare_features(features, stats, device):
    x = torch.tensor(features, dtype=torch.float32, device=device)
    x.div_(x.norm(dim=1, keepdim=True).clamp_min(1e-12))
    if stats is None:
        stats = (x.mean(dim=0), x.std(dim=0) + 1e-6)
    return x.sub_(stats[0]).div_(stats[1]), stats


def fit_eye(features, labels, count, cfg):
    spec = cfg["head"]
    device = torch.device(cfg["device"]["name"])
    x, stats = prepare_features(features, None, device)
    y = torch.tensor(labels, dtype=torch.long, device=device)
    head = nn.Linear(x.shape[1], count).to(device)
    opt = torch.optim.AdamW(head.parameters(), lr=spec["lr"],
                            weight_decay=spec["weight_decay"])
    loss_fn = nn.CrossEntropyLoss(
        weight=_class_weights(labels, count, device))
    steps = spec["epochs"] * math.ceil(len(y) / spec["batch_size"])
    fade = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    for _ in range(spec["epochs"]):
        order = torch.randperm(len(y), device=device)
        for start in range(0, len(y), spec["batch_size"]):
            idx = order[start:start + spec["batch_size"]]
            opt.zero_grad()
            loss_fn(head(x[idx]), y[idx]).backward()
            opt.step()
            fade.step()
    return {"head": head, "stats": stats,
            "centres": class_centres(features, labels, count)}


def head_scores(model, features, cfg):
    device = torch.device(cfg["device"]["name"])
    x, _ = prepare_features(features, model["stats"], device)
    with torch.no_grad():
        return model["head"](x).cpu()


def predict_head(model, features, cfg):
    return torch.softmax(head_scores(model, features, cfg), dim=1).numpy()
