import argparse
import time

import numpy as np
import torch

from macromind_ai.backbones.registry import load_backbone
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.items import ITEM_READERS
from macromind_ai.features.extract import embed_crops
from macromind_ai.features.store import save_features
from macromind_ai.runtime import setup_device


def extract_items(cfg, bundle, source):
    spec = cfg["sources"][source]
    items = ITEM_READERS[spec["layout"]](spec)
    start = time.time()
    feats = embed_crops(bundle, spec["root"], items, cfg)
    save_features(cfg, bundle["name"], source + "_items", {
        "features": feats.astype(np.float16),
        "files": [item["file"] for item in items],
        "raw": [item["food"] for item in items],
        "split": [item["split"] for item in items],
        "grams": np.array([item["grams"] for item in items], np.float32),
        "boxes": np.array([item["box"] for item in items], np.float32),
        "groups": np.array([item["group"] for item in items], np.int32)})
    print("%-11s %-6s %6d items  %.0f items/s"
          % (bundle["name"], source, len(items),
             len(items) / (time.time() - start)), flush=True)


def main():
    parser = argparse.ArgumentParser(description="extract food item crops")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--backbones", nargs="*")
    parser.add_argument("--sources", nargs="*")
    args = parser.parse_args()
    cfg = load_config(args.config)
    device = setup_device(cfg)
    for name in args.backbones or cfg["items"]["backbones"]:
        bundle = load_backbone(name, device, cfg["tune"]["model"])
        for source in args.sources or cfg["items"]["sources"]:
            extract_items(cfg, bundle, source)
        del bundle
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
