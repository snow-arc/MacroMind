import argparse

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.detect.train import train_detector
from macromind_ai.runtime import setup_device


def main():
    parser = argparse.ArgumentParser(description="train the food detector")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--pieces", action="store_true",
                        help="train the model that counts pieces")
    args = parser.parse_args()
    cfg = load_config(args.config)
    spec = cfg["detector"]
    if args.pieces:
        spec = dict(spec, model=cfg["pieces"]["model"],
                    **cfg["pieces"]["train"])
    print("saved " + train_detector(spec, setup_device(cfg)))


if __name__ == "__main__":
    main()
