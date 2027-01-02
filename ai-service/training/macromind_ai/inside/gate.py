import numpy as np
import torch
from torch import nn


def unit(rows):
    rows = np.asarray(rows, np.float32)
    return rows / np.linalg.norm(rows, axis=1, keepdims=True)


def fit_gate(food, other, spec):
    x = torch.tensor(np.concatenate([unit(food), unit(other)]))
    y = torch.tensor(np.r_[np.ones(len(food)), np.zeros(len(other))],
                     dtype=torch.float32)
    weight = torch.where(y > 0, 1 / len(food), 1 / len(other)) / 2
    line = nn.Linear(x.shape[1], 1)
    optimizer = torch.optim.LBFGS(line.parameters(), max_iter=spec["steps"],
                                  line_search_fn="strong_wolfe")

    def closure():
        optimizer.zero_grad()
        loss = (weight * nn.functional.binary_cross_entropy_with_logits(
            line(x)[:, 0], y, reduction="none")).sum() \
            + spec["decay"] * (line.weight ** 2).sum()
        loss.backward()
        return loss

    optimizer.step(closure)
    return {"weight": line.weight.data[0], "bias": line.bias.data[0]}


def food_chance(gate, view):
    score = unit(view) @ gate["weight"].cpu().numpy() + float(gate["bias"])
    return 1 / (1 + np.exp(-score))
