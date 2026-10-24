import argparse
import os

from macromind_ai.collect.web import collect_class
from macromind_ai.config import DEFAULT_CONFIG, load_config


def food101_classes(cfg):
    path = os.path.join(cfg["sources"]["food101"]["root"], "meta",
                        "classes.txt")
    with open(path, encoding="utf-8") as fh:
        return fh.read().split()


def main():
    parser = argparse.ArgumentParser(description="collect modern photos")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    spec = cfg["collect"]
    root = cfg["sources"]["food101web"]["root"]
    for cls in food101_classes(cfg):
        name = cls.replace("_", " ")
        queries = [template.format(name=name)
                   for template in spec["templates"]]
        count = collect_class(cls, queries, os.path.join(root, cls), spec)
        print("%-24s %d" % (cls, count), flush=True)


if __name__ == "__main__":
    main()
