import os

MENA_SPLITS = (("train", "training_exif"), ("test", "testing_exif"))


def _jordanian(spec):
    entries = []
    for cls in spec["classes"]:
        for name in sorted(os.listdir(os.path.join(spec["root"], cls))):
            if name.endswith(".jpg"):
                entries.append((cls + "/" + name, cls, "cv"))
    return entries


def _food101(spec):
    entries = []
    for split in ("train", "test"):
        path = os.path.join(spec["root"], "meta", split + ".txt")
        with open(path, encoding="utf-8") as fh:
            for line in fh.read().split():
                entries.append(("images/" + line + ".jpg",
                                line.split("/")[0], split))
    return entries


def _mena150(spec):
    entries = []
    for split, folder in MENA_SPLITS:
        base = os.path.join(spec["root"], folder)
        for cls in sorted(os.listdir(base)):
            for name in sorted(os.listdir(os.path.join(base, cls))):
                if name.lower().endswith((".jpg", ".png")):
                    entries.append((folder + "/" + cls + "/" + name, cls,
                                    split))
    return entries


def _feedback(spec):
    entries = []
    root = spec["root"]
    labels = sorted(os.listdir(root)) if os.path.isdir(root) else []
    for cls in labels:
        if os.path.isdir(os.path.join(root, cls)):
            for name in sorted(os.listdir(os.path.join(root, cls))):
                entries.append((cls + "/" + name, cls, "feedback"))
    return entries


READERS = {"jordanian": _jordanian, "food101": _food101,
           "mena150": _mena150, "feedback": _feedback}


def list_source(cfg, name):
    if name not in READERS:
        raise SystemExit("unknown source %r" % name)
    return READERS[name](cfg["sources"][name])
