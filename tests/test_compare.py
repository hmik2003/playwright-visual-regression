"""The comparison on its own, with tiny pictures."""

from io import BytesIO

from compare import COLOUR_TOLERANCE, compare
from PIL import Image


def picture(colour=(100, 100, 100), size=(20, 10), dot=None) -> bytes:
    image = Image.new("RGB", size, colour)
    if dot:
        image.putpixel((3, 3), dot)
    file = BytesIO()
    image.save(file, "PNG")
    return file.getvalue()


def test_equal_pictures_are_the_same():
    assert compare(picture(), picture()).same


def test_one_changed_pixel_is_enough():
    assert compare(picture(), picture(dot=(255, 0, 0))).changed_pixels == 1


def test_a_change_nobody_can_see_is_ignored():
    assert compare(picture(), picture(dot=(100 + COLOUR_TOLERANCE, 100, 100))).same
    assert not compare(picture(), picture(dot=(100 + COLOUR_TOLERANCE + 1, 100, 100))).same


def test_a_longer_page_is_a_change():
    result = compare(picture(size=(20, 10)), picture(size=(20, 12)))
    assert result.changed_pixels == 40
    assert "from 20x10 to 20x12" in result.note


def test_the_result_shows_both_pictures_and_the_difference():
    result = compare(picture(), picture(dot=(255, 0, 0)))
    assert result.picture.size == (20 * 3 + 32, 10)
    assert result.picture.getpixel((2 * 36 + 3, 3)) == (230, 0, 122)
