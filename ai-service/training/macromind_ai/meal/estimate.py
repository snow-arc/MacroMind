import math

import torch

MACROS = ("protein", "carbs", "fat")


def read_photo(meal, views, share):
    food, full = views
    with torch.no_grad():
        got = meal["net"](food, full, torch.tensor(
            [share], device=food.device))[0].tolist()
    return dict(zip(("grams",) + MACROS + ("pieces", "family"), got))


def is_counted(meal, dish, label):
    return bool(dish and dish["unit"]
                and label in meal["net"].spec.get("counted", ()))


def by_pieces(photo, unit):
    seen = max(photo["pieces"], 0.5) * unit
    heap = max(photo["grams"] / seen, 1.0) ** photo["family"]
    return dict(photo, grams=seen * heap, counted=True, **{
        key: photo[key] * seen * heap / photo["grams"] for key in MACROS})


def dish_trust(near, spec):
    share = (near - spec["low"]) / (spec["high"] - spec["low"])
    return min(max(share, 0.0), 1.0) * spec["most"]


def lean_on_table(photo, per100, trust, soft):
    out = dict(photo)
    for key in MACROS:
        usual = per100[key] * photo["grams"] / 100
        out[key] = math.exp(trust * math.log(usual + soft) + (1 - trust)
                            * math.log(photo[key] + soft)) - soft
    return out
