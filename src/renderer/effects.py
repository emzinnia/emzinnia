"""Seasonal party backdrop and moving foil, below the text layer."""

from functools import lru_cache
from math import sin, tau

from PIL import Image, ImageDraw

from .landscape import SCALE, landscape
from .layout import MODERN_PARTY, blend
from .typography import ASSETS


@lru_cache(maxsize=1)
def foil():
    return Image.open(ASSETS / "hologram.png").convert("RGB").resize((1072, 184))


def shimmer(scene, phase, opacity):
    """Sweep stepped bands of foil across the landscape on its own pixel grid."""
    width, height = scene.size
    offset = round((0.33 if phase is None else phase) * (width + height + 50)) - 50
    d = ImageDraw.Draw(scene, "RGBA")
    for start, end, color in [
        (0, 3, (148, 245, 255)),
        (8, 17, (174, 228, 255)),
        (18, 23, (255, 215, 252)),
        (24, 34, (255, 249, 200)),
        (43, 44, (255, 255, 255)),
    ]:
        x = offset + start
        w = end - start
        d.polygon(
            [(x, 0), (x + w, 0), (x + w - height, height), (x - height, height)],
            color + (round(opacity * 160),),
        )


def weather(field, season, phase, extra_sky):
    """A few drifting flakes, petals, fireflies or leaves on a two-second loop."""
    color = {
        "winter": (236, 252, 255),
        "spring": (255, 195, 227),
        "summer": (255, 243, 131),
        "autumn": (255, 174, 73),
    }[season]
    d = ImageDraw.Draw(field, "RGBA")
    count = 29 if extra_sky else 19
    offset = 24 if extra_sky else 0
    for i in range(count):
        t = ((phase or 0) + i * 7 / count) % 1
        x = round((i + 0.5) * field.width / count + 4 * sin(tau * t))
        y = 2 + (i * i * 7 + 11 * i + offset) % (41 + extra_sky) + round(20 * t)
        # Fade before each particle wraps back to the start of its path.
        tint = color + (round(200 * min(1, t * 5, (1 - t) * 5)),)
        if season == "summer":
            y = extra_sky + 35 + i * 19 % 28 + round(2 * sin(tau * t))
        if season in ("spring", "autumn"):
            tilt = round(sin(tau * t))
            d.line((x - 1, y + tilt, x + 1, y - tilt), tint, 2)
        elif i % 3 == 0:
            d.line((x, y - 1, x, y + 1), tint)
            d.line((x - 1, y, x + 1, y), tint)
        else:
            d.point((x, y), tint)


def backdrop(a, x, y, panel, phase):
    width, height, baseline, radius = panel
    season = a.c.get("season", "auto")
    if season == "auto":
        month = int(a.s["generated_at"][5:7])
        season = ("winter", "spring", "summer", "autumn")[month % 12 // 3]
    size = width // SCALE, height // SCALE
    color = a.theme["team_box"]
    field = Image.new("RGB", size, color)
    shadow = a.track
    if season != "none":
        extra_sky = (baseline - MODERN_PARTY.baseline) // SCALE
        scene, ground = landscape(size, season, a.light, extra_sky)
        field = Image.blend(scene, field, 0.12)
        shadow = blend(ground, "#102047", 0.38 if a.light else 0.55)
        weather(field, season, phase, extra_sky)
    options = a.c.get("hologram", {})
    if options.get("enabled", True):
        shimmer(field, phase, options.get("opacity", 0.15))
    clip = Image.new("L", size)
    ImageDraw.Draw(clip).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius // SCALE, 255)
    a.im.paste(
        field.resize((width, height), Image.Resampling.NEAREST),
        (x, y),
        clip.resize((width, height), Image.Resampling.NEAREST),
    )
    return shadow


def profile_foil(a, position, mask):
    """Follow the profile silhouette so transparent pixels stay clear."""
    options = a.c.get("hologram", {})
    if options.get("enabled", True) and options.get("apply_to_profile", False):
        strength = options.get("opacity", 0.15) * 120 / 255
        a.im.paste(foil().resize(mask.size), position, mask.point(lambda p: round(p * strength)))
