"""Seasonal party backdrop and moving foil, below the text layer."""

from functools import lru_cache
from math import cos, sin, tau

from PIL import Image, ImageChops, ImageDraw

from .layout import blend
from .typography import ASSETS


@lru_cache(maxsize=1)
def foil():
    return Image.open(ASSETS / "hologram.png").convert("RGB").resize((1072, 184))


def backdrop(a, left, top, width):
    season = a.c.get("season", "auto")
    if season == "auto":
        month = int(a.s["generated_at"][5:7])
        season = ("winter", "spring", "summer", "autumn")[month % 12 // 3]
    if season == "none":
        return
    tint = {"winter": "#97dcff", "spring": "#ff94bd", "summer": "#ffca54", "autumn": "#ff8844"}[
        season
    ]
    color = blend(a.theme["team_box"], tint, 0.32)
    for j in range(26):
        x = left + 30 + round(j * 40 * width / 1072)
        y = top + 25 + j * 47 % 132
        r = 4 + j % 6
        if season == "winter":
            for i in range(3):
                dx, dy = cos(i * tau / 6) * r, sin(i * tau / 6) * r
                a.d.line((x - dx, y - dy, x + dx, y + dy), color, 2)
        elif season == "autumn":
            a.d.polygon([(x - r, y + r), (x - r, y - 2), (x + r, y - r), (x + r, y + 2)], color)
        elif season == "spring":
            for i in range(5):
                u, v = x + cos(i * tau / 5) * r * 0.6, y + sin(i * tau / 5) * r * 0.6
                a.d.ellipse((u - 3, v - 3, u + 3, v + 3), color)
        else:
            a.d.ellipse((x - r, y - r, x + r, y + r), outline=color, width=3)


def shimmer(a, phase, x, y, width, height, radius):
    options = a.c.get("hologram", {})
    if not options.get("enabled", True):
        return
    opacity = options.get("opacity", 0.15)
    mask = Image.new("L", (width, height))
    d = ImageDraw.Draw(mask)
    offset = 0 if phase is None else round(phase * (width + 268))
    for i in range(width):
        alpha = opacity * (0.28 + 0.72 * max(0, 1 - abs(i - offset + 134) / 134))
        d.line((i, 0, i, height), round(alpha * 255))
    clip = Image.new("L", mask.size)
    ImageDraw.Draw(clip).rounded_rectangle((0, 0, width - 1, height - 1), radius, 255)
    a.im.paste(foil().crop((0, 0, width, height)), (x, y), ImageChops.multiply(clip, mask))


def profile_foil(a, position, mask):
    """Follow the profile silhouette so transparent pixels stay clear."""
    options = a.c.get("hologram", {})
    if options.get("enabled", True) and options.get("apply_to_profile", False):
        strength = options.get("opacity", 0.15) * 120 / 255
        a.im.paste(foil().resize(mask.size), position, mask.point(lambda p: round(p * strength)))
