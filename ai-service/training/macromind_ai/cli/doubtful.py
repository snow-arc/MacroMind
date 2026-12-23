import argparse

import numpy as np

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.data.doubt import find_doubtful, write_doubtful
from macromind_ai.data.world import load_everything
from macromind_ai.runtime import setup_device


def main():
    parser = argparse.ArgumentParser(
        description="list training photos whose label looks wrong")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    setup_device(cfg)
    world = load_everything(cfg, cfg["doubt"]["backbone"])
    rows = find_doubtful(cfg, world)
    write_doubtful(cfg, [world["source"][i] + "/" + world["files"][i]
                         for i in rows])
    train = world["split"] == "train"
    for source in cfg["doubt"]["sources"]:
        mine = world["source"] == source
        print("%-11s %5d of %6d training photos look mislabeled" % (
            source, np.count_nonzero(mine[rows]),
            np.count_nonzero(mine & train)))


if __name__ == "__main__":
    main()
