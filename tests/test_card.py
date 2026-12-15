import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from config import ROOT, load_config
from main import build
from pokemon import PokemonFetcher
from renderer import render


class Card(unittest.TestCase):
    def setUp(self):
        self.c = load_config()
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
