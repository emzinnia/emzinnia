from functools import lru_cache

from PIL import Image, ImageDraw, ImageOps

from .effects import profile_foil
from .layout import blend
from .typography import ASSETS, font


@lru_cache(maxsize=2)
def trainer_sprite(height=252):
    with Image.open(ASSETS / "trainer.png") as source:
        sprite = source.convert("RGBA")
    # Ignore near-invisible edge noise when centering the full silhouette.
    bounds = sprite.getchannel("A").point(lambda p: p if p >= 8 else 0).getbbox()
    return ImageOps.contain(sprite.crop(bounds), (height, height), Image.Resampling.BOX)


def trainer_backdrop(a, x):
    background = a.theme["background"]
    tint = blend(background, a.accent, 0.115 if a.light else 0.17)
    a.d.ellipse((x - 108, 181, x + 108, 397), fill=tint)
    a.d.line((x - 108, 289, x + 108, 289), background, 10)
    a.d.ellipse((x - 53, 236, x + 53, 342), fill=tint, outline=background, width=10)
    a.d.ellipse((x - 77, 401, x + 77, 421), a.track)


def draw_profile_art(a, x, *, bottom=414, height=252, backdrop=True):
    if a.c.get("profile_style") == "trainer":
        art = trainer_sprite(height)
        if a.c.get("layout") == "reverse":
            art = ImageOps.mirror(art)
        position = (x - art.width // 2, bottom - art.height)
        mask = art.getchannel("A")
        if backdrop:
            trainer_backdrop(a, x)
    else:
        art = ImageOps.fit(Image.open(ASSETS / "profile.png").convert("RGB"), (228, 228))
        mask = Image.new("L", art.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, 227, 227), 56, 255)
        center = bottom - height // 2 + 4
        a.box(x - 118, center - 118, 236, 236, 60, a.accent)
        position = (x - 114, center - 114)
    a.im.paste(art, position, mask)
    profile_foil(a, position, mask)


def profile(a):
    x = a.left + 210
    a.text(x, 70, "hello, i'm", 30, a.dim, False, "m")
    name = a.c.get("display_name", a.c["github_username"])
    size = 68
    while font(size, True).getlength(name) > 406 and size > 14:
        size -= 1
    colors = (
        ["#ff717a", "#ffaf59", "#ffda63", "#72d595", "#65b5ff", "#ae90ff", "#f483bd"]
        if not a.light
        else ["#c83e4c", "#b75810", "#967000", "#128053", "#166fba", "#7650ce", "#bc3579"]
    )
    pos = x - sum(font(size, True).getlength(ch) for ch in name) / 2
    for i, ch in enumerate(name):
        a.text(pos, 146, ch, size, colors[i % 7], True)
        pos += font(size, True).getlength(ch)
    draw_profile_art(a, x)
    a.box(x - 210, 452, 420, 288, 32, a.panel)
    a.d.polygon([(x - 22, 454), (x, 430), (x + 22, 454)], a.panel)
    lines, size = wrap_blurb(a.c.get("blurb", []), 360, 248, 29)
    for i, line in enumerate(lines):
        a.text(
            x,
            596 + (i - (len(lines) - 1) / 2) * (size + 6) + size * 0.34,
            line,
            size,
            a.fg,
            False,
            "m",
            360,
        )
    a.text(x, 806, f"TRAINER SINCE  {a.s['since']}", 28, a.accent, True, "m")
    a.text(x, 847, a.s["generated_at"][:10] + "  ·  UTC", 23, a.dim, False, "m")


def wrap_blurb(paragraphs, width, height, max_size, *, pixel=False, spacing=6):
    for size in range(max_size, 15, -1):
        lines = []
        for paragraph in paragraphs:
            line = ""
            for word in paragraph.split():
                if line and font(size, pixel=pixel).getlength(line + " " + word) > width:
                    lines.append(line)
                    line = ""
                line = (line + " " + word).strip()
            lines.append(line)
        if len(lines) * (size + spacing) <= height:
            return lines, size
    raise ValueError("Shorten the blurb")
