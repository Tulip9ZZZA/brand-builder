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
hand-built SVG); without it, it produces annotated boards and ready-to-paste image prompts.

MIT licensed. No third-party logos are included; scripts are dependency-free Python 3.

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

The skill is one folder. The verified method works with any agent that can read files:

- Point the agent at the folder and say: "Follow `brand-builder/SKILL.md` exactly."
- Keep `SKILL.md`, `references/`, `scripts/`, `assets/` and `tests/` together;
  the skill resolves them relative to its own folder.
- Client-specific install locations (e.g. Claude Code's skill folders) follow your
  client's convention - the file layout above is the only requirement.

Requirements: Python 3.8+ (standard library only). Optional but recommended: `cairosvg`
(`pip install cairosvg`) or any SVG renderer so the agent can render and look at its work.
Optional: your own reference-logo library at `assets/library/` (never shipped with this skill -
see `NOTICE.md`).

## Try it

Give your agent a messy brief and ask for a brand:

> "Build the brand for this: my family runs a small ceramics studio and we're finally opening
> a storefront. hand-thrown mugs and planters, mostly women 25-45, we sell at markets and on
> Instagram. we want warm and crafty but not twee. no name yet. budget is small."

The agent will create the package, ask at most five questions (or state assumptions), write
strategy → verbal → three logo directions (and stop for your choice), then build the kit and
the guideline. Then regenerate the guideline any time the package changes:

```bash
python3 brand-builder/scripts/build_guideline.py your-brand/
python3 brand-builder/scripts/audit_package.py --package your-brand/
```

## A real worked example

Test brief 1 (`tests/briefs/brief-1-software.md` - a deliberately messy brief for a
photographer scheduling tool) was run end to end by a fresh agent using only this skill.
What it produced in the documented run:

- **Strategy**: positioning sentence "For solo photographers, Sittings is the only booking
  studio that turns a DM into a booked, paid, and papered sitting" - with the competitor
  test applied (the sentence fails on Calendly's wall and on the DM's wall), a bullseye
  persona, first surfaces, refused clichés, and a signed-off-feel values list.
- **Naming**: the working title "Lumen Bookings" was killed with evidence (two live
  same-audience products named Lumen); "Sittings" chosen from finalists with real
  prior-art/domain checks recorded in `verbal.md`.
- **Three directions**: A "Held Hour" (arc + golden disc - recommended and chosen),
  B "Studio Stamp" (seal), C "Portrait Frame" - all built, audited, rendered.
- **Kit**: 7 hand-built SVGs (`logo-primary/horizontal/stacked/symbol/mono/reversed/favicon`),
  5-colour palette with 7 WCAG contrast pairs (all passing), icon set + webmanifest,
  renders at 512/64/16 px.
- **Guideline**: 53 KB self-contained HTML, zero external references, screenshots verified
  at desktop and 380 px.
- **Audits**: `audit_package` 0 fail / 0 warn; `svg_audit` 100/100 on kit masters; the
  availability table survived independent spot-checking (the killed "Lumen" name really is
  taken by photographer-tools).

## Stage map

| Stage | Alone? | Output |
|---|---|---|
| Discovery | yes | package + `strategy.md` intake, assumptions |
| Strategy | yes | `strategy.md` |
| Verbal (naming, voice, messaging, tagline, story) | yes | `verbal.md` |
| Visual directions | - | three SVG directions + checkpoint (stops for your choice) |
| Kit | after choice | 7 SVGs + `palette.json` + renders |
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
- **Non-Latin wordmarks** are delivered as symbol + licensed-font strategy (see
  `references/logo-craft.md`) unless the drawing agent can credibly construct the script.
- **Generated images are references, never masters.** What the skill generates and what it
  tested is always stated; what failed is reported, not hidden.
- Font licences are noted but must be confirmed by you before commercial use.

## Credits

Built on two MIT projects - logo craft and scripts reused from
[logo-design-skill](https://github.com/kaankiziltug/logo-design-skill); package architecture
and naming/voice concepts adapted from [brand-skills](https://github.com/cofoundy/brand-skills)
and its upstreams. Full notices in [NOTICE](NOTICE.md).

## Licence

MIT - see [LICENSE](LICENSE).

## Outlined typography & rendering

- `scripts/text_to_path.py`: converts free-licensed OFL fonts to pure SVG `<path>` outlines using `fontTools` + `libharfbuzz` (including Thai shaping) with an em-unit tracking guardrail (`abs(tracking) <= 1.0`).
- `scripts/render_png.py`: includes a native `librsvg-ctypes` backend and writes `<stem>-<size>.png` in `--out-dir` when `--size != 512` so 16px renders do not overwrite 512px masters.
- `scripts/screenshot.py`: falls back to `weasyprint` + `pdftocairo` when Playwright is unavailable.
