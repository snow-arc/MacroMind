import os
import tomllib

from macromind_ai.config import CONFIG_DIR

EMPTY = {"unit": None, "protein": None, "starch": None, "drink": False}


def load_dishes(cfg):
    path = os.path.join(CONFIG_DIR, cfg["nutrition"]["dishes"])
    with open(path, "rb") as fh:
        rows = tomllib.load(fh)["dishes"]
    return {name: {**EMPTY, **row} for name, row in rows.items()}
