import argparse

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.inside.empty import fetch_empty, fetch_meals
from macromind_ai.inside.fetch import fetch_segments
from macromind_ai.inside.things import read_things


def main():
    parser = argparse.ArgumentParser(description="photos with a mask of "
                                     "every ingredient, and photos without "
                                     "food")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    print(fetch_segments(cfg["inside"]["segments"]), flush=True)
    spec, pieces = cfg["inside"]["empty"], cfg["pieces"]["lvis"]["foods"]
    rows = read_things(spec["list"])
    print(fetch_empty(rows, spec, pieces), flush=True)
    print(fetch_meals(rows, spec, pieces))


if __name__ == "__main__":
    main()
