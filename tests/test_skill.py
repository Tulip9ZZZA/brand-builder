#!/usr/bin/env python3
"""test_skill.py — regression + contract tests for the brand-builder skill.

Run:  python3 -m unittest discover -s tests -p "test_*.py" -v   (from repo root)
or:   python3 tests/test_skill.py

Each test names the fix it locks in. Fixtures are built in temp dirs; nothing
in the repo is modified.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
sys.path.insert(0, SCRIPTS)

MANIFEST = """schema_version: 1
slug: "{slug}"
name: "{name}"
one_liner: "test package"
status: draft
stage: ""
industry: ""
languages: [en]
links:
  domain: ""
  repo: ""
created: 2026-12-29
updated: 2026-12-29
version: 1
artifacts:
  context: false
  naming: false
  strategy: {strategy}
  verbal: false
  visual: {visual}
  kit: {kit}
  guideline: false
  audit: false
"""

FULL_STRATEGY = """# Strategy

## Assumptions
- assume things

## Positioning
For someone, Brand is the only category that does the thing.

## Audience
One person paragraph.

## Competitors
A, B, C.

## First surfaces
Instagram avatar, painted sign, bag stamp.

## Vision
To become the best — built on craft.

## Mission
Do the work daily.

## Values
- **Shade** - decides things

## Personality
Calm, precise.
"""

FULL_VERBAL = """# Verbal

## Name
Kept.

## Voice
We sound calm and exact.

## Messaging
Core message here.

## Tagline
**Slow mornings**

## Story
A real origin.

## Vocabulary
We say X. We avoid Y.
"""

FULL_VISUAL = """# Visual

## Directions
Three routes.

## Chosen
Direction A.

## Logo usage
Clear space rules.

## Colour
Deep green anchors.

## Typography
Serif display (OFL).

## Imagery
Warm natural light.
"""

GOOD_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
    "<title>Test logo</title>"
    '<circle cx="128" cy="128" r="90" fill="#2F4A3C"/>'
    "</svg>"
)

GOOD_PALETTE = {
    "colors": [
        {"name": "Ink", "hex": "#1A1D1C", "role": "text"},
        {"name": "Paper", "hex": "#F3EFE6", "role": "background"},
    ],
    "pairs": [{"fg": "Ink", "bg": "Paper", "min": 4.5}],
}

KIT_FILES = ["logo-primary", "logo-horizontal", "logo-stacked", "logo-symbol",
             "logo-mono", "logo-reversed", "favicon"]


class _Case(unittest.TestCase):
    def pkg(self, **manifest_flags):
        d = tempfile.mkdtemp(prefix="bbtest-")
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        manifest = MANIFEST.format(slug="test-brand", name="Test Brand",
                                   strategy="true" if manifest_flags.get("strategy") else "false",
                                   visual="true" if manifest_flags.get("visual") else "false",
                                   kit="true" if manifest_flags.get("kit") else "false")
        with open(os.path.join(d, "brand.yaml"), "w") as fh:
            fh.write(manifest)
        return d

    def write(self, d, rel, content):
        path = os.path.join(d, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        return path

    def audit(self, d):
        return subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "audit_package.py"),
                               "--package", d], capture_output=True, text=True)


# ---------------------------------------------------------------- 1. incomplete work

class TestIncompleteWorkFails(_Case):
    """Fix 1: audit_package must fail a stage whose required content is missing."""

    def test_missing_strategy_headings_fail(self):
        d = self.pkg(strategy=True)
        self.write(d, "strategy.md", "# Strategy\n\n## Positioning\nSomething.\n")  # no Vision/Mission/...
        r = self.audit(d)
        self.assertNotEqual(r.returncode, 0, "audit must fail when strategy headings are missing")
        self.assertIn("Vision", r.stdout, "must name the missing heading")

    def test_missing_verbal_headings_fail(self):
        d = self.pkg()
        self.write(d, "verbal.md", "# Verbal\n\n## Voice\nCalm.\n")  # no Messaging/Tagline/Story/Vocabulary
        r = self.audit(d)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Vocabulary", r.stdout)

    def test_missing_visual_headings_fail(self):
        d = self.pkg()
        self.write(d, "visual.md", "# Visual\n\n## Chosen\nA.\n")  # no Colour/Typography/Imagery/Directions
        r = self.audit(d)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Imagery", r.stdout)

    def test_kit_claimed_but_logos_missing_fails(self):
        d = self.pkg()
        self.write(d, "visual.md", FULL_VISUAL)  # contains ## Chosen => kit stage claimed
        self.write(d, "assets/logo-primary.svg", GOOD_SVG)  # only one of seven
        r = self.audit(d)
        self.assertNotEqual(r.returncode, 0, "kit stage without the 7 SVGs must fail")
        self.assertIn("logo-stacked.svg", r.stdout)
        self.assertIn("palette.json", r.stdout)

    def test_kit_claimed_but_palette_missing_fails(self):
        d = self.pkg()
        self.write(d, "visual.md", FULL_VISUAL)
        for name in KIT_FILES:
            self.write(d, f"assets/{name}.svg", GOOD_SVG)
        r = self.audit(d)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("palette.json", r.stdout)

    def test_half_built_package_passes_finished_stages(self):
        d = self.pkg(strategy=True)
        self.write(d, "strategy.md", FULL_STRATEGY)  # complete; nothing else exists
        r = self.audit(d)
        self.assertEqual(r.returncode, 0, f"a complete single stage must pass, got:\n{r.stdout}")
        self.assertNotIn("Vocabulary", r.stdout, "must not demand stages that have not started")


# ---------------------------------------------------------------- 2. sanitization + palette

class TestGuidelineSanitization(_Case):
    """Fix 2: build_guideline sanitizes inlined SVGs; audit fails on the same."""

    DIRTY_SVG_A = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
        "<title>Dirty A</title>"
        "<script>alert(1)</script>"
        '<circle cx="60" cy="60" r="40" fill="#2F4A3C" onclick="steal()"/>'
        '<a href="https://evil.example/x.svg"><rect x="10" y="10" width="30" height="30"/></a>'
        '<defs><linearGradient id="shared"><stop offset="0" stop-color="#fff"/></linearGradient></defs>'
        '<rect x="90" y="10" width="30" height="30" fill="url(#shared)"/>'
        "</svg>"
    )
    DIRTY_SVG_B = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256">'
        "<title>Dirty B</title>"
        '<image href="http://tracker.example/pixel.png" width="10" height="10"/>'
        '<defs><linearGradient id="shared"><stop offset="0" stop-color="#000"/></linearGradient></defs>'
        '<circle cx="128" cy="128" r="60" fill="url(#shared)"/>'
        "</svg>"
    )

    def build(self, d):
        return subprocess.run([sys.executable, "-I", os.path.join(SCRIPTS, "build_guideline.py"), d],
                              capture_output=True, text=True)

    def test_scripts_and_handlers_stripped(self):
        d = self.pkg()
        self.write(d, "assets/logo-primary.svg", self.DIRTY_SVG_A)
        r = self.build(d)
        html = open(os.path.join(d, "guideline.html"), encoding="utf-8").read()
        self.assertNotIn("<script", html, "inline <script> must be removed")
        self.assertNotIn("onclick", html, "event handlers must be removed")
        self.assertNotIn("alert(1)", html)

    def test_external_references_removed(self):
        d = self.pkg()
        self.write(d, "assets/logo-primary.svg", self.DIRTY_SVG_A)
        self.write(d, "assets/logo-symbol.svg", self.DIRTY_SVG_B)
        r = self.build(d)
        html = open(os.path.join(d, "guideline.html"), encoding="utf-8").read()
        self.assertNotIn("evil.example", html, "external links must not survive inlining")
        self.assertNotIn("tracker.example", html, "external images must not survive inlining")

    def test_clashing_ids_made_unique(self):
        d = self.pkg()
        self.write(d, "assets/logo-primary.svg", self.DIRTY_SVG_A)
        self.write(d, "assets/logo-symbol.svg", self.DIRTY_SVG_B)
        r = self.build(d)
        html = open(os.path.join(d, "guideline.html"), encoding="utf-8").read()
        self.assertLessEqual(html.count('id="shared"'), 1,
                             "two SVGs defining id='shared' must not collide after inlining")

    def test_audit_fails_on_dirty_svg(self):
        d = self.pkg()
        self.write(d, "assets/logo-primary.svg", self.DIRTY_SVG_A)
        self.write(d, "assets/logo-symbol.svg", self.DIRTY_SVG_B)
        r = self.audit(d)
        self.assertNotEqual(r.returncode, 0, "audit must fail on script/handler/external SVGs")
        self.assertTrue(any(k in r.stdout for k in ("script", "onclick", "external")),
                        f"audit must name the sanitization problem, got:\n{r.stdout}")

    def test_audit_fails_on_invalid_palette_hex(self):
        d = self.pkg()
        pal = {"colors": [{"name": "Mango", "hex": "#ZZZZZZ", "role": "accent"}], "pairs": []}
        self.write(d, "assets/palette.json", json.dumps(pal))
        r = self.audit(d)
        self.assertNotEqual(r.returncode, 0, "invalid hex with no pairs must still fail")

    def test_audit_fails_on_palette_pair_referencing_unknown_colour(self):
        d = self.pkg()
        pal = {"colors": [{"name": "Ink", "hex": "#111111", "role": "text"}],
               "pairs": [{"fg": "Ghost", "bg": "Ink", "min": 4.5}]}
        self.write(d, "assets/palette.json", json.dumps(pal))
        r = self.audit(d)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Ghost", r.stdout)

    def test_guideline_fails_clean_on_invalid_palette(self):
        d = self.pkg()
        self.write(d, "assets/logo-primary.svg", GOOD_SVG)
        pal = {"colors": [{"name": "Mango", "hex": "#ZZZZZZ", "role": "accent"}], "pairs": []}
        self.write(d, "assets/palette.json", json.dumps(pal))
        r = self.build(d)
        self.assertNotEqual(r.returncode, 0, "build_guideline must refuse an invalid palette")
        self.assertNotIn("Traceback", r.stderr, "must fail with a clear message, not a crash")


# ---------------------------------------------------------------- 3. markdown rendering

class TestMarkdownRendering(unittest.TestCase):
    """Fix 3: tables, ordered lists, subheadings and links render as HTML."""

    @classmethod
    def setUpClass(cls):
        import build_guideline
        cls.md = staticmethod(build_guideline.md_to_html)

    def test_table_renders(self):
        html = self.md("| Name | Hex |\n|---|---|\n| Ink | #111 |\n| Paper | #EEE |\n")
        self.assertIn("<table>", html)
        self.assertIn("<th>Name</th>", html)
        self.assertIn("<td>Ink</td>", html)
        self.assertIn("<td>#EEE</td>", html)

    def test_ordered_list_renders(self):
        html = self.md("1. first step\n2. second step\n3. third step\n")
        self.assertIn("<ol>", html)
        self.assertIn("<li>first step</li>", html)
        self.assertEqual(html.count("<li>"), 3)

    def test_subheading_renders(self):
        html = self.md("### Clear space\nKeep 1x symbol height.\n#### Minimum size\n16 px.\n")
        self.assertIn("<h4>Clear space</h4>", html)
        self.assertIn("<h5>Minimum size</h5>", html)

    def test_link_renders(self):
        html = self.md("Download from [Google Fonts](https://fonts.google.com/specimen/Fraunces).")
        self.assertIn('<a href="https://fonts.google.com/specimen/Fraunces">Google Fonts</a>', html)

    def test_javascript_links_never_render(self):
        html = self.md("[click](javascript:alert(1))")
        self.assertNotIn("javascript:", html)

    def test_bullets_and_bold_still_work(self):
        html = self.md("- **Shade** - decides things\n")
        self.assertIn("<li>", html)
        self.assertIn("<strong>Shade</strong>", html)


# ---------------------------------------------------------------- 4. slugs

class TestSlugs(unittest.TestCase):
    """Fix 4: non-Latin names get unique, stable slugs."""

    @classmethod
    def setUpClass(cls):
        import brandpkg
        cls.brandpkg = brandpkg

    def test_two_thai_names_differ(self):
        self.assertNotEqual(self.brandpkg.slugify("บ้านระย้า"), self.brandpkg.slugify("บ้านสวน"))

    def test_thai_slug_is_stable(self):
        self.assertEqual(self.brandpkg.slugify("บ้านระย้า"), self.brandpkg.slugify("บ้านระย้า"))

    def test_thai_slug_is_usable(self):
        slug = self.brandpkg.slugify("บ้านระย้า")
        self.assertRegex(slug, r"^[a-z0-9]+(-[a-z0-9]+)*$", "slug must be spec-valid [a-z0-9-]")
        self.assertLessEqual(len(slug), 64)

    def test_mixed_script_name_is_unique_too(self):
        a = self.brandpkg.slugify("Cafe บ้านระย้า")
        b = self.brandpkg.slugify("Cafe บ้านสวน")
        self.assertNotEqual(a, b, "two non-Latin names sharing an ASCII prefix must still differ")
        self.assertTrue(a.startswith("cafe-"))

    def test_ascii_names_unchanged(self):
        self.assertEqual(self.brandpkg.slugify("Pan de Nena"), "pan-de-nena")
        self.assertEqual(self.brandpkg.slugify("Sittings"), "sittings")

    def test_init_two_thai_names_two_dirs(self):
        tmp = tempfile.mkdtemp(prefix="bbslug-")
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        script = os.path.join(SCRIPTS, "brandpkg.py")
        r1 = subprocess.run([sys.executable, "-I", script, "init", "--name", "บ้านระย้า",
                             "--date", "2026-12-29"], capture_output=True, text=True, cwd=tmp)
        r2 = subprocess.run([sys.executable, "-I", script, "init", "--name", "บ้านสวน",
                             "--date", "2026-12-29"], capture_output=True, text=True, cwd=tmp)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        dirs = sorted(os.listdir(tmp))
        self.assertEqual(len(dirs), 2, f"two Thai brands must create two distinct packages: {dirs}")
        self.assertNotEqual(dirs[0], dirs[1])


# ---------------------------------------------------------------- 5. NOTICE link + README evidence

class TestDocs(unittest.TestCase):
    """Fix 5: NOTICE link resolves; README makes no claims without repo evidence."""

    def test_notice_link_resolves(self):
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "NOTICE.md")),
                        "README links NOTICE.md — the file must exist under that name")

    def test_notice_urls_are_canonical(self):
        text = open(os.path.join(ROOT, "NOTICE.md"), encoding="utf-8").read()
        for url in ("https://github.com/kaankiziltug/logo-design-skill",
                    "https://github.com/cofoundy/brand-skills",
                    "https://github.com/glacierphonk/naming",
                    "https://github.com/arnabbagxd/Brand-building-skills"):
            self.assertIn(url, text)

    def test_readme_referenced_repo_paths_exist(self):
        text = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
        for ref in ("tests/briefs/", "NOTICE.md", "LICENSE", "references/logo-craft.md"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, ref)),
                            f"README references {ref} — it must exist in the repo")

    def test_readfile_no_unverifiable_claims(self):
        text = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read().lower()
        banned = [
            "~/.claude",              # install path never verified in this project
            "shipped alongside this repo",  # scoring pack is not in the repo
            "verified by an independent reviewer",  # reviewers ran outside the repo; claim lives in review/, not here
        ]
        for claim in banned:
            self.assertNotIn(claim, text, f"README must not claim what the repo cannot show: {claim!r}")


# ---------------------------------------------------------------- 6. CI

class TestCI(unittest.TestCase):
    """Fix 6: the tests run in CI."""

    def test_workflow_exists_and_runs_tests(self):
        path = os.path.join(ROOT, ".github", "workflows", "test.yml")
        self.assertTrue(os.path.isfile(path), "CI workflow missing")
        text = open(path, encoding="utf-8").read()
        self.assertIn("unittest", text)




class TestUpgrades(unittest.TestCase):
    def test_svg_audit_fails_on_style_import(self):
        import svg_audit
        with tempfile.TemporaryDirectory() as d:
            svg = os.path.join(d, "bad.svg")
            with open(svg, "w", encoding="utf-8") as fh:
                fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                         '<style>@import url("https://example.com/a.css");</style>'
                         '<rect width="80" height="80" x="10" y="10" fill="#111"/></svg>')
            info = svg_audit.audit(svg)
            codes = [f["code"] for f in info["findings"] if f["level"] == "FAIL"]
            self.assertIn("external-css", codes)

    def test_audit_package_fails_on_empty_package(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "brand.yaml"), "w", encoding="utf-8") as fh:
                fh.write("name: EmptyCo\nslug: emptyco\nartifacts:\n  strategy: false\n")
            res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "audit_package.py"), "--package", d],
                                 capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("nothing is built yet", res.stdout + res.stderr)

    def test_text_to_path_tracking_guardrail_and_outline(self):
        import text_to_path
        def _find_font(hints):
            for base in ("/usr/share/fonts", "/Library/Fonts", "C:\\Windows\\Fonts"):
                if not os.path.isdir(base):
                    continue
                for r, _, files in os.walk(base):
                    for fn in sorted(files):
                        if fn.lower().endswith((".ttf", ".otf")):
                            low = fn.lower()
                            if any(h in low for h in hints):
                                return os.path.join(r, fn)
            for base in ("/usr/share/fonts",):
                for r, _, files in os.walk(base):
                    for fn in sorted(files):
                        if fn.lower().endswith((".ttf", ".otf")):
                            return os.path.join(r, fn)
            return None
        latin_font = _find_font(["archivoblack", "dejavusans", "liberation", "noto", "droid"])
        self.assertIsNotNone(latin_font, "Expected at least one system TTF/OTF font for text_to_path test")
        with self.assertRaises(ValueError):
            text_to_path.text_to_svg_paths("TEST", latin_font, size=72, tracking=2.5)
        out = text_to_path.text_to_svg_paths("TEST", latin_font, size=72, tracking=0.04)
        self.assertIn("<path d=", out["svg_group"])
        self.assertGreater(out["width"], 0)
        thai_font = _find_font(["thai", "droidsansfallback"])
        if thai_font:
            th = text_to_path.text_to_svg_paths("บ้านระย้า", thai_font, size=72, tracking=0.0)
            self.assertIn("<path d=", th["svg_group"])
            self.assertGreater(th["width"], 0)

    def test_render_png_out_dir_16px_does_not_overwrite_512(self):
        import render_png
        with tempfile.TemporaryDirectory() as d:
            svg = os.path.join(d, "logo-primary.svg")
            with open(svg, "w", encoding="utf-8") as fh:
                fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                         '<rect x="10" y="10" width="80" height="80" fill="#141111"/></svg>')
            r1 = subprocess.run([sys.executable, os.path.join(SCRIPTS, "render_png.py"), svg,
                                 "--out-dir", d, "--size", "512"], capture_output=True, text=True)
            r2 = subprocess.run([sys.executable, os.path.join(SCRIPTS, "render_png.py"), svg,
                                 "--out-dir", d, "--size", "16"], capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertEqual(render_png.png_size(os.path.join(d, "logo-primary.png")), (512, 512))
            self.assertEqual(render_png.png_size(os.path.join(d, "logo-primary-16.png")), (16, 16))

    def test_guideline_uses_base64_img_logo_isolation_and_favicon_strip(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "assets"))
            with open(os.path.join(d, "brand.yaml"), "w", encoding="utf-8") as fh:
                fh.write("name: TestBrand\nslug: testbrand\n")
            for name in ("logo-primary.svg", "favicon.svg"):
                with open(os.path.join(d, "assets", name), "w", encoding="utf-8") as fh:
                    fh.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="24" fill="#111"/></svg>')
            out = os.path.join(d, "guideline.html")
            res = subprocess.run([sys.executable, os.path.join(SCRIPTS, "build_guideline.py"), d, "--out", out],
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            html_out = open(out, encoding="utf-8").read()
            self.assertIn("data:image/svg+xml;base64,", html_out)
            self.assertIn("favicon-strip", html_out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
