import unittest

from PIL import Image, ImageChops

from config import ROOT, load_config
from pokemon import PokemonFetcher
from renderer.effects import backdrop
from renderer.layout import HANDHELD_PARTY, MODERN_PARTY, Canvas
from renderer.team import party_layout, team


class Party(unittest.TestCase):
    def test_party_pixels_survive_foil_and_motion(self):
        config = load_config(ROOT / "fixtures/config.yaml")
        sprites = PokemonFetcher().get_team_sprites(config["pokemon_team"], True)
        card = Canvas({"season": "winter", "hologram": {"opacity": 1}}, {}, False)
        for panel in (HANDHELD_PARTY, MODERN_PARTY):
            layout = list(party_layout(sprites, panel))
            for frame in [None, *range(20)]:
                phase = None if frame is None else frame / 20
                team(card, sprites, phase, origin=(0, 0), panel=panel)
                for i, (source, (im, x)) in enumerate(zip(sprites, layout, strict=True)):
                    with self.subTest(panel=panel, frame=frame, member=i):
                        # Only the compact Modern panel needs Diancie at native size.
                        scale = 1 if panel == MODERN_PARTY and i == 5 else 2
                        self.assertEqual(im.size, (source.width * scale, source.height * scale))
                        self.assertEqual(x % 2, 0)
                        expected = source.resize(im.size, Image.Resampling.NEAREST)
                        mask = expected.getchannel("A")
                        rgb = expected.convert("RGB")
                        for lift in range(0, 9, 2):
                            bottom = panel.baseline - lift
                            actual = card.im.crop((x, bottom - im.height, x + im.width, bottom))
                            diff = ImageChops.difference(rgb, actual)
                            if not Image.composite(diff, Image.new("RGB", im.size), mask).getbbox():
                                break
                        else:
                            self.fail("Sprite moved off the grid or its colors changed")

    def field(self, season, *, light=False, phase=None, month=12, foil=True, panel=HANDHELD_PARTY):
        card = Canvas(
            {"season": season, "hologram": {"enabled": foil}},
            {"generated_at": f"2026-{month:02d}-01T00:00:00Z"},
            light,
        )
        backdrop(card, 60, 60, panel, phase)
        return card.im.crop((60, 60, 60 + panel.width, 60 + panel.height))

    def test_pixel_landscapes_loop_and_keep_their_grid(self):
        nearest = Image.Resampling.NEAREST
        for panel in (HANDHELD_PARTY, MODERN_PARTY):
            size = panel.width, panel.height
            for season in ("winter", "spring", "summer", "autumn"):
                for light in (False, True):
                    with self.subTest(size=size, season=season, light=light):
                        start = self.field(season, light=light, phase=0, panel=panel)
                        frame = self.field(season, light=light, phase=0.5, panel=panel)
                        end = self.field(season, light=light, phase=1, panel=panel)
                        self.assertEqual(start.tobytes(), end.tobytes())
                        self.assertNotEqual(start.tobytes(), frame.tobytes())
                        small = frame.resize((size[0] // 2, size[1] // 2), nearest)
                        self.assertEqual(small.resize(size, nearest).tobytes(), frame.tobytes())

    def test_calendar_and_independent_foil(self):
        for month, season in [
            (2, "winter"),
            (3, "spring"),
            (6, "summer"),
            (9, "autumn"),
            (12, "winter"),
        ]:
            with self.subTest(month=month):
                automatic = self.field("auto", month=month)
                self.assertEqual(automatic.tobytes(), self.field(season).tobytes())
                self.assertNotEqual(
                    self.field(season, foil=False, phase=0).tobytes(),
                    self.field(season, foil=False, phase=0.5).tobytes(),
                )
        plain = self.field("none", foil=False)
        self.assertEqual(
            len(plain.crop((12, 12, plain.width - 12, plain.height - 12)).getcolors()), 1
        )
        self.assertNotEqual(plain.tobytes(), self.field("none").tobytes())

    def test_crowded_party_and_oversized_custom_sprites(self):
        for panel, limit in [(HANDHELD_PARTY, 224), (MODERN_PARTY, 144)]:
            for size in [(90, 47), (400, 320), (20, 180), (300, 10)]:
                sprite = Image.new("RGBA", size, "blue")
                for count in range(1, 7):
                    with self.subTest(panel=panel, size=size, count=count):
                        party = list(party_layout([sprite] * count, panel))
                        self.assertEqual(len(party), count)
                        self.assertEqual(len({im.size for im, x in party}), 1)
                        end = 0
                        for im, x in party:
                            self.assertGreaterEqual(x, end)
                            self.assertLessEqual(im.height, limit)
                            end = x + im.width
                        self.assertLessEqual(end, panel.width)
                        self.assertEqual(sprite.size, size)
