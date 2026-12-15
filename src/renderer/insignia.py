"""Small original pixel motifs for the printed title and milestone pins."""

from .layout import blend

# Each level runs from the outline through the three enamel colors to a glint.
BALL = (
    "     11111     ",
    "   113333311   ",
    "  13553333331  ",
    " 1355333333331 ",
    " 1333333333331 ",
    "133333111332221",
    "133331555122221",
    "111111545111111",
    "144441555144441",
    "155544111444441",
    " 1555555544441 ",
    " 1555555444441 ",
    "  15554444441  ",
    "   114444411   ",
    "     11111     ",
)

STAR = (
    "       1       ",
    "      141      ",
    "      151      ",
    "     14541     ",
    "     14531     ",
    "111114543311111",
    " 1445543333331 ",
    "  14333333221  ",
    "   133333221   ",
    "   143333321   ",
    "   133323321   ",
    "  14332123321  ",
    "  13211 11231  ",
    "   11     11   ",
)

GEM = (
    "       1       ",
    "      151      ",
    "     14541     ",
    "    1455541    ",
    "   145344441   ",
    "  14533334441  ",
    " 1453333333441 ",
    "155333553332221",
    " 1443335333221 ",
    "  14433333221  ",
    "   144333221   ",
    "    1443221    ",
    "     14321     ",
    "      121      ",
    "       1       ",
)

WINGS = (
    "       1       ",
    "      151      ",
    "11   14541   11",
    "151  14341  151",
    "154111434111451",
    " 1543143413451 ",
    "  14314341341  ",
    "114331434133411",
    " 1543113113451 ",
    "  14321312341  ",
    "   132131231   ",
    "    1123211    ",
    "      121      ",
    "       1       ",
)


MARKS = {
    "star": (
        "    X    ",
        "    X    ",
        "   XXX   ",
        "XXXXXXXXX",
        " XXXXXXX ",
        "  XXXXX  ",
        "  XXXXX  ",
        " XX   XX ",
        " X     X ",
    ),
    "commit": (
        "         ",
        "         ",
        "   XXX   ",
        "  X   X  ",
        "XXX   XXX",
        "  X   X  ",
        "   XXX   ",
        "         ",
        "         ",
    ),
    "pr": (
        "XX   X   ",
        "XX  XX   ",
        " X XXXXX ",
        " X  XX X ",
        " X   X X ",
        " X     X ",
        " X     X ",
        "XX    XXX",
        "XX    XXX",
    ),
    "issue": (
        "  XXXXX  ",
        " X     X ",
        "X   X   X",
        "X   X   X",
        "X   X   X",
        "X       X",
        "X   X   X",
        " X     X ",
        "  XXXXX  ",
    ),
    "contribution": (
        "         ",
        "      XX ",
        "      XX ",
        "   XX XX ",
        "   XX XX ",
        "XX XX XX ",
        "XX XX XX ",
        "XX XX XX ",
        "         ",
    ),
}


def mark(a, x, y, name, color):
    for j, row in enumerate(MARKS[name]):
        for i, pixel in enumerate(row):
            if pixel == "X":
                a.box(x + i * 3, y + j * 3, 3, 3, 0, color)


def emblem(a, x, y, pattern, color, scale=4):
    colors = (
        "#172643",
        blend(color, "#47204a", 0.34),
        color,
        "#c6d7ee" if pattern is BALL else blend(color, "#ffffff", 0.5),
        "#fffef3",
    )
    left = x - len(pattern[0]) * scale // 2
    top = y - len(pattern) * scale // 2
    for row, line in enumerate(pattern):
        for col, pixel in enumerate(line):
            if pixel != " ":
                a.box(
                    left + col * scale, top + row * scale, scale, scale, 0, colors[int(pixel) - 1]
                )
