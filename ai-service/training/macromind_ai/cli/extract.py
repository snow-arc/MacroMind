import argparse
import time

import torch

from macromind_ai.backbones.registry import load_backbone
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.catalog import list_images
from macromind_ai.features.extract import embed_images
from macromind_ai.features.store import save_features
from macromind_ai.runtime import setup_device


def extract_one(cfg, name, device):
    files, labels = list_images(cfg)
    start = time.time()
    bundle = load_backbone(name, device)
    loaded = time.time()
    feats = embed_images(bundle, files, cfg, device)
    save_features(cfg, name, {"features": feats, "labels": labels,
                              "files": files})
    rate = len(files) / (time.time() - loaded)
    print("%-11s %d images  dim=%d  load %.0fs  %.0f img/s"
          % (name, len(files), feats.shape[1], loaded - start, rate))


def main():
    parser = argparse.ArgumentParser(description="extract image features")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--backbones", nargs="*")
    args = parser.parse_args()
    cfg = load_config(args.config)
    device = setup_device(cfg)
    for name in args.backbones or cfg["features"]["backbones"]:
        extract_one(cfg, name, device)
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
