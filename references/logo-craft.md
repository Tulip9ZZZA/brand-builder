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

## Anti-sameness & small-size guardrails

AI-built logos drift into one look unless you actively break it:
- **No default cream + charcoal + terracotta.** Pick ground, ink and accent from the brand's actual world (cobalt, moss, vermilion, bone, ink-black, brass, slate, acid-lime, etc.). Consider dark or saturated primary fields when the positioning earns it.
- **Vary the lockup architecture.** Do not default every brand to a `1:1` tinted card with a centered icon stacked over centered text. Use horizontal lockups (`viewBox="0 0 640 256"`), pure wordmarks with one ownable letterform move, compact monograms, or asymmetric mark+type pairings when they fit the surfaces better.
- **Zero decorative crutches.** Skip hairline outer borders, flanking rules, and tiny 2-4 px dots/diamonds. Every primitive must survive at 24 px; drop any detail below ~2.5% of the canvas width.
- **Secondary text floor.** Sub-lines (location, category, second script) must be at least ~25-30% of primary wordmark height, or omit them from the primary lockup so they do not turn into dust.
- **16 px favicon discipline.** Build `favicon.svg` as a dedicated high-contrast tile (<= 3 bold shapes, thick strokes >= 10% of tile width, no fine steam/rules/sub-text) that stays unmistakable at 16x16.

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

## Wordmarks and Non-Latin scripts (default: `scripts/text_to_path.py`)

Use `scripts/text_to_path.py` as the **default** way to build wordmarks for both Latin and
non-Latin scripts (including Thai via HarfBuzz shaping):

```bash
python3 scripts/text_to_path.py "Brand Name" --font /path/to/OFL-Font.ttf --size 72 --tracking 0.02
python3 scripts/text_to_path.py "บ้านระย้า" --font /path/to/Thai-OFL.ttf --size 72 --tracking 0.0
```

1. Pick an installed free-licensed (SIL OFL-1.1 / Apache-2.0 / MIT) font that covers the script.
2. Run `scripts/text_to_path.py` to emit pure SVG `<path>` outlines (zero live `<text>`) and
   record the font family and licence in `visual.md`. Keep `--tracking` in em units
   (`abs(tracking) <= 1.0`, and `0.0` for connected/complex scripts like Thai or Arabic).
3. Render the outlined wordmark with `scripts/render_png.py` and visually inspect vowel/tone
   mark placement (e.g., Thai above/below marks) at both 512 px and small sizes.
4. Only if no local licensed font exists for that script on the machine: build the symbol as the
   master mark, document the missing font plainly, and pair it with a Latin transliteration lockup.

## Reference library (optional, user-supplied)

This skill ships **no third-party logos** (they are trademarks). If the user places their own
reference library in `assets/library/` (SVG files plus `catalog.json`, same shape as the
upstream logo-design-skill library), `search_library.py`-style searching and shelf tests can
use it. Without it, use knowledge of the category instead — never trace or adapt an existing
logo, yours or a library's.
