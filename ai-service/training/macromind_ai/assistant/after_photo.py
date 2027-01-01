import re

from macromind_ai.assistant.negate import group_of

ATE = r"(?:اكلت|كليت|اكلنا|كلينا|خلصت|خلصنا|اكلي)"
OF = r"(?:ه|ها|هم|هن|و)"
PARTS = {"نص": 0.5, "نصف": 0.5, "ربع": 0.25, "ثلث": 0.33, "تلت": 0.33,
         "ثلثين": 0.67, "تلتين": 0.67, "ثلثي": 0.67, "تلتي": 0.67}
PART = "|".join(sorted(PARTS, key=len, reverse=True))
EATEN = re.compile(
    rf"(?<!\w){ATE}(?: \w+){{0,2}} (?P<a>{PART}){OF}?(?!\w)"
    rf"|(?<!\w)(?P<b>{PART}){OF}(?!\w)"
    rf"|(?<!\w)(?P<c>{PART}) (?:ال)?(?:صحن|طبق|سدر|صينيه) بس(?!\w)")
ATE_PLATES = re.compile(rf"(?<!\w){ATE}(?!\w)")
GONE = re.compile(
    r"(?<!\w)(?:احذف\w*|شيل\w*|امسح\w*|الغي|ما في|ما فيه|ما فيها|ما كان"
    r"|مش موجود\w*|مو موجود\w*|مش هون|مش بالصوره|ما شفت)(?!\w)")
BIRD = re.compile(r"(?<!\w)(?:(نص|نصف|ربع) (?:ال)?(?:دجاجه|جاجه|فروج|فروجه)"
                  r"|(?:دجاجه|جاجه|فروج|فروجه) (كامله|كامل))(?!\w)")
BIRDS = {"ربع": 1.0, "نص": 2.0, "نصف": 2.0}
SIDE = re.compile(r"(?<!\w)(?:(?:بس|فقط) (?:ال)?(?:رز|برغل|معكرونه|خبز)"
                  r"|(?:ال)?(?:رز|برغل|معكرونه|خبز) (?:بس|فقط))(?!\w)")
LEFT = re.compile(r"(?<!\w)ما (?:اكلت|كليت|اكلنا) (\w+)")


def eaten_part(text, slots):
    found = EATEN.search(text)
    if found:
        return PARTS[next(filter(None, found.groups()))]
    if ATE_PLATES.search(text) and (slots.get("share") or 1) >= 1.5:
        return slots["share"]
    return None


def left_out(text):
    if SIDE.search(text):
        return ["chicken", "meat", "fish"]
    found = LEFT.search(text)
    return [group_of(found[1])] if found and group_of(found[1]) else []


def read_after(text, slots, seen):
    out, eaten, bird = dict(slots), eaten_part(text, slots), BIRD.search(text)
    if eaten:
        out.update(eaten=eaten, size=None, share=None, count=None)
    if bird:
        out["count"] = BIRDS.get(bird[1], 4.0)
        out.update(count_of=None, weights=None)
    named = [*slots.get("foods", []), *slots.get("denied", []),
             *slots.get("avoid", [])]
    gone = [x for x in dict.fromkeys(named) if x in seen]
    if gone and GONE.search(text):
        return dict(out, gone=gone, foods=[], avoid=[], denied=[])
    groups = left_out(text)
    if groups:
        out.update(avoid=groups, without=True)
    return {key: value for key, value in out.items() if value is not None}
