import argparse

import numpy as np

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.meal.kitchens import leave_one_out
from macromind_ai.meal.more import with_more
from macromind_ai.meal.rows import weighed_rows
from macromind_ai.meal.train import train_meal
from macromind_ai.runtime import setup_device

LINE = "| %s | %s |"


def report(cfg):
    rows = with_more(cfg, weighed_rows(cfg))
    got = leave_one_out(rows, cfg["meal"], setup_device(cfg))
    print("| hidden kitchen | grams | kcal | protein | carbs | fat |")
    print("|---" * 6 + "|")
    for name, (close, _) in got.items():
        print(LINE % (name, " | ".join(
            "-" if np.isnan(v) else "%.0f%%" % v for v in close)))
    print(LINE % ("mean", " | ".join("%.0f%%" % v for v in np.nanmean(
        [close for close, _ in got.values()], axis=0))))


def main():
    parser = argparse.ArgumentParser(description="train the meal model")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--evaluate", action="store_true")
    args = parser.parse_args()
    cfg = load_config(args.config)
    if args.evaluate:
        report(cfg)
    else:
        print("saved " + train_meal(cfg))


if __name__ == "__main__":
    main()
