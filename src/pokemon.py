"""Prefer the supplied party, then validated disk cache, then PokeAPI."""

import re
from io import BytesIO
from pathlib import Path

from PIL import Image

from network import fetch

ROOT = Path(__file__).resolve().parents[1]


def identity(entry):
    item = {"name": entry} if isinstance(entry, str) else entry
    if (
        not isinstance(item, dict)
        or not isinstance(item.get("name"), str)
        or not re.fullmatch("[a-z0-9-]+", item["name"])
        or not isinstance(item.get("shiny", False), bool)
    ):
        raise ValueError("Expected a lowercase Pokémon slug and optional shiny boolean")
    return item["name"], item.get("shiny", False)


def sprite(entry, offline=False):
    name, shiny = identity(entry)
    filename = name + ("-shiny" if shiny else "") + ".png"
    supplied = ROOT / "fixtures/team" / filename
    path = ROOT / ".sprites" / filename
    for source in (supplied, path):
        if source.exists():
            try:
                with Image.open(source) as image:
                    return image.convert("RGBA")
            except OSError:
                if source == supplied:
                    raise
    if offline:
        raise ValueError(f"Missing offline sprite {filename}")
    data = fetch("https://pokeapi.co/api/v2/pokemon/" + name).json()
    url = data["sprites"]["front_shiny" if shiny else "front_default"]
    if not url or not url.startswith("https://raw.githubusercontent.com/PokeAPI/sprites/"):
        raise ValueError(f"Unavailable sprite for {filename}")
    image = Image.open(BytesIO(fetch(url).content)).convert("RGBA")
    if not image.getbbox():
        raise ValueError("Empty sprite")
    path.parent.mkdir(exist_ok=True)
    image.save(path)
    return image


class PokemonFetcher:
    def get_team_sprites(self, team, offline=False):
        return [sprite(member, offline) for member in team]
