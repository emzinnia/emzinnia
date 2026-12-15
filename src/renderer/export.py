"""Standalone SVG with selectable text and an animated PNG companion."""

from base64 import b64encode
from html import escape
from io import BytesIO

from .card import render
from .typography import ASSETS


def svg(card):
    buffer = BytesIO()
    card.im.save(buffer, "PNG")
    image = b64encode(buffer.getvalue()).decode()
    styles = ""
    for weight, face in [(400, "Regular"), (700, "Bold")]:
        data = b64encode((ASSETS / f"SourceSans3-{face}.otf").read_bytes()).decode()
        styles += f"@font-face{{font-family:Source;font-weight:{weight};src:url(data:font/otf;base64,{data})}}"
    text = "".join(
        f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(value)}</text>'
        for x, y, value, size, color, bold in card.lines
    )
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" width="1600" height="900"><title>GitHub Trainer Card</title><style>{styles}</style><image width="1600" height="900" href="data:image/png;base64,{image}"/><g font-family="Source,sans-serif">{text}</g></svg>'


def animation(c, s, sprites, light, path):
    def frames():
        for n in range(20):
            card = render(c, s, sprites, light, n / 20)
            yield card.paint(card.im)

    sequence = frames()
    next(sequence).save(path, save_all=True, append_images=list(sequence), duration=100, loop=0)
