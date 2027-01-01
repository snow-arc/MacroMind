import sys
import tempfile

import support
from macromind_ai.assistant.talk import Assistant
from macromind_ai.cli.assistant import train
from macromind_ai.config import load_config
from macromind_ai.data.names import load_names
from macromind_ai.nutrition.dishes import load_dishes

VALUE = {"kcal": 201, "protein": 9.0, "fat": 9.0, "carbs": 21.0}


class Names:
    def __init__(self, cfg):
        self.names, self.dishes = load_names(cfg), load_dishes(cfg)
        self.table = {label: {"per100": VALUE} for label in self.dishes}


def helper():
    cfg = load_config(str(support.SETTINGS))
    cfg["assistant"]["intents"] = tempfile.mkdtemp() + "/intents.npz"
    train(cfg)
    return Assistant(cfg, Names(cfg))


def report(name, count, wrong):
    print("%s: %d cases, %d wrong" % (name, count, len(wrong)))
    for line in wrong:
        print("   ", line)
    sys.exit(bool(wrong))


def said(assistant, *texts, today=None):
    state = None
    for text in texts:
        got = assistant.reply(text, state, today)
        state = got["state"]
    return got
