"""Standalone SVG with selectable text and an animated PNG companion."""

from base64 import b64encode
from html import escape
from io import BytesIO

from .card import render
from .typography import ASSETS, PIXEL_FONT, Line


def svg_text(line: Line):
    family = "DPPt" if line.pixel else "Source"
    weight = 700 if line.bold and not line.pixel else 400
    shadow = f' style="text-shadow:3px 3px {line.shadow}"' if line.shadow else ""
    return (
        f'<text x="{line.x}" y="{line.y}" font-family="{family},sans-serif" '
        f'font-size="{line.size}" font-weight="{weight}" fill="{line.color}"{shadow}>'
        f"{escape(line.value)}</text>"
    )


def svg(card):
    buffer = BytesIO()
    card.im.save(buffer, "PNG")
    image = b64encode(buffer.getvalue()).decode()
    styles = ""
    metadata = ""
    for bold, face in [(False, "Regular"), (True, "Bold")]:
        if any(not line.pixel and line.bold == bold for line in card.lines):
            data = b64encode((ASSETS / f"SourceSans3-{face}.otf").read_bytes()).decode()
            styles += f"@font-face{{font-family:Source;font-weight:{700 if bold else 400};src:url(data:font/otf;base64,{data})}}"
    if any(line.pixel for line in card.lines):
        data = b64encode(PIXEL_FONT.read_bytes()).decode()
        styles += f"@font-face{{font-family:DPPt;src:url(data:font/ttf;base64,{data})}}"
        notice = PIXEL_FONT.with_name("license_pokemon-dppt.txt").read_text(encoding="utf-8-sig")
        metadata = f"<metadata>{escape(notice.strip())}</metadata>"
    text = "".join(svg_text(line) for line in card.lines)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900">'
        f"<title>GitHub Trainer Card</title>{metadata}<style>{styles}</style>"
        '<image width="1600" height="900" image-rendering="pixelated" '
        f'href="data:image/png;base64,{image}"/>'
        f"<g>{text}</g></svg>"
    )


def animation(c, s, sprites, light, path):
    def frames():
        for n in range(20):
            card = render(c, s, sprites, light, n / 20)
            yield card.paint(card.im)

    sequence = frames()
    next(sequence).save(path, save_all=True, append_images=list(sequence), duration=100, loop=0)
