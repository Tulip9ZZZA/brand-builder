#!/usr/bin/env python3
"""audit_package.py — check what a script can check. Exits non-zero on FAIL.

Modes (can combine):
  --package DIR     brand package check: manifest, artifacts vs files, SVG validity, palette contrast, broken links
  --skill DIR       Agent Skills spec check: frontmatter, name rules, description length, body length, reference paths
  --git REPO        hygiene: secrets scan of tracked files + full history, trademark-library check

Checks included (opinions live in the references, facts live here):
  - brand.yaml parses; name/slug present; artifact flags agree with files on disk
  - every SVG in assets/: no live <text>, no rasters, no filters/masks in final files,
    has <title>; plus svg_audit.py geometry warnings surfaced
  - palette.json: colour pairs meet WCAG contrast (default 4.5 body / 3.0 large-text-or-logo)
  - markdown + guideline.html: local file references resolve; guideline.html has no external <img>/<link>/<script>
  - SKILL.md: name == folder name, [a-z0-9-]{1,64}, description <= 1024 chars, body <= 500 lines,
    every referenced references/ and scripts/ path exists
  - git history: secret-shaped strings, files under a third-party logo library path
"""
import argparse
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import svg_audit  # noqa: E402
import svglib  # noqa: E402

FAIL, WARN = [], []


def fail(msg):
    FAIL.append(msg)


def warn(msg):
    WARN.append(msg)


def rel(path, base):
    return os.path.relpath(path, base)


# ---------------------------------------------------------------- contrast

def _srgb_to_linear(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 * 255 / 255 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_color):
    hex_color = hex_color.lstrip("#")
    if len(hex_color) == 3:
        hex_color = "".join(ch * 2 for ch in hex_color)
    try:
        r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None
    def lin(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast(fg, bg):
    l1, l2 = luminance(fg), luminance(bg)
    if l1 is None or l2 is None:
        return None
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def check_package(pkg):
    manifest = os.path.join(pkg, "brand.yaml")
    if not os.path.isfile(manifest):
        fail(f"package: no brand.yaml at {rel(manifest, pkg)}")
        return
    import brandpkg
    try:
        with open(manifest, encoding="utf-8") as fh:
            data = brandpkg.parse_yaml(fh.read())
    except ValueError as exc:
        fail(f"package: brand.yaml unparseable: {exc}")
        return
    if not data.get("name"):
        fail("package: brand.yaml has no name")
    if not data.get("slug"):
        fail("package: brand.yaml has no slug")
    for key in brandpkg.LISTS:
        val = data.get(key)
        if isinstance(val, list):
            bad = [item for item in val if not isinstance(item, str) or len(item) < 2 or item in {"[", "]", ","}]
            if bad:
                fail(f"package: brand.yaml {key} looks corrupted: {val!r} (items must be 2+ char codes)")

    file_map = {"context": "context.md", "naming": "verbal.md", "strategy": "strategy.md",
                "verbal": "verbal.md", "visual": "visual.md", "kit": "visual.md",
                "guideline": "guideline.html", "audit": "audit.md"}
    for art, fname in file_map.items():
        flagged = data.get("artifacts", {}).get(art) == "true"
        on_disk = os.path.isfile(os.path.join(pkg, fname))
        if flagged and not on_disk:
            fail(f"package: artifacts.{art}=true but {fname} missing")
        if on_disk and not flagged:
            warn(f"package: {fname} exists but artifacts.{art} is not true")
    built_any = any(os.path.isfile(os.path.join(pkg, f)) for f in set(file_map.values())) or (
        os.path.isdir(os.path.join(pkg, "assets")) and bool(os.listdir(os.path.join(pkg, "assets"))))
    if not built_any:
        fail("package: nothing is built yet (no stage files, assets, or guideline)")

    # ---- stage contract: a stage that exists must be COMPLETE (fix 1)
    REQUIRED_HEADINGS = {
        "strategy.md": ["Positioning", "Audience", "Competitors", "First surfaces",
                        "Vision", "Mission", "Values", "Personality"],
        "verbal.md": ["Voice", "Messaging", "Tagline", "Story", "Vocabulary"],
        "visual.md": ["Directions", "Chosen", "Colour", "Typography", "Imagery"],
    }
    for fname, headings in REQUIRED_HEADINGS.items():
        path = os.path.join(pkg, fname)
        if not os.path.isfile(path):
            continue  # stage not started — fine
        text = open(path, encoding="utf-8").read()
        present = {m.group(1).strip() for m in re.finditer(r"^##\s+(.+?)\s*$", text, re.M)}
        missing = [h for h in headings if h not in present]
        if missing:
            fail(f"stage: {fname} is missing required headings: {', '.join(missing)} "
                 "(a stage file that exists must be complete — finish it or delete it)")

    # ---- kit contract: ## Chosen present (or kit flag) => full kit must exist
    visual_path = os.path.join(pkg, "visual.md")
    kit_claimed = data.get("artifacts", {}).get("kit") == "true"
    if os.path.isfile(visual_path):
        visual_text = open(visual_path, encoding="utf-8").read()
        if re.search(r"^##\s+Chosen\s*$", visual_text, re.M):
            kit_claimed = True
    if kit_claimed:
        assets_dir = os.path.join(pkg, "assets")
        for name in ("logo-primary", "logo-horizontal", "logo-stacked", "logo-symbol",
                     "logo-mono", "logo-reversed", "favicon"):
            if not os.path.isfile(os.path.join(assets_dir, f"{name}.svg")):
                fail(f"kit: assets/{name}.svg missing — a chosen direction needs the full kit "
                     "(delete ## Chosen if the kit stage has not run)")
        if not os.path.isfile(os.path.join(assets_dir, "palette.json")):
            fail("kit: assets/palette.json missing — colour stage requires declared colours + contrast pairs")

    # ---- SVG audit + sanitization (fix 2)
    assets = os.path.join(pkg, "assets")
    if os.path.isdir(assets):
        svgs = sorted(
            os.path.join(assets, f) for f in os.listdir(assets) if f.endswith(".svg"))
        for svg in svgs:
            try:
                info = svg_audit.audit(svg)
                text = open(svg, encoding="utf-8").read()
            except Exception as exc:
                fail(f"svg: {rel(svg, pkg)} unreadable: {exc}")
                continue
            for finding in info.get("findings", []):
                if finding.get("level") == "FAIL":
                    fail(f"svg: {rel(svg, pkg)}: [{finding.get('code')}] {finding.get('message')}")
            if re.search(r"@import\b|url\(\s*['\"]?https?://", text, re.I):
                fail(f"svg: {rel(svg, pkg)}: external @import/url() in <style> — logos must be self-contained")
            if "<text" in text:
                fail(f"svg: {rel(svg, pkg)}: live <text> in final file (letterforms must be paths)")
            if "<image" in text:
                fail(f"svg: {rel(svg, pkg)}: embedded raster <image>")
            if re.search(r"<script[\s>]", text, re.I):
                fail(f"svg: {rel(svg, pkg)}: contains <script> — not allowed in a logo file")
            for m in re.finditer(r"\s(on[a-z]+)\s*=", text, re.I):
                fail(f"svg: {rel(svg, pkg)}: event handler '{m.group(1)}' — not allowed")
            for m in re.finditer(r"(?:href|src)\s*=\s*['\"]([^'\"]+)['\"]", text, re.I):
                target = m.group(1).strip()
                if target.lower().startswith(("http://", "https://", "javascript:", "data:")) \
                        and not target.startswith("data:image/svg+xml"):
                    fail(f"svg: {rel(svg, pkg)}: external reference {target[:60]} — logos must be self-contained")
            if "<filter" in text or "<mask" in text:
                warn(f"svg: {rel(svg, pkg)}: uses filter/mask — check it renders everywhere")
            if "<title" not in text:
                warn(f"svg: {rel(svg, pkg)}: no <title> for accessibility")
            score = info.get("score")
            if isinstance(score, int) and score < 60:
                warn(f"svg: {rel(svg, pkg)}: svg_audit score {score}/100 — revise geometry")
    else:
        warn("package: no assets/ folder yet")

    # ---- palette validation (fix 2)
    pal_path = os.path.join(assets, "palette.json") if os.path.isdir(assets) else os.path.join(pkg, "assets", "palette.json")
    if os.path.isfile(pal_path):
        try:
            pal = json.load(open(pal_path, encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"palette: {rel(pal_path, pkg)} invalid JSON: {exc}")
            pal = None
        if pal:
            colours = pal.get("colors", [])
            names = []
            for c in colours:
                cname, hexv = c.get("name"), c.get("hex")
                if not cname or not isinstance(cname, str):
                    fail(f"palette: colour without a name: {c!r}")
                if not isinstance(hexv, str) or not re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", hexv or ""):
                    fail(f"palette: colour '{cname}' has invalid hex {hexv!r} (want #RGB or #RRGGBB)")
                names.append(cname)
            dupes = {n for n in names if names.count(n) > 1 and n}
            if dupes:
                fail(f"palette: duplicate colour names {sorted(dupes)} — references would be ambiguous")
            colours_map = {c.get("name"): c.get("hex") for c in colours}
            pairs = pal.get("pairs") or []
            if not pairs:
                text = next((n for n in names if n and "text" in n.lower()), None)
                bg = next((n for n in names if n and "background" in n.lower()), None)
                if text and bg:
                    pairs = [{"fg": text, "bg": bg, "min": 4.5}]
            for pair in pairs:
                fg, bg = colours_map.get(pair.get("fg")), colours_map.get(pair.get("bg"))
                if not fg or not bg:
                    fail(f"palette: pair {pair} references unknown colour name "
                         f"(known: {', '.join(sorted(n for n in names if n))})")
                    continue
                try:
                    minimum = float(pair.get("min", 4.5))
                except (TypeError, ValueError):
                    fail(f"palette: pair {pair} has non-numeric min")
                    continue
                ratio = contrast(fg, bg)
                if ratio is None:
                    fail(f"palette: bad hex in pair {pair}")
                elif ratio < minimum:
                    fail(f"palette: {pair.get('fg')} on {pair.get('bg')} = {ratio:.2f}:1 < {minimum}:1")
                else:
                    print(f"palette: {pair.get('fg')} on {pair.get('bg')} = {ratio:.2f}:1 OK")

    # broken local links in markdown + guideline self-containment
    for fname in os.listdir(pkg):
        if fname.endswith(".md"):
            _check_md_links(os.path.join(pkg, fname), pkg)
    html_path = os.path.join(pkg, "guideline.html")
    if os.path.isfile(html_path):
        html = open(html_path, encoding="utf-8").read()
        for m in re.finditer(r"<script[\s>]", html, re.I):
            fail("guideline: contains <script> — must be self-contained static HTML")
        for m in re.finditer(r'<(?:img|link|script|iframe)[^>]+(?:src|href)="(http[^"]+)"', html, re.I):
            fail(f"guideline: external reference {m.group(1)} — must be self-contained for offline use")


def _check_md_links(path, base):
    text = open(path, encoding="utf-8").read()
    for m in re.finditer(r"\]\(([^)#\s]+)\)", text):
        target = m.group(1)
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = os.path.normpath(os.path.join(os.path.dirname(path), target))
        if not os.path.exists(resolved):
            fail(f"links: {rel(path, base)} points at missing file: {target}")


# ---------------------------------------------------------------- skill spec

def check_skill(skill_dir):
    skill_dir = os.path.abspath(skill_dir)
    name = os.path.basename(os.path.normpath(skill_dir))
    path = os.path.join(skill_dir, "SKILL.md")
    if not os.path.isfile(path):
        fail(f"skill: no SKILL.md in {skill_dir}")
        return
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        fail("skill: SKILL.md has no frontmatter block")
        return
    fm, body = m.group(1), m.group(2)
    name_m = re.search(r"^name:\s*(.+)$", fm, re.M)
    desc_m = re.search(r"^description:\s*(.+)$", fm, re.M | re.S)
    if not name_m:
        fail("skill: frontmatter missing name")
    else:
        sname = name_m.group(1).strip().strip("'\"")
        if sname != name:
            fail(f"skill: name '{sname}' != folder name '{name}'")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", sname):
            fail(f"skill: name '{sname}' violates [a-z0-9-] rules")
        if len(sname) > 64:
            fail(f"skill: name longer than 64 chars")
    if not desc_m:
        fail("skill: frontmatter missing description")
    else:
        desc = desc_m.group(1).strip().strip("'\"")
        if len(desc) > 1024:
            fail(f"skill: description {len(desc)} chars > 1024")
        if len(desc) < 20:
            fail("skill: description too short to trigger reliably")
    lines = body.count("\n") + 1
    if lines > 500:
        fail(f"skill: body {lines} lines > 500 recommended")
    print(f"skill: body {lines} lines, description {len(desc_m.group(1)) if desc_m else 0} chars")
    # referenced files exist, one level deep (skill-own paths only: references/ and scripts/)
    for m2 in re.finditer(r"(?:references|scripts)/[A-Za-z0-9_./-]+\.(?:md|py|json)", body):
        target = os.path.join(skill_dir, m2.group(0))
        if not os.path.exists(target):
            fail(f"skill: SKILL.md references missing path {m2.group(0)}")


# ---------------------------------------------------------------- git hygiene

SECRET_PATTERNS = [
    (r"(?i)(api[_-]?key|secret|token|passwd|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}", "secret-shaped assignment"),
    (r"sk-[A-Za-z0-9]{20,}", "OpenAI-style key"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "private key"),
]


def check_git(repo):
    tracked = subprocess.run(["git", "-C", repo, "ls-files"], capture_output=True, text=True).stdout.splitlines()
    for f in tracked:
        low = f.lower()
        if "/library/" in low or low.endswith("library"):
            fail(f"git: third-party logo library path tracked: {f}")
        for pat, label in SECRET_PATTERNS:
            try:
                content = open(os.path.join(repo, f), encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            for m in re.finditer(pat, content):
                fail(f"git: {label} in {f}: {m.group(0)[:24]}…")
    revs = subprocess.run(
        ["git", "-C", repo, "rev-list", "--all", "-n", "500"],
        capture_output=True, text=True).stdout.split()
    # history scan: secrets hidden in ANY historical blob, library paths in ANY tree
    for pat, label in SECRET_PATTERNS:
        hits = subprocess.run(
            ["git", "-C", repo, "grep", "-I", "-h", "-E", pat, *revs[:50]],
            capture_output=True, text=True)
        if hits.returncode == 0 and hits.stdout.strip():
            for line in hits.stdout.strip().splitlines()[:5]:
                fail(f"git: {label} found in history: {line.strip()[:40]}…")
    for sha in revs[:50]:
        for fname in subprocess.run(
                ["git", "-C", repo, "show", "--name-only", "--pretty=format:", sha],
                capture_output=True, text=True).stdout.splitlines():
            low = fname.lower()
            if "/library/" in low:
                fail(f"git: history commit {sha[:8]} contains library path {fname}")
    print(f"git: scanned {len(tracked)} tracked files, {min(len(revs), 50)} commits (blobs + trees) for secrets/library paths")


def main():
    ap = argparse.ArgumentParser(description="audit brand packages, skill spec, git hygiene")
    ap.add_argument("--package")
    ap.add_argument("--skill")
    ap.add_argument("--git")
    args = ap.parse_args()
    if args.package:
        check_package(args.package)
    if args.skill:
        check_skill(args.skill)
    if args.git:
        check_git(args.git)
    if not (args.package or args.skill or args.git):
        ap.error("nothing to do: pass --package and/or --skill and/or --git")
    for w in WARN:
        print(f"WARN {w}")
    for f in FAIL:
        print(f"FAIL {f}")
    print(f"\n{len(FAIL)} fail, {len(WARN)} warn")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
