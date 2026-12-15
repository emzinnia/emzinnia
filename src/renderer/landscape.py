"""A small mountain route drawn at half of the card's resolution."""

from functools import lru_cache
from random import Random

from PIL import Image, ImageDraw

from .layout import blend

SCALE = 2

# Sky, horizon, mountain, foliage, ground and a seasonal accent, from dusk to day.
PALETTES = {
    "winter": (
        ("#152755", "#968ddd", "#394f91", "#163262", "#7498cc", "#b0dfff"),
        ("#7dc3f6", "#ffeddb", "#7497c7", "#3c7495", "#e2f4ff", "#ffffff"),
    ),
    "spring": (
        ("#292359", "#ee96c5", "#675490", "#864776", "#366578", "#ffaccd"),
        ("#89d1f7", "#fff3e3", "#968cc7", "#dd7a9a", "#9cd998", "#ffe2ee"),
    ),
    "summer": (
        ("#0c2958", "#539daf", "#235676", "#104956", "#287570", "#ffdf76"),
        ("#54b7eb", "#fcf6d9", "#549cb0", "#348256", "#8dce67", "#ffeb6c"),
    ),
    "autumn": (
        ("#3c285e", "#ef936d", "#734778", "#9f483c", "#99583b", "#ffbd55"),
        ("#97c9e8", "#fff0b8", "#b77b79", "#c45d35", "#e9b65d", "#ffdf61"),
    ),
}


def sky(scene, d, top, horizon, light, tall):
    width = scene.width
    bands, step = (18, 5) if tall else (12, 4)
    for band in range(bands):
        y = band * step
        d.rectangle((0, y, width, y + step - 1), blend(top, horizon, band / (bands - 1)))
    x, y = (round(width * 0.118), 25) if tall else (round(width * 0.14), 15)
    if not light:
        rng = Random(17)
        for _ in range(98 if tall else 60):
            u, v = rng.randrange(3, width - 3), rng.randrange(2, 50 if tall else 28)
            if abs(u - x) > 14:
                d.point((u, v), rng.choice(["#ffedac", "#abbbe4", "#758ac1"]))
        stars = (
            [
                (0.045, 13),
                (0.228, 18),
                (0.312, 31),
                (0.378, 12),
                (0.485, 21),
                (0.65, 11),
                (0.745, 27),
                (0.96, 9),
            ]
            if tall
            else [(0.045, 8), (0.284, 12), (0.535, 7), (0.79, 10), (0.956, 5)]
        )
        for u, v in stars:
            u = round(width * u)
            d.line((u - 2, v, u + 2, v), "#89b9e6")
            d.line((u, v - 2, u, v + 2), "#89b9e6")
            d.point((u, v), "#fcffdd")
    # Preserve the sky bands through the dark side of the moon.
    for r in (14, 11):
        glow = Image.new("L", scene.size)
        ImageDraw.Draw(glow).ellipse((x - r, y - r, x + r, y + r), 22 if light else 14)
        scene.paste("#fff5bb", (0, 0, *scene.size), glow)
    disk = Image.new("L", scene.size)
    mask = ImageDraw.Draw(disk)
    mask.ellipse((x - 8, y - 8, x + 8, y + 8), 255)
    if not light:
        mask.ellipse((x - 3, y - 10, x + 10, y + 3), 0)
    scene.paste("#fff8ce", (0, 0, *scene.size), disk)
    clouds = (
        [(0.018, 40), (0.212, 29), (0.31, 47), (0.532, 31), (0.68, 43), (0.89, 38)]
        if tall
        else [(0.018, 21), (0.26, 20), (0.57, 24), (0.695, 13), (0.89, 19)]
    )
    for u, y in clouds:
        x = round(u * width)
        tint = blend(
            blend(top, horizon, y / ((bands - 1) * step)), "#fff7ed", 0.83 if light else 0.12
        )
        for x0, x1, h in [(0, 39, 1), (6, 33, 2), (13, 24, 4), (16, 22, 5), (27, 31, 3)]:
            d.rectangle((x + x0, y - h, x + x1, y), tint)
        d.line((x - 6, y + 2, x + 12, y + 2), tint)
        d.line((x + 17, y + 2, x + 26, y + 2), tint)


# Preserve the point lists as rows so each mountain face is legible.
# fmt: off
def mountains(d, width, horizon, rock, light, tall):
    base, slope, rise = (18, 2.7, 1.46) if tall else (0, 2, 1)

    def ridge(points, color):
        d.polygon([(round(x * width / 247), round(base + y * slope)) for x, y in points], color)

    ridge(
        [(0, 13), (9, 16), (17, 10), (30, 19), (49, 13), (64, 20), (86, 10),
         (102, 20), (129, 12), (146, 18), (166, 9), (185, 20), (211, 12),
         (229, 18), (247, 10), (247, 32), (0, 32)],
        blend(rock, horizon, 0.63),
    )
    lit = blend(rock, horizon, 0.42)
    snow = blend(horizon, "#ffffff", 0.93 if light else 0.49)

    def peak(x, y):
        def face(points, color):
            d.polygon([(x + u, y + round(v * rise)) for u, v in points], color)

        face([(-67, 44), (-29, 19), (-21, 17), (-10, 7), (-6, 6), (0, 0), (8, 8),
              (14, 10), (24, 19), (33, 21), (65, 44)], rock)
        face([(-67, 44), (-29, 19), (-21, 17), (-10, 7), (-6, 6), (0, 0), (2, 6),
              (-7, 15), (-4, 14), (-17, 26), (-14, 20), (-30, 31), (-24, 24)], lit)
        face([(-21, 17), (-10, 7), (-6, 6), (0, 0), (8, 8), (14, 10), (18, 14), (9, 11),
              (5, 8), (7, 13), (1, 7), (-6, 15), (-4, 9), (-11, 14), (-9, 10)], snow)
        face([(0, 0), (8, 8), (14, 10), (18, 14), (9, 11), (5, 8), (7, 13),
              (1, 7), (-2, 10), (1, 4)], blend(snow, rock, 0.43))
        face([(6, 14), (15, 18), (19, 25)], lit)
        face([(-12, 13), (-23, 22), (-19, 17)], snow)

    peaks = ([(0.019, 52), (0.49, 43), (0.418, 31), (0.696, 49)] if tall else
             [(0.019, 25), (0.49, 19), (0.424, 9), (0.79, 21)])
    for u, y in peaks:
        peak(round(width * u), y)
    ridge(
        [(0, 21), (19, 17), (38, 22), (57, 19), (83, 25), (113, 17),
         (147, 23), (164, 20), (186, 23), (219, 15), (247, 22), (247, 32), (0, 32)],
        blend(rock, "#11214d", 0.14),
    )


def pine(d, x, y, shade, leaf, tip, small=False):
    d.rectangle((x - 1, y - 12, x + 1, y), shade)
    for level, r in enumerate((8, 6, 4) if small else (10, 8, 6, 4)):
        b = y - 4 - level * 6
        d.polygon([(x - r, b), (x, b - r - 5), (x + r, b), (x + 2, b - 1),
                   (x + 1, b + 1), (x - 3, b)], shade)
        d.polygon([(x - r, b - 2), (x, b - r - 6), (x + r, b - 2), (x + 2, b - 4),
                   (x + 4, b - 2), (x - 2, b - 3), (x - 2, b)], leaf)
        d.polygon([(x - r, b - 3), (x, b - r - 6), (x + r, b - 3), (x + 2, b - 6),
                   (x + 4, b - 4), (x, b - 6), (x - 3, b - 3), (x - 3, b - 5)], tip)


def broadleaf(d, x, y, shade, leaf, tip, small=False):
    d.rectangle((x - 2, y - 16, x + 2, y), shade)
    clusters = [(0, 12, 8), (-7, 14, 6), (7, 15, 7), (1, 18, 6),
                (6, 21, 5), (-5, 22, 7), (0, 26, 5)]
    for dx, dy, r in (clusters[:4] if small else clusters):
        u, v = x + dx, y - dy
        d.ellipse((u - r, v - r, u + r, v + r), shade)
        d.ellipse((u - r, v - r, u + r, v + r - 3), leaf)
        d.line((u - r + 1, v - 1, u - r + 3, v - 3), tip, 2)
        d.line((u - 2, v - r, u + 1, v - r), tip)
        d.point((u + 2, v - r + 2), tip)
# fmt: on


def cabin(d, x, rock, light, winter):
    dark = blend(rock, "#0d1d40", 0.64)
    wall = blend(rock, "#d68257", 0.45)
    roof = "#b3d8ee" if winter else "#ce5656"
    glass = "#99d5f4" if light else "#ffb452"
    d.rectangle((x - 10, 50, x + 10, 61), dark)
    d.rectangle((x - 9, 52, x + 9, 59), wall)
    d.rectangle((x - 2, 54, x + 2, 61), dark)
    d.point((x + 1, 57), glass)
    d.rectangle((x + 4, 40, x + 6, 46), dark)
    for i in range(8):
        w = 5 + i
        d.line((x - w, 44 + i, x + w, 44 + i), dark)
        d.line((x - w, 42 + i, x + w, 42 + i), roof)
    d.line((x - 11, 48, x + 11, 48), blend(roof, dark, 0.28))
    d.line((x - 5, 42, x + 5, 42), blend(roof, "#fff6e8", 0.46))
    for dx in (-7, 4):
        d.rectangle((x + dx, 54, x + dx + 3, 57), glass)
        d.line((x + dx, 54, x + dx + 3, 54), "#cceaff" if light else "#fffad3")
    for dx, y in [(6, 38), (7, 36), (10, 34)]:
        d.line((x + dx, y, x + dx + 2, y), blend(rock, "#fffefe", 0.45))


def meadow(d, size, ground, leaf, accent, season, rng):
    width, height = size
    bank = blend(ground, leaf, 0.33)
    d.rectangle((0, 62, width, height), ground)
    for x in range(0, width, 6):
        y = rng.randint(58, 62)
        d.rectangle((x, y, x + 10, 64), bank)
        d.rectangle((x, y, x + 8, y + 1), blend(bank, "#ffffff", 0.31))
    for _ in range(width // 4):
        x, y = rng.randrange(width), rng.randrange(65, height)
        d.line((x, y, x + rng.randrange(1, 8), y), blend(ground, leaf, 0.19))
    for x in range(5, width, 18):
        x += rng.randint(-3, 3)
        y = rng.randrange(67, height - 1)
        if season == "winter":
            d.line((x - 1, y, x + 1, y), accent)
            if x % 3:
                d.line((x, y - 1, x, y + 1), accent)
        elif season == "autumn":
            d.line((x - 2, y + 1, x + 2, y - 1), accent, 2)
            d.line((x - 1, y, x + 2, y), leaf)
        else:
            d.line((x - 2, y - 1, x, y + 1), bank)
            d.line((x + 2, y, x, y + 1), leaf)
            d.line((x, y - 2, x, y), accent)
            d.line((x - 1, y - 1, x + 1, y - 1), accent)


@lru_cache(maxsize=32)
def landscape(size, season, light, extra_sky):
    width, height = size
    scene = Image.new("RGB", size)
    d = ImageDraw.Draw(scene)
    top, horizon, rock, leaf, ground, accent = PALETTES[season][light]
    rng = Random(17)
    tall = extra_sky > 0
    sky(scene, d, top, horizon, light, tall)
    mountains(d, width, horizon, rock, light, tall)
    # Keep the trees, cabin and trail on the same native grid below either skyline.
    foreground = scene.crop((0, extra_sky, width, height))
    d = ImageDraw.Draw(foreground)
    heights = (5, 20) if tall else (4, 14)
    for y, color in [(51, blend(rock, leaf, 0.36)), (60, blend(rock, leaf, 0.76))]:
        for x in range(0, width + 7, 4):
            d.polygon([(x - 6, y + 5), (x, y - rng.randint(*heights)), (x + 6, y + 5)], color)
    winter = season == "winter"
    shade = blend(leaf, "#0d1e42", 0.54)
    tip = blend(leaf, accent if season != "summer" else "#8ae47b", 0.58 if light else 0.42)
    cabin(d, round(width * (0.403 if tall else 0.685)), rock, light, winter)
    tree = pine if winter else broadleaf
    distant = (
        [(0.034, 61), (0.135, 60), (0.255, 62), (0.508, 59), (0.58, 62), (0.959, 61)]
        if tall
        else [(0.034, 61), (0.16, 60), (0.28, 62), (0.49, 59), (0.817, 62), (0.959, 61)]
    )
    nearby = (
        [(0.117, 62), (0.274, 65), (0.742, 60), (0.607, 65)]
        if tall
        else [(0.134, 62), (0.307, 65), (0.46, 59), (0.844, 65)]
    )
    for u, y in distant:
        tree(d, round(width * u), y, shade, leaf, blend(tip, leaf, 0.4), small=True)
    for u, y in nearby:
        tree(d, round(width * u), y, shade, leaf, tip)
    meadow(d, foreground.size, ground, leaf, accent, season, rng)
    for x in (2, width - 3):
        tree(d, x, 69, shade, leaf, tip)
    scene.paste(foreground, (0, extra_sky))
    return scene, ground
