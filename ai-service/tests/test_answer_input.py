from support import SPEC, run

from macromind_ai.nutrition.answer_input import read_answers

BAD = {"pieces": ["-1", "21", "20.5", "2.25", "0.3", "abc", "٢", " 2", "2 ",
                  "2\n", "1e1", "+1", "NaN", "inf", "1,5", "02", "2.", ".5",
                  "2.50", "-0", "２", "²", "1_0", "9" * 5000, " "],
       "cups": ["10.5", "-0.5", "0.3", "٣", "1/2", "a", " ", "11"],
       "people": ["0", "21", "2.5", "2.0", "-1", "two", "٢", " 3", "02",
                  "1000", "3\n"],
       "size": ["medium", "Normal", "huge", "x" * 5000, "large ", " "],
       "oil": ["medium", "LOW", "high ", "x" * 5000],
       "grams": ["0", "0.0", "000", "5001", "-5", "1e3", "12345", "٣٠٠",
                 "300g", " 300", "300\n", "1.234", "NaN"],
       "eaten": ["0", "0.00", "4.5", "half", "1/2", "-1", "0,5", "٠.٥"]}


def test_not_given():
    assert read_answers({}, SPEC) == {}
    empty = dict.fromkeys(BAD, "")
    assert read_answers(empty, SPEC) == {}
    assert read_answers(dict.fromkeys(BAD), SPEC) == {}


def test_every_allowed_value():
    for i in range(41):
        text = f"{i / 2:g}"
        assert read_answers({"pieces": text}, SPEC) == {"pieces": i / 2}
        if i <= 20:
            assert read_answers({"cups": text}, SPEC) == {"cups": i / 2}
    for i in range(1, 21):
        assert read_answers({"people": str(i)}, SPEC) == {"people": i}
    for name in SPEC["sizes"]:
        assert read_answers({"size": name}, SPEC) == {"size": name}
    for name in SPEC["oils"]:
        assert read_answers({"oil": name}, SPEC) == {"oil": name}
    assert read_answers({"pieces": "2.0"}, SPEC) == {"pieces": 2.0}
    for text in ("1", "300", "412.5", "5000"):
        assert read_answers({"grams": text}, SPEC) == {"grams": float(text)}
    for text in ("0.25", "0.5", "1", "2", "4"):
        assert read_answers({"eaten": text}, SPEC) == {"eaten": float(text)}


def test_rejected():
    for field, values in BAD.items():
        for text in values:
            try:
                read_answers({field: text}, SPEC)
            except ValueError as err:
                assert field in str(err) and len(str(err)) < 200
                continue
            raise AssertionError((field, text[:20]))


run(globals())
