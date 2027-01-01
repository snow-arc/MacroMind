import argparse

import numpy as np

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.weighed.manifest import build, save


def line(name, rows, why):
    if not rows:
        return "%-10s skipped: %s" % (name, why)
    grams = np.percentile([row["grams"] for row in rows], [10, 50, 90])
    return "%-10s photos %5d  groups %5d  grams %4.0f %4.0f %4.0f  " \
        "macros %5d" % (name, len(rows), len({r["group"] for r in rows}),
                        *grams, sum(r["protein"] is not None for r in rows))


def main():
    parser = argparse.ArgumentParser(description="build weighed manifest")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--output")
    args = parser.parse_args()
    cfg = load_config(args.config)
    rows = []
    for name, found, why in build(cfg):
        print(line(name, found, why), flush=True)
        rows += found
    path = args.output or cfg["weighed"]["manifest"]
    save(cfg, rows, path)
    print("saved %d photos to %s" % (len(rows), path))


if __name__ == "__main__":
    main()
