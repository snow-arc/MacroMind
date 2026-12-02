import os

import numpy as np
import torch

from macromind_ai.data.portions import load_targets
from macromind_ai.features.store import has_features, load_features
from macromind_ai.train.regress import build_head, fit_regressor


def weight_rows(cfg):
    spec = cfg["weight"]
    xs, ys = [], []
    for source in spec["sources"]:
        data = load_features(cfg, spec["backbone"], source)
        targets = load_targets(cfg["sources"][source])
        xs.append(data["features"].astype(np.float32))
        ys.append(np.array([targets[str(d)][0] for d in data["raw"]],
                           dtype=np.float32))
    if has_features(cfg, spec["backbone"], spec["calibration"]):
        data = load_features(cfg, spec["backbone"], spec["calibration"])
        copies = int(np.clip(round(spec["calibration_rows"]
                                   / len(data["grams"])),
                             spec["min_copies"], spec["max_copies"]))
        xs += [data["features"].astype(np.float32)] * copies
        ys += [data["grams"].astype(np.float32)] * copies
    return np.concatenate(xs), np.concatenate(ys)


def train_weights(cfg):
    x, y = weight_rows(cfg)
    return fit_regressor(x, y[:, None], cfg["weight"]["hidden"], cfg)


def save_weights(path, model, count, cfg):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    torch.save({"state_dict": model["head"].state_dict(),
                "mean": model["stats"][0].cpu(),
                "std": model["stats"][1].cpu(),
                "scale": model["scale"].cpu(),
                "hidden": cfg["weight"]["hidden"],
                "backbone": cfg["weight"]["backbone"],
                "calibration": count}, path)
    return path


def load_weights(path, device):
    if not os.path.exists(path):
        return None
    saved = torch.load(path, map_location=device)
    head = build_head(saved["mean"].shape[0], saved["hidden"], 1)
    head.load_state_dict(saved["state_dict"])
    return {"head": head.to(device).eval(),
            "stats": (saved["mean"].to(device), saved["std"].to(device)),
            "scale": saved["scale"].to(device),
            "calibration": saved["calibration"]}
