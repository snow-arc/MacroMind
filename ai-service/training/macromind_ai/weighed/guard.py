import os

FORBIDDEN = "home"


def refuse_kitchen(name):
    if name.strip().lower() == FORBIDDEN:
        raise SystemExit("refused: %r is the final exam" % name)
    return name


def relative(root, path):
    inside = os.path.relpath(os.path.realpath(path), os.path.realpath(root))
    parts = inside.split(os.sep)
    if parts[0] == os.pardir:
        raise SystemExit("refused: %s is outside %s" % (path, root))
    if FORBIDDEN in (part.lower() for part in parts):
        raise SystemExit("refused: %s belongs to the final exam" % path)
    return inside


def refuse_paths(root, spec):
    for value in spec.values():
        if isinstance(value, str) and os.path.isabs(value):
            inside = os.path.relpath(os.path.realpath(value),
                                     os.path.realpath(root))
            if FORBIDDEN in inside.lower().split(os.sep):
                raise SystemExit("refused: %s is the final exam" % value)
