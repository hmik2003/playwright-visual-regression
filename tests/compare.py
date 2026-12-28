"""Compares two pictures pixel by pixel."""

from dataclasses import dataclass
from io import BytesIO

from PIL import Image, ImageChops

# Browsers smooth the edges of letters and curves. A change this small in one colour (of 255) is not visible.
COLOUR_TOLERANCE = 12

# The browser can draw 1 or 2 pixels of a round corner differently from one picture to the next, even in
# the same Docker image. The smallest mistake in test_catches_changes.py changes more than 800 pixels.
ALLOWED_PIXELS = 20


@dataclass
class Comparison:
    changed_pixels: int
    note: str
    picture: Image.Image  # expected, actual, and the changed pixels in pink

    @property
    def same(self) -> bool:
        return self.changed_pixels <= ALLOWED_PIXELS


def compare(expected_png: bytes, actual_png: bytes) -> Comparison:
    expected = Image.open(BytesIO(expected_png)).convert("RGB")
    actual = Image.open(BytesIO(actual_png)).convert("RGB")
    size = max(expected.width, actual.width), max(expected.height, actual.height)

    # A page that grew or shrank is a change too, so the missing part counts as changed
    mask = Image.new("L", size, 255)
    overlap = min(expected.width, actual.width), min(expected.height, actual.height)
    area = (0, 0, *overlap)
    biggest = Image.new("L", overlap)
    for channel in ImageChops.difference(expected.crop(area), actual.crop(area)).split():
        biggest = ImageChops.lighter(biggest, channel)
    mask.paste(biggest.point(lambda value: 255 if value > COLOUR_TOLERANCE else 0), (0, 0))

    changed = mask.histogram()[255]
    note = f"{changed} of {size[0] * size[1]} pixels changed"
    if expected.size != actual.size:
        note += f", and the size went from {expected.width}x{expected.height} to {actual.width}x{actual.height}"
    return Comparison(changed, note, _side_by_side(expected, actual, mask))


def _side_by_side(expected: Image.Image, actual: Image.Image, mask: Image.Image) -> Image.Image:
    faded = Image.blend(actual, Image.new("RGB", actual.size, "white"), 0.75)
    difference = Image.new("RGB", mask.size, "white")
    difference.paste(faded, (0, 0))
    difference.paste(Image.new("RGB", mask.size, "#e6007a"), (0, 0), mask)

    gap = 16
    picture = Image.new("RGB", (mask.width * 3 + gap * 2, mask.height), "#94a3b8")
    for index, part in enumerate((expected, actual, difference)):
        picture.paste(part, (index * (mask.width + gap), 0))
    return picture
