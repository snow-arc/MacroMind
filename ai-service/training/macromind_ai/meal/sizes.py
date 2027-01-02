import math


def _options(grams, dish, count, told):
    usual = dish["unit"]["grams"] if dish["unit"] else dish["bit"]
    sizes = [(count, usual)] + [(count, g) for g in dish["others"]]
    if dish["whole"] and told is not None:
        sizes.append((1, max(grams, dish["whole"])))
    return sizes


def best_count(seen, dish, counts, spec):
    grams, told = seen
    usual = dish["unit"]["grams"] if dish["unit"] else dish["bit"]
    count = min(counts, key=lambda n: abs(math.log(
        n * usual / (spec["lean"] * grams))))
    sizes = _options(grams, dish, count, told)
    told = [0.0] * len(sizes) if told is None else told
    cost = [spec["usual"] * (place > 0) - float(told[place])
            + abs(math.log(pieces * size / grams))
            for place, (pieces, size) in enumerate(sizes)]
    return sizes[cost.index(min(cost))]
