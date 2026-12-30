# Generated logo results

This directory contains the real SVG logo outputs from the second review run of Brand Builder. It is included as a visual proof set so contributors and users can inspect what the skill produces, not as a promise that every result is final client work.

## Browse the results

- [`contact_sheet_all20.png`](contact_sheet_all20.png) — all 20 brands in one view, including primary marks, favicons, and audit scores.
- [`batch1_contact_sheet.png`](batch1_contact_sheet.png) — five baseline runs before the anti-sameness fixes.
- [`batch2_contact_sheet.png`](batch2_contact_sheet.png) — fifteen runs after the fixes.
- [`audit_summary.json`](audit_summary.json) — machine-readable primary and favicon scores.
- `batch1/` and `batch2/` — each brand's `logo-primary.svg`, `favicon.svg`, and rendered PNG sizes.

## What the review checked

The run checked pure-vector SVG output, small-size favicon rendering, and audit scores. Batch 1 is intentionally kept as a baseline: it exposed palette and lockup convergence. Batch 2 shows the subsequent anti-sameness and small-size guardrails in action across Latin, Thai, Arabic, Korean, Vietnamese, Cyrillic, and Greek scripts.

To reproduce or extend this kind of review, use the briefs in [`../../tests/briefs/`](../../tests/briefs/) with an agent following [`../../SKILL.md`](../../SKILL.md), then run the SVG and package audits described in the root README.
