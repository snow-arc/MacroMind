import math
import time

import torch
from torch.optim.swa_utils import AveragedModel, get_ema_multi_avg_fn
from torch.utils.data import DataLoader

from macromind_ai.detect.lists import read_plates
from macromind_ai.detect.model import new_detector, save_detector
from macromind_ai.detect.plates import Plates, together


def _groups(model, spec):
    slow = [p for n, p in model.named_parameters()
            if "backbone" in n and p.requires_grad]
    fast = [p for n, p in model.named_parameters()
            if "backbone" not in n and p.requires_grad]
    return [{"params": slow, "lr": spec["backbone_lr"]},
            {"params": fast, "lr": spec["lr"]}]


def _pace(step, total, warm):
    if step < warm:
        return (step + 1) / warm
    share = (step - warm) / max(1, total - warm)
    return 0.05 + 0.95 * (1 + math.cos(math.pi * share)) / 2


def _step(model, tools, batch, device):
    images, labels = batch
    images = images.to(device, non_blocking=True).float() / 255
    labels = [{k: v.to(device) for k, v in row.items()} for row in labels]
    with torch.autocast(device.type, dtype=torch.bfloat16,
                        enabled=device.type == "cuda"):
        loss = model(pixel_values=images, labels=labels).loss
    tools["optimizer"].zero_grad(set_to_none=True)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 0.1)
    tools["optimizer"].step()
    tools["pace"].step()
    return float(loss)


def _run(model, loader, spec, device):
    total = spec["passes"] * len(loader)
    optimizer = torch.optim.AdamW(_groups(model, spec),
                                  weight_decay=spec["decay"])
    tools = {"optimizer": optimizer,
             "pace": torch.optim.lr_scheduler.LambdaLR(
                 optimizer, lambda s: _pace(s, total, spec["warm"]))}
    mean = AveragedModel(model, multi_avg_fn=get_ema_multi_avg_fn(
        spec["average"]), use_buffers=True)
    for turn in range(spec["passes"]):
        clock, losses = time.time(), []
        for batch in loader:
            losses.append(_step(model, tools, batch, device))
            mean.update_parameters(model)
        print("pass %d of %d, loss %.3f, %.0fs" % (
            turn + 1, spec["passes"], sum(losses) / len(losses),
            time.time() - clock), flush=True)
    return mean.module


def train_detector(spec, device):
    rows = read_plates(spec, spec["lists"])
    loader = DataLoader(
        Plates(spec, rows, True), spec["batch"], shuffle=True,
        drop_last=True, num_workers=spec["workers"], collate_fn=together,
        pin_memory=True, persistent_workers=True)
    print(len(rows), "photos,", len(loader), "steps a pass", flush=True)
    model = new_detector(spec["base"]).to(device).train()
    return save_detector(spec["model"], _run(model, loader, spec, device),
                         spec["side"])
