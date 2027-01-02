import re

ASKED = re.compile(
    r"(?<!\w)(?:(?:شو|ايش|وش|ماذا|ما) (?:هي )?(?:في|فيه|فيها|جوا|جوات|جواته|"
    r"جواتها|داخل|بداخل|داخله|داخلها|يحتوي|تحتوي|محتوي|محتويات|مكونات|"
    r"مكوناته|مكوناتها)|(?:ال)?مكونات\w*|(?:من|م) (?:شو|ايش|ماذا) "
    r"(?:معمول|مكون|يتكون|تتكون|بيتكون|بتتكون|مصنوع)\w*|(?:من )?وين "
    r"(?:ال)?(?:بروتين|دهون|كارب)\w*|مصدر (?:ال)?بروتين\w*|"
    r"(?:ليش|ليه|لماذا|كيف) (?:\w+ ){0,3}(?:ال)?بروتين\w*)(?!\w)")
MADE = re.compile(r"(?:شو|ايش|ماذا) معمول")


def asks_inside(items, memory, slots):
    known = slots.get("foods") or memory.pictured and memory.foods
    return bool(known and ASKED.search(" ".join(items)))


def named(slots, memory):
    labels = slots.get("foods") or memory.foods
    if len(labels) > 1 and MADE.search(" ".join(slots["items"])):
        labels = [x for x in labels if not x.startswith("maamoul")]
    return labels[:2]
