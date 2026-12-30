<p align="center">
  <img src="assets/logo-banner.svg" alt="brand-builder" width="760" />
</p>

# brand-builder

An open-source [Agent Skill](https://agentskills.io) that takes a rough description of a
business and produces a complete, coherent brand: strategy, naming, voice, messaging, three
distinct logo directions, a full hand-built SVG logo kit, a colour palette with WCAG contrast
checks, typography with licence notes, and a self-contained HTML brand guideline - all held
in one **brand package** so any later session continues without re-asking.

One skill, one entry point. It adapts to whatever tools your agent actually has: with image
generation it builds mood boards and mockups (references only - master logos are always
pure-vector SVG); without it, it produces annotated boards and ready-to-paste image prompts.

MIT licensed. No third-party logos are included. Core package, audit, and guideline scripts use
Python 3 standard library only; `scripts/text_to_path.py` uses optional `fontTools` + `libharfbuzz`.

## Logo output

The repository's own identity is a real output of the same SVG-first approach: a hand-built,
outlined banner lockup and a square icon, both shipped as inspectable vector assets.

<p align="center">
  <img src="assets/logo-icon.svg" alt="Brand Builder generated logo icon" width="180" />
  <br />
  <em>Generated logo icon - pure SVG, ready for small-size use.</em>
</p>

<p align="center">
  <img src="assets/logo-banner.svg" alt="Brand Builder generated banner logo" width="760" />
  <br />
  <em>Generated banner lockup - the README hero artwork.</em>
</p>

## What it makes

```
<your-brand>/
  brand.yaml          # manifest - the queryable head
  strategy.md         # positioning, audience, competitors, vision, mission, values, personality
  verbal.md           # name, voice, messaging, tagline, story, vocabulary
  visual.md           # three directions, chosen direction, logo usage, colour, type, imagery
  assets/             # logo-primary/horizontal/stacked/symbol/mono/reversed/favicon.svg + palette.json + renders
  guideline.html      # generated, self-contained - opens offline, reads well on a phone
  audit.md            # (audit/redesign mode)
```

## Install

The skill is one folder and works with any agent that can read files:

- Point the agent at the folder and say: "Follow `brand-builder/SKILL.md` exactly."
- Keep `SKILL.md`, `references/`, `scripts/`, `assets/` and `tests/` together;
  the skill resolves them relative to its own folder.
- Client-specific install locations (e.g. Claude Code's skill folders) follow your
  client's convention - the file layout above is the only requirement.

Requirements: Python 3.8+ (standard library for core scripts). Optional: `fontTools` +
`libharfbuzz` for `scripts/text_to_path.py` wordmark outlining (including Thai); `cairosvg`,
`librsvg`, Inkscape, or Chromium for `scripts/render_png.py`; `playwright` or
`weasyprint` + `pdftocairo` for `scripts/screenshot.py`. Optional: your own reference-logo
library at `assets/library/` (never shipped with this skill - see `NOTICE.md`).

## Try it

Give your agent a messy brief and ask for a brand:

> "Build the brand for this: my family runs a small ceramics studio and we're finally opening
> a storefront. hand-thrown mugs and planters, mostly women 25-45, we sell at markets and on
> Instagram. we want warm and crafty but not twee. no name yet. budget is small."

The agent will create the package, ask at most five questions (or state assumptions), write
strategy -> verbal -> three logo directions (and stop for your choice), then build the kit and
the guideline. Regenerate and audit any time the package changes:

```bash
python3 brand-builder/scripts/text_to_path.py "Brand Name" --font /path/to/OFL-Font.ttf --size 72
python3 brand-builder/scripts/build_guideline.py your-brand/
python3 brand-builder/scripts/audit_package.py --package your-brand/
```

## Stage map

| Stage | Alone? | Output |
|---|---|---|
| Discovery | yes | package + `strategy.md` intake, assumptions |
| Strategy | yes | `strategy.md` |
| Verbal (naming, voice, messaging, tagline, story) | yes | `verbal.md` |
| Visual directions | - | three SVG directions + checkpoint (stops for your choice) |
| Kit | after choice | 7 SVGs (wordmarks outlined via `text_to_path.py`) + `palette.json` + renders |
| Guideline | yes | `guideline.html` |
| Critique / redesign | yes | `audit.md` or updated stages |

## Limits

- **No trademark clearance.** The agent can run prior-art and domain *checks* when it has
  network access, but that is not legal clearance. Get a professional search before a name
  goes to market.
- **No third-party logos shipped.** Reference libraries are trademarks; bring your own folder
  if you want shelf tests against real marks.
- **Colour in print is guidance only.** HEX/RGB are exact; CMYK/Pantone notes shift by
  substrate and press.
- **Wordmarks & non-Latin scripts:** `scripts/text_to_path.py` outlines installed OFL/free fonts
  (including Thai via HarfBuzz) into pure SVG `<path>` masters. Only fall back to a
  font-dependent file when no local licensed font for that script is installed.
- **Generated images are references, never masters.** What the skill generates and what it
  tested is always stated; what failed is reported, not hidden.
- Font licences are noted but must be confirmed by you before commercial use.

## Development & tests

```bash
python3 -m unittest discover -s tests -v
python3 scripts/audit_package.py --skill .
```

## Credits

Built on two MIT projects - logo craft and scripts reused from
[logo-design-skill](https://github.com/kaankiziltug/logo-design-skill); package architecture
and naming/voice concepts adapted from [brand-skills](https://github.com/cofoundy/brand-skills)
and its upstreams. Full notices in [NOTICE.md](NOTICE.md).

## Licence

MIT - see [LICENSE](LICENSE).
