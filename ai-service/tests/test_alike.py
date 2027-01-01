import support

from macromind_ai.nutrition.alike import agreement

NEAR = support.SETTINGS_ALL["app"]["alike"]
DISHES = {"kabsa": support.dish("chicken", "rice"),
          "mandi": support.dish("chicken", "rice"),
          "sayadieh": support.dish("fish", "rice"),
          "falafel": support.dish(unit=17), "salad": support.dish(),
          "soup": support.dish()}
KCAL = {"kabsa": 150, "mandi": 170, "sayadieh": 150, "falafel": 340,
        "salad": 60, "soup": 60}


def guesses(*rows):
    return [{"label": label, "confidence": share, "score": 9.0,
             "usual": 12.0, "nutrition": {"per100": {"kcal": KCAL[label]}}
             if label in KCAL else None} for label, share in rows]


def check(want, *rows):
    share, score = agreement(guesses(*rows), DISHES, NEAR)
    assert abs(share - want) < 1e-9, (rows, share)
    backed = want > rows[0][1]
    assert (score > 0.8) == backed and score >= 0.75, (rows, score)


def test_look_alikes_back_each_other():
    check(0.7, ("kabsa", 0.43), ("mandi", 0.27), ("sayadieh", 0.2))


def test_other_foods_do_not():
    check(0.4, ("kabsa", 0.4), ("sayadieh", 0.3), ("falafel", 0.2))
    check(0.4, ("salad", 0.4), ("soup", 0.3))
    check(0.4, ("unknown", 0.4), ("kabsa", 0.3))


if __name__ == "__main__":
    support.run(globals())
