"""The comparison on its own, with tiny pictures."""

from io import BytesIO

from compare import ALLOWED_PIXELS, COLOUR_TOLERANCE, compare
from PIL import Image

GREY = (100, 100, 100)
RED = (255, 0, 0)


def picture(size=(40, 10), changed=0, colour=RED) -> bytes:
    """A grey picture in which the first pixels have another colour."""
    image = Image.new("RGB", size, GREY)
    for index in range(changed):
        image.putpixel((index % size[0], index // size[0]), colour)
    file = BytesIO()
    image.save(file, "PNG")
    return file.getvalue()


def test_equal_pictures_are_the_same():
    result = compare(picture(), picture())
    assert result.same
    assert result.changed_pixels == 0


def test_the_limit_is_exact():
    assert compare(picture(), picture(changed=ALLOWED_PIXELS)).same
    assert not compare(picture(), picture(changed=ALLOWED_PIXELS + 1)).same


def test_a_colour_change_nobody_can_see_is_ignored():
    almost_grey = (100 + COLOUR_TOLERANCE, 100, 100)
    a_bit_redder = (100 + COLOUR_TOLERANCE + 1, 100, 100)
    assert compare(picture(), picture(changed=400, colour=almost_grey)).changed_pixels == 0
    assert compare(picture(), picture(changed=400, colour=a_bit_redder)).changed_pixels == 400


def test_a_longer_page_is_a_change():
    result = compare(picture(size=(40, 10)), picture(size=(40, 12)))
    assert not result.same
    assert result.changed_pixels == 80
    assert "from 40x10 to 40x12" in result.note


def test_the_result_shows_both_pictures_and_the_difference():
    result = compare(picture(), picture(changed=1))
    assert result.picture.size == (40 * 3 + 32, 10)
    assert result.picture.getpixel((0, 0)) == GREY
    assert result.picture.getpixel((56, 0)) == RED
    assert result.picture.getpixel((112, 0)) == (230, 0, 122)
