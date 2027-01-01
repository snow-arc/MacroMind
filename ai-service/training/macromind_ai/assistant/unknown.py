from macromind_ai.assistant.arabic import STOP, bare, forms, stems
from macromind_ai.assistant.numbers import number, part
from macromind_ai.assistant.units import KIND, TWO

EGGS = frozenset("بيض بيضه بيضات بيضتين egg eggs".split())
COOKED = (("boiled_egg", frozenset("مسلوق مسلوقه boiled".split())),
          ("fried_egg", frozenset("مقلي مقليه عيون fried".split())),
          ("scrambled_eggs", frozenset("مخفوق scrambled".split())))
VAGUE = frozenset("لحمه لحم جاج دجاج فراخ برياني".split())
JUICE = frozenset("عصير juice".split())
DRINKS = frozenset((
    "شاي قهوه نسكافيه كولا بيبسي سفن ميرندا فانتا عيران كابتشينو لاتيه "
    "قمردين سحلب تمرهندي سوس cola pepsi coffee tea").split())


def drinks(items, raw, foods):
    known = {k for f in foods for k in range(f["place"], f["end"])}
    found = [raw[k] for k, word in enumerate(items) if k not in known
             and DRINKS & {word, bare(word), bare(word.removeprefix("و"))}]
    pairs = [f"{raw[k]} {raw[k + 1]}" for k in range(len(items) - 1)
             if (items[k].removeprefix("و"), items[k + 1]) in (
                 ("قمر", "الدين"), ("تمر", "هندي"))]
    return [name.removeprefix("و") for name in found + pairs]


def _cooking(items, place):
    near = items[place + 1:place + 3] + items[max(place - 1, 0):place]
    for word in near:
        for label, names in COOKED:
            if names.intersection(stems(word)):
                return label
    return None


def _juices(items, raw, foods):
    kept, unknown = [], {}
    for food in foods:
        place = food["place"] - 1
        if place >= 0 and JUICE.intersection(forms(items[place])):
            unknown[place] = f"{raw[place]} {raw[place + 1]}"
        else:
            kept.append(food)
    return kept, unknown


def settle(items, raw, foods):
    foods, unknown = _juices(items, raw, foods)
    covered = {k for f in foods for k in range(f["place"], f["end"])}
    for place, word in enumerate(items):
        if place in covered:
            continue
        follows = place - 1 in covered and not word.startswith("و")
        egg = EGGS.intersection(forms(word))
        label = _cooking(items, place) if egg else None
        if label:
            foods.append({"label": label, "place": place, "end": place + 1})
        elif egg or not follows and VAGUE.intersection(forms(word)):
            shown = raw[place]
            unknown[place] = shown[1:] if shown.startswith("و") else shown
    return sorted(foods, key=lambda f: f["place"]), unknown


def amount_only(items):
    return all(w == STOP or number(w) or part(w) or w in KIND or w in TWO
               for w in items)
