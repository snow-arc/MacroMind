from functools import lru_cache

VOWELS = "اوي"
ALIKE = {frozenset(pair) for pair in (
    "ضظ", "ذز", "ذد", "ثت", "ثس", "قك", "صس", "طت", "ضد", "هح")}
COMMON = frozenset((
    "حلوه حلوين ختيار بروتين كاسات مشوار سلامه كثير كتير تمرين التمرين "
    "مقليه مشويه مسلوقه عاديه كبيره صغيره").split())


def _gap(short, long):
    for k in range(1, len(long)):
        if long[k] in VOWELS and long[:k] + long[k + 1:] == short:
            return True
    return False


def _swap(word, other):
    diff = [k for k, (a, b) in enumerate(zip(word, other)) if a != b]
    if len(diff) == 1:
        return frozenset((word[diff[0]], other[diff[0]])) in ALIKE
    if len(diff) != 2 or diff[1] != diff[0] + 1:
        return False
    first, second = diff
    return word[first] == other[second] and word[second] == other[first]


@lru_cache(maxsize=65536)
def near(word, other):
    if len(word) < 5 or word in COMMON or word[:1] != other[:1]:
        return False
    if len(word) == len(other):
        return word != other and _swap(word, other)
    if abs(len(word) - len(other)) != 1:
        return False
    return _gap(*sorted((word, other), key=len))
