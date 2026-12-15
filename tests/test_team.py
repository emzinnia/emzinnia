import unittest

from PIL import Image, ImageChops

from config import ROOT, load_config
from pokemon import PokemonFetcher
from renderer.effects import backdrop
from renderer.layout import Canvas
from renderer.team import party_layout, team


class Party(unittest.TestCase):
    def test_party_pixels_survive_foil_and_motion(self):
        config = load_config(ROOT / "fixtures/config.yaml")
        sprites = PokemonFetcher().get_team_sprites(config["pokemon_team"], True)
        card = Canvas({"season": "winter", "hologram": {"opacity": 1}}, {}, False)
        for width in (988, 1072):
            layout = list(party_layout(sprites, width))
            for frame in [None, *range(20)]:
                phase = None if frame is None else frame / 20
                team(card, sprites, phase, origin=(0, 0), width=width)
                for i, (source, (im, x)) in enumerate(zip(sprites, layout, strict=True)):
                    with self.subTest(width=width, frame=frame, member=i):
                        # Mega Diancie is already 109px tall. The other five fit at 2x.
                        scale = 1 if i == 5 else 2
                        self.assertEqual(im.size, (source.width * scale, source.height * scale))
                        self.assertEqual(x % 2, 0)
                        expected = source.resize(im.size, Image.Resampling.NEAREST)
                        mask = expected.getchannel("A")
                        rgb = expected.convert("RGB")
                        for lift in range(0, 9, 2):
                            bottom = 152 - lift
                            actual = card.im.crop((x, bottom - im.height, x + im.width, bottom))
                            diff = ImageChops.difference(rgb, actual)
                            if not Image.composite(diff, Image.new("RGB", im.size), mask).getbbox():
                                break
                        else:
                            self.fail("Sprite moved off the grid or its colors changed")

    def field(self, season, *, light=False, phase=None, month=12, foil=True, size=(988, 172)):
        card = Canvas(
            {"season": season, "hologram": {"enabled": foil}},
            {"generated_at": f"2026-{month:02d}-01T00:00:00Z"},
            light,
        )
        backdrop(card, 60, 60, *size, 12, phase)
        return card.im.crop((60, 60, 60 + size[0], 60 + size[1]))

    def test_pixel_landscapes_loop_and_keep_their_grid(self):
        nearest = Image.Resampling.NEAREST
        for size in ((988, 172), (1072, 184)):
            for season in ("winter", "spring", "summer", "autumn"):
                for light in (False, True):
                    with self.subTest(size=size, season=season, light=light):
                        start = self.field(season, light=light, phase=0, size=size)
                        frame = self.field(season, light=light, phase=0.5, size=size)
                        end = self.field(season, light=light, phase=1, size=size)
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
        self.assertEqual(len(plain.crop((12, 12, 976, 160)).getcolors()), 1)
        self.assertNotEqual(plain.tobytes(), self.field("none").tobytes())

    def test_crowded_party_and_oversized_custom_sprites(self):
        for size in [(90, 47), (400, 320), (20, 180), (300, 10)]:
            sprite = Image.new("RGBA", size, "blue")
            for count in range(1, 7):
                with self.subTest(size=size, count=count):
                    party = list(party_layout([sprite] * count, 988))
                    self.assertEqual(len(party), count)
                    self.assertEqual(len({im.size for im, x in party}), 1)
                    end = 0
                    for im, x in party:
                        self.assertGreaterEqual(x, end)
                        self.assertLessEqual(im.height, 144)
                        end = x + im.width
                    self.assertLessEqual(end, 988)
                    self.assertEqual(sprite.size, size)
