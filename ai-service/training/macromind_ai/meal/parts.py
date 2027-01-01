import numpy as np
import torch


def area_share(box, owner):
    area = np.maximum((box[:, 2] - box[:, 0]) * (box[:, 3] - box[:, 1]),
                      1e-4)
    return area / np.bincount(owner, area)[owner]


def main_parts(box, owner):
    share = area_share(box, owner)
    order = np.lexsort((share, owner))
    return order[np.append(np.diff(owner[order]) > 0, True)]


def tensors(rows, device):
    owner = rows["owner"]
    share = area_share(rows["box"], owner).astype(np.float32)
    return (torch.tensor(rows["food"], device=device),
            torch.tensor(rows["full"], device=device)[
                torch.tensor(owner, device=device)],
            torch.tensor(share, device=device))


def split_total(guess, total, owner):
    guess = np.maximum(guess, 1e-6)
    return guess * total[owner] / np.bincount(owner, guess)[owner]


def add_parts(values, owner, count):
    return np.stack([np.bincount(owner, column, count)
                     for column in values.T], axis=1)
