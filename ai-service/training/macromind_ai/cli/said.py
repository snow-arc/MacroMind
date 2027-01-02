import argparse
import os
import tomllib

import numpy as np
import open_clip
import torch

from macromind_ai.backbones.registry import SPECS
from macromind_ai.config import CONFIG_DIR, DEFAULT_CONFIG, load_config
from macromind_ai.meal.said import save_said


def read_texts(cfg):
    with open(os.path.join(CONFIG_DIR, cfg["pieces"]["said"]), "rb") as fh:
        foods = tomllib.load(fh)["said"]
    return [(name, place, text) for name, sizes in foods.items()
            for place, texts in enumerate(sizes) for text in texts]


def embed_texts(backbone, texts):
    _, arch, weights = SPECS[backbone]
    model, _, _ = open_clip.create_model_and_transforms(
        arch, pretrained=weights)
    with torch.no_grad():
        said = model.eval().encode_text(
            open_clip.get_tokenizer(arch)(texts), normalize=True)
        return said.numpy(), float(model.logit_scale.exp())


def main():
    parser = argparse.ArgumentParser(description="turn the words for every "
                                     "size of a piece into vectors")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    rows = read_texts(cfg)
    said, scale = embed_texts(cfg["meal"]["backbone"], [r[2] for r in rows])
    groups = {}
    for (name, place, _), vector in zip(rows, said):
        groups.setdefault((name, place), []).append(vector)
    print("saved " + save_said(cfg["pieces"]["sizes"], [
        (name, place, np.mean(vectors, axis=0))
        for (name, place), vectors in groups.items()], scale))


if __name__ == "__main__":
    main()
