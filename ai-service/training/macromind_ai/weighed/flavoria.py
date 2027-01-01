import collections
import csv
import datetime
import glob
import os
import zoneinfo

from macromind_ai.weighed.record import EMPTY, row


def _key(spec, cells):
    text = cells[spec["time"]].strip().replace(".", "-")[:19]
    moment = datetime.datetime.strptime(text, "%Y-%m-%d %H:%M:%S")
    zone = zoneinfo.ZoneInfo(spec["zone"])
    tray = cells[spec["tray"]].strip()[len(spec["tray_prefix"]):]
    return (cells[spec["session"]], int(tray),
            int(moment.replace(tzinfo=zone).timestamp()))


def _lines(spec):
    for path in sorted(glob.glob(os.path.join(spec["labels"], "*.csv"))):
        with open(path, encoding="utf-8-sig") as fh:
            yield from csv.DictReader(fh)


def _trays(spec):
    trays = {}
    for cells in _lines(spec):
        try:
            key, grams = _key(spec, cells), float(cells[spec["grams"]])
            name = " ".join(cells[spec["food"]].split())
        except (ValueError, AttributeError, KeyError):
            continue
        foods = trays.setdefault(key, collections.Counter())
        foods[name] += grams
    return trays


def read(cfg, rng):
    spec = cfg["weighed"]["flavoria"]
    if not os.path.isdir(spec["labels"]):
        raise FileNotFoundError(2, "no label folder", spec["labels"])
    rows = []
    for key, foods in sorted(_trays(spec).items()):
        stem = "%s_tray%d_%d" % key
        path = os.path.join(spec["photos"], stem + ".jpg")
        total = sum(foods.values())
        low, high = spec["plate_grams"]
        if min(foods.values()) >= 0 and low <= total <= high \
                and os.path.isfile(path):
            rows.append(row("flavoria", path, stem, (total, *EMPTY)))
    return rows
