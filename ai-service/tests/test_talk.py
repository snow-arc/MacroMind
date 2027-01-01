import json

from talk_cases import TALKS
from talker import helper, report


def found(state, key):
    values = [part[key] for part in (state, state["given"], state["wants"])
              if key in part]
    return next((v for v in values if v is not None), values[0])


def wrong(assistant):
    for talk in TALKS:
        state = None
        for text, intent, want in talk:
            got = assistant.reply(text, json.loads(json.dumps(state)))
            state = got["state"]
            bad = {key: found(state, key) for key, value in want.items()
                   if found(state, key) != value}
            if got["intent"] != intent or bad or not got["text"]:
                yield "%s: want %s %s got %s %s" % (
                    text, intent, want, got["intent"], bad)


def strange(assistant):
    texts = ["", " ", "؟؟؟", "a" * 5000, "\x00", "😀", "{foods}", "1e9",
             "0", "-3", "لا", "الأول", "ا" * 300]
    states = [None, {}, {"foods": ["nothing"]}, {"turn": -5}, [], "x",
              {"offered": [{"foods": ["nope"]}]}, {"counts": {"x": 1}},
              {"asked": "size", "foods": ["maqluba"]},
              {"asked": "pieces", "foods": ["falafel"], "done": True}]
    for text in texts:
        for state in states:
            got = assistant.reply(text, state)
            if not got["text"]:
                yield "no reply to %r with %r" % (text[:20], state)


if __name__ == "__main__":
    talker = helper()
    count = sum(len(talk) for talk in TALKS) + 130
    report("talk", count, [*wrong(talker), *strange(talker)])
