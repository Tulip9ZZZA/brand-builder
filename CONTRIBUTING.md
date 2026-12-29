# Contributing

Thanks for helping improve Brand Builder. Changes are welcome in the skill instructions, reference material, and dependency-light Python utilities.

## Before you start

Read [`SKILL.md`](SKILL.md) to understand the package contract and stage workflow. Keep generated brand assets and examples honest: do not add fake claims, third-party logos, or secrets.

## Local checks

Run the checks relevant to your change:

```bash
python3 -m compileall -q scripts
python3 scripts/audit_package.py --help
python3 scripts/svg_audit.py --help
git diff --check
```

If you change package structure or SVG behavior, validate a representative package with `audit_package.py` and `svg_audit.py` as described in the README.

## Pull requests

Please explain what changed, why it changed, and how you validated it. Keep pull requests focused; documentation, reference, and implementation changes are easier to review when separated where practical.
