import io

import support
from PIL import Image

from macromind_ai.infer.predictor import open_image

GOOD = (("JPEG", "RGB"), ("PNG", "RGBA"), ("PNG", "P"), ("WEBP", "RGBA"),
        ("GIF", "P"), ("BMP", "RGB"))
EPS = (b"%!PS-Adobe-3.0 EPSF-3.0\n%%BoundingBox: 0 0 10 10\n%%EndComments\n"
       b"showpage\n%%EOF\n")


def encoded(kind, mode, size=(40, 30)):
    data = io.BytesIO()
    Image.new(mode, size).save(data, kind)
    return data.getvalue()


def refused(data):
    try:
        open_image(data)
    except ValueError as err:
        return bool(str(err))
    return False


def test_photos_open():
    for kind, mode in GOOD:
        image = open_image(encoded(kind, mode))
        assert image.mode == "RGB" and image.size == (40, 30), (kind, mode)


def test_other_files_are_refused():
    for data in (b"", b"hello", b"\x00" * 5000, EPS, b"%PDF-1.4\n",
                 encoded("JPEG", "RGB")[:60]):
        assert refused(data), data[:12]


def test_huge_photo_is_refused():
    assert refused(encoded("PNG", "1", (20000, 20000)))


support.run(globals())
