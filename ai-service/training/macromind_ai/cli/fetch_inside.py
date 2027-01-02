import argparse

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.inside.empty import fetch_empty
from macromind_ai.inside.fetch import fetch_segments


def main():
    parser = argparse.ArgumentParser(description="photos with a mask of "
                                     "every ingredient, and photos without "
                                     "food")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    print(fetch_segments(cfg["inside"]["segments"]), flush=True)
    print(fetch_empty(cfg["inside"]["empty"], cfg["pieces"]["lvis"]["foods"]))


if __name__ == "__main__":
    main()
