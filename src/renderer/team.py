from math import sin, tau

from PIL import Image

from .effects import backdrop
from .layout import MODERN_PARTY

MAX_LIFT = 8


def snap(value):
    """Stay on the 2px grid so half-size cards retain whole pixels."""
    return 2 * round(value / 2)


def fit_sprite(sprite, width, height):
    """Double whole pixels when they fit. Only shrink oversized custom art."""
    im = sprite.crop(sprite.getbbox())
    if im.width * 2 <= width and im.height * 2 <= height:
        return im.resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
    im.thumbnail((width, height), Image.Resampling.NEAREST)
    return im


def shadow_width(im):
    return 124 if im.height > 200 else 96


def party_layout(sprites, panel):
    """Let wide wings use spare space before falling back to equal slots."""
    if not sprites:
        return
    budget = panel.width - 16 * len(sprites)
    height = panel.baseline - MAX_LIFT
    party = [fit_sprite(s, budget, height) for s in sprites]
    if sum(max(shadow_width(im), im.width) for im in party) > budget:
        party = [fit_sprite(s, budget // len(sprites), height) for s in sprites]
    slots = [max(shadow_width(im), im.width) for im in party]
    gap = (panel.width - sum(slots)) / len(party)
    left = gap / 2
    for im, slot in zip(party, slots, strict=True):
        yield im, snap(left + (slot - im.width) / 2)
        left += slot + gap


def team(a, sprites, phase=None, *, origin=None, panel=MODERN_PARTY):
    x, y = origin or (a.right, 36)
    shade = backdrop(a, x, y, panel, phase)
    baseline = y + panel.baseline
    for i, (im, offset) in enumerate(party_layout(sprites, panel)):
        cx = snap(x + offset + im.width // 2)
        hop = 0 if phase is None else max(0, sin(tau * (phase - i / len(sprites))))
        lift = snap(MAX_LIFT * hop**2)
        shadow = shadow_width(im) // 2 - lift
        for row, inset in enumerate((22, 10, 4, 0, 4, 10, 22)):
            half = shadow - inset
            a.box(cx - half, baseline - 8 + row * 2, half * 2, 2, 0, shade)
        top = min(baseline - im.height, baseline - 40 - snap(im.height / 2))
        a.im.paste(im, (x + offset, top - lift), im)
