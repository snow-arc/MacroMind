import math

from macromind_ai.meal.estimate import MACROS


def is_counted(meal, dish, label):
    return bool(dish and dish["unit"]
                and label in meal["net"].spec.get("counted", ()))


def by_pieces(photo, unit, spec=None):
    seen = max(photo["pieces"], 0.5) * unit
    more = max(photo["grams"] / seen, 1.0)
    grams = seen * more ** (_hidden(photo["pieces"], spec) if spec
                            else photo["family"])
    return dict(photo, grams=grams, counted=True, **{
        key: photo[key] * grams / photo["grams"] for key in MACROS})


def best_count(grams, dish, counts, spec):
    usual = dish["unit"]["grams"] if dish["unit"] else dish["bit"]
    count = min(counts, key=lambda n: abs(math.log(
        n * usual / (spec["lean"] * grams))))
    sizes = [(usual, 0.0)] + [(g, spec["usual"]) for g in dish["others"]]
    return count, min(sizes, key=lambda size: size[1] + abs(math.log(
        count * size[0] / grams)))[0]


def side_share(rank, spec):
    return spec["side"] if rank < 1 else 1.0


def _hidden(pieces, spec):
    return min(max(pieces - spec["few"], 0) / spec["heap"], 1.0) \
        * spec["under"]
