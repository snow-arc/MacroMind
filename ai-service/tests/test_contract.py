import copy
import json
import os
import sys
from types import SimpleNamespace

import support

from macromind_ai.contract.compare import lost
from macromind_ai.contract.sample import compact, put_block, shorten

APP = support.HERE / "app"


def schema():
    os.environ["MACROMIND_API_ONLY"] = "1"
    sys.modules["state"] = SimpleNamespace(
        service=None, review=None, PREFIX="", STATIC=str(APP / "static"))
    sys.path.insert(0, str(APP))
    import main
    return json.loads(json.dumps(main.app.openapi()))


def test_docs_are_from_this_code():
    saved = json.loads((support.HERE / "docs" / "openapi.json").read_text(
        "utf-8"))
    gone = list(lost(saved, schema()))
    assert not gone, "the contract would break: %s" % gone
    assert saved == schema(), "docs/openapi.json is old, run cli.describe"


def test_what_breaks():
    old = schema()
    for change, count in (
            (lambda d: d["paths"].pop("/foods"), 1),
            (lambda d: shapes(d, "Food").pop("box"), 1),
            (lambda d: shapes(d, "Food").update(box={"type": "string"}), 1),
            (lambda d: shapes(d, "Food").update(extra={"type": "string"}),
             0),
            (lambda d: d["components"]["schemas"]["Again"]["required"].append(
                "food"), 1)):
        new = copy.deepcopy(old)
        change(new)
        assert len(list(lost(old, new))) == count
        assert not list(lost(old, old))


def shapes(doc, name):
    return doc["components"]["schemas"][name]["properties"]


def test_sample():
    reply = {"foods": [{"predictions": [1, 2, 3], "questions": [
        {"choices": [1, 2]}, {"min": 1}]}]}
    assert shorten(reply)["foods"][0]["predictions"] == [1]
    text = put_block("# a\n```json\nold\n```\nend", "# a", compact(reply))
    assert json.loads(text.split("```json\n")[1].split("```")[0]) == reply
    assert text.endswith("```\nend")


if __name__ == "__main__":
    support.run(globals())
