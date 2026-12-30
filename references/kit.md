# The kit

Final production files for the chosen direction. Everything here is generated or hand-built,
audited, and rendered-before-shipping. Required files in `assets/` (exact names the audit and
guideline stages expect):

| File | What |
|---|---|
| `logo-primary.svg` | The main lockup (chosen direction, refined) |
| `logo-horizontal.svg` | Symbol + name side by side |
| `logo-stacked.svg` | Symbol above name |
| `logo-symbol.svg` | Symbol only (the 16 px / avatar / app-icon source) |
| `logo-mono.svg` | One colour (single hex), works everywhere |
| `logo-reversed.svg` | For dark/photo backgrounds |
| `favicon.svg` | Simplified small-size cut of the symbol |
| `palette.json` | Colours + declared contrast pairs (see below) |
| renders/ | PNG renders of every SVG at several sizes — proof you looked |

`export_variants.py` produces the mono/reversed/favicon/app-icon set from a final SVG; hand
correct what the automation can't (optical thinning of the reversed cut, simplified favicon).

## Order of work

1. **Refine the chosen direction**: final geometry, optical corrections, small-size cut,
   thinned reversed version. This is where the last 10% of quality lives — budget effort for
   it; "direction ≠ done". **Run the letter test on the final rendered wordmark** (not just
   the symbol): render at full size, look, and confirm every letter reads as intended — a
   bowl that closes at the wrong height turns a P into a D, and the audit script cannot
   catch that; only looking can.
2. **Colour**: 1–2 brand colours ideally. Ownable within the category (check the competitors'
   habits; if the category owns a colour, either claim a different one or earn the same one
   differently). Name colours in the brand's own world where it helps memory. Reproducibility:
   give HEX always; RGB for screens; note CMYK/Pantone as guidance only (values shift by
   substrate — say so rather than fake precision).
3. **Contrast pairs** — write `assets/palette.json`:

```json
{
  "colors": [
    {"name": "Teak", "hex": "#2F4A3C", "role": "brand primary"},
    {"name": "Paper", "hex": "#F3EFE6", "role": "background"},
    {"name": "Ink", "hex": "#1A1D1C", "role": "text"}
  ],
  "pairs": [
    {"fg": "Ink", "bg": "Paper", "min": 4.5},
    {"fg": "Paper", "bg": "Teak", "min": 3.0}
  ]
}
```

   The audit script computes WCAG ratios; body text must clear 4.5:1, large text / logo uses
   3.0:1. Fix colours that fail — do not weaken the threshold.
4. **Typography**: max two families. Every font: name, weights, licence (OFL/Apache/free-for-
   logo-use), where it lives (Google Fonts link or bundled source), fallback stack. If the
   brand deserves custom letterforms, say what was customised and why. Never recommend a font
   that is free to view but not free to use in a logo without saying it costs money.
5. **Imagery direction**: one paragraph on the photographic/illustration world (subject,
   light, treatment, what it must always avoid — stock clichés named), plus 2–3 example
   descriptions. If media generation is available, generate 2–4 reference boards and mark them
   REFERENCE ONLY (see `media-tools.md`); if not, write the ready-to-paste prompts into
   `visual.md` so the user can generate elsewhere.
6. **Usage rules** (`visual.md ## Logo usage`): clear space (define from a logo element, e.g.
   the height of the symbol's key feature), minimum sizes (px where it breaks), approved
   backgrounds, and 5–6 misuses that are actually likely (stretching, shadows, outline,
   busy backgrounds, unapproved colours, re-typing the wordmark).
7. **Audit everything, render everything, look:**

```bash
python3 scripts/text_to_path.py "<Name>" --font <ofl-font.ttf> --size 72   # default for wordmarks (incl. Thai)
python3 scripts/svg_audit.py assets/*.svg
python3 scripts/audit_package.py --package <pkg>
python3 scripts/render_png.py assets/*.svg --out-dir assets/renders --size 512
```

Fix every FAIL. Warnings: fix or justify in `visual.md ## Chosen`.

**When you fix a defect, fix every copy of it.** A letterform or geometry error usually
exists in every lockup and every direction file that shares the construction: grep the whole
package for the pattern (not just the kit), then regenerate EVERY derived artifact —
preview sheets, concept sheet, guideline, renders — because they embed copies. A fix that
stops at one file ships the defect in the other five.

## Handover (deliver independence, not dependency)

Present: the package path, one paragraph per file group, the regeneration commands
(`build_guideline.py`, `export_variants.py`), the licence notes, and the limits (no trademark
clearance; colour shifts in print; fonts the user must license locally if not OFL). The goal
is a brand the user can run without you: files that are named clearly, rules that fit on one
screen, and a tool that regenerates the guideline from the package.
