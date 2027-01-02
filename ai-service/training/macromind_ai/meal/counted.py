from macromind_ai.meal.estimate import MACROS


def is_counted(meal, dish, label):
    return bool(dish and dish["unit"]
                and label in meal["net"].spec.get("counted", ()))


def by_pieces(photo, unit, spec=None):
    seen = max(photo["pieces"], 0.5) * unit
    more = max(photo["grams"] / seen, 1.0)
    grams = seen * more ** (max(_hidden(photo["pieces"], spec), photo.get(
        "heap", 0)) if spec else photo["family"])
    return dict(photo, grams=grams, counted=True, **{
        key: photo[key] * grams / photo["grams"] for key in MACROS})


def at_least(photo, grams):
    times = max(grams / photo["grams"], 1.0)
    return dict(photo, **{key: photo[key] * times
                          for key in ("grams",) + MACROS})


def side_share(rank, spec):
    return spec["side"] if rank < 1 else 1.0


def _hidden(pieces, spec):
    return min(max(pieces - spec["few"], 0) / spec["heap"], 1.0) \
        * spec["under"]
