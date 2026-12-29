# Media tools

Adapt to whatever the running agent can actually do — by capability, not product name.
Established at setup (SKILL.md §"check your tools") and recorded in `visual.md ## Directions`
intro as one line: which capability tier is in play.

## The three tiers

| Tier | Detection | Allowed uses |
|---|---|---|
| **MCP/CLI media generation** (image or video via MCP server or CLI, e.g. a hosted generator) | tool inventory shows an image/video MCP or CLI | Mood boards, concept exploration, mockups, optional motion. **Show estimated cost (credits/quota) and get an explicit yes before the first generation.** |
| **Built-in image generation** (native to the agent) | the agent can produce images itself | Same uses; no cost gate, still reference-only |
| **None** | neither exists | Pure SVG/HTML. Mood boards become annotated HTML/SVG boards; provide ready-to-paste prompts instead |

## What generated media is for — and what it is never for

- **For**: mood boards (2–4 directions from the strategy, each annotated with what to look
  at), mockups of a direction on real surfaces (cup, sign, app icon, packaging), exploring a
  colour/type territory, optional motion studies.
- **Never**: master logos. No generated image, and no auto-trace of one, ships as a master
  file. Generated images carry category averages and will pull the mark toward the category
  cliché — that is the opposite of ownable. The final logos are hand-built SVG, always.
- Have the idea first; use generation to *see* the territory, then build the real mark from
  construction rules, not from a picture.

## No-media fallback (tier 3)

- Mood board: a small HTML/SVG page in the package (`assets/moodboard.html`) — colour fields,
  type samples in the actual fonts, the mark at three sizes, and 4–6 *described* image slots
  (one sentence each on subject, light, treatment). Annotated beats pretty.
- Mockups: place the SVG on simple drawn surfaces (a flat cup shape, a dark rectangle for the
  sign, a browser chrome frame) — enough to judge scale and contrast.
- Ready-to-paste prompts: write 2–4 image-generation prompts into `visual.md ## Imagery`,
  each tied to a strategy element, each stating style, subject, light, mood, and what to
  avoid. Mark them: "for reference boards only — not for logo generation."

## Honesty rules

- Record which tier was used; if a generation fails or is refused, say so in the chat and in
  the package — fall back to the next tier and continue.
- Never present a generated mockup as a photograph of a real application.
- Never claim a mood board was generated when it wasn't, or that a test ran when it didn't.
- The user's eyes at the checkpoint see hand-built SVG marks; generated images appear only as
  clearly-labelled reference material.
