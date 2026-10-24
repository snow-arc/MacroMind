import os

import torch


def save_model(run_dir, model, classes, cfg):
    path = os.path.join(run_dir, "model.pt")
    torch.save({"state_dict": model["head"].state_dict(),
                "mean": model["stats"][0].cpu(),
                "std": model["stats"][1].cpu(),
                "classes": list(classes),
                "backbone": cfg["world"]["backbone"]}, path)
    return path
