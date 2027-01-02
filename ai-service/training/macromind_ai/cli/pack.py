import argparse
import os
import shutil

import torch

from macromind_ai.backbones.packed import pack_vision
from macromind_ai.backbones.registry import load_backbone
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.delivery import write_list
from macromind_ai.infer.predictor import load_head
from macromind_ai.infer.words import without_words
from macromind_ai.meal.said import load_said


def check_words(cfg):
    model = load_head(cfg["app"]["model"], torch.device("cpu"))
    missing = without_words(load_said(cfg["words"]["file"]),
                            model["classes"])
    if missing:
        raise SystemExit("no words for %s: run macromind_ai.cli.said first"
                         % ", ".join(missing[:5]))


def main():
    parser = argparse.ArgumentParser(description="collect the model files "
                                     "that serving needs in one folder")
    parser.add_argument("folder")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    args = parser.parse_args()
    cfg = load_config(args.config)
    check_words(cfg)
    os.makedirs(args.folder, exist_ok=True)
    bundle = load_backbone(cfg["world"]["backbone"], torch.device("cpu"),
                           cfg["tune"]["model"])
    print("saved " + pack_vision(bundle["forward"], os.path.join(
        args.folder, os.path.basename(cfg["tune"]["packed"]))))
    names = [os.path.basename(cfg["tune"]["packed"])]
    for path in (cfg["crop"]["model"], cfg["pieces"]["model"],
                 cfg["words"]["file"],
                 cfg["app"]["model"], cfg["meal"]["model"],
                 cfg["inside"]["model"],
                 cfg["nutrition"]["table"], cfg["assistant"]["intents"]):
        names.append(os.path.basename(path))
        print("copied " + shutil.copyfile(path, os.path.join(
            args.folder, names[-1])))
    rows = write_list(args.folder, names, cfg["delivery"]["list"])
    print("%d files, %d MB" % (len(rows), sum(
        row["bytes"] for row in rows) >> 20))


if __name__ == "__main__":
    main()
