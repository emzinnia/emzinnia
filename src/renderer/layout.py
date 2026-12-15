from typing import NamedTuple

from PIL import Image, ImageColor, ImageDraw

from .typography import Lettering

DARK = dict(
    background="#1a1b27",
    header_box="#24283b",
    team_box="#24283b",
    text="#e3eaff",
    secondary="#8792bf",
    accent="#7aa2f7",
    language_bar_border="#ffffff",
)
LIGHT = dict(
    background="#edf2ff",
    header_box="#ffffff",
    team_box="#dbe6ff",
    text="#202943",
    secondary="#53617e",
    accent="#3254ab",
    language_bar_border="#233557",
)


class PartyPanel(NamedTuple):
    width: int
    height: int
    baseline: int
    radius: int


MODERN_PARTY = PartyPanel(1072, 184, 152, 36)
HANDHELD_PARTY = PartyPanel(988, 252, 232, 12)


def blend(a, b, t):
    a = ImageColor.getrgb(a) if isinstance(a, str) else a
    b = ImageColor.getrgb(b) if isinstance(b, str) else b
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b, strict=True))


class Canvas(Lettering):
    def __init__(self, c, s, light):
        super().__init__()
        self.c = c
        self.s = s
        self.light = light
        self.theme = DARK | c.get("theme", {})
        if light:
            self.theme.update(LIGHT)
        self.fg = self.theme["text"]
        self.dim = self.theme["secondary"]
        self.accent = self.theme["accent"]
        self.panel = self.theme["header_box"]
        self.track = blend(self.panel, self.dim, 0.25)
        self.im = Image.new("RGB", (1600, 900), self.theme["background"])
        self.d = ImageDraw.Draw(self.im)
        self.d.rounded_rectangle((2, 2, 1597, 897), 40, outline=self.accent, width=5)
        self.left, self.right = (1140, 40) if c.get("layout") == "reverse" else (40, 488)

    def box(self, x, y, w, h, r, color):
        self.d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, color)

    def ball(self, x, y, r):
        self.d.ellipse((x - r, y - r, x + r, y + r), outline=self.accent, width=4)
        self.d.line((x - r, y, x + r, y), self.accent, width=4)
        self.d.ellipse((x - 8, y - 8, x + 8, y + 8), self.panel, self.accent, width=4)
