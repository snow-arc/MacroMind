import os

from macromind_ai.weighed.record import EMPTY, row


def _number(value):
    return isinstance(value, (int, float)) and value >= 0


def _grams(spec, cells):
    size = spec["block"]
    totals = cells[1:size]
    blocks = [cells[i:i + size] for i in range(size, len(cells), size)]
    foods = [block[1:] for block in blocks
             if block[0] not in ("", None) or block[1] not in ("", None)]
    numbers = [value for part in [totals, *foods] for value in part]
    if not foods or not all(_number(value) for value in numbers):
        return None
    for place, total in enumerate(totals):
        scale = spec["kilojoules"] if place == spec["energy_place"] else 1
        gap = sum(food[place] for food in foods) - total
        if abs(gap) / scale > max(1, 0.01 * total / scale):
            return None
    return sum(food[0] for food in foods)


def read(cfg, rng):
    import openpyxl

    spec = cfg["weighed"]["omni"]
    book = openpyxl.load_workbook(spec["labels"], read_only=True)
    rows = []
    for cells in book[spec["sheet"]].iter_rows(values_only=True):
        if not isinstance(cells[0], int):
            continue
        path = os.path.join(spec["photos"], "%04d.jpg" % cells[0])
        grams = _grams(spec, cells) if os.path.isfile(path) else None
        if grams is not None:
            rows.append(row("omni", path, str(cells[0]), (grams, *EMPTY)))
    return rows
