import os

import torch
from torch import nn

from macromind_ai.meal.scale import prepare

VIEWS = ("food", "full")
HEADS = ("switch", "family", "pieces")
NEVER = -20.0


def build_net(size, spec):
    return nn.Sequential(
        nn.Linear(size, spec["wide"]), nn.GELU(), nn.Dropout(spec["drop"][0]),
        nn.Linear(spec["wide"], spec["narrow"]), nn.GELU(),
        nn.Dropout(spec["drop"][1]), nn.Linear(spec["narrow"], 1))


class MealModel(nn.Module):
    def __init__(self, dim, spec):
        super().__init__()
        self.spec = spec
        size = 2 * dim + 1
        self.line = nn.Linear(size, 1)
        self.nets = nn.ModuleList(build_net(size, spec["net"])
                                  for _ in range(spec["net"]["count"]))
        self.values = nn.Linear(dim, 3)
        for head in HEADS:
            setattr(self, head, nn.Linear(size, 1))
            nn.init.zeros_(getattr(self, head).weight)
            nn.init.constant_(getattr(self, head).bias, NEVER)
        self.register_buffer("middle", torch.zeros(1))
        for view in VIEWS:
            self.register_buffer(view + "_mean", torch.zeros(dim))
            self.register_buffer(view + "_std", torch.ones(dim))

    def learn_scale(self, view, x):
        _, (mean, std) = prepare(x, self.spec)
        getattr(self, view + "_mean").copy_(mean)
        getattr(self, view + "_std").copy_(std)

    def view(self, name, x):
        stats = (getattr(self, name + "_mean"), getattr(self, name + "_std"))
        return prepare(x, self.spec, stats)[0]

    def inputs(self, food, full, share):
        return torch.cat([self.view("food", food), self.view("full", full),
                          share[:, None].log()], dim=1)

    def forward(self, food, full, share, beside=None):
        x = self.inputs(food, full, share)
        logs = [self.line(x)] + [net(x) + self.middle for net in self.nets]
        plate, tray = torch.stack(logs).mean(dim=0), self.family(x)
        if beside is not None:
            tray = tray + beside[:, None]
        chance = self.switch(x).sigmoid()
        grams = (plate + chance * (tray - plate).clamp_min(0)).exp()
        soft = self.spec["soft"]
        macros = self.values(x[:, :food.shape[1]]).exp() * (
            grams + soft["grams"])
        return torch.cat([grams, (macros - soft["macros"]).clamp_min(0),
                          self.pieces(x).exp(), chance], dim=1)


def save_meal(path, model, backbone, count):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    torch.save({"state_dict": model.state_dict(), "spec": model.spec,
                "dim": model.values.in_features, "backbone": backbone,
                "calibration": count}, path)
    return path


def load_meal(path, device):
    if not os.path.exists(path):
        return None
    saved = torch.load(path, map_location=device)
    model = MealModel(saved["dim"], saved["spec"])
    model.load_state_dict(saved["state_dict"])
    return {"net": model.to(device).eval(), "backbone": saved["backbone"],
            "calibration": saved["calibration"]}
