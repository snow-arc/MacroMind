import numpy as np
import torch
from torch import nn


def fit_net(net, x, y, job):
    weight, spec = job
    pick = torch.tensor(weight / weight.sum())
    opt = torch.optim.AdamW(net.parameters(), lr=spec["lr"],
                            weight_decay=spec["decay"])
    fade = torch.optim.lr_scheduler.CosineAnnealingLR(opt, spec["steps"])
    for _ in range(spec["steps"]):
        idx = torch.multinomial(pick, spec["batch"],
                                replacement=True).to(x.device)
        noisy = x[idx] + spec["noise"] * torch.randn_like(x[idx])
        loss = nn.functional.smooth_l1_loss(net(noisy), y[idx],
                                            beta=spec["beta"])
        opt.zero_grad()
        loss.backward()
        opt.step()
        fade.step()


def fit_nets(model, x, y, weight):
    middle = float(np.median(y))
    model.middle.fill_(middle)
    target = torch.tensor(y - middle, dtype=torch.float32,
                          device=x.device)[:, None]
    for seed, net in enumerate(model.nets):
        torch.manual_seed(seed)
        for layer in net:
            if hasattr(layer, "reset_parameters"):
                layer.reset_parameters()
        fit_net(net.train(), x, target, (weight, model.spec["net"]))
