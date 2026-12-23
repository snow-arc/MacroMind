import argparse
import time

import numpy as np
import torch

from macromind_ai.backbones.registry import load_backbone
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.sources import list_source
from macromind_ai.features.extract import SquarePad, embed_images
from macromind_ai.features.store import save_features
from macromind_ai.runtime import setup_device


def extract_source(cfg, bundle, source):
    entries = list_source(cfg, source)
    files = [entry[0] for entry in entries]
    if source in cfg["features"]["square"]:
        bundle = dict(bundle, transform=SquarePad(bundle["transform"]))
    start = time.time()
    feats = embed_images(bundle, cfg["sources"][source]["root"], files, cfg)
    save_features(cfg, bundle["name"], source, {
        "features": feats.astype(np.float16), "files": files,
        "raw": [entry[1] for entry in entries],
        "split": [entry[2] for entry in entries]})
    print("%-11s %-10s %6d images  dim=%d  %.0f img/s"
          % (bundle["name"], source, len(files), feats.shape[1],
             len(files) / (time.time() - start)), flush=True)


def parse_args():
    parser = argparse.ArgumentParser(description="extract image features")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--backbones", nargs="*")
    parser.add_argument("--sources", nargs="*")
    return parser.parse_args()


def main():
    args = parse_args()
    cfg = load_config(args.config)
    device = setup_device(cfg)
    for name in args.backbones or cfg["features"]["backbones"]:
        bundle = load_backbone(name, device, cfg["tune"]["model"])
        for source in args.sources or cfg["features"]["sources"]:
            extract_source(cfg, bundle, source)
        del bundle
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
