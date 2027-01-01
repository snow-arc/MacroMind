import argparse

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.detect.train import train_detector
from macromind_ai.runtime import setup_device


def main():
    parser = argparse.ArgumentParser(description="train the food detector")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    print("saved " + train_detector(cfg["detector"], setup_device(cfg)))


if __name__ == "__main__":
    main()
