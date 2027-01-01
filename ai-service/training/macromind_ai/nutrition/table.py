import json
import os
import tomllib

from macromind_ai.config import CONFIG_DIR
from macromind_ai.nutrition.dishes import load_dishes
from macromind_ai.nutrition.usda import load_values

KEYS = ("kcal", "protein", "fat", "carbs")


def load_map(cfg):
    path = os.path.join(CONFIG_DIR, cfg["nutrition"]["map"])
    with open(path, "rb") as fh:
        return tomllib.load(fh)["foods"]


def _mix(parts, values):
    per100 = {key: 0.0 for key in KEYS}
    for fdc, share in parts:
        for key in KEYS:
            per100[key] += share * values[str(fdc)].get(key, 0.0)
    return {key: round(value, 1) for key, value in per100.items()}


def _entry(food, values, portion):
    given = food.get("per100")
    per100 = ({key: round(float(given[key]), 1) for key in KEYS} if given
              else _mix(food["parts"], values))
    entry = {"kind": food["kind"], "per100": per100,
             "serving_g": portion,
             "parts": [[str(fdc), share] for fdc, share in food["parts"]]}
    if "source" in food:
        entry["source"] = food["source"]
    return entry


def build_table(cfg):
    foods = load_map(cfg)
    ids = {fdc for food in foods.values() for fdc, _ in food["parts"]}
    values = load_values(cfg, ids)
    dishes = load_dishes(cfg)
    return {name: _entry(food, values, dishes[name]["portion_g"])
            for name, food in foods.items()}


def save_table(cfg, table):
    path = cfg["nutrition"]["table"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(table, fh, indent=1, ensure_ascii=False)
    return path
