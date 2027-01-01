import math

import torch

MACROS = ("protein", "carbs", "fat")


def read_photo(meal, views, share):
    food, full = views
    with torch.no_grad():
        got = meal["net"](food, full, torch.tensor(
            [share], device=food.device))[0].tolist()
    return dict(zip(("grams",) + MACROS, got))


def dish_trust(near, spec):
    share = (near - spec["low"]) / (spec["high"] - spec["low"])
    return min(max(share, 0.0), 1.0) * spec["most"]


def lean_on_table(photo, per100, trust, soft):
    out = {"grams": photo["grams"]}
    for key in MACROS:
        usual = per100[key] * photo["grams"] / 100
        out[key] = math.exp(trust * math.log(usual + soft) + (1 - trust)
                            * math.log(photo[key] + soft)) - soft
    return out
