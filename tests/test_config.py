import unittest

from config import load_config, validate


class Config(unittest.TestCase):
    def test_invalid(self):
        for change in [
            {"theme": {"text": "red"}},
            {"pokemon_team": ["../bad"]},
            {"hologram": {"opacity": 2}},
            {"layout": "bad"},
            {"profile_style": "bad"},
            {"card_style": "bad"},
            {"languages": {"border": "false"}},
        ]:
            with self.subTest(change), self.assertRaises(ValueError):
                validate(load_config() | change)
