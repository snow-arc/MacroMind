import json
import os
import tomllib

CONFIG_DIR = os.path.join(os.path.dirname(__file__), "..", "configs")
DEFAULT_CONFIG = os.path.join(CONFIG_DIR, "default.toml")
HOME = "MACROMIND_HOME"


def load_config(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    cfg, home = tomllib.loads(text), os.environ.get(HOME)
    if not home:
        return cfg
    return tomllib.loads(text.replace(cfg["paths"]["home"], home))


def save_config(cfg, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2, ensure_ascii=False)
