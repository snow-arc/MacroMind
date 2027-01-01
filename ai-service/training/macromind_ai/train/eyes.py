import math

import numpy as np
import torch
from torch import nn

from macromind_ai.train.classes import usual_scores
from macromind_ai.train.head import fit_eye, head_scores


def join_eyes(eyes):
    count, first = len(eyes), eyes[0]["head"]
    head = nn.Linear(count * first.in_features, first.out_features)
    with torch.no_grad():
        head.weight.copy_(torch.cat([e["head"].weight for e in eyes], 1)
                          / count)
        head.bias.copy_(sum(e["head"].bias for e in eyes) / count)
    root = math.sqrt(count)
    return {"head": head.to(first.weight.device), "stats": tuple(
        torch.cat([e["stats"][k] for e in eyes]) / root for k in range(2)),
        "centres": np.hstack([e["centres"] for e in eyes]) / root}


def fit_head(features, labels, count, cfg):
    size, wide = features.shape[1], cfg["head"]["eye"]
    parts = range(0, size, wide) if size % wide == 0 else [0]
    eyes = [fit_eye(features[:, k:k + wide] if len(parts) > 1 else features,
                    labels, count, cfg) for k in parts]
    model = join_eyes(eyes) if len(eyes) > 1 else eyes[0]
    scores = head_scores(model, features, cfg).numpy()
    return dict(model, usual=usual_scores(scores, labels, count))
