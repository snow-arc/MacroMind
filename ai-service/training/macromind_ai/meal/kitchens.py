import numpy as np
import torch

from macromind_ai.meal.fit import fit_meal
from macromind_ai.meal.heads import ALBUM
from macromind_ai.meal.parts import add_parts, tensors
from macromind_ai.meal.rows import take

ENERGY = np.array([4.0, 4.0, 9.0])
FLOOR = np.array([20.0, 40.0, 5.0, 5.0, 5.0])


def answer(model, rows, device):
    with torch.no_grad():
        got = model(*tensors(rows, device)).cpu().numpy()
    got = add_parts(got, rows["owner"], len(rows["grams"]))
    return with_energy(got[:, 0], got[:, 1:4])


def with_energy(grams, macros):
    return np.column_stack([grams, macros @ ENERGY, macros])


def score(said, true):
    miss = np.abs(said - true)
    close = 100 - 100 * np.median(miss / np.maximum(true, FLOOR), axis=0)
    hits = 100 * (miss <= np.maximum(0.25 * true, FLOOR)).mean(axis=0)
    return close, hits


def leave_one_out(rows, spec, device):
    out = {}
    for kitchen in dict.fromkeys(rows["kitchen"]):
        if kitchen == ALBUM:
            continue
        held = rows["kitchen"] == kitchen
        model = fit_meal(take(rows, ~held), spec, device)
        hidden = take(rows, held)
        out[kitchen] = score(answer(model, hidden, device), with_energy(
            hidden["grams"], hidden["macros"]))
    return out
