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
    others = _read(cfg["nutrition"]["parts"])["others"]
    return {name: {**EMPTY, "oil": name not in dry, "bit": bits.get(name),
                   "others": others.get(name, []), **row}
            for name, row in rows.items()}
