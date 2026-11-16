import argparse

from macromind_ai.collect.archive import download, extract
from macromind_ai.config import DEFAULT_CONFIG, load_config


def main():
    parser = argparse.ArgumentParser(description="download a dataset archive")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    parser.add_argument("--source", required=True)
    args = parser.parse_args()
    spec = load_config(args.config)["sources"][args.source]
    path = download(spec["url"], spec["archives"], spec["archive"])
    print("ready: " + extract(path, spec["root"]), flush=True)


if __name__ == "__main__":
    main()
