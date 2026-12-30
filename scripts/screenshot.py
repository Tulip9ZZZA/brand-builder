#!/usr/bin/env python3
"""screenshot.py - screenshot an HTML file at desktop and phone widths.

Uses Playwright Chromium when available, falling back to WeasyPrint + pdftocairo
(+ Pillow stitching) when Playwright is not installed.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile


def _screenshot_weasyprint(target, out_dir, widths, base):
    import weasyprint
    from PIL import Image
    if not shutil.which("pdftocairo"):
        raise RuntimeError("pdftocairo not installed")
    for width in widths:
        w = int(width)
        with tempfile.TemporaryDirectory() as tmp:
            pdf = os.path.join(tmp, f"{base}-{w}.pdf")
            css = weasyprint.CSS(string=f"@page {{ size: {w}px 1600px; margin: 0; }}")
            weasyprint.HTML(filename=target).write_pdf(pdf, stylesheets=[css])
            prefix = os.path.join(tmp, "page")
            subprocess.run(["pdftocairo", "-png", "-r", "96", pdf, prefix], check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            pages = sorted(os.path.join(tmp, f) for f in os.listdir(tmp) if f.startswith("page") and f.endswith(".png"))
            imgs = [Image.open(p).convert("RGB") for p in pages]
            total_h = sum(im.height for im in imgs)
            max_w = max(im.width for im in imgs)
            stitched = Image.new("RGB", (max_w, total_h), (255, 255, 255))
            y = 0
            for im in imgs:
                stitched.paste(im, (0, y))
                y += im.height
            out = os.path.join(out_dir, f"{base}-{w}.png")
            stitched.save(out)
            print(f"wrote {out} (weasyprint)")


def main():
    ap = argparse.ArgumentParser(description="screenshot HTML at two widths")
    ap.add_argument("html")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--widths", nargs="*", default=[1280, 380])
    args = ap.parse_args()

    target = os.path.abspath(args.html)
    if not os.path.isfile(target):
        print(f"screenshot: no such file: {target}", file=sys.stderr)
        sys.exit(1)
    os.makedirs(args.out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(target))[0]

    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for width in args.widths:
                page = browser.new_page(viewport={"width": int(width), "height": 1200})
                page.goto("file://" + target)
                page.wait_for_timeout(300)
                out = os.path.join(args.out_dir, f"{base}-{width}.png")
                page.screenshot(path=out, full_page=True)
                print(f"wrote {out}")
                page.close()
            browser.close()
        return
    except Exception:
        pass

    try:
        _screenshot_weasyprint(target, args.out_dir, args.widths, base)
    except Exception as exc:
        print(f"screenshot: neither playwright nor weasyprint+pdftocairo available ({exc})", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
