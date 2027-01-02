import support
from macromind_ai.infer.choose import one_each, worth_showing

PLAIN = {"protein": None, "starch": None, "drink": False, "unit": None}
DISHES = {
    "hash_brown": PLAIN, "egg": dict(PLAIN, unit={"grams": 50}),
    "kabsa": dict(PLAIN, protein="chicken", starch="rice"),
    "white_rice": dict(PLAIN, starch="rice"),
    "dajaj_mashwi": dict(PLAIN, protein="chicken"),
    "cola": dict(PLAIN, drink=True)}
SHIFTED = [0.3, 0.0, 0.8, 1.0]
WIDE, INNER = [0.0, 0.0, 1.0, 1.0], [0.3, 0.3, 0.7, 0.7]
LEFT, RIGHT = [0.0, 0.0, 0.45, 1.0], [0.55, 0.0, 1.0, 1.0]
BOWLS = [[0.1, 0.1, 0.3, 0.3], [0.4, 0.1, 0.6, 0.3], [0.1, 0.6, 0.3, 0.8]]
TABLE = [("white_rice", BOWLS[0], 0.6), ("dajaj_mashwi", BOWLS[1], 0.5),
         ("egg", BOWLS[2], 0.5)]
CASES = (
    ("one dish, two boxes", [("kabsa", WIDE, 0.5), ("kabsa", INNER, 0.9)],
     [("kabsa", INNER)]),
    ("the surer box is the wide one",
     [("kabsa", WIDE, 0.9), ("kabsa", INNER, 0.5)], [("kabsa", WIDE)]),
    ("chicken on kabsa", [("kabsa", WIDE, 0.5), ("dajaj_mashwi", INNER, 0.9)],
     [("kabsa", WIDE)]),
    ("chicken on rice",
     [("white_rice", WIDE, 0.9), ("dajaj_mashwi", INNER, 0.5)],
     [("white_rice", WIDE), ("dajaj_mashwi", INNER)]),
    ("two plates of one dish", [("kabsa", LEFT, 0.9), ("kabsa", RIGHT, 0.5)],
     [("kabsa", LEFT), ("kabsa", RIGHT)]),
    ("a drink in front of the dish", [("kabsa", WIDE, 0.9),
                                      ("cola", INNER, 0.5)],
     [("kabsa", WIDE), ("cola", INNER)]),
    ("one heap in two boxes that overlap",
     [("hash_brown", LEFT, 0.9), ("hash_brown", SHIFTED, 0.5)],
     [("hash_brown", LEFT)]),
    ("two eggs that touch", [("egg", LEFT, 0.9), ("egg", SHIFTED, 0.5)],
     [("egg", LEFT), ("egg", SHIFTED)]),
    ("a food without a dish", [("unknown", WIDE, 0.9)], [("unknown", WIDE)]),
    ("a box around a whole table", [("kabsa", WIDE, 0.4)] + TABLE,
     [(label, box) for label, box, _ in TABLE]),
    ("pieces on a sure kabsa", [("kabsa", WIDE, 0.9)] + TABLE,
     [("kabsa", WIDE)]),
    ("a sure plate that holds other bowls",
     [("hash_brown", WIDE, 0.9)] + TABLE, [("hash_brown", WIDE)] + [
         (label, box) for label, box, _ in TABLE]))


def main():
    wrong = 0
    for name, given, want in CASES:
        foods = [{"label": label, "box": box, "score": score, "top": [
            {"confidence": score, "score": score, "usual": 1.0}]}
                 for label, box, score in given]
        got = [(f["label"], f["box"]) for f in one_each(
            foods, DISHES, support.SETTINGS_ALL)]
        if got != want:
            wrong += 1
            print("   ", name, got)
    big = {"box": WIDE, "top": [{"confidence": 0.2, "score": 1, "usual": 9}]}
    for share, score, want in ((0.9, 8, 2), (0.3, 8, 1), (0.9, 3, 1)):
        side = {"box": [0.9, 0.9, 1.0, 1.0], "top": [
            {"confidence": share, "score": score, "usual": 9}]}
        found = worth_showing([big, side], support.SETTINGS_ALL)
        if len(found) != want or worth_showing([], support.SETTINGS_ALL):
            wrong += 1
            print("    side", share, score, len(found))
    print("nested boxes: %d cases, %d wrong" % (len(CASES) + 3, wrong))
    raise SystemExit(bool(wrong))


if __name__ == "__main__":
    main()
