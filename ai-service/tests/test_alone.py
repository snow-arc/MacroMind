from PIL import Image
from support import run

from macromind_ai.infer.alone import GREY, cut_alone

RED, BLUE = (200, 0, 0), (0, 0, 200)


def table():
    image = Image.new("RGB", (200, 100), RED)
    image.paste(BLUE, (100, 0, 200, 100))
    return image


def colours(crop):
    return {crop.getpixel((x, 50)) for x in range(crop.width)}


def test_one_food_is_cut_as_it_was():
    assert colours(cut_alone(table(), [[0.0, 0.0, 0.5, 1.0]], 0, 0.2)) == {
        RED, BLUE}


def test_the_dish_beside_it_is_hidden():
    boxes = [[0.0, 0.0, 0.5, 1.0], [0.5, 0.0, 1.0, 1.0]]
    assert colours(cut_alone(table(), boxes, 0, 0.2)) == {RED, GREY}
    assert colours(cut_alone(table(), boxes, 1, 0.2)) == {BLUE, GREY}


def test_a_food_inside_another_keeps_its_own_pixels():
    boxes = [[0.0, 0.0, 1.0, 1.0], [0.4, 0.2, 0.6, 0.8]]
    assert colours(cut_alone(table(), boxes, 1, 0.5)) == {RED, BLUE, GREY}
    assert GREY not in colours(cut_alone(table(), boxes, 0, 0.1))


run(globals())
