from PIL import Image, ImageDraw, ImageOps

from .typography import ASSETS, font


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
    portrait = ImageOps.fit(Image.open(ASSETS / "profile.png").convert("RGB"), (228, 228))
    mask = Image.new("L", portrait.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 227, 227), 56, 255)
    a.box(x - 118, 174, 236, 236, 60, a.accent)
    a.im.paste(portrait, (x - 114, 178), mask)
    a.box(x - 210, 452, 420, 288, 32, a.panel)
    a.d.polygon([(x - 22, 454), (x, 430), (x + 22, 454)], a.panel)
    for size in range(29, 15, -1):
        lines = []
        for paragraph in a.c.get("blurb", []):
            line = ""
            for word in paragraph.split():
                if line and font(size).getlength(line + " " + word) > 360:
                    lines.append(line)
                    line = ""
                line = (line + " " + word).strip()
            lines.append(line)
        if len(lines) * (size + 6) <= 248:
            break
    else:
        raise ValueError("Shorten the blurb")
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
