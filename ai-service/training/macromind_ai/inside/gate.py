import numpy as np
import torch
from torch import nn


def unit(rows):
    rows = np.asarray(rows, np.float32)
    return rows / np.linalg.norm(rows, axis=1, keepdims=True)


def fit_gate(groups, spec):
    x = torch.tensor(np.concatenate([unit(views) for views, _, _ in groups]))
    count = [len(views) for views, _, _ in groups]
    y = torch.tensor(np.repeat([float(food) for _, food, _ in groups],
                               count), dtype=torch.float32)
    weight = torch.tensor(np.repeat([share / len(views) for views, _, share
                                     in groups], count), dtype=torch.float32)
    weight /= weight.sum()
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


def is_food(food, spec):
    if food["sure"]:
        return True
    top = food["top"][0]
    named = food["known"] and top["score"] >= spec["weak"] * top["usual"]
    return food["chance"] >= spec["food" if named else "unnamed"]


def food_chance(gate, view):
    score = unit(view) @ gate["weight"].cpu().numpy() + float(gate["bias"])
    return 1 / (1 + np.exp(-score))
