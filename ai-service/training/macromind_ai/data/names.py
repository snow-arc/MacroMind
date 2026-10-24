import os
import re
import tomllib

from macromind_ai.config import CONFIG_DIR
from macromind_ai.data.taxonomy import normalize

FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ة": "ه", "ى": "ي"})
MARKS = re.compile("[ً-ْـ]")


def load_names(cfg):
    path = os.path.join(CONFIG_DIR, cfg["app"]["names"])
    with open(path, "rb") as fh:
        return tomllib.load(fh)["names"]


def display(names, label):
    return names.get(label, label.replace("_", " "))


def _fold(text):
    words = MARKS.sub("", text.strip()).translate(FOLD).split()
    return " ".join(w[2:] if w.startswith("ال") and len(w) > 3 else w
                    for w in words)


def resolve_label(names, text):
    wanted = _fold(text)
    for key, name in names.items():
        if wanted == _fold(name) or normalize(text) == key:
            return key
    return normalize(text)
