import os
import time

import torch

from macromind_ai.config import save_config


def setup_device(cfg):
    dev = cfg["device"]
    if dev["name"] == "auto":
        dev["name"] = "cuda" if torch.cuda.is_available() else "cpu"
    if dev["name"] == "cuda" and not torch.cuda.is_available():
        raise SystemExit("config asks for cuda but no GPU is visible")
    torch.backends.cudnn.benchmark = dev["cudnn_benchmark"]
    torch.backends.cuda.matmul.allow_tf32 = dev["tf32"]
    torch.backends.cudnn.allow_tf32 = dev["tf32"]
    return torch.device(dev["name"])


def new_run_dir(cfg, name):
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = os.path.join(cfg["paths"]["runs"], stamp + "_" + name)
    os.makedirs(path, exist_ok=True)
    save_config(cfg, os.path.join(path, "config.json"))
    return path


def mixed(device, cfg):
    return torch.autocast(device.type, enabled=cfg["device"]["amp"]
                          and device.type == "cuda")
