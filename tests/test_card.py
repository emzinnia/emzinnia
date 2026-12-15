import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from config import ROOT, load_config
from main import build
from pokemon import PokemonFetcher
from renderer import render
from renderer.stats import best_day


class Card(unittest.TestCase):
    def setUp(self):
        self.c = load_config(ROOT / "fixtures/config.yaml")
        self.s = json.loads((ROOT / "fixtures/stats.json").read_text())
        self.team = PokemonFetcher().get_team_sprites(self.c["pokemon_team"], True)

    def test_offline_failure_preserves_card(self):
        with (
            TemporaryDirectory() as temp,
            patch("network.requests.request", side_effect=AssertionError),
        ):
            path = Path(temp) / "stats.png"
            path.write_bytes(b"old")
            with self.assertRaises(ValueError):
                build(self.c | {"pokemon_team": ["absent"]}, self.s, Path(temp), True)
            self.assertEqual(path.read_bytes(), b"old")

    def test_progression(self):
        for career in (999, 1000):
            card = render(self.c, self.s | {"career": career}, self.team)
            values = [line[2] for line in card.lines]
            self.assertIn("LV. 01" if career == 999 else "LV. 02", values)
            self.assertIn(f"{1000 - career % 1000:,} XP to next level", values)

    def test_best_day_boundaries(self):
        stats = {"generated_at": "2025-01-01T00:00:00+00:00"}
        self.assertEqual(
            best_day(stats | {"history": [1234, 0, 1234, 5]}),
            (2, "Best day · Dec 31", "+1,234 XP"),
        )
        self.assertEqual(best_day(stats | {"history": [1]}), (0, "Best day · Jan 1", "+1 XP"))
        for days in ([], [0] * 126):
            self.assertEqual(best_day(stats | {"history": days}), (None, "Best day", "0 XP"))

    def test_best_day_matches_activity_grid(self):
        # Older caches can still contain a favorite. Only the visible history matters.
        stats = self.s | {"favorite": "Old value"}
        for style in ("modern", "hoenn", "sinnoh"):
            for light in (False, True):
                with self.subTest(style=style, light=light):
                    card = render(self.c | {"card_style": style}, stats, self.team, light)
                    values = [line.value.lower() for line in card.lines]
                    self.assertIn("best day · nov 12", values)
                    self.assertIn("+211 xp", values)
                    self.assertNotIn("old value", values)
                    # Nov 12 is the second square in column 14 of this snapshot.
                    if style == "modern":
                        center = (card.right + 505 + 13 * 16 + 6, 711 + 18 + 7)
                    else:
                        center = (552 + 381 + 13 * 14, 492 + 10)
                    self.assertEqual(card.im.getpixel(center), (255, 251, 227))

    def test_trainer_foil_follows_silhouette(self):
        from PIL import ImageChops

        from renderer.profile import trainer_sprite

        config = self.c | {"profile_style": "trainer"}
        plain = render(config | {"hologram": {"enabled": False}}, self.s, self.team)
        foil = render(
            config | {"hologram": {"apply_to_profile": True, "opacity": 1}}, self.s, self.team
        )
        sprite = trainer_sprite()
        x = plain.left + 210 - sprite.width // 2
        y = 414 - sprite.height
        delta = ImageChops.difference(plain.im, foil.im).crop((0, 0, plain.right, 900))
        self.assertIsNotNone(delta.getbbox())
        delta.paste(
            "black",
            (x, y, x + sprite.width, 414),
            sprite.getchannel("A").point(lambda p: 255 if p else 0),
        )
        self.assertIsNone(delta.getbbox())

    def test_legacy_profile(self):
        from PIL import ImageChops

        config = self.c.copy()
        config.pop("profile_style", None)
        legacy = render(config, self.s, self.team)
        portrait = render(config | {"profile_style": "portrait"}, self.s, self.team)
        trainer = render(config | {"profile_style": "trainer"}, self.s, self.team)
        self.assertIsNone(ImageChops.difference(legacy.im, portrait.im).getbbox())
        self.assertIsNotNone(ImageChops.difference(legacy.im, trainer.im).getbbox())

    def test_exports(self):
        from xml.etree import ElementTree

        from PIL import Image, ImageChops

        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            build(self.c, self.s, out, True)
            for name in ("stats", "stats-light"):
                with Image.open(out / (name + "-animated.png")) as image:
                    self.assertEqual(image.n_frames, 20)
                    first = image.copy()
                    image.seek(5)
                    self.assertIsNotNone(
                        ImageChops.difference(first, image).crop((550, 95, 610, 175)).getbbox()
                    )
                    self.assertIsNotNone(
                        ImageChops.difference(first, image).crop((650, 50, 750, 85)).getbbox()
                    )
                doc = ElementTree.parse(out / (name + ".svg"))
                self.assertEqual(doc.find("{*}image").get("image-rendering"), "pixelated")
                self.assertIn("TypeScript", [e.text for e in doc.findall(".//{*}text")])

    def test_seasons(self):
        self.assertEqual(
            len(
                {
                    render(self.c | {"season": season}, self.s, self.team)
                    .im.crop((500, 50, 680, 180))
                    .tobytes()
                    for season in ["spring", "summer", "autumn", "winter", "none"]
                }
            ),
            5,
        )

    def test_visual_baselines(self):
        from PIL import Image, ImageChops, ImageStat

        for light, name in [(False, "league"), (True, "reverse")]:
            card = render(self.c | {"layout": name}, self.s, self.team, light)
            actual = card.paint(card.im).resize((800, 450))
            with Image.open(ROOT / "tests" / (name + ".png")) as expected:
                diff = ImageChops.difference(expected, actual)
                for x in range(0, 800, 100):
                    for y in range(0, 450, 90):
                        with self.subTest(name=name, x=x, y=y):
                            self.assertLess(
                                max(ImageStat.Stat(diff.crop((x, y, x + 100, y + 90))).mean), 3
                            )

    def test_cached_sprite(self):
        from pokemon import sprite

        with (
            TemporaryDirectory() as tmp,
            patch("pokemon.ROOT", Path(tmp)),
            patch("pokemon.fetch") as request,
        ):
            request.return_value.json.return_value = {
                "sprites": {
                    "front_default": "https://raw.githubusercontent.com/PokeAPI/sprites/example.png"
                }
            }
            request.return_value.content = (ROOT / "fixtures/team/croagunk.png").read_bytes()
            first = sprite("example")
            self.assertEqual(first.tobytes(), sprite("example", True).tobytes())
            self.assertEqual(request.call_count, 2)
