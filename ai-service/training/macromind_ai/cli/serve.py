import argparse
import os

import uvicorn

from macromind_ai.config import DEFAULT_CONFIG, load_config

APP_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "app")


def main():
    parser = argparse.ArgumentParser(description="run the web app")
    parser.add_argument("--config", default=DEFAULT_CONFIG)
    args = parser.parse_args()
    cfg = load_config(args.config)
    os.environ["MACROMIND_CONFIG"] = os.path.abspath(args.config)
    uvicorn.run("main:app", app_dir=os.path.abspath(APP_DIR),
                host=cfg["app"]["host"], port=cfg["app"]["port"])


if __name__ == "__main__":
    main()
