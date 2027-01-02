import numpy as np
import support

from macromind_ai.infer.words import (CLASS, class_words, vote,
                                      without_words)

SAID = {CLASS + name: 50.0 * np.eye(3)[k:k + 1]
        for k, name in enumerate(("hummus", "fatteh", "rice"))}


def test_words_lean_to_what_the_photo_looks_like():
    words = class_words(SAID, ["hummus", "fatteh", "rice"])
    got = vote(words, np.array([2.0, 1.0, 0.0]), 0.1)
    assert got.argmax() == 0 and got.max() == 1 and got[2] < got[1] < 1
    assert np.allclose(vote(words, np.array([2.0, 1.0, 0.0]), 0.0), 1)
    far = vote(words, np.array([200.0, 100.0, 0.0]), 0.1)
    assert np.allclose(far, got)


def test_a_class_without_words_is_judged_like_the_others():
    words = class_words(SAID, ["hummus", "rice", "pizza"])
    got = vote(words, np.array([2.0, 1.0, 0.0]), 0.1)
    assert got[0] == 1 and got[1] < got[2] < 1
    assert without_words(SAID, ["hummus", "pizza"]) == ["pizza"]
    assert class_words({}, ["hummus"]) is None
    assert vote(None, np.ones(3), 0.1) == 1.0


if __name__ == "__main__":
    support.run(globals())
