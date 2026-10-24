import argparse

from macromind_ai.collect.gcs import list_objects, mirror
from macromind_ai.config import DEFAULT_CONFIG, load_config


def main():
    parser = argparse.ArgumentParser(description="download nutrition5k")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    cfg = load_config(parser.parse_args().config)
    spec = cfg["sources"]["nutrition5k"]
    names = []
    for prefix in spec["prefixes"]:
        names += list_objects(spec["bucket"], prefix)
    keep = [name for name in names if not name.endswith(tuple(spec["skip"]))]
    print("%d files to mirror" % len(keep), flush=True)
    done = mirror(spec["bucket"], keep, spec["root"],
                  2 * cfg["device"]["workers"])
    print("downloaded %d new files into %s" % (done, spec["root"]))


if __name__ == "__main__":
    main()
