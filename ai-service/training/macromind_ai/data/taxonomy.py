import os
import tomllib

from macromind_ai.config import CONFIG_DIR


def normalize(name):
    return name.strip().lower().replace("-", "_").replace(" ", "_")


def target_class(cfg, source, raw):
    return cfg["merge"].get(source + "/" + raw, normalize(raw))


def _read(name, table):
    with open(os.path.join(CONFIG_DIR, name), "rb") as fh:
        return tomllib.load(fh)[table]


def target_classes(cfg, source, data):
    chosen = cfg["sources"][source].get("labels")
    if chosen is None:
        labels = [target_class(cfg, source, raw) for raw in data["raw"]]
    else:
        known = _read(chosen, "labels")
        labels = [known.get(raw) for raw in data["raw"]]
    fixes = _read(cfg["world"]["relabel"], "photos")
    return [fixes.get(source + "/" + name, label)
            for name, label in zip(data["files"], labels)]


def class_index(names):
    classes = sorted(set(names))
    return classes, {name: i for i, name in enumerate(classes)}
