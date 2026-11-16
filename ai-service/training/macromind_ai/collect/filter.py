import numpy as np
import open_clip
import torch

from macromind_ai.backbones.registry import SPECS

PROMPT = "a photo of {}, a type of food."


def _unit(rows):
    return rows / np.linalg.norm(rows, axis=1, keepdims=True)


def text_embeddings(names, backbone, device):
    kind, arch, weights = SPECS[backbone]
    if kind != "clip":
        raise SystemExit("%s has no text encoder for filtering" % backbone)
    model, _, _ = open_clip.create_model_and_transforms(arch,
                                                        pretrained=weights)
    tokens = open_clip.get_tokenizer(arch)(
        [PROMPT.format(name.replace("_", " ")) for name in names])
    with torch.no_grad():
        text = model.to(device).encode_text(tokens.to(device)).float()
    return _unit(text.cpu().numpy())


def zero_shot_keep(feats, labels, text, top):
    ranks = np.argsort(-(_unit(feats) @ text.T), axis=1)[:, :top]
    return np.array([label in row for label, row in zip(labels, ranks)])


def near_duplicates(feats, others, threshold, chunk):
    unit, other = _unit(feats), _unit(others).T
    best = [(unit[start:start + chunk] @ other).max(axis=1)
            for start in range(0, len(unit), chunk)]
    return np.concatenate(best) >= threshold


def duplicates_within(feats, labels, threshold):
    unit = _unit(feats)
    labels = np.asarray(labels)
    drop = np.zeros(len(feats), dtype=bool)
    for label in np.unique(labels):
        rows = np.nonzero(labels == label)[0]
        close = np.triu(unit[rows] @ unit[rows].T, k=1) >= threshold
        drop[rows[close.any(axis=0)]] = True
    return drop
