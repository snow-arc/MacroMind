import torch

MACROS = ("protein", "carbs", "fat")


def read_photo(meal, views, share, beside=0.0):
    food, full = views
    with torch.no_grad():
        got = meal["net"](food, full, *(torch.tensor(
            [v], device=food.device) for v in (share, beside)))[0].tolist()
    return dict(zip(("grams",) + MACROS + ("pieces", "family"), got))
