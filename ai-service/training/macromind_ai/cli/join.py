import argparse

import torch

from macromind_ai.config import DEFAULT_CONFIG, load_config


def main():
    parser = argparse.ArgumentParser(description="make one vision model "
                                     "with an eye from every tuned one")
    parser.add_argument("tuned", nargs="+")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    args = parser.parse_args()
    spec = load_config(args.config)["tune"]
    saved = [torch.load(path, map_location="cpu") for path in args.tuned]
    if {one["depth"] for one in saved} != {spec["depth"]}:
        raise SystemExit("the models do not have the same depth")
    torch.save({"base": spec["base"], "depth": spec["depth"], "tails": [
        tail for one in saved for tail in one["tails"]]}, spec["model"])
    print("saved %s with %d eyes" % (spec["model"], sum(
        len(one["tails"]) for one in saved)))


if __name__ == "__main__":
    main()
