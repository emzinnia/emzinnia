from math import sin, tau

from PIL import Image

from .effects import backdrop, shimmer


def team(a, sprites, phase=None, *, origin=None, width=1072, height=184, radius=36):
    x, y = origin or (a.right, 36)
    a.box(x, y, width, height, radius, a.theme["team_box"])
    backdrop(a, x, y, width)
    for i, sprite in enumerate(sprites):
        sprite = sprite.crop(sprite.getbbox())
        scale = min(1.3, 144 / max(sprite.size))
        im = sprite.resize(tuple(round(n * scale) for n in sprite.size), Image.Resampling.NEAREST)
        cx = x + round((i + 0.5) * width / len(sprites))
        lift = 0 if phase is None else round(8 * max(0, sin(tau * (phase - i / len(sprites)))) ** 2)
        a.d.ellipse((cx - 47 + lift, y + 145, cx + 47 - lift, y + 157), a.track)
        a.im.paste(
            im, (cx - im.width // 2, y + min(152 - im.height, 112 - im.height // 2) - lift), im
        )
    shimmer(a, phase, x, y, width, height, radius)
