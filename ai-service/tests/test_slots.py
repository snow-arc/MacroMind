from slot_cases import CASES
from talker import helper, report

from macromind_ai.assistant.slots import read_slots


def same(got, want):
    if isinstance(want, list):
        return sorted(got or []) == sorted(want)
    return got == want


def wrong(index, cases):
    for text, want in cases:
        got = read_slots(text, index)
        bad = {key: got.get(key) for key, value in want.items()
               if not same(got.get(key), value)}
        if bad:
            yield "%s: want %s got %s" % (text, want, bad)


if __name__ == "__main__":
    every = [case for cases in CASES.values() for case in cases]
    report("slots", len(every), list(wrong(helper().desk.index, every)))
