from macromind_ai.assistant.arabic import bare, forms, stems, tokens
from macromind_ai.assistant.fuzzy import near
from macromind_ai.assistant.meals import WORDS

BLOCKED = frozenset((
    "ما قيمه دال بري كلوب روب فو بيض بيضه بيضات بيضتين egg eggs لحمه لحم "
    "جاج دجاج فراخ برياني chicken meat").split())


def name_index(names, aliases, extra=None):
    index = {}
    named = {label: [name] for label, name in names.items()}
    for source in (extra or {}, named, aliases):
        for label, texts in source.items():
            for text in texts:
                key = tuple(bare(w) for w in tokens(text)[1])
                if key and not (len(key) == 1 and key[0] in BLOCKED):
                    index.setdefault(key, label)
    return index


def _buckets(index):
    first, letters = {}, {}
    for key in index:
        if key[0] not in first and len(key[0]) >= 4:
            letters.setdefault(key[0][0], []).append(key[0])
        first.setdefault(key[0], []).append(key)
    return first, letters


def _rank(items, place, key):
    if place + len(key) > len(items):
        return None
    worst = 0
    for got, want in zip(items[place:place + len(key)], key):
        if want != items[place] and got.startswith("و") \
                and got != items[place] and not want.startswith("و"):
            return None
        if want in forms(got):
            continue
        if want in stems(got):
            worst = max(worst, 1)
        elif near(bare(got), want):
            worst = 2
        else:
            return None
    return worst < 2, len(key), -worst


def _best(items, place, buckets):
    first, letters = buckets
    if items[place] in WORDS:
        return None
    word = bare(items[place])
    starts = [s for s in stems(items[place]) if s in first]
    starts += [w for w in letters.get(word[:1], ()) if near(word, w)]
    ranked = [(rank, key) for start in starts for key in first[start]
              if (rank := _rank(items, place, key))]
    return max(ranked, key=lambda pair: pair[0], default=(None, None))[1]


def find_foods(items, index):
    buckets, found, place = _buckets(index), [], 0
    while place < len(items):
        key = _best(items, place, buckets)
        if key is None:
            place += 1
            continue
        found.append({"label": index[key], "place": place,
                      "end": place + len(key)})
        place += len(key)
    return found
