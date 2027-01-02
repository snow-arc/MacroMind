import hashlib
import json
import os
import shutil
import urllib.request

BLOCK = 1 << 20


def digest(path):
    total = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(BLOCK), b""):
            total.update(block)
    return total.hexdigest()


def write_list(folder, names, listed):
    rows = [{"name": name, "bytes": os.path.getsize(os.path.join(
        folder, name)), "sha256": digest(os.path.join(folder, name))}
        for name in names]
    with open(os.path.join(folder, listed), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1)
    return rows


def _take(url, path, row):
    part = path + ".part"
    with urllib.request.urlopen(url, timeout=60) as got, open(
            part, "wb") as fh:
        shutil.copyfileobj(got, fh, BLOCK)
    if digest(part) != row["sha256"]:
        os.remove(part)
        raise OSError("%s arrived damaged" % row["name"])
    os.replace(part, path)


def fetch(spec):
    os.makedirs(spec["folder"], exist_ok=True)
    base = spec["url"].rstrip("/") + "/"
    with urllib.request.urlopen(base + spec["list"], timeout=30) as got:
        rows = json.load(got)
    for row in rows:
        path = os.path.join(spec["folder"], os.path.basename(row["name"]))
        if os.path.exists(path) and os.path.getsize(path) == row["bytes"] \
                and digest(path) == row["sha256"]:
            continue
        print("downloading %s, %d MB" % (row["name"], row["bytes"] >> 20),
              flush=True)
        _take(base + row["name"], path, row)
    return len(rows)


def update(spec):
    if not spec["url"]:
        return
    try:
        print("%d model files are up to date" % fetch(spec), flush=True)
    except (OSError, ValueError) as err:
        print("no update of the models: %s" % err, flush=True)
