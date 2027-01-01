import argparse

from macromind_ai.backbones.registry import load_backbone
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.infer.crop import load_detector
from macromind_ai.meal.album import (add_photos, join, read_album,
                                     save_album)
from macromind_ai.runtime import setup_device
from macromind_ai.weighed.manifest import load


def main():
    parser = argparse.ArgumentParser(description="embed weighed photos")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--most", type=int, default=0,
                        help="stop after this many new photos")
    args = parser.parse_args()
    cfg = load_config(args.config)
    album = read_album(cfg)
    done = set() if album is None else set(album["files"].tolist())
    left = [row["file"] for row in load(cfg, cfg["weighed"]["manifest"])
            if row["file"] not in done]
    device = setup_device(cfg)
    tools = (load_backbone(cfg["meal"]["backbone"], device),
             load_detector(cfg["crop"], device))
    names, step = left[:args.most or None], cfg["meal"]["chunk"]
    for start in range(0, len(names), step):
        album = join(album, add_photos(cfg, tools, names[start:start + step]))
        save_album(cfg, album)
        print("%d of %d" % (len(done) + min(start + step, len(names)),
                            len(done) + len(left)), flush=True)


if __name__ == "__main__":
    main()
