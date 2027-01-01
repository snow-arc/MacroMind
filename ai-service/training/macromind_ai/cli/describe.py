import argparse
import json
import re
import time
from pathlib import Path

import requests

from macromind_ai.contract.compare import lost
from macromind_ai.contract.sample import (compact, foods_page, put_block,
                                          shorten)

DOCS = Path(__file__).resolve().parents[3] / "docs"
TIMES = 3


def ask(url, photo):
    clock = time.time()
    with open(photo, "rb") as fh:
        reply = requests.post(url + "/predict", data={"people": "2"},
                              files={"file": fh}, timeout=120)
    reply.raise_for_status()
    return reply.json(), time.time() - clock


def write_schema(url, breaking):
    path, new = DOCS / "openapi.json", requests.get(
        url + "/openapi.json", timeout=30).json()
    if path.exists():
        gone = list(lost(json.loads(path.read_text("utf-8")), new))
        if gone and not breaking:
            raise SystemExit("the contract would break:\n  "
                             + "\n  ".join(gone))
    path.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n",
                    "utf-8")
    return new["info"]["version"]


def main():
    parser = argparse.ArgumentParser(description="write docs/ from the "
                                     "running service")
    parser.add_argument("photo")
    parser.add_argument("--url", default="http://127.0.0.1:8800")
    parser.add_argument("--breaking", action="store_true",
                        help="allow fields to disappear")
    args = parser.parse_args()
    version = write_schema(args.url, args.breaking)
    foods = requests.get(args.url + "/foods", timeout=30).json()
    (DOCS / "foods.md").write_text(foods_page(foods), "utf-8")
    runs = [ask(args.url, args.photo) for _ in range(TIMES)]
    page = DOCS / "api-contract.md"
    text = put_block(page.read_text("utf-8"), "### Reply 200", compact(
        shorten(runs[-1][0])))
    text = re.sub(r"Version .*\n", "Version %s, %d foods, written from the "
                  "running service on %s.\n" % (version, len(foods),
                                                time.strftime("%Y-%m-%d")),
                  text, count=1)
    text = re.sub(r"`/predict` takes about [\d.]+ s", "`/predict` takes "
                  "about %.0f s" % sorted(took for _, took in runs)[1], text)
    page.write_text(text, "utf-8")
    print("docs written: version %s, %d foods, %.1f s a photo" % (
        version, len(foods), sorted(took for _, took in runs)[1]))


if __name__ == "__main__":
    main()
