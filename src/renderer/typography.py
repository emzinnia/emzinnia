from functools import lru_cache
from pathlib import Path

from PIL import ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parents[1] / "assets"


@lru_cache(maxsize=128)
def font(size, bold=False):
    return ImageFont.truetype(
        str(ASSETS / ("SourceSans3-Bold.otf" if bold else "SourceSans3-Regular.otf")), size
    )


class Lettering:
    def __init__(self):
        self.lines = []

    def text(self, x, y, value, size, color, bold=False, align="l", width=None):
        value = str(value)
        while width and font(size, bold).getlength(value) > width and size > 12:
            size -= 1
        face = font(size, bold)
        if width and face.getlength(value) > width:
            raise ValueError("Text too wide: " + value)
        left = x - {"l": 0, "m": 0.5, "r": 1}[align] * face.getlength(value)
        self.lines.append((left, y, value, size, color, bold))

    def paint(self, background):
        im = background.copy()
        draw = ImageDraw.Draw(im)
        for x, y, s, size, color, bold in self.lines:
            draw.text((x, y), s, color, font(size, bold), anchor="ls")
        return im
