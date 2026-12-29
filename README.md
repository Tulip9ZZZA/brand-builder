<div align="center">
  <img src="assets/brand-builder-mark.svg" alt="Brand Builder mark" width="120" />
  <h1>Brand Builder</h1>
  <p><strong>Turn a rough business brief into a coherent brand package your next agent session can continue.</strong></p>
  <p>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-171A2B.svg" alt="MIT License"></a>
    <a href="https://agentskills.io"><img src="https://img.shields.io/badge/format-Agent%20Skill-FF7657.svg" alt="Agent Skill"></a>
    <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.8%2B-3776AB.svg" alt="Python 3.8 or newer"></a>
  </p>
</div>

Brand Builder is an open-source [Agent Skill](https://agentskills.io) for building a brand from a messy starting point. It connects positioning, naming, voice, messaging, visual direction, and a hand-built SVG logo kit into one portable **brand package**.

The workflow adapts to the tools available to the agent. If image generation is available, it can create mood boards and mockups as references. Master logos remain hand-built SVG files; without image generation, the skill falls back to annotated boards and ready-to-paste prompts.

## What you get

A completed brand package has a predictable structure:

```text
<your-brand>/
├── brand.yaml          # manifest and artifact flags
├── strategy.md         # positioning, audience, competitors, values
├── verbal.md           # name, voice, messaging, tagline, story
├── visual.md           # directions, chosen system, colour, type, imagery
├── assets/             # SVG logo kit, palette, icons, and renders
├── guideline.html      # generated, self-contained brand guideline
└── audit.md            # critique/redesign findings when applicable
```

The full build runs through discovery, strategy, verbal identity, three visual directions, a user checkpoint, the selected logo kit, and a generated guideline. Individual stages can also be run independently.

## Quick start

Brand Builder is a folder-based skill. Copy or symlink the directory containing `SKILL.md`, `references/`, and `scripts/` into the skill directory used by your agent client.

```bash
git clone https://github.com/Tulip9ZZZA/brand-builder.git
cd brand-builder
```

Requirements:

- Python 3.8 or newer
- Standard-library Python only for the core scripts
- Optional: `cairosvg` or another SVG renderer so the agent can inspect logo work

Then point your agent at `SKILL.md` and provide a brief such as:

> Build the brand for a small ceramics studio opening its first storefront. We want warm and crafted, but not twee.

The agent will create a package, state assumptions or ask a small number of high-value questions, develop strategy and verbal identity, then present three visual directions before building the final kit.

## Regenerate and audit a package

Once a package exists, the generated guideline and audit can be refreshed directly:

```bash
python3 scripts/build_guideline.py path/to/your-brand/
python3 scripts/audit_package.py --package path/to/your-brand/
```

Useful logo checks include:

```bash
python3 scripts/svg_audit.py path/to/your-brand/assets/*.svg
python3 scripts/render_png.py path/to/your-brand/assets/*.svg \
  --out-dir path/to/your-brand/renders --size 512
```

## Stage map

| Stage | Output |
| --- | --- |
| Discovery | Package manifest, intake, assumptions |
| Strategy | Positioning, audience, competitors, vision, mission, values, personality |
| Verbal | Name, voice, messaging, tagline, story, vocabulary |
| Visual directions | Three distinct SVG directions and a checkpoint before the kit |
| Kit | Primary, horizontal, stacked, symbol, monochrome, reversed, and favicon SVGs plus palette and renders |
| Guideline | Self-contained `guideline.html` that works offline and responds to small screens |
| Critique / redesign | `audit.md` and updated stages when improving an existing brand |

## Design principles

- Positioning before pixels.
- One clear idea per mark.
- Hand-built SVG masters only: no live text, rasters, or filters.
- Test at small sizes, in one colour, reversed, and against category references.
- Treat generated images as references, never as logo masters.
- Record what was tested, what was skipped, and what still needs human review.

## Repository map

- [`SKILL.md`](SKILL.md) — operating instructions and stage workflow
- [`references/`](references/) — discovery, strategy, verbal, visual, craft, kit, and guideline guidance
- [`scripts/`](scripts/) — dependency-light package, audit, SVG, rendering, and guideline utilities
- [`tests/`](tests/) — evaluation scenarios and deliberately messy briefs
- [`NOTICE`](NOTICE) — upstream attribution and licensing notes

## Development and validation

The project has no third-party runtime dependencies. Before opening a pull request, run the relevant checks for any changed scripts or references:

```bash
python3 -m compileall -q scripts
python3 scripts/audit_package.py --help
python3 scripts/svg_audit.py --help
git diff --check
```

For changes to the package format or generated output, run the commands in **Regenerate and audit a package** against a representative package and include the result in the pull request description.

## Limits and responsible use

- Brand Builder does not provide trademark clearance. Have a qualified professional perform a clearance search before launch.
- No third-party logos are shipped. Bring your own reference library if you want shelf tests against real marks.
- HEX/RGB values are exact; print colour conversions vary with substrate and press.
- Non-Latin wordmarks may be delivered as a symbol plus a licensed-font strategy unless the drawing agent can credibly construct the script.
- Font licences must be confirmed before commercial use.

## Credits

The project builds on MIT-licensed work from [logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) and adapts package architecture and naming/voice concepts from [brand-skills](https://github.com/cofoundy/brand-skills). See [`NOTICE`](NOTICE) for the full attribution record.

## License

MIT — see [`LICENSE`](LICENSE).
