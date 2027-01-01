import os
import re
import zipfile

from macromind_ai.weighed.record import EMPTY, row


def _weights(spec, data):
    import xlrd

    grams = {}
    for sheet in xlrd.open_workbook(file_contents=data).sheets():
        for k in range(1, sheet.nrows):
            cells = sheet.row_values(k)
            found = cells[spec["grams_column"]]
            if isinstance(found, float) and found > 0:
                grams[str(cells[spec["name_column"]])] = found
    return grams


def read(cfg, rng):
    spec = cfg["weighed"]["ecust"]
    with zipfile.ZipFile(spec["archive"]) as pack:
        grams = _weights(spec, pack.read(spec["table"]))
        members = sorted(pack.namelist())
    rows = []
    for member in members:
        hit = re.match(spec["pattern"], member)
        path = os.path.join(spec["photos"], os.path.basename(member))
        if hit and hit[1] in grams and int(hit[2]) <= spec["views"] \
                and os.path.isfile(path):
            rows.append(row("ecust", path, "ecust" + hit[1],
                            (grams[hit[1]], *EMPTY)))
    return rows
