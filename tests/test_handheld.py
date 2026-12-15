import json
import unittest
from itertools import product
from xml.etree import ElementTree

from PIL import Image, ImageChops, ImageStat

from config import ROOT, load_config
from pokemon import PokemonFetcher
from renderer import render
from renderer.export import svg
from renderer.typography import font


class HandheldCard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load_config(ROOT / "fixtures/config.yaml")
        cls.stats = json.loads((ROOT / "fixtures/stats.json").read_text())
        cls.team = PokemonFetcher().get_team_sprites(cls.config["pokemon_team"], True)

    def card(self, style, *, layout="reverse", light=False, phase=None, stats=None, **options):
        c = self.config | {"card_style": style, "layout": layout} | options
        return render(c, self.stats if stats is None else stats, self.team, light, phase)

    def test_style_baselines(self):
        for style, light in [("sinnoh", False), ("hoenn", True)]:
            card = self.card(style, light=light)
            actual = card.paint(card.im).resize((800, 450))
            with Image.open(ROOT / f"tests/{style}.png") as expected:
                diff = ImageChops.difference(expected, actual)
                for x, y in product(range(0, 800, 100), range(0, 450, 90)):
                    with self.subTest(style=style, x=x, y=y):
                        self.assertLess(
                            max(ImageStat.Stat(diff.crop((x, y, x + 100, y + 90))).mean), 3
                        )

    def test_records_and_moving_party(self):
        for style, light, layout in product(
            ("sinnoh", "hoenn"), (False, True), ("league", "reverse")
        ):
            with self.subTest(style=style, light=light, layout=layout):
                card = self.card(style, layout=layout, light=light, phase=0)
                values = [line.value for line in card.lines]
                self.assertIn("TypeScript", values)
                self.assertIn("LV. 20", values)
                self.assertIn("19,584 career XP", values)
                self.assertTrue(any("4407518" in value for value in values))
                self.assertTrue(any(line.pixel and "TRAINER" in line.value for line in card.lines))
                self.assertEqual(any(not line.pixel for line in card.lines), style == "hoenn")
                moving = self.card(style, layout=layout, light=light, phase=0.25)
                delta = ImageChops.difference(card.im, moving.im)
                x = 52 if layout == "reverse" else 560
                self.assertIsNotNone(delta.crop((x + 60, 740, x + 100, 815)).getbbox())
                delta.paste("black", (x, 588, x + 988, 840))
                self.assertIsNone(delta.getbbox())

    def test_diancie_at_double_size_even_at_the_top_of_her_hop(self):
        expected = self.team[-1].resize((220, 218), Image.Resampling.NEAREST)
        for style, layout, (phase, top) in product(
            ("sinnoh", "hoenn"), ("league", "reverse"), [(None, 602), (1 / 12, 594)]
        ):
            with self.subTest(style=style, layout=layout, phase=phase):
                card = self.card(style, layout=layout, phase=phase)
                x = (52 if layout == "reverse" else 560) + 752
                actual = card.im.crop((x, top, x + 220, top + 218))
                diff = ImageChops.difference(expected.convert("RGB"), actual)
                diff.paste("black", mask=ImageChops.invert(expected.getchannel("A")))
                self.assertIsNone(diff.getbbox())

    def test_legacy_cache_and_long_values(self):
        stats = self.stats | {
            "languages": [],
            "total_commits": 987654321,
            "career": 999999,
        }
        stats.pop("trainer_id")
        for style in ("sinnoh", "hoenn"):
            card = self.card(style, stats=stats, display_name="W" * 39, profile_style="portrait")
            self.assertFalse(any("ID No." in line.value for line in card.lines))
            self.assertIn("No matching languages", [line.value for line in card.lines])
            for line in card.lines:
                face = font(line.size, line.bold, line.pixel)
                self.assertGreaterEqual(line.x, 20)
                self.assertLessEqual(line.x + face.getlength(line.value), 1580)

    def test_stars_are_earned(self):
        for index, (key, step) in enumerate(
            [("total_stars", 50), ("total_commits", 100), ("merged", 25)]
        ):
            x = 512 + 54 * index
            low = self.card("sinnoh", stats=self.stats | {key: step - 1})
            high = self.card("sinnoh", stats=self.stats | {key: step})
            self.assertNotEqual(low.im.getpixel((x, 64)), high.im.getpixel((x, 64)))
            self.assertEqual(high.im.getpixel((x, 64)), (255, 203, 60))

    def test_selectable_svg(self):
        for style in ("sinnoh", "hoenn"):
            card = self.card(style, labels={"stats": "A & B"})
            doc = ElementTree.fromstring(svg(card))
            self.assertEqual(
                [t.text for t in doc.findall(".//{*}text")], [line.value for line in card.lines]
            )
            self.assertIn("DPPt", doc.find("{*}style").text)
