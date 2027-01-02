import argparse
import os
import tomllib

import numpy as np
import open_clip
import torch

from macromind_ai.backbones.registry import SPECS
from macromind_ai.config import CONFIG_DIR, DEFAULT_CONFIG, load_config
from macromind_ai.data.names import load_names
from macromind_ai.infer.predictor import load_head
from macromind_ai.infer.words import CLASS
from macromind_ai.meal.said import HEAP, save_said
from macromind_ai.nutrition.dishes import load_dishes
from macromind_ai.runtime import setup_device

BATCH = 90


def read_told(cfg):
    with open(os.path.join(CONFIG_DIR, cfg["words"]["texts"]), "rb") as fh:
        told = tomllib.load(fh)
    return told, lambda name: told["english"].get(
        name, name.replace("_", " "))


def read_texts(cfg):
    told, english = read_told(cfg)
    rows = [(name, place, text) for name, sizes in told["said"].items()
            for place, texts in enumerate(sizes) for text in texts]
    counted = [name for name, dish in load_dishes(cfg).items()
               if (dish["unit"] or dish["bit"]) and not dish["drink"]]
    return rows + [(HEAP + name, place, form.format(english(name)))
                   for name in counted for place, kind in enumerate(
                       ("one", "many")) for form in told["heap"][kind]] \
        + list(class_texts(cfg, told["classes"], english))


def class_texts(cfg, forms, english):
    arabic = load_names(cfg)
    classes = load_head(cfg["app"]["model"], torch.device("cpu"))["classes"]
    for name in map(str, classes):
        for form in forms["en"]:
            yield CLASS + name, 0, form.format(english(name))
        for form in forms["ar"]:
            yield CLASS + name, 0, form.format(arabic.get(name, name))


def embed_texts(backbone, texts, device):
    _, arch, weights = SPECS[backbone]
    model, _, _ = open_clip.create_model_and_transforms(
        arch, pretrained=weights)
    model.visual = None
    cut = open_clip.get_tokenizer(arch)
    model = (model.half() if device.type == "cuda" else model).to(
        device).eval()
    with torch.no_grad():
        said = torch.cat([model.encode_text(cut(texts[at:at + BATCH]).to(
            device), normalize=True).float().cpu()
            for at in range(0, len(texts), BATCH)])
        return said.numpy(), float(model.logit_scale.exp())


def main():
    parser = argparse.ArgumentParser(description="turn the words for every "
                                     "size of a piece and for every food "
                                     "into vectors")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    rows = read_texts(cfg)
    said, scale = embed_texts(cfg["meal"]["backbone"], [r[2] for r in rows],
                              setup_device(cfg))
    groups = {}
    for (name, place, _), vector in zip(rows, said):
        groups.setdefault((name, place), []).append(vector)
    print("saved " + save_said(cfg["words"]["file"], [
        (name, place, np.mean(vectors, axis=0))
        for (name, place), vectors in groups.items()], scale))


if __name__ == "__main__":
    main()
