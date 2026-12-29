# Guideline spec

The brand guideline is **generated**, not written: `scripts/build_guideline.py <package>`
turns the package into one self-contained HTML file. Same package in, same guideline out —
edit the package, regenerate, never hand-edit the HTML.

## What the generator reads

| Source | Sections used |
|---|---|
| `brand.yaml` | name, one-liner, tagline (header) |
| `visual.md` | `## Chosen`, `## Logo usage`, `## Colour`, `## Typography`, `## Imagery` |
| `assets/*.svg` | logo tiles — filenames containing `reversed`/`favicon`/`mono` render on dark tiles |
| `assets/palette.json` | swatches + contrast table (computed with WCAG ratios) |
| `strategy.md` | `## Positioning`, `## Audience`, `## Competitors`, `## Vision`, `## Mission`, `## Values`, `## Personality` |
| `verbal.md` | `## Voice`, `## Messaging`, `## Tagline`, `## Story`, `## Vocabulary`, `## Name` |

Missing sources are skipped — a half-built package still gets a correct half-guideline.
That is the point of generation: it works at every stage.

## Required behaviour of the output

- **Self-contained**: inline CSS, inline SVG, zero external requests (no CDN fonts, no remote
  images). Font references are names + links in text, not loaded assets.
- **Offline**: opens from `file://` with no network.
- **Responsive**: readable at 360 px width; the logo grid collapses to one column.
- **Honest footer**: "Generated from the brand package — regenerate instead of editing."
- After building, screenshot it (top and bottom) and check: header, logo tiles visible and
  correctly placed (reversed/favicon on dark), swatches match `palette.json`, contrast table
  present, no broken tiles, phone-width legibility.

```bash
python3 scripts/build_guideline.py <package>
python3 scripts/audit_package.py --package <package>   # flags external references if any
```

If a section looks wrong, fix the **stage file**, rerun the generator. The guideline is a view
of the package, never a second source of truth.
