from .languages import languages
from .layout import Canvas
from .profile import profile
from .stats import progression, stats
from .team import team


def render(config, data, sprites, light=False, phase=None):
    a = Canvas(config, data, light)
    profile(a)
    team(a, sprites, phase)
    stats(a)
    languages(a)
    progression(a)
    return a
