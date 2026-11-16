import os
import secrets

from macromind_ai.config import DEFAULT_CONFIG, load_config
from review import Review
from service import Service

STATIC = os.path.join(os.path.dirname(__file__), "static")


def share_token(path):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fd = os.open(path, os.O_WRONLY | os.O_CREAT, 0o600)
        with os.fdopen(fd, "w") as fh:
            fh.write(secrets.token_urlsafe(18))
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip()


service = Service(load_config(os.environ.get("MACROMIND_CONFIG",
                                             DEFAULT_CONFIG)))
review = Review(service, service.cfg["share"])
PREFIX = "/s/" + share_token(service.cfg["share"]["token"])
