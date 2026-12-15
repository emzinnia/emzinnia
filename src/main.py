"""Build the trainer card from a verified snapshot or GitHub."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from dotenv import load_dotenv

from config import ROOT, load_config
from github_stats import GitHubStats
from pokemon import PokemonFetcher
from renderer import render
from renderer.export import animation, svg


def build(c, s, directory, offline=False):
    sprites = PokemonFetcher().get_team_sprites(c["pokemon_team"], offline)
    directory.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=directory) as tmp:
        stage = Path(tmp)
        for light, name in [(False, "stats"), (True, "stats-light")]:
            card = render(c, s, sprites, light)
            card.paint(card.im).save(stage / (name + ".png"))
            (stage / (name + ".svg")).write_text(svg(card))
            animation(c, s, sprites, light, stage / (name + "-animated.png"))
        for path in stage.iterdir():
            path.replace(directory / path.name)


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preview", action="store_true", help="Render offline to output/preview")
    mode.add_argument("--cache", action="store_true", help="Reuse the last matching live snapshot")
    mode.add_argument("--gh", action="store_true", help="Use the signed-in GitHub CLI")
    parser.add_argument("--config", default=ROOT / "config.yaml")
    args = parser.parse_args()
    c = load_config(args.config)
    out = ROOT / "output"
    cache = out / "stats_cache.json"
    key = [c["github_username"], c.get("excluded_languages", [])]
    if args.preview:
        s = json.loads((ROOT / "fixtures/stats.json").read_text())
        out = out / "preview"
    elif args.cache:
        saved = json.loads(cache.read_text())
        if saved.get("key") != key:
            raise ValueError("Run a fresh build for this account and exclusions")
        s = saved["stats"]
    else:
        load_dotenv(ROOT / ".env")
        s = GitHubStats(key[0], cli=args.gh).get_all_stats(key[1])
    build(c, s, out, args.preview)
    if not args.preview and not args.cache:
        cache.write_text(json.dumps({"key": key, "stats": s}))
    print(f"Built {out} using data from {s['generated_at']}")


if __name__ == "__main__":
    main()
