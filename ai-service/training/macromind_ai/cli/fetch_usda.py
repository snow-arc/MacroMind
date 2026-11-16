import argparse

from macromind_ai.collect.archive import download, extract
from macromind_ai.config import DEFAULT_CONFIG, load_config


def main():
    parser = argparse.ArgumentParser(description="download usda tables")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    spec = load_config(parser.parse_args().config)["sources"]["usda"]
    for name in spec["files"]:
        path = download(spec["base"] + name, spec["root"], name)
        folder = extract(path, path[:-len(".zip")])
        print("ready: " + folder, flush=True)


if __name__ == "__main__":
    main()
