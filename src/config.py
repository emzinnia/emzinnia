"""Validate the same configuration for the CLI and local editor."""

import re
from pathlib import Path

import yaml

from pokemon import identity

ROOT = Path(__file__).resolve().parents[1]


def validate(c):
    if (
        not isinstance(c, dict)
        or not isinstance(c.get("github_username"), str)
        or not re.fullmatch("[A-Za-z0-9-]{1,39}", c["github_username"])
    ):
        raise ValueError("Invalid github_username")
    if not isinstance(c.get("pokemon_team"), list) or not 1 <= len(c["pokemon_team"]) <= 6:
        raise ValueError("Choose 1–6 team members")
    for entry in c["pokemon_team"]:
        identity(entry)
    for k in ("theme", "languages", "hologram", "labels"):
        if not isinstance(c.get(k, {}), dict):
            raise ValueError(f"Invalid {k}")
    for k, v in c.get("theme", {}).items():
        if not isinstance(v, str) or not re.fullmatch("#[0-9a-fA-F]{6}", v):
            raise ValueError(f"Invalid color {k}")
    for key in ("blurb", "excluded_languages"):
        values = c.get(key, [])
        if not isinstance(values, list) or any(not isinstance(x, str) for x in values):
            raise ValueError(f"Invalid {key}")
    for v in [c.get("display_name", c["github_username"]), *c.get("labels", {}).values()]:
        if not isinstance(v, str) or not v.strip() or len(v) > 40:
            raise ValueError("Use 1–40 characters for names and labels")
    for group, keys in (
        ("languages", ("scale_bars", "gradient", "border")),
        ("hologram", ("enabled", "apply_to_profile")),
    ):
        for k in keys:
            if not isinstance(c.get(group, {}).get(k, False), bool):
                raise ValueError(f"Invalid {group}.{k}")
    opacity = c.get("hologram", {}).get("opacity", 0.15)
    if type(opacity) not in (int, float) or not 0 <= opacity <= 1:
        raise ValueError("Opacity must be 0–1")
    if c.get("layout", "league") not in ("league", "reverse"):
        raise ValueError("Invalid layout")
    if c.get("card_style", "modern") not in ("modern", "sinnoh", "hoenn"):
        raise ValueError("Choose modern, sinnoh or hoenn for card_style")
    if c.get("profile_style", "portrait") not in ("portrait", "trainer"):
        raise ValueError("Choose trainer or portrait for profile_style")
    if c.get("season", "auto") not in ("auto", "spring", "summer", "autumn", "winter", "none"):
        raise ValueError("Invalid season")
    return c


def load_config(path=ROOT / "config.yaml"):
    return validate(yaml.safe_load(Path(path).read_text()))
