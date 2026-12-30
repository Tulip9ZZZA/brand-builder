# Visual directions

Strategy → three clearly different directions. This is the bridge the two halves of brand
work usually miss: the words set a temperature and a territory, and the visuals must occupy
that territory. Every direction here has to answer: **which positioning idea does this express,
and why can only this brand own it?**

## Before drawing anything

1. **Re-read the strategy**: positioning sentence, bullseye person, trust calibration, voice
   temperature, first surfaces, clichés to avoid.
2. **Voice before shapes.** Run the temperature check: the mark must match how the brand
   talks (bold voice ≠ timid mark; calm voice ≠ aggressive angles). Shape vocabulary follows
   the brand's material world: man-made/engineered → straight geometry and precise joints;
   natural/organic → curves and flow. Symmetry reads as stability and trust; deliberate
   asymmetry reads as energy and humanity — choose from the brief, not from habit.
3. **Category scan again, visually.** List the category's default symbols, layouts and colour
   habits. Each direction should either deliberately break one shared pattern or comply
   knowingly. Name the clichés you are refusing in the direction notes.
4. **Concept lenses.** Generate from three lenses, not one: what the business **does**, how it
   **does it** (the method/ritual is where distinctive ideas hide), and **what people get**
   (the feeling or outcome). Most category clichés come from lens one alone.
5. **Word map.** From the name + offering + personality words: nouns, metaphors, opposites;
   circle the intersections worth building. Keep the map in the package (`visual.md` intro)
   so the reasoning survives.

6. **Anti-convergence check.** Reject the default AI craft template (warm cream card + charcoal + terracotta accent + centered icon stacked above text with thin rules). Pull ground colour, accent temperature, and lockup shape (horizontal, wordmark, monogram, dark field, or badge) directly from the brief's real surfaces and environment.

## Three directions, three arguments

Produce **three genuinely different directions** — not three executions of one idea. Useful
spreads: (A) the strategy-literal safe-but-strong route, (B) the opposite-of-category route,
(C) the stretch the user didn't ask for but should consider. Each direction record contains:

- **Name** (a route name, not just "Option B") and a **one-sentence idea** — if the idea can't
  be said in one sentence, it won't read in a glance; refine or drop it.
- **Territory link**: which positioning element it expresses; why it's ownable here (one line
  on the category's shared pattern it breaks or reframes).
- **Mark type** and why (`logo-craft.md`): wordmark / lettermark / monogram / pictorial /
  abstract / emblem / combination / system. Explore at least two different types across the
  three directions.
- **Type + colour territory**: one type family direction (with licence intent) and a palette
  direction (with the trust calibration and the category's colour habits as context). Name
  colours in the brand's own world when possible — an ownable name makes the palette stick.
- **The idea gate AND the aesthetic gate are separate** — judge each independently; a clever
  concept never rescues bad form, and pretty form never rescues a dead idea.
- **Honest risks**: one per direction (what could age badly, what could confuse, where it's
  weakest at 16 px).

## Build and test each direction

For each direction build the symbol/lockup in SVG (`references/logo-craft.md`), using `scripts/text_to_path.py` as the default for wordmarks (including Thai), then:

```bash
python3 scripts/svg_audit.py direction-a.svg direction-b.svg direction-c.svg
python3 scripts/render_png.py direction-a.svg direction-b.svg direction-c.svg --out-dir renders --size 512
```

Look at the renders. Fix form problems (near-miss angles, tiny details, unbalanced weight)
before showing anyone. If a mood/mockup capability exists (`media-tools.md`), place each
direction on one real surface; if not, describe the placement in words. Optional but strong:
put each mark beside 2–3 category exemplars at the same size (`preview_sheet.py`) — it should
hold its own.

## The checkpoint (mandatory in the skill)

Render the concept sheet, look at it yourself, then show the user:

- the sheet (one image, all three directions),
- one line per direction: route name + idea + territory link,
- your recommendation with the reasoning and the honest risk,
- the kit offer, and **stop — wait for the choice**.

Present directions in a form that invites reaction to the idea, not to pixel polish: low
fidelity on purpose until the concept is chosen — high-res polish attracts colour-and-shape
comments and buries the strategic question. Keep all directions in the package (`visual.md ## Directions`) even after the choice; dropped routes are part of the record.

If the user wants changes, iterate the chosen direction (or rebuild a hybrid) and re-present;
if they can't pick, recommend one and say what the kit would contain for it. The kit (stage 5)
only starts after a direction is chosen.
