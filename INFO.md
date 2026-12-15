# GitHub Trainer Card

The [profile](README.md) uses the Sinnoh design with the trainer on the left (`layout: league`). All six Pokémon share the same 2× pixel scale, including Mega Diancie. Open the full-size card to see the mountain trail [by day](output/stats-light.png) or [at night](output/stats.png).

## Preview locally

Use Python 3.11 or later and uv. From the repository root, run the following commands to preview the supplied team without GitHub credentials.

```sh
uv sync --locked
uv run --locked src/main.py --preview
uv run --locked src/editor.py
```

Open [Trainer Card Studio](http://127.0.0.1:8765). Select a style to preview it, then click or tap the card to see the pixels at actual size. Style, layout and season controls override YAML when selected. Light preview changes the preview only. Download the validated YAML and replace `config.yaml` when ready. The editor never writes your changes automatically.

The preview uses a fixed snapshot from `fixtures/stats.json`, including the language percentages. It writes only to `output/preview/`. Changing the account or language exclusions requires a live build for updated numbers. Preview and editor use supplied or previously cached sprites only.

## Generate your card

- Run `uv run --locked src/main.py --gh` with a signed-in GitHub CLI, or set `GITHUB_ACCESS_TOKEN` in your environment or local `.env` and run `uv run --locked src/main.py`.
- The signed-in account must match `github_username`. The card includes aggregate data from accessible private repositories. Review the generated artifacts before sharing.
- Use `--config path/to/card.yaml` to try another configuration. Use `--cache` to reuse a matching live snapshot. The cache key includes account and language exclusions.
- Each build produces dark and light PNG, animated PNG and standalone SVG files. Open an SVG directly to select text. The README respects system color and reduced-motion preferences. The static dark PNG is the fallback.
- The [Generate Stats Card workflow](.github/workflows/generate-stats.yml) runs daily. It reads the repository secret `ACCESS_TOKEN` for statistics and uses the workflow token to commit outputs. To refresh the card after a change, choose **Actions → Generate Stats Card → Run workflow** on the default branch. The workflow checks the code and visual baselines before generating all six files. Failed API requests or rendering errors leave the previous cards in place.

## Customize

### Card styles

Choose a `card_style` in `config.yaml` or compare the designs in the running editor. The [Trainer Card gallery](https://bulbapedia.bulbagarden.net/wiki/Trainer_Card_(game)#Gallery) inspired the handheld designs.

| Card style | Appearance | Example |
| --- | --- | --- |
| [`sinnoh`](http://127.0.0.1:8765/?style=sinnoh&layout=league) | Blue frame, DPPt pixel lettering throughout, striped records and a separate badge case | [Dark preview](output/stats.png) |
| [`hoenn`](http://127.0.0.1:8765/?style=hoenn&layout=reverse) | Mint stripes, pixel headings and scores, Source Sans labels and greeting | [Light preview](tests/hoenn.png) |
| [`modern`](http://127.0.0.1:8765/?style=modern&layout=league) | Original rounded panels and Source Sans throughout | [Original preview](tests/league.png) |

Without `card_style`, the renderer uses Modern. Set `layout: reverse` for a trainer on the right or `layout: league` for a trainer on the left. The handheld styles use their own palettes and keep the configurable stat icon colors. Their ID is your public GitHub account number. Older cached stats omit the ID until the next live build.

### Trainer and party

Set `profile_style: trainer` in `config.yaml` to show the [full-body trainer sprite](src/assets/trainer.png). Use a transparent PNG facing right. The reverse layout automatically flips it toward the team. Set `profile_style: portrait` or omit the setting to use the [original portrait](src/assets/profile.png).

The supplied party comes from the original profile card. Choose one to six lowercase PokeAPI slugs. Use `{name: poochyena, shiny: true}` for a shiny variant. Live builds fetch additional sprites into `.sprites/`. You can also supply transparent PNGs in `fixtures/team/` named after the slug with an optional `-shiny` suffix.

The renderer trims transparent padding and doubles each pixel when there’s room. Sinnoh and Hoenn reserve 224 pixels of sprite height plus 8 pixels for the hop. Mega Diancie’s 110 × 109 sprite becomes 220 × 218, keeping the same pixel size as the rest of the party. Modern has a 144-pixel height limit, so she stays at her native size there.

Wide sprites can use spare space between teammates. If doubling would crowd the party, the renderer tries native size before shrinking oversized artwork. Scaling uses nearest-neighbor sampling, and the foil moves behind the team to preserve the sprites’ colors.

The party stands on a mountain trail by day in light mode and under a crescent moon in dark mode. Set `season` to `spring` for blossoms, `summer` for fireflies, `autumn` for falling leaves or `winter` for snow. The default `auto` follows northern hemisphere meteorological seasons using the snapshot month. Use `none` for a plain field. Set `hologram.enabled` to false to turn off the foil independently.

The Modern dark palette uses six-digit hex colors in `theme`. Light mode uses a separate high-contrast palette. Language bars scale to the leader by default. Turn off `languages.scale_bars` for a fixed 100% scale.

## How scoring works

- Each calendar contribution earns one XP. Every 1,000 career contributions advances one level. The heatmap covers the latest 126 days, oldest at top left, with seven days per column. A streak can continue through yesterday until today ends.
- Badges show completed steps of 50 stars, 100 calendar-year commit contributions and 25 merged pull requests. Each category lights one gold star in the handheld header when it reaches its first step. Stars cover owned repositories. Issues and pull requests are lifetime counts. The contribution total covers 365 UTC dates including today. Restricted contributions are never added separately to commits.
- A gold spark marks the **Best day** on the 18-week grid. The card shows the date and XP earned on the day with the most contributions. Ties go to the most recent date. A quiet grid shows 0 XP without a date or spark.
- Active projects are owned, non-fork, unarchived repositories pushed to in those 365 days.
- Language bars measure current bytes in owned non-fork repositories. Exclusions apply before ranking and calculating percentages. Only the top five appear, so visible values can total less than 100%.

## Checks

Run `uv run --locked python -m unittest`, `uv run --locked ruff check src tests` and `uv run --locked ruff format --check src tests`. Tests use fixed fixtures for the visual baselines so editing the active team does not change the expected images.

## Font credits

The pixel typeface is [Pokemon DPPt](https://fontstruct.com/fontstructions/show/1951915) by aztecwarrior28, licensed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The [font](src/assets/fonts/pokemon-dppt.ttf) and [original notice](src/assets/fonts/license_pokemon-dppt.txt) are unchanged from the [archived distribution](https://github.com/pagefaultgames/pokerogue/tree/fe7fe845/public/fonts). SVGs that use the font embed its attribution.
