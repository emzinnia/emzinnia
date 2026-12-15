from math import sin, tau

from PIL import Image

from .effects import backdrop, shimmer


def team(a, sprites, phase=None):
    x = a.right
    a.box(x, 36, 1072, 184, 36, a.theme["team_box"])
    backdrop(a, phase)
    for i, sprite in enumerate(sprites):
        sprite = sprite.crop(sprite.getbbox())
        scale = min(1.3, 144 / max(sprite.size))
        im = sprite.resize(tuple(round(n * scale) for n in sprite.size), Image.Resampling.NEAREST)
        cx = x + round((i + 0.5) * 1072 / len(sprites))
        lift = 0 if phase is None else round(8 * max(0, sin(tau * (phase - i / len(sprites)))) ** 2)
        a.d.ellipse((cx - 47 + lift, 181, cx + 47 - lift, 193), a.track)
        a.im.paste(im, (cx - im.width // 2, min(188 - im.height, 148 - im.height // 2) - lift), im)
    shimmer(a, phase)
