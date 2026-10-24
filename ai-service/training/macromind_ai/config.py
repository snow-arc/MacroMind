import json
import os
import tomllib

CONFIG_DIR = os.path.join(os.path.dirname(__file__), "..", "configs")
DEFAULT_CONFIG = os.path.join(CONFIG_DIR, "default.toml")


def load_config(path):
    with open(path, "rb") as fh:
        return tomllib.load(fh)


def save_config(cfg, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2, ensure_ascii=False)
