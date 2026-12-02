import argparse

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.feedback.calibration import read_weights
from macromind_ai.runtime import setup_device
from macromind_ai.train.weights import save_weights, train_weights


def main():
    parser = argparse.ArgumentParser(description="train the dish weight model")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    setup_device(cfg)
    count = len(read_weights(cfg))
    path = save_weights(cfg["weight"]["model"], train_weights(cfg), count,
                        cfg)
    print("saved %s with %d weighed photos" % (path, count))


if __name__ == "__main__":
    main()
