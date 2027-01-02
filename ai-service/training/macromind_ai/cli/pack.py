import argparse
import os
import shutil

import torch

from macromind_ai.backbones.packed import pack_vision
from macromind_ai.backbones.registry import load_backbone
from macromind_ai.config import DEFAULT_CONFIG, load_config


def main():
    parser = argparse.ArgumentParser(description="collect the model files "
                                     "that serving needs in one folder")
    parser.add_argument("folder")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    args = parser.parse_args()
    cfg = load_config(args.config)
    os.makedirs(args.folder, exist_ok=True)
    bundle = load_backbone(cfg["world"]["backbone"], torch.device("cpu"),
                           cfg["tune"]["model"])
    print("saved " + pack_vision(bundle["forward"], os.path.join(
        args.folder, os.path.basename(cfg["tune"]["packed"]))))
    for path in (cfg["crop"]["model"], cfg["pieces"]["model"],
                 cfg["pieces"]["sizes"],
                 cfg["app"]["model"], cfg["meal"]["model"],
                 cfg["inside"]["model"],
                 cfg["nutrition"]["table"], cfg["assistant"]["intents"]):
        print("copied " + shutil.copy(path, args.folder))


if __name__ == "__main__":
    main()
