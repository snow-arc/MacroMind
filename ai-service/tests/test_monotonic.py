from support import ALL, DISHES, PHOTO, SPEC, photos, run

from macromind_ai.nutrition.answers import solve

HALVES = [i / 2 for i in range(41)]
RANGES = {"size": list(SPEC["sizes"]), "oil": list(SPEC["oils"]),
          "pieces": HALVES, "cups": HALVES[:21]}
METRICS = {"size": "grams", "pieces": "protein", "cups": "carbs",
           "oil": "fat"}
SIZE_WITH_CUPS_EXCEPTION_SHARE = 0.03


def check(field, others, share=0.0):
    for photo in [PHOTO, *photos(200)]:
        for kind, row in DISHES.items():
            got = [solve(photo, row, dict(others, **{field: v}), SPEC)[0]
                   [METRICS[field]] for v in RANGES[field]]
            for low, high in zip(got, got[1:]):
                floor = low * (1 - share) - 1e-9
                assert high >= floor, (field, kind, photo, low, high)


def test_alone():
    for field in RANGES:
        check(field, {})


def test_others_monotonic_with_all_answers():
    for field in ("pieces", "cups", "oil"):
        for people in (1, 3, 6):
            others = {k: v for k, v in ALL.items() if k != field}
            check(field, dict(others, people=people))


def test_size_with_cups_exception():
    for people in (1, 3, 6):
        others = {"pieces": 20.0, "cups": 4.0, "oil": "high",
                  "people": people}
        check("size", others, SIZE_WITH_CUPS_EXCEPTION_SHARE)
        del others["cups"]
        check("size", others)


run(globals())
