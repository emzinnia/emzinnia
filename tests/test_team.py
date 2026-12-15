import unittest

from PIL import Image, ImageChops

from config import ROOT, load_config
from pokemon import PokemonFetcher
from renderer.layout import Canvas
from renderer.team import party_layout, team


class Party(unittest.TestCase):
    def test_party_pixels_survive_foil_and_motion(self):
        config = load_config(ROOT / "fixtures/config.yaml")
        sprites = PokemonFetcher().get_team_sprites(config["pokemon_team"], True)
        card = Canvas({"season": "none", "hologram": {"opacity": 1}}, {}, False)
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
