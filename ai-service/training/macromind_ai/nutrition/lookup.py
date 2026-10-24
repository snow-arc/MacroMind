import json
import os


def load_table(cfg):
    path = cfg["nutrition"]["table"]
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def for_dish(table, label):
    entry = table.get(label)
    if entry is None:
        return None
    return {"kind": entry["kind"], "per100": entry["per100"],
            "serving_g": entry["serving_g"]}
