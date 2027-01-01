import math

import torch

MACROS = ("protein", "carbs", "fat")


def read_photo(meal, views, share, beside=0.0):
    food, full = views
    with torch.no_grad():
        got = meal["net"](food, full, *(torch.tensor(
            [v], device=food.device) for v in (share, beside)))[0].tolist()
    return dict(zip(("grams",) + MACROS + ("pieces", "family"), got))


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
