from datetime import date, timedelta
from math import cos, pi, sin
from typing import NamedTuple

from .layout import blend

MILESTONES = (
    ("total_stars", 50, "stars", "#ecb853"),
    ("total_commits", 100, "commits", "#69c798"),
    ("merged", 25, "merged", "#b68ff7"),
)


class BestDay(NamedTuple):
    index: int | None
    label: str
    value: str


def best_day(stats):
    """Choose the latest top score from exactly the days shown on the card."""
    days = stats["history"]
    xp, index = max(((n, i) for i, n in enumerate(days)), default=(0, None))
    if not xp:
        return BestDay(None, "Best day", "0 XP")
    last = date.fromisoformat(stats["generated_at"][:10])
    day = last - timedelta(days=len(days) - 1 - index)
    return BestDay(index, f"Best day · {day:%b} {day.day}", f"+{xp:,} XP")


def record_color(a):
    return "#924600" if a.light else "#ffda65"


def sparkle(a, x, y, *, compact=False):
    """Four-point gold spark centered on the record cell."""
    spans = (1, 3, 7, 3, 1) if compact else (1, 1, 3, 7, 3, 1, 1)
    for row, span in enumerate(spans):
        a.box(x - span, y - len(spans) + row * 2, span * 2, 2, 0, record_color(a))
    a.box(x - 1, y - 1, 2, 2, 0, "#fffbe3")


def stats(a):
    x = a.right + 32
    s = a.s
    a.text(
        x, 284, a.c.get("labels", {}).get("stats", "stats").upper(), 29, a.accent, True, width=440
    )
    for i, (key, label, tint) in enumerate(
        [
            ("total_stars", "stars", "star"),
            ("total_commits", "commits in " + s["generated_at"][:4], "commit"),
            ("total_prs", "pull requests", "pr"),
            ("total_issues", "issues", "issue"),
            ("contributions", "contributions · 365d", "contribution"),
        ]
    ):
        y = 344 + 62 * i
        a.box(x, y - 28, 7, 30, 3, a.theme.get(tint + "_color", a.accent))
        a.text(x + 129, y, f"{s[key]:,}", 40, a.fg, True, "r", 106)
        a.text(x + 154, y, label, 32, a.fg, width=340)


def progression(a):
    x = a.right
    s = a.s
    career = s["career"]
    level, xp = divmod(career, 1000)
    a.box(x, 642, 1072, 222, 30, a.panel)
    a.text(x + 30, 691, f"LV. {level + 1:02}", 34, a.accent, True, width=102)
    a.text(x + 148, 690, f"{career:,} career contributions", 28, a.fg, True, width=315)
    a.box(x + 30, 710, 430, 13, 6, a.track)
    if xp:
        a.box(x + 30, 710, max(2, round(0.43 * xp)), 13, 6, a.accent)
    a.text(x + 30, 756, f"{1000 - xp:,} XP to next level", 24, a.dim)
    for i, (key, step, label, color) in enumerate(MILESTONES):
        cx = x + 52 + i * 151
        value = s[key] // step * step
        a.d.polygon(
            [(cx + cos(j * pi / 3) * 23, 811 + sin(j * pi / 3) * 23) for j in range(6)],
            color if value else a.track,
        )
        a.d.polygon(
            [
                (
                    cx + cos(j * pi / 5 - pi / 2) * (15 if j % 2 == 0 else 7),
                    811 + sin(j * pi / 5 - pi / 2) * (15 if j % 2 == 0 else 7),
                )
                for j in range(10)
            ],
            a.panel,
        )
        a.text(cx + 32, 810, f"{value:,}+", 25, a.fg, True, width=84)
        a.text(cx + 32, 833, label, 21, a.dim)
    x += 505
    a.text(x, 688, "18 WEEKS", 23, a.dim, True)
    record = best_day(s)
    for i, n in enumerate(s["history"]):
        col, row = divmod(i, 7)
        if i == record.index:
            sparkle(a, x + col * 16 + 6, 711 + row * 18 + 7)
            continue
        a.box(
            x + col * 16,
            711 + row * 18,
            13,
            15,
            3,
            blend(a.panel, a.accent, min(1, 0.28 + n * 0.07)) if n else a.track,
        )
    for i, (label, value) in enumerate(
        [
            ("STREAK", str(s["streak"]) + " days"),
            ("ACTIVE PROJECTS", str(s["projects"])),
            (record.label.upper(), record.value),
        ]
    ):
        a.text(x + 317, 677 + i * 65, label, 20, a.dim, True)
        color = record_color(a) if i == 2 and record.index is not None else a.fg
        a.text(x + 317, 707 + i * 65, value, 28, color, True, width=178)
    a.ball(x + 524, 814, 23)
