import os
import tomllib

import numpy as np

from macromind_ai.config import CONFIG_DIR


def local_odds(classes, spec):
    odds = np.ones(len(classes), dtype=np.float32)
    if not spec["list"]:
        return odds
    with open(os.path.join(CONFIG_DIR, spec["list"]), "rb") as fh:
        groups = tomllib.load(fh)
    for name, labels in groups.items():
        odds[np.isin(classes, labels)] = spec["odds"][name]
    return odds
