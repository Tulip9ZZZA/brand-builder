#!/usr/bin/env python3
"""build_guideline.py — generate a self-contained HTML brand guideline from a
brand package. Same package in, same guideline out.

Reads:
  brand.yaml         manifest (name, one_liner, tagline, archetype, …)
  strategy.md        ## Vision ## Mission ## Values ## Personality ## Positioning ## Audience ## Competitors
  verbal.md          ## Voice ## Messaging ## Tagline ## Story ## Vocabulary
  visual.md          ## Directions ## Chosen ## Colour ## Typography ## Imagery
  assets/palette.json  colours + contrast pairs (same file audit_package.py checks)
  assets/*.svg       every SVG is inlined; *_reversed / dark variants shown on dark tiles

Writes: guideline.html (single file, inline CSS + inline SVG, no external
requests, responsive). Deterministic except file mtimes. Missing sections are
skipped, so it works at every stage of the package.
"""
import argparse
import base64
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_package import contrast  # noqa: E402

CSS = """
:root{--ink:#1a1d1c;--paper:#faf9f6;--line:#e4e1da;--accent:#555;}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Georgia,'Times New Roman',serif;color:var(--ink);background:var(--paper);line-height:1.55}
main{max-width:880px;margin:0 auto;padding:24px 20px 80px}
header{padding:56px 0 32px;border-bottom:3px solid var(--ink)}
header h1{font-size:2.6rem;letter-spacing:-0.02em}
header p{color:var(--accent);margin-top:8px;font-size:1.1rem}
nav{position:sticky;top:0;background:var(--paper);border-bottom:1px solid var(--line);padding:10px 0;z-index:5}
nav div{max-width:880px;margin:0 auto;padding:0 20px;display:flex;gap:14px;flex-wrap:wrap}
nav a{font-family:Helvetica,Arial,sans-serif;font-size:.8rem;text-transform:uppercase;letter-spacing:.08em;color:var(--accent);text-decoration:none}
section{padding:40px 0;border-bottom:1px solid var(--line)}
h2{font-size:1.05rem;font-family:Helvetica,Arial,sans-serif;text-transform:uppercase;letter-spacing:.14em;margin-bottom:22px;color:var(--accent)}
h3{font-size:1.15rem;margin:22px 0 8px}
p,li{max-width:62ch}
ul{padding-left:20px;margin:8px 0}
table{border-collapse:collapse;width:100%;margin:14px 0;font-family:Helvetica,Arial,sans-serif;font-size:.88rem}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:#f1efe9;font-weight:600}
.logo-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.logo-tile{border:1px solid var(--line);border-radius:8px;padding:18px;display:flex;flex-direction:column;align-items:center;gap:12px;min-height:170px;justify-content:center}
.logo-tile.dark{background:#1b1d1c;border-color:#1b1d1c}
.logo-tile small{font-family:Helvetica,Arial,sans-serif;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;font-size:.7rem}
.logo-tile.dark small{color:#9a9c98}
.logo-tile svg{max-width:200px;max-height:120px;width:auto;height:auto}
.swatches{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px}
.swatch{border:1px solid var(--line);border-radius:8px;overflow:hidden;font-family:Helvetica,Arial,sans-serif;font-size:.82rem}
.swatch .chip{height:74px}
.swatch .meta{padding:10px}
.swatch .meta b{display:block}
.quote{border-left:3px solid var(--ink);padding:4px 16px;margin:14px 0;font-style:italic}
.dodont{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.dodont>div{border:1px solid var(--line);border-radius:8px;padding:14px}
.dodont h4{font-family:Helvetica,Arial,sans-serif;font-size:.8rem;text-transform:uppercase;letter-spacing:.1em;margin-bottom:8px}
footer{padding:28px 0;color:var(--accent);font-family:Helvetica,Arial,sans-serif;font-size:.78rem}
.hero-logo{max-width:220px;max-height:90px;margin-bottom:16px;display:block}
.logo-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.logo-tile img{max-width:200px;max-height:120px;width:auto;height:auto;display:block}
.favicon-strip{display:flex;gap:14px;flex-wrap:wrap;margin-top:16px;align-items:center}
.fav-chip{display:inline-flex;align-items:center;gap:8px;padding:8px 12px;border:1px solid var(--line);border-radius:8px;font-family:Helvetica,Arial,sans-serif;font-size:.75rem}
.fav-chip.dark{background:#1b1d1c;color:#f5f5f3;border-color:#1b1d1c}
.specimen{border:1px solid var(--line);border-radius:8px;padding:16px;margin-top:14px;background:#fff}
.specimen .big{font-size:1.6rem;letter-spacing:-0.01em;margin-bottom:6px}
.mock-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:16px}
.mock-card{border:1px solid var(--line);border-radius:8px;padding:14px;font-family:Helvetica,Arial,sans-serif;font-size:.82rem}
.mock-card.dark{background:var(--ink);color:var(--paper);border-color:var(--ink)}
@media (max-width:640px){.logo-grid,.mock-grid{grid-template-columns:1fr}}
@media (max-width:640px){header h1{font-size:2rem}.dodont{grid-template-columns:1fr}}
"""

DARK_MARKERS = ("reversed", "on-dark", "white", "knockout", "favicon")


def read(path):
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    return ""


def sections(markdown_text):
    """Split stage markdown into {heading: body} by ## headings."""
    out, current = {"_intro": []}, "_intro"
    for line in (markdown_text or "").splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            current = m.group(1).strip()
            out[current] = []
        else:
            out.setdefault(current, []).append(line)
    return {k: "\n".join(v).strip() for k, v in out.items() if "\n".join(v).strip()}


def md_to_html(text):
    """Small, safe subset: paragraphs, bullets, numbered lists, tables, ###/####
    subheads, links, bold/italic/code, quotes (fix 3)."""
    parts, buf = [], []

    def flush_para():
        if buf:
            parts.append("<p>%s</p>" % inline("".join(buf)))
            buf.clear()

    def inline(t):
        t = html.escape(t, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        def _link(m):
            url = m.group(2).strip()
            if not re.match(r"^(https?://|mailto:|#|/|\./)", url):
                return m.group(1)  # disallowed scheme: keep the text, drop the link
            return f"<a href=\"{url}\">{m.group(1)}</a>"
        t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", _link, t)
        return t

    clean = re.sub(r"<!--.*?-->", "", text or "", flags=re.S)
    lines = clean.splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            flush_para()
        elif s.startswith("### "):
            flush_para()
            parts.append("<h4>%s</h4>" % inline(s[4:]))
        elif s.startswith("#### "):
            flush_para()
            parts.append("<h5>%s</h5>" % inline(s[5:]))
        elif s.startswith("> "):
            flush_para()
            parts.append("<div class='quote'>%s</div>" % inline(s[2:]))
        elif s.startswith("| ") or s.startswith("|-") or (s.startswith("|") and i + 1 < len(lines)
                                                          and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1].strip())):
            # markdown table: header row + separator + body rows
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            i -= 1
            if len(rows) >= 2 and re.match(r"^[\s:|-]+$", "".join(rows[1])):
                header, body = rows[0], rows[2:]
                cells = "".join("<th>%s</th>" % inline(c) for c in header)
                out = ["<table><tr>%s</tr>" % cells]
                for row in body:
                    cells = "".join("<td>%s</td>" % inline(c) for c in row)
                    out.append("<tr>%s</tr>" % cells)
                parts.append("".join(out) + "</table>")
            else:
                for row in rows:
                    parts.append("<p>%s</p>" % inline(" | ".join(row)))
        elif re.match(r"^\d+[.)]\s+", s):
            flush_para()
            items = []
            while i < len(lines) and re.match(r"^\d+[.)]\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+[.)]\s+", "", lines[i].strip()))
                i += 1
            i -= 1
            parts.append("<ol>%s</ol>" % "".join("<li>%s</li>" % inline(it) for it in items))
        elif s.startswith("- ") or s.startswith("* "):
            flush_para()
            item = s[2:]
            while i + 1 < len(lines) and re.match(r"^\s{2,}\S", lines[i + 1]):
                i += 1
                item += " " + lines[i].strip()
            parts.append("<ul><li>%s</li></ul>" % inline(item))
        else:
            buf.append(s + " ")
        i += 1
    flush_para()
    # merge consecutive lists/tables of the same kind into one block
    CLOSERS = {"<ul>": "</ul>", "<ol>": "</ol>", "<table>": "</table>"}
    out = []
    for p in parts:
        kind = next((k for k in CLOSERS if p.startswith(k)), None)
        if kind and out and out[-1].startswith(kind):
            prev = out[-1][: -len(CLOSERS[kind])]      # drop previous closer
            out[-1] = prev + p[len(kind):]             # append new body (opener removed)
        else:
            out.append(p)
    return "\n".join(out)


def sanitize_svg(svg, tag):
    """Make an SVG safe to inline: no scripts, no event handlers, no external
    references, and no id clashes with other inlined SVGs (fix 2)."""
    # drop <script> elements entirely (paired or self-closing)
    svg = re.sub(r"<script[\s>][^<]*(?:<(?!/script>)[^<]*)*</script>", "", svg, flags=re.I | re.S)
    svg = re.sub(r"<script[^>]*/>", "", svg, flags=re.I)
    # drop event-handler attributes (onclick=…, onload=…, on*=
    svg = re.sub(r"\s+on[a-z]+\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)", "", svg, flags=re.I)
    # drop external-resource elements (remote images/uses) and external hrefs/srcs
    svg = re.sub(r"<(?:image|use)[^>]*\b(?:xlink:href|href|src)\s*=\s*[\"']https?://[^\"']*[\"'][^>]*>", "", svg, flags=re.I)
    svg = re.sub(r"\s(?:href|src)\s*=\s*[\"']https?://[^\"']*[\"']", "", svg, flags=re.I)
    svg = re.sub(r"\s(?:href|src)\s*=\s*[\"']javascript:[^\"']*[\"']", "", svg, flags=re.I)
    # namespace ids: id="X" -> id="{tag}X", and matching url(#X) / #X references
    ids = set(re.findall(r'\bid\s*=\s*["\']([^"\']+)["\']', svg))
    for i in ids:
        if not i:
            continue
        esc = re.escape(i)
        svg = re.sub(rf'\bid\s*=\s*["\']{esc}["\']', f'id="{tag}{esc}"', svg)
        svg = svg.replace(f"url(#{esc})", f"url(#{tag}{esc})")
        svg = re.sub(rf'((?:xlink:)?href\s*=\s*["\'])#{esc}(["\'])', rf"\g<1>#{tag}{esc}\g<2>", svg)
    return svg


def svg_for(pkg, fname, dark=False, tag=""):
    path = os.path.join(pkg, "assets", fname)
    if not os.path.isfile(path):
        return None
    svg = read(path)
    m = re.search(r"<svg[^>]*>", svg)
    if m and "width=" not in m.group(0):
        svg = svg.replace("<svg", '<svg width="200"', 1)
    return sanitize_svg(svg, tag)


def svg_img_tag(svg, alt, css_class="", width=None, height=None):
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    attrs = [f'src="data:image/svg+xml;base64,{b64}"', f'alt="{html.escape(alt)}"']
    if css_class:
        attrs.append(f'class="{css_class}"')
    if width:
        attrs.append(f'width="{width}"')
    if height:
        attrs.append(f'height="{height}"')
    return "<img " + " ".join(attrs) + "/>"


def _theme_css(pkg):
    pal_path = os.path.join(pkg, "assets", "palette.json")
    if not os.path.isfile(pal_path):
        return ""
    try:
        pal = json.load(open(pal_path, encoding="utf-8"))
        cols = pal.get("colors", [])
        if not cols:
            return ""
        from audit_package import luminance
        ranked = sorted([(luminance(c["hex"]) or 0.5, c["hex"]) for c in cols if c.get("hex")])
        ink = ranked[0][1]
        paper = ranked[-1][1] if ranked[-1][0] > 0.7 else "#faf9f6"
        accent = ranked[len(ranked) // 2][1]
        return f":root{{--ink:{ink};--paper:{paper};--accent:{accent};}}"
    except Exception:
        return ""


def logo_tiles(pkg):
    tiles = []
    candidates = sorted(f for f in os.listdir(os.path.join(pkg, "assets"))
                        if f.endswith(".svg")) if os.path.isdir(os.path.join(pkg, "assets")) else []
    for fname in candidates:
        dark = any(k in fname.lower() for k in DARK_MARKERS)
        tiles.append((fname, dark))
    order = ["primary", "horizontal", "stacked", "symbol", "wordmark", "mono", "one-colour", "one-color", "reversed", "favicon"]
    def rank(item):
        fname, _ = item
        low = fname.lower()
        for i, key in enumerate(order):
            if key in low:
                return (i, fname)
        return (len(order), fname)
    return sorted(tiles, key=rank)


def validate_palette(pal):
    """Return a list of problems; empty list = valid (fix 2)."""
    problems = []
    names = []
    for c in pal.get("colors", []):
        cname, hexv = c.get("name"), c.get("hex")
        if not cname or not isinstance(cname, str):
            problems.append(f"colour without a name: {c!r}")
        if not isinstance(hexv, str) or not re.fullmatch(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", hexv or ""):
            problems.append(f"colour '{cname}' has invalid hex {hexv!r} (want #RGB or #RRGGBB)")
        names.append(cname)
    dupes = sorted({n for n in names if n and names.count(n) > 1})
    if dupes:
        problems.append(f"duplicate colour names: {', '.join(dupes)}")
    known = {c.get("name") for c in pal.get("colors", [])}
    for pair in pal.get("pairs", []):
        if pair.get("fg") not in known or pair.get("bg") not in known:
            problems.append(f"pair {pair.get('fg')}/{pair.get('bg')} references unknown colour name")
        try:
            float(pair.get("min", 4.5))
        except (TypeError, ValueError):
            problems.append(f"pair {pair.get('fg')}/{pair.get('bg')} has non-numeric min {pair.get('min')!r}")
    return problems


def palette_section(pkg):
    pal_path = os.path.join(pkg, "assets", "palette.json")
    if not os.path.isfile(pal_path):
        return "", ""
    pal = json.load(open(pal_path, encoding="utf-8"))
    colours = pal.get("colors", [])
    sw = []
    for c in colours:
        hexv = c.get("hex", "#000000")
        r = int(hexv[1:3], 16); g = int(hexv[3:5], 16); b = int(hexv[5:7], 16)
        sw.append(
            f"<div class='swatch'><div class='chip' style='background:{hexv}'></div>"
            f"<div class='meta'><b>{html.escape(c.get('name',''))}</b>{hexv} · rgb({r},{g},{b})"
            f"<br><small>{html.escape(c.get('role',''))}</small></div></div>")
    sw_html = "<div class='swatches'>%s</div>" % "".join(sw)
    rows = []
    for pair in pal.get("pairs", []):
        fgc = next((c for c in colours if c.get("name") == pair.get("fg")), None)
        bgc = next((c for c in colours if c.get("name") == pair.get("bg")), None)
        if not fgc or not bgc:
            continue
        ratio = contrast(fgc["hex"], bgc["hex"])
        ok = ratio is not None and ratio >= float(pair.get("min", 4.5))
        rows.append(
            f"<tr><td><span style='background:{bgc['hex']};color:{fgc['hex']};padding:2px 10px;border-radius:4px'>Aa</span></td>"
            f"<td>{html.escape(pair.get('fg',''))} on {html.escape(pair.get('bg',''))}</td>"
            f"<td>{ratio:.2f}:1</td><td>{pair.get('min', 4.5)}:1</td>"
            f"<td>{'pass' if ok else 'FAIL'}</td></tr>")
    tbl = ("<h3>Contrast checks</h3><table><tr><th>Sample</th><th>Pair</th><th>Ratio</th>"
           "<th>Minimum</th><th>Result</th></tr>%s</table>" % "".join(rows)) if rows else ""
    return sw_html, tbl


def build(pkg, out_path):
    manifest = {}
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import brandpkg
        manifest = brandpkg.parse_yaml(read(os.path.join(pkg, "brand.yaml")))
    except Exception:
        pass
    name = manifest.get("name") or "Brand"
    one_liner = manifest.get("one_liner") or ""
    tagline = manifest.get("tagline") or ""

    strat = sections(read(os.path.join(pkg, "strategy.md")))
    verb = sections(read(os.path.join(pkg, "verbal.md")))
    vis = sections(read(os.path.join(pkg, "visual.md")))

    parts = []
    parts.append("<!doctype html><html lang='%s'><head><meta charset='utf-8'>"
                 "<meta name='viewport' content='width=device-width,initial-scale=1'>"
                 "<title>%s - Brand guidelines</title><style>%s%s</style></head><body>"
                 % (html.escape((manifest.get("languages") or ["en"])[0]), html.escape(name), CSS, _theme_css(pkg)))
    hero_svg = svg_for(pkg, "logo-primary.svg", tag="hero-") or svg_for(pkg, "logo-horizontal.svg", tag="hero-")
    hero_html = svg_img_tag(hero_svg, name + " logo", css_class="hero-logo") if hero_svg else ""
    parts.append("<main><header>%s<h1>%s</h1><p>%s</p></header>" % (hero_html, html.escape(name), html.escape(one_liner)))
    if tagline:
        parts.append("<p class='quote' style='font-size:1.2rem'>“%s”</p>" % html.escape(tagline))

    nav = []
    body = []

    # Logo
    tiles = logo_tiles(pkg)
    if tiles:
        nav.append(("logo", "Logo"))
        tile_html = []
        for idx, (fname, dark) in enumerate(tiles):
            svg = svg_for(pkg, fname, dark, tag=f"gl{idx}-")
            if svg is None:
                continue
            label = os.path.splitext(fname)[0].replace("_", " ").replace("-", " ")
            tile_html.append("<div class='logo-tile%s'>%s<small>%s</small></div>"
                             % (" dark" if dark else "", svg_img_tag(svg, label), html.escape(label)))
        fav_svg = svg_for(pkg, "favicon.svg", tag="fav-")
        fav_strip = ""
        if fav_svg:
            fav_strip = ("<div class='favicon-strip'>"
                         f"<span class='fav-chip'>{svg_img_tag(fav_svg, 'favicon 32px', width=32, height=32)} 32px light</span>"
                         f"<span class='fav-chip dark'>{svg_img_tag(fav_svg, 'favicon 32px dark', width=32, height=32)} 32px dark</span>"
                         f"<span class='fav-chip'>{svg_img_tag(fav_svg, 'favicon 16px', width=16, height=16)} 16px light</span>"
                         f"<span class='fav-chip dark'>{svg_img_tag(fav_svg, 'favicon 16px dark', width=16, height=16)} 16px dark</span>"
                         "</div>")
        body.append("<section id='logo'><h2>Logo</h2><div class='logo-grid'>%s</div>%s%s</section>"
                    % ("".join(tile_html), fav_strip,
                       md_to_html(vis.get("Logo usage", "")) if vis.get("Logo usage") else ""))

    # Colour — validate palette before building anything from it (fix 2)
    pal_path = os.path.join(pkg, "assets", "palette.json")
    if os.path.isfile(pal_path):
        try:
            pal_obj = json.load(open(pal_path, encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"palette: invalid JSON in {pal_path}: {exc}", file=sys.stderr)
            sys.exit(2)
        problems = validate_palette(pal_obj)
        if problems:
            for p in problems:
                print(f"palette: {p}", file=sys.stderr)
            print("palette: fix assets/palette.json before generating the guideline", file=sys.stderr)
            sys.exit(2)
    sw, tbl = palette_section(pkg)
    colour_body = md_to_html(vis.get("Colour", "") or vis.get("Color", ""))
    if sw or colour_body:
        nav.append(("colour", "Colour"))
        body.append("<section id='colour'><h2>Colour</h2>%s%s%s</section>" % (colour_body, sw, tbl))

    # Typography
    typo = vis.get("Typography", "")
    if typo:
        specimen = ("<div class='specimen'><div class='big'>Aa Bb Cc 0123456789 / ก ข ค ง บ้านระย้า</div>"
                    "<div>The quick brown fox jumps over the lazy dog. เป็นมนุษย์สุดประเสริฐเลิศคุณค่า</div></div>")
        mocks = ("<div class='mock-grid'>"
                 f"<div class='mock-card'><b>Web Header</b><br>{html.escape(name)} &middot; Shop &middot; Story &middot; Contact</div>"
                 f"<div class='mock-card dark'><b>Signage Plaque</b><br>{html.escape(name)}</div>"
                 f"<div class='mock-card'><b>Packaging Stamp</b><br>{html.escape(tagline or name)}</div>"
                 f"<div class='mock-card dark'><b>Key Tag</b><br>{html.escape(name[:18])}</div>"
                 "</div>")
        nav.append(("typography", "Type"))
        body.append("<section id='typography'><h2>Typography</h2>%s</section>" % md_to_html(typo))

    # Imagery
    imagery = vis.get("Imagery", "")
    if imagery:
        nav.append(("imagery", "Imagery"))
        body.append("<section id='imagery'><h2>Imagery</h2>%s</section>" % md_to_html(imagery))

    # Strategy
    if strat:
        nav.append(("strategy", "Strategy"))
        chunks = []
        for key in ("Positioning", "Audience", "Competitors", "First surfaces",
                    "Vision", "Mission", "Values", "Personality"):
            if strat.get(key):
                chunks.append("<h3>%s</h3>%s" % (html.escape(key), md_to_html(strat[key])))
        body.append("<section id='strategy'><h2>Strategy</h2>%s</section>" % "".join(chunks))

    # Verbal
    if verb:
        nav.append(("verbal", "Voice & words"))
        chunks = []
        for key in ("Voice", "Messaging", "Tagline", "Story", "Vocabulary", "Name"):
            if verb.get(key):
                chunks.append("<h3>%s</h3>%s" % (html.escape(key), md_to_html(verb[key])))
        body.append("<section id='verbal'><h2>Voice &amp; words</h2>%s</section>" % "".join(chunks))

    # Visual directions / rationale
    chosen = vis.get("Chosen", "")
    if chosen:
        nav.append(("chosen-direction", "Direction"))
        body.append("<section id='chosen-direction'><h2>Chosen direction</h2>%s</section>" % md_to_html(chosen))

    if nav:
        parts.append("<nav><div>%s</div></nav>" % "".join(
            "<a href='#%s'>%s</a>" % (sid, html.escape(label)) for sid, label in nav))
    parts.extend(body)
    parts.append("<footer>Generated from the brand package by build_guideline.py — regenerate instead of editing by hand.</footer>")
    parts.append("</main></body></html>")

    out = "\n".join(parts)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {out_path} ({len(out)} bytes)")


def main():
    ap = argparse.ArgumentParser(description="build self-contained HTML guideline from a brand package")
    ap.add_argument("package")
    ap.add_argument("--out", default=None, help="output path (default: <package>/guideline.html)")
    args = ap.parse_args()
    build(args.package, args.out or os.path.join(args.package, "guideline.html"))


if __name__ == "__main__":
    main()
