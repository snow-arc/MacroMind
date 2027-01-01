import argparse

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.detect.lvis import fetch_lvis
from macromind_ai.detect.taught import label_taught
from macromind_ai.runtime import setup_device


def main():
    parser = argparse.ArgumentParser(description="photos with a box around "
                                     "every piece, to train the counter")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    print(fetch_lvis(cfg["detector"], cfg["pieces"]["lvis"]), flush=True)
    print(label_taught(cfg, setup_device(cfg)))


if __name__ == "__main__":
    main()
