"""Trainer ID, records, badge case and party strip for the handheld styles."""

from .insignia import BALL, GEM, STAR, WINGS, emblem, mark
from .language_colors import GITHUB_LANGUAGE_COLORS
from .layout import HANDHELD_PARTY, blend
from .profile import draw_profile_art, wrap_blurb
from .stats import MILESTONES, best_day, record_color, sparkle
from .team import team
from .typography import font

WHITE = "#fafcff"
NAVY = "#10284f"


def plate(a, x, y, w, h, color, step=4):
    """Two square steps at each corner, aligned to the card's pixel grid."""
    a.box(x + step * 2, y, w - step * 4, h, 0, color)
    a.box(x + step, y + step, w - step * 2, h - step * 2, 0, color)
    a.box(x, y + step * 2, w, h - step * 4, 0, color)


class Handheld:
    def __init__(self, a):
        self.a = a
        self.hoenn = a.c["card_style"] == "hoenn"
        self.edge = "#14474f" if self.hoenn else "#142956"
        self.ribbon = "#13726d" if self.hoenn else "#3055a0"
        self.trim = "#a4ebce" if self.hoenn else "#88d4ff"
        self.accent = "#48dfba" if self.hoenn else "#69ceff"
        self.ink = "#14364a" if a.light else "#f3faff"
        self.secondary = "#375771" if a.light else "#bed6f4"
        self.paper = (
            ("#e6fff3" if self.hoenn else "#eef8ff")
            if a.light
            else ("#143a42" if self.hoenn else "#192e53")
        )
        self.stripe = blend(self.paper, self.ribbon, 0.10 if a.light else 0.28)
        self.line = blend(self.paper, self.trim if not a.light else self.ribbon, 0.27)
        self.number = ("#116a6a" if self.hoenn else "#265a9b") if a.light else self.accent
        self.wide, self.trainer = (44, 1068) if a.c.get("layout") == "reverse" else (552, 44)

    def frame(self, x, y, w, h, fill):
        a = self.a
        plate(a, x, y, w, h, self.edge, 6)
        plate(a, x + 4, y + 4, w - 8, h - 8, blend(self.trim, WHITE, 0.5), 5)
        plate(a, x + 8, y + 8, w - 16, h - 16, fill, 4)

    def label(self, x, y, value, width):
        self.a.text(
            x,
            y,
            value,
            30 if self.hoenn else 48,
            self.ink,
            self.hoenn,
            width=width,
            pixel=not self.hoenn,
        )

    def hoenn_shell(self):
        a = self.a
        a.d.rectangle((0, 0, 1599, 899), self.edge)
        plate(a, 6, 6, 1588, 888, "#93afaf", 12)
        plate(a, 12, 12, 1576, 876, "#f0fff4", 10)
        plate(a, 20, 20, 1560, 860, self.ribbon, 9)
        for y in range(48, 856, 12):
            a.box(20, y, 1560, 5, 0, "#268480")
        a.box(20, 114, 1560, 542, 0, self.paper)
        for y in range(114, 650, 12):
            a.box(20, y, 1560, 4, 0, blend(self.paper, self.ribbon, 0.09))
        a.box(44, 34, 456, 68, 0, self.edge)
        a.box(48, 38, 448, 60, 0, "#75dcf3")
        emblem(a, 86, 68, BALL, "#f45056", 3)
        a.text(138, 86, "TRAINER CARD", 64, NAVY, pixel=True)
        if a.s.get("trainer_id") is not None:
            a.text(
                550,
                82,
                f"ID No. {a.s['trainer_id']}",
                48,
                WHITE,
                pixel=True,
                shadow=self.edge,
                width=340,
            )
        a.text(962, 82, f"TRAINER SINCE  {a.s['since']}", 48, WHITE, pixel=True, shadow=self.edge)
        self.stars(1386, 66)

    def stars(self, x, y):
        for i, (key, step, _, _) in enumerate(MILESTONES):
            color = "#ffcb3c" if self.a.s[key] >= step else "#7990af"
            emblem(self.a, x + i * 54, y, STAR, color, 3)

    def sinnoh_shell(self):
        a = self.a
        a.d.rectangle((0, 0, 1599, 899), self.edge)
        plate(a, 4, 4, 1592, 892, self.trim, 12)
        plate(a, 10, 10, 1580, 880, WHITE, 10)
        plate(a, 16, 16, 1568, 868, self.ribbon, 8)
        plate(a, 22, 22, 1556, 856, self.edge, 7)
        top = blend(self.ribbon, self.trim, 0.57 if a.light else 0.19)
        bottom = blend(self.ribbon, self.edge, 0.06 if a.light else 0.65)
        plate(a, 26, 26, 1548, 848, bottom, 6)
        for y in range(102, 850, 4):
            color = blend(top, bottom, (y - 102) / 748)
            a.box(26, y, 1548, 4, 0, color)
            if y % 8 == 0:
                a.box(26, y, 1548, 2, 0, tuple(min(255, v + 6) for v in color))
        plate(a, 26, 26, 1548, 82, self.ribbon, 6)
        for j in range(3):
            x = 662 + 38 * j
            a.d.polygon(
                [(x, 104), (x + 52, 26), (x + 76, 26), (x + 24, 104)],
                blend(self.ribbon, self.trim, 0.22 + 0.20 * j),
            )
        a.box(26, 104, 1548, 8, 0, self.edge)
        a.box(26, 104, 1548, 4, 0, self.trim)
        emblem(a, 86, 64, BALL, "#f45056")
        a.text(144, 83, "TRAINER'S CARD", 64, WHITE, pixel=True, shadow=self.edge)
        self.stars(512, 64)
        a.text(838, 79, f"TRAINER SINCE  {a.s['since']}", 48, WHITE, pixel=True, shadow=self.edge)
        if a.s.get("trainer_id") is not None:
            plate(a, 1198, 36, 344, 58, self.edge)
            a.text(1222, 79, "ID No.", 48, self.trim, pixel=True)
            a.text(1516, 80, a.s["trainer_id"], 48, WHITE, align="r", width=200, pixel=True)

    def records(self):
        a = self.a
        s = a.s
        x = self.wide
        for left, key in [(x, "stats"), (x + 512, "languages")]:
            if self.hoenn:
                a.box(left + 16, 136, 460, 44, 0, self.ribbon)
                if key == "stats":
                    for i in range(5):
                        a.box(left + 16, 231 + i * 49, 460, 3, 0, self.line)
            else:
                self.frame(left, 128, 492, 310, self.paper)
                plate(a, left + 8, 136, 476, 48, self.ribbon)
                a.box(left + 8, 164, 476, 20, 0, self.ribbon)
                for row in [1, 3]:
                    a.box(left + 8, 184 + 49 * row, 476, 49, 0, self.stripe)
            a.text(
                left + 28,
                173,
                a.c.get("labels", {}).get(key, key).upper(),
                48,
                WHITE,
                width=438,
                pixel=True,
                shadow=self.edge,
            )
        fields = [
            ("total_stars", "Stars", "star"),
            ("total_commits", "Commits · " + s["generated_at"][:4], "commit"),
            ("total_prs", "Pull requests", "pr"),
            ("total_issues", "Issues", "issue"),
            ("contributions", "Contributions · 365d", "contribution"),
        ]
        for i, (key, label, tint) in enumerate(fields):
            y = 209 + 49 * i
            color = a.theme.get(tint + "_color", self.accent)
            mark(a, x + 24, y - 13, tint, blend(color, self.edge, 0.4) if a.light else color)
            self.label(x + 66, y + (11 if self.hoenn else 13), label, 286)
            a.text(x + 462, y + 13, f"{s[key]:,}", 48, self.ink, align="r", width=100, pixel=True)

    def languages(self):
        a = self.a
        x = self.wide + 512
        rows = a.s["languages"]
        opts = a.c.get("languages", {})
        if not rows:
            self.label(x + 28, 254, "No matching languages", 410)
        for i, (name, pct) in enumerate(rows):
            y = 209 + 49 * i
            self.label(x + 28, y + (3 if self.hoenn else 5), name, 302)
            a.text(x + 464, y + 5, f"{pct:.1f}%", 48, self.ink, align="r", width=104, pixel=True)
            color = GITHUB_LANGUAGE_COLORS.get(name) or self.accent
            span = 436
            w = round(span * pct / ((rows[0][1] or 100) if opts.get("scale_bars", True) else 100))
            start = x + 28
            if not a.light:
                color = blend(color, WHITE, 0.19)
            if opts.get("border"):
                a.box(start - 2, y + 12, span + 4, 10, 0, a.theme["language_bar_border"])
            a.box(start, y + 14, span, 6, 0, self.line)
            if pct > 0:
                w = max(1, w)
                a.box(start, y + 14, w, 6, 0, color)
                if opts.get("gradient"):
                    for j in range(w):
                        a.box(start + j, y + 14, 1, 6, 0, blend(color, self.accent, j / w))
                a.box(start, y + 14, w, 2, 0, blend(color, WHITE, 0.35))

    def experience(self):
        a = self.a
        x = self.wide
        s = a.s
        self.frame(x, 450, 1004, 120, self.paper)
        level, xp = divmod(s["career"], 1000)
        a.text(x + 28, 491, f"LV. {level + 1:02}", 48, self.number, width=126, pixel=True)
        a.text(
            x + 330,
            488,
            f"{s['career']:,} career XP",
            32,
            self.ink,
            align="r",
            width=178,
            pixel=True,
        )
        a.box(x + 28, 498, 302, 24, 2, self.edge)
        a.box(x + 32, 502, 294, 16, 0, self.line)
        length = round(294 * xp / 1000)
        if length:
            a.box(x + 32, 502, length, 16, 0, "#17b793")
            a.box(x + 32, 502, length, 6, 0, "#68ffbd")
        a.text(x + 28, 552, f"{1000 - xp:,} XP to next level", 32, self.secondary, pixel=True)
        for div in (352, 650):
            a.box(x + div, 464, 3, 92, 0, self.line)
        a.text(x + 376, 482, "ACTIVITY · 18 WEEKS", 32, self.secondary, pixel=True)
        record = best_day(s)
        for i, n in enumerate(s["history"]):
            col, row = divmod(i, 7)
            if i == record.index:
                sparkle(a, x + 381 + col * 14, 492 + row * 10, compact=True)
                continue
            tone = blend(self.paper, self.number, min(1, 0.42 + n * 0.06)) if n else self.line
            a.box(x + 376 + col * 14, 488 + row * 10, 11, 8, 0, tone)
        for i, (label, value) in enumerate(
            [
                ("Streak", f"{s['streak']} days"),
                ("Active projects", s["projects"]),
                (record.label, record.value),
            ]
        ):
            y = 484 + i * 34
            a.text(
                x + 674,
                y,
                label,
                26 if self.hoenn else 32,
                self.secondary,
                width=192,
                pixel=not self.hoenn,
            )
            a.text(
                x + 978,
                y,
                value,
                32,
                record_color(a) if i == 2 and record.index is not None else self.ink,
                align="r",
                width=104 if i == 2 else 134,
                pixel=True,
            )

    def identity(self):
        a = self.a
        x = self.trainer
        cx = x + 244
        if self.hoenn:
            a.box(x + 18, 204, 452, 4, 0, self.line)
            field = self.paper
        else:
            self.frame(x, 128, 488, 516, self.paper)
            field = blend(self.paper, self.ribbon, 0.21)
            for y in range(208, 540, 8):
                a.box(x + 8, y, 472, 8, 0, field)
                a.box(x + 8, y, 472, 3, 0, self.stripe)
        ink = self.line
        a.d.ellipse((cx - 144, 228, cx + 144, 516), ink)
        a.box(cx - 146, 364, 292, 16, 0, field)
        a.d.ellipse((cx - 72, 300, cx + 72, 444), ink, field, 16)
        a.d.ellipse((cx - 104, 502, cx + 104, 526), self.line)
        draw_profile_art(a, cx, bottom=518, height=300, backdrop=False)
        name = a.c.get("display_name", a.c["github_username"])
        colors = (
            ["#ff8279", "#ffb85f", "#ffdd69", "#7beba2", "#76caff", "#c399ff", "#fc8cca"]
            if not a.light
            else ["#c5324c", "#af5316", "#885c00", "#14734c", "#2459af", "#7643ca", "#b53964"]
        )
        size = 80
        while size > 20 and font(size, pixel=True).getlength(name) > 436:
            size -= 1
        pos = cx - font(size, pixel=True).getlength(name) / 2
        for i, ch in enumerate(name):
            a.text(
                pos,
                194,
                ch,
                size,
                colors[i % len(colors)],
                pixel=True,
                shadow=WHITE if a.light else NAVY,
            )
            pos += font(size, pixel=True).getlength(ch)
        a.box(x + 8, 540, 472, 4, 0, ink)
        for i, (key, step, label, color) in enumerate(MILESTONES):
            value = a.s[key] // step * step
            left = x + 26 + 154 * i
            emblem(a, left + 30, 589, (STAR, GEM, WINGS)[i], color if value else "#8798b3")
            a.text(left + 68, 584, f"{value:,}+", 32, self.ink, width=78, pixel=True)
            a.text(
                left + 68,
                615,
                label,
                22 if self.hoenn else 28,
                self.secondary,
                width=81,
                pixel=not self.hoenn,
            )

    def message(self):
        a = self.a
        x = self.trainer
        self.frame(x, 660, 488, 188, self.paper)
        pixel = not self.hoenn
        lines, size = wrap_blurb(
            a.c.get("blurb", []),
            434,
            162,
            32 if pixel else 25,
            pixel=pixel,
            spacing=0 if pixel else 2,
        )
        for i, line in enumerate(lines):
            a.text(
                x + 24,
                754 + (i - (len(lines) - 1) / 2) * (size if pixel else size + 2) + size * 0.28,
                line,
                size,
                self.ink,
                width=434,
                pixel=pixel,
            )
        if lines and font(size, pixel=pixel).getlength(lines[-1]) < 408:
            for j in range(4):
                a.box(x + 440 + j * 4, 816 + j * 4, 28 - 8 * j, 4, 0, "#f65562")

    def draw(self, sprites, phase):
        a = self.a
        if self.hoenn:
            self.hoenn_shell()
        else:
            self.sinnoh_shell()
        a.text(800, 869, a.s["generated_at"][:10] + "  UTC", 28, WHITE, align="m", pixel=True)
        self.identity()
        self.records()
        self.languages()
        self.experience()
        self.message()
        panel = HANDHELD_PARTY
        self.frame(self.wide, 580, panel.width + 16, panel.height + 16, self.paper)
        a.theme["team_box"] = self.stripe
        a.track = self.line
        team(a, sprites, phase, origin=(self.wide + 8, 588), panel=panel)
