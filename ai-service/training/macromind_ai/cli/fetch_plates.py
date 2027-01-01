import argparse

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.detect.fetch import fetch_plates
from macromind_ai.detect.own import label_own
from macromind_ai.runtime import setup_device


def main():
    parser = argparse.ArgumentParser(description="photos with a box around "
                                     "every food, to train the detector")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--own", action="store_true",
                        help="only draw boxes on our own photos")
    args = parser.parse_args()
    cfg = load_config(args.config)
    if not args.own:
        for line in fetch_plates(cfg["detector"]):
            print(line, flush=True)
    print(label_own(cfg, setup_device(cfg)))


if __name__ == "__main__":
    main()
