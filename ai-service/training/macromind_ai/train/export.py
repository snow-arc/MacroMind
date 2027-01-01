import os

import torch


def save_model(path, model, classes, cfg):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    torch.save({"state_dict": model["head"].state_dict(),
                "mean": model["stats"][0].cpu(),
                "std": model["stats"][1].cpu(),
                "classes": list(classes),
                "centres": torch.tensor(model["centres"]),
                "usual": torch.tensor(model["usual"]),
                "backbone": cfg["world"]["backbone"],
                "feedback_count": model.get("feedback_count", 0)}, path)
    return path
