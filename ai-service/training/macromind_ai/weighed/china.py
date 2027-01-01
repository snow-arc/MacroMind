import os

from macromind_ai.weighed.record import row

KEYS = ("grams", "protein", "carbs", "fat")


def _food(cells, columns):
    try:
        return tuple(float(cells[columns[key]] or 0) for key in KEYS)
    except ValueError:
        return None


def _meals(spec):
    import openpyxl

    book = openpyxl.load_workbook(spec["truth"], read_only=True)
    columns, meals, name = spec["columns"], {}, None
    for cells in book.worksheets[0].iter_rows(min_row=2, values_only=True):
        if cells[columns["photo"]] is not None:
            name = str(cells[columns["photo"]]).zfill(spec["digits"])
            who = (cells[columns["meal"]], str(cells[columns["sitting"]]))
            meals[name] = ("china|%s|%s" % who, [])
        if name and cells[columns["food"]] is not None \
                and cells[columns["grams"]]:
            meals[name][1].append(_food(cells, columns))
    return meals


def read(cfg, rng):
    spec = cfg["weighed"]["china"]
    names = sorted(os.listdir(spec["photos"]))
    meals, rows = _meals(spec), []
    for name in names:
        group, foods = meals.get(name[:spec["digits"]], ("", []))
        if name.endswith(spec["suffix"]) and foods and None not in foods:
            values = [round(sum(part), 2) for part in zip(*foods)]
            rows.append(row("china", os.path.join(spec["photos"], name),
                            group, values))
    return rows
