# Logo craft

Hand-building marks in SVG so they survive 16 px, one colour, and a decade. A logo is an
identifier, not an explanation: simple, distinctive, relevant, built with craft that is
invisible when done right and glaring when not.

## Mark types (choose deliberately; explore at least two across the directions)

| Type | Best when | Watch out |
|---|---|---|
| Wordmark | The name is distinctive; verbal-first brands | Generic type in an unmodified font — give the letterforms one ownable move |
| Letterform / monogram | Long names, small surfaces, heritage | Reads as generic initials unless the construction carries an idea |
| Pictorial | A concrete symbol the brand can own (rebus of the name) | Literalism — the product drawn is the product category's cliché |
| Abstract | Owned system, big-picture brands; the "empty vessel" that gains meaning | Nothing to hold onto on day one — needs the brand around it to pour meaning in |
| Emblem | Craft, badges, community, heritage | Dies at 16 px unless there is a simplified cut |
| Combination | Most small brands: symbol + name | Two elements competing; lock relative sizes and spacing |
| System | Brands that talk a lot (campaigns, sub-brands) | Needs discipline — a loose system reads as inconsistency |

A new abstract mark has no meaning on day one — meaning is poured in by everything the brand
does. Judge marks on endurance, not launch splash. Memory beats prettiness: memorable wins.

## Construction discipline

- Canvas: `viewBox="0 0 256 256"` for symbols; lockups keep height 256. Solid black on white
  first, colour later.
- Build from primitives and arcs; use exact angles (0/15/30/45/60/90°); keep radii and stroke
  widths consistent; few anchors, each curve doing one job.
- Negative space is drawn with real holes (`fill-rule="evenodd"` or subtracted paths) — never
  white shapes painted on top (they break on photo backgrounds and in one-colour).
- **No `<text>` in finished files.** Letterforms are paths. (Exploration may use `<text>` but
  flag it and never ship it.) Every final SVG has `<title>`.
- Save iterations (`concept-a-v1.svg`, `-v2.svg`) instead of overwriting — comparisons are how
  form improves.
- Add `<title>` and keep file names semantic: `logo-primary.svg`, `logo-horizontal.svg`,
  `logo-stacked.svg`, `logo-symbol.svg`, `logo-mono.svg`, `logo-reversed.svg`,
  `favicon.svg` — the kit, audit and guideline stages all expect these names.

## Optical refinement (where AI-drawn marks usually fail)

- **Overshoot**: round and pointed forms overshoot the baseline/cap by ~1–3% so they *look*
  the same size as flat forms.
- **Bone effect**: rounded strokes look thinner than straight ones at equal weight — bump them.
- **Horizontals** read heavier than verticals — thin horizontal strokes slightly.
- **Optical centre**: centre slightly above geometric centre for symbols that "sit" low.
- **Reversed/thin versions**: thin strokes gain weight on dark backgrounds — thin the reversed
  cut.
- **Near-miss angles**: 0.3–3° off a clean angle read as mistakes, not style. Snap them
  (`svg_audit.py` flags them).

## The letter test and junction test (when the mark touches type)

1. Every modified letter must still read as that letter at first glance — if the K reads as an
   h, revise; cleverness never buys legibility.
2. Inspect every stroke junction: no accidental notches, slivers, lumps or ink traps where
   strokes meet.

## Testing loop (run at least twice; fixes between runs)

```bash
python3 scripts/svg_audit.py <svgs>          # geometry, text, rasters, complexity
python3 scripts/preview_sheet.py <svgs> --refs-industry <industry> -o preview.html
python3 scripts/render_png.py <svgs> --out-dir renders --size 512   # then LOOK
```

Then check, in order:

- **Scale**: the idea survives 16–24 px; gaps and strokes are big enough; else simplify or add
  a small-size cut (a compact monogram where the lockup can't be read at real size).
- **One colour**: does the mark work with colour removed entirely? Colour may enhance a
  concept, never rescue one.
- **Reversed**: thin-weight check on dark; knockouts become holes.
- **Readings**: mirror it, rotate 180°, squint — check for unintended shapes or words.
- **Shelf test**: next to 3–4 real competitors at the same size; if your eye doesn't land on
  yours, you designed for comfort. (20-logo swap test logic: if the category's marks could
  swap unnoticed, that's the unclaimed space — leave it, don't add to it.)
- **Aesthetic gate vs idea gate**: pass both, separately. A 30–50-year-old-brand moodboard
  placement is the gold standard for the aesthetic gate: if it belongs there, form is sound.
- **Peer test**: next to 3–4 exemplary marks of the same technique, yours should look equally
  resolved.

## Non-Latin and multilingual names

Hand-constructing non-Latin letterforms you don't know is how brands get fake-looking type.
If the name is in a script you cannot draw credibly:

1. Build the **symbol** as the master mark.
2. Pair it with the name set in a real, licensed font — deliver the wordmark as a
   font-dependent SVG (marked clearly, live text OK in a *separate* file named
   `logo-wordmark-font.svg` with a README note) plus the font name, licence and download
   source. Never claim font-dependent SVG is a master file.
3. Provide the Latin transliteration as a drawn path lockup for international surfaces where
   the script can't be typeset locally.
4. Say plainly that the sign printer / local vendor must own or install the font; offer the
   fallback (symbol + drawn Latin lockup) as the universal cut.
5. Check the script renders at all sizes you promise; if no local font exists, say so and
   don't pretend.

## Reference library (optional, user-supplied)

This skill ships **no third-party logos** (they are trademarks). If the user places their own
reference library in `assets/library/` (SVG files plus `catalog.json`, same shape as the
upstream logo-design-skill library), `search_library.py`-style searching and shelf tests can
use it. Without it, use knowledge of the category instead — never trace or adapt an existing
logo, yours or a library's.
