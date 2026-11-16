import argparse
import os
import re
import shutil
import zipfile

from macromind_ai.collect.archive import download
from macromind_ai.config import DEFAULT_CONFIG, load_config

KEY = re.compile(r"[a-z_]+/[\w-]+\.jpg")


def read_verified(archive, suffix):
    members = [name for name in archive.namelist() if name.endswith(suffix)]
    if not members:
        raise SystemExit("%s is missing from the archive" % suffix)
    with archive.open(members[0]) as fh:
        lines = fh.read().decode("utf-8").splitlines()[1:]
    rows = [line.split("\t") for line in lines if line.strip()]
    return members[0][:-len(suffix)], rows


def copy_images(archive, prefix, keys, root):
    copied = 0
    for key in keys:
        target = os.path.join(root, key)
        if not KEY.fullmatch(key) or os.path.exists(target):
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with archive.open(prefix + "images/" + key) as src:
            with open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)
        copied += 1
    return copied


def main():
    parser = argparse.ArgumentParser(description="get verified food-101n")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    spec = load_config(parser.parse_args().config)["sources"]["food101n"]
    path = download(spec["url"], spec["archives"], spec["archive"])
    with zipfile.ZipFile(path) as archive:
        for suffix in spec["verified"]:
            prefix, rows = read_verified(archive, suffix)
            keys = [row[0] for row in rows if row[-1].strip() == "1"]
            copied = copy_images(archive, prefix, keys, spec["root"])
            print("%-24s rows %6d  correct %6d  copied %6d"
                  % (suffix, len(rows), len(keys), copied), flush=True)


if __name__ == "__main__":
    main()
