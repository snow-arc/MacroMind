import torch
from torch import nn

from macromind_ai.train.head import prepare_features


def build_head(dim, hidden, out):
    if not hidden:
        return nn.Linear(dim, out)
    return nn.Sequential(nn.Linear(dim, hidden), nn.GELU(),
                         nn.Linear(hidden, out))


def fit_regressor(features, targets, hidden, cfg):
    spec = cfg["portion"]
    device = torch.device(cfg["device"]["name"])
    torch.manual_seed(spec["seed"])
    x, stats = prepare_features(features, None, device)
    scale = torch.tensor(targets.mean(axis=0), device=device)
    y = torch.tensor(targets, device=device) / scale
    head = build_head(x.shape[1], hidden, targets.shape[1]).to(device)
    opt = torch.optim.AdamW(head.parameters(), lr=spec["lr"],
                            weight_decay=spec["weight_decay"])
    for _ in range(spec["epochs"]):
        order = torch.randperm(len(y), device=device)
        for start in range(0, len(y), spec["batch_size"]):
            idx = order[start:start + spec["batch_size"]]
            opt.zero_grad()
            nn.functional.l1_loss(head(x[idx]), y[idx]).backward()
            opt.step()
    return {"head": head, "stats": stats, "scale": scale}


def predict_regressor(model, features, cfg):
    device = torch.device(cfg["device"]["name"])
    x, _ = prepare_features(features, model["stats"], device)
    with torch.no_grad():
        return (model["head"](x) * model["scale"]).cpu().numpy()
