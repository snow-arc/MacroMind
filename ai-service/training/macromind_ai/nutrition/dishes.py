import os
import tomllib

from macromind_ai.config import CONFIG_DIR

EMPTY = {"unit": None, "protein": None, "starch": None, "drink": False}


def _read(name):
    with open(os.path.join(CONFIG_DIR, name), "rb") as fh:
        return tomllib.load(fh)


def load_dishes(cfg):
    rows = _read(cfg["nutrition"]["dishes"])["dishes"]
    dry = set(_read(cfg["nutrition"]["dry"])["labels"])
    bits = _read(cfg["nutrition"]["bits"])["bits"]
    sizes = _read(cfg["nutrition"]["parts"])
    return {name: {**EMPTY, "oil": name not in dry, "bit": bits.get(name),
                   "others": sizes["others"].get(name, []),
                   "whole": sizes["whole"].get(name), **row}
            for name, row in rows.items()}
