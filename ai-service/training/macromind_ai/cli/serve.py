import argparse
import asyncio
import os
import sys

import uvicorn

from macromind_ai.config import DEFAULT_CONFIG, load_config
from macromind_ai.delivery import update

APP_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "app")


def server(module, host, port):
    return uvicorn.Server(uvicorn.Config(module + ":app", host=host,
                                         port=port))


async def serve_all(servers):
    await asyncio.gather(*(item.serve() for item in servers))


def main():
    parser = argparse.ArgumentParser(description="run the web app")
    parser.add_argument("--config", default=os.environ.get(
        "MACROMIND_CONFIG", DEFAULT_CONFIG))
    args = parser.parse_args()
    cfg = load_config(args.config)
    update(dict(cfg["delivery"], url=os.environ.get(
        "MACROMIND_MODELS_URL", cfg["delivery"]["url"])))
    os.environ["MACROMIND_CONFIG"] = os.path.abspath(args.config)
    sys.path.insert(0, os.path.abspath(APP_DIR))
    host = os.environ.get("MACROMIND_HOST", cfg["app"]["host"])
    servers = [server("main", host, cfg["app"]["port"])]
    if not os.environ.get("MACROMIND_API_ONLY"):
        servers.append(server("share", host, cfg["share"]["port"]))
    asyncio.run(serve_all(servers))


if __name__ == "__main__":
    main()
