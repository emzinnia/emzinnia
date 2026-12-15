from .handheld import Handheld
from .languages import languages
from .layout import Canvas
from .profile import profile
from .stats import progression, stats
from .team import team


def render(config, data, sprites, light=False, phase=None):
    a = Canvas(config, data, light)
    if config.get("card_style", "modern") != "modern":
        Handheld(a).draw(sprites, phase)
        return a
    profile(a)
    team(a, sprites, phase)
    stats(a)
    languages(a)
    progression(a)
    return a
