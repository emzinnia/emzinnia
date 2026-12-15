from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

from PIL import ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets"
PIXEL_FONT = ASSETS / "fonts/pokemon-dppt.ttf"


@lru_cache(maxsize=128)
def font(size, bold=False, pixel=False):
    path = (
        PIXEL_FONT
        if pixel
        else ASSETS / ("SourceSans3-Bold.otf" if bold else "SourceSans3-Regular.otf")
    )
    # Pillow otherwise switches text metrics when the host has optional RAQM support.
    return ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.BASIC)


class Line(NamedTuple):
    x: float
    y: float
    value: str
    size: int
    color: str
    bold: bool
    pixel: bool
    shadow: str | None


class Lettering:
    def __init__(self):
        self.lines: list[Line] = []

    def text(
        self,
        x,
        y,
        value,
        size,
        color,
        bold=False,
        align="l",
        width=None,
        *,
        pixel=False,
        shadow=None,
    ):
        value = str(value)
        while width and font(size, bold, pixel).getlength(value) > width and size > 12:
            size -= 1
        face = font(size, bold, pixel)
        if width and face.getlength(value) > width:
            raise ValueError("Text too wide: " + value)
        left = x - {"l": 0, "m": 0.5, "r": 1}[align] * face.getlength(value)
        self.lines.append(Line(left, y, value, size, color, bold, pixel, shadow))

    def paint(self, background):
        im = background.copy()
        draw = ImageDraw.Draw(im)
        for line in self.lines:
            face = font(line.size, line.bold, line.pixel)
            if line.shadow:
                draw.text((line.x + 3, line.y + 3), line.value, line.shadow, face, anchor="ls")
            draw.text((line.x, line.y), line.value, line.color, face, anchor="ls")
        return im
