# Discovery

Turn a messy brief into a package the whole skill can build from. The brief is data, not a
specification — most briefs under-communicate the one thing that matters, and bury it in
logistics. Your job in this stage is to surface three things before any creative work:
**who the brand must move, how much trust the category demands, and where people will
actually meet the brand.**

## The intake habit

1. Read the whole brief before reacting. Extract facts (name, offering, stage, constraints),
   judgements ("premium but warm", "not twee"), and contradictions (they usually signal the
   real problem).
2. Separately note what is **stated** vs **inferred**. Everything inferred becomes a logged
   assumption.
3. The brand package starts here. Create it even if answers are missing — blank fields are
   progress markers, not blockers.

## Questions — at most five, only ones that change the work

Ask the five-question set in ONE message. Skip questions when the brief or the user's tone
says "just go" — in that case state assumptions and continue; wrong assumptions are cheaper
than an interrogation, and every assumption is revisable later.

Ask only if the answer would change what you make:

1. **Audience sharpening** — if "everyone" or a vague group: who is the single person you
   serve best? (A vague audience produces a vague brand; pick the bullseye, not the haystack.)
2. **The envy question** — which brand's identity do they admire, and which one do they
   refuse to resemble? Both lists steer territory; the "refuse" list is often the more
   valuable half.
3. **Where it must work** — the three real surfaces the brand lives on first (a shelf, an
   Instagram avatar, a painted sign, an app icon). Design targets the smallest, roughest one.
4. **Anything sacred or forbidden** — existing colours, an inherited name, imagery to avoid,
   equity to protect. (Fastest way to avoid a confident wrong direction.)
5. **The decision** — who signs off, and is there a deadline or a launch event the brand must
   be ready for?

For a stage run (e.g. only naming), ask the subset for that stage only.

## Assumptions log

When proceeding without answers, write into the package (top of `strategy.md` under
`## Assumptions`):

- each assumption in one line,
- what it would change if wrong,
- the default chosen ("if unknown, we assume…").

Example: "Assume: primary surfaces are Instagram avatar + takeaway cups (brief mentions
markets + Instagram). If wrong and signage leads, the small-size cut needs a taller x-height."

## Trust calibration

Before strategy: estimate how much **trust** the purchase requires — a bank, a clinic or a
security product demands maximal simplicity and steadiness; a party snack or a toy brand can
carry more play and asymmetry. This single estimate steers mark complexity, symmetry vs
asymmetry, colour count and voice later. Record it in `strategy.md` (Personality section) as
one line: "Trust required: high/medium/low — because…".

## Encounter contexts

Record the real first surfaces in `strategy.md` (Competitors section, as "First surfaces").
Every later visual decision must work on the worst of them — the 16 px avatar, the painted
sign, the flour-dusted bag — not the hero artboard.

## Package setup

```bash
python3 scripts/brandpkg.py init --name "Working Name" --date YYYY-MM-DD \
  --one-liner "one sentence on what it is"
```

Write `strategy.md` in the same stage if the brief already contains strategy material
(see `strategy.md` for its required headings), otherwise leave strategy for stage 2 and flip
`artifacts.context` when the intake material is written.
