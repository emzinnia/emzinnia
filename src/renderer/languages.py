from language_colors import GITHUB_LANGUAGE_COLORS

from .layout import blend


def languages(a):
    x = a.right + 586
    a.text(
        x,
        284,
        a.c.get("labels", {}).get("languages", "languages").upper(),
        29,
        a.accent,
        True,
        width=445,
    )
    opts = a.c.get("languages", {})
    rows = a.s["languages"]
    if not rows:
        a.text(x, 360, "No matching languages", 29, a.dim)
    for i, (name, pct) in enumerate(rows):
        y = 334 + 63 * i
        color = GITHUB_LANGUAGE_COLORS.get(name) or a.accent
        a.text(x, y, name, 30, a.fg, width=322)
        a.text(x + 448, y, f"{pct:.1f}%", 28, a.fg, True, "r")
        w = max(
            3, round(448 * pct / ((rows[0][1] or 100) if opts.get("scale_bars", True) else 100))
        )
        a.box(x, y + 10, 448, 11, 5, a.track)
        a.box(x, y + 10, w, 11, 5, color)
        if opts.get("gradient"):
            for j in range(5, w - 5):
                a.d.line((x + j, y + 10, x + j, y + 20), blend(color, a.accent, j / w))
        if opts.get("border"):
            a.d.rounded_rectangle(
                (x, y + 10, x + w - 1, y + 20), 5, outline=a.theme["language_bar_border"]
            )
