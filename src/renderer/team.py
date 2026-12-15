from math import sin, tau

from PIL import Image

from .effects import backdrop, shimmer

GROUND = 152
MAX_LIFT = 8
MAX_HEIGHT = GROUND - MAX_LIFT
SHADOW_WIDTH = 96


def snap(value):
    """Stay on the 2px grid so half-size cards retain whole pixels."""
    return 2 * round(value / 2)


def fit_sprite(sprite, width):
    """Double whole pixels when they fit. Only shrink oversized custom art."""
    im = sprite.crop(sprite.getbbox())
    if im.width * 2 <= width and im.height * 2 <= MAX_HEIGHT:
        return im.resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
    im.thumbnail((width, MAX_HEIGHT), Image.Resampling.NEAREST)
    return im


def party_layout(sprites, width):
    """Let wide wings use spare space before falling back to equal slots."""
    if not sprites:
        return
    budget = width - 16 * len(sprites)
    party = [fit_sprite(s, budget) for s in sprites]
    if sum(max(SHADOW_WIDTH, im.width) for im in party) > budget:
        party = [fit_sprite(s, budget // len(sprites)) for s in sprites]
    slots = [max(SHADOW_WIDTH, im.width) for im in party]
    gap = (width - sum(slots)) / len(party)
    left = gap / 2
    for im, slot in zip(party, slots, strict=True):
        yield im, snap(left + (slot - im.width) / 2)
        left += slot + gap


def team(a, sprites, phase=None, *, origin=None, width=1072, height=184, radius=36):
    x, y = origin or (a.right, 36)
    a.box(x, y, width, height, radius, a.theme["team_box"])
    backdrop(a, x, y, width)
    shimmer(a, phase, x, y, width, height, radius)
    for i, (im, offset) in enumerate(party_layout(sprites, width)):
        cx = x + offset + im.width // 2
        hop = 0 if phase is None else max(0, sin(tau * (phase - i / len(sprites))))
        lift = snap(MAX_LIFT * hop**2)
        shadow = SHADOW_WIDTH // 2 - 1 - lift
        a.d.ellipse((cx - shadow, y + GROUND - 7, cx + shadow, y + GROUND + 5), a.track)
        top = min(GROUND - im.height, 112 - snap(im.height / 2))
        a.im.paste(im, (x + offset, y + top - lift), im)
