import argparse

from macromind_ai.backbones.packed import load_vision
from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.meal.singles import extract_singles
from macromind_ai.runtime import setup_device


def main():
    parser = argparse.ArgumentParser(description="features of single foods "
                                     "with a known weight on full plates")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    count = extract_singles(cfg, load_vision(cfg, setup_device(cfg)))
    print("%d single foods" % count)


if __name__ == "__main__":
    main()
