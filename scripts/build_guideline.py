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
    """Small, safe subset: paragraphs, bullets, bold, quotes, tables skipped (rare in stage files)."""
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
        return t
    for line in (text or "").splitlines():
        s = line.strip()
        if not s:
            flush_para()
        elif s.startswith("- ") or s.startswith("* "):
            flush_para()
            parts.append("<ul><li>%s</li></ul>" % inline(s[2:]))
        elif s.startswith("> "):
            flush_para()
            parts.append("<div class='quote'>%s</div>" % inline(s[2:]))
        else:
            buf.append(s + " ")
    flush_para()
    # merge consecutive uls
    out, prev_ul = [], False
    for p in parts:
        is_ul = p.startswith("<ul>")
        if is_ul and prev_ul:
            out[-1] = out[-1][:-len("</ul>")] + p[len("<ul>"):]
        else:
            out.append(p)
        prev_ul = is_ul
    return "\n".join(out)


def svg_for(pkg, fname, dark=False):
    path = os.path.join(pkg, "assets", fname)
    if not os.path.isfile(path):
        return None
    svg = read(path)
    m = re.search(r"<svg[^>]*>", svg)
    if m and "width=" not in m.group(0):
        svg = svg.replace("<svg", '<svg width="200"', 1)
    # strip <title> duplication noise is fine to keep; no scripts allowed
    return svg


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
                 "<title>%s — Brand guidelines</title><style>%s</style></head><body>"
                 % (html.escape((manifest.get("languages") or ["en"])[0]), html.escape(name), CSS))
    parts.append("<main><header><h1>%s</h1><p>%s</p></header>" % (html.escape(name), html.escape(one_liner)))
    if tagline:
        parts.append("<p class='quote' style='font-size:1.2rem'>“%s”</p>" % html.escape(tagline))

    nav = []
    body = []

    # Logo
    tiles = logo_tiles(pkg)
    if tiles:
        nav.append(("logo", "Logo"))
        tile_html = []
        for fname, dark in tiles:
            svg = svg_for(pkg, fname, dark)
            if svg is None:
                continue
            label = os.path.splitext(fname)[0].replace("_", " ").replace("-", " ")
            tile_html.append("<div class='logo-tile%s'>%s<small>%s</small></div>"
                             % (" dark" if dark else "", svg, html.escape(label)))
        body.append("<section id='logo'><h2>Logo</h2><div class='logo-grid'>%s</div>%s</section>"
                    % ("".join(tile_html),
                       md_to_html(vis.get("Logo usage", "")) if vis.get("Logo usage") else ""))

    # Colour
    sw, tbl = palette_section(pkg)
    colour_body = md_to_html(vis.get("Colour", "") or vis.get("Color", ""))
    if sw or colour_body:
        nav.append(("colour", "Colour"))
        body.append("<section id='colour'><h2>Colour</h2>%s%s%s</section>" % (colour_body, sw, tbl))

    # Typography
    typo = vis.get("Typography", "")
    if typo:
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
