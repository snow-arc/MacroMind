import json
import tempfile
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import support

from macromind_ai import delivery

NAMES = ["a.pt", "b.json"]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def shop(folder):
    for name in NAMES:
        (folder / name).write_bytes(name.encode() * 5000)
    delivery.write_list(str(folder), NAMES, "models.json")
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(
        Quiet, directory=str(folder)))
    Thread(target=server.serve_forever, daemon=True).start()
    return server, "http://127.0.0.1:%d" % server.server_address[1]


def test_only_what_changed_is_downloaded():
    with tempfile.TemporaryDirectory() as one, \
            tempfile.TemporaryDirectory() as two:
        source, home = Path(one), Path(two)
        server, url = shop(source)
        spec = {"url": url, "list": "models.json", "folder": str(home)}
        assert delivery.fetch(spec) == 2
        first = (home / "a.pt").stat().st_mtime_ns
        (source / "b.json").write_bytes(b"better")
        delivery.write_list(str(source), NAMES, "models.json")
        delivery.fetch(spec)
        assert (home / "a.pt").stat().st_mtime_ns == first
        assert (home / "b.json").read_bytes() == b"better"
        server.shutdown()


def test_a_damaged_file_never_replaces_a_good_one():
    with tempfile.TemporaryDirectory() as one, \
            tempfile.TemporaryDirectory() as two:
        source, home = Path(one), Path(two)
        server, url = shop(source)
        spec = {"url": url, "list": "models.json", "folder": str(home)}
        delivery.fetch(spec)
        rows = json.loads((source / "models.json").read_text())
        rows[0]["sha256"] = "0" * 64
        (source / "models.json").write_text(json.dumps(rows))
        delivery.update(spec)
        assert (home / "a.pt").read_bytes() == b"a.pt" * 5000
        assert not list(home.glob("*.part"))
        server.shutdown()
        delivery.update(dict(spec, url="http://127.0.0.1:9"))
        delivery.update(dict(spec, url=""))


if __name__ == "__main__":
    support.run(globals())
