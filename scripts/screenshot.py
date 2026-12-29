#!/usr/bin/env python3
"""screenshot.py — screenshot an HTML file (or URL) at desktop and phone widths
using Playwright's bundled Chromium. Falls back with a clear message if Playwright
is unavailable. Dependency: playwright (pip install playwright && playwright install
chromium) — optional; if absent, use any browser tool you have.
"""
import argparse
import os
import sys


def main():
    ap = argparse.ArgumentParser(description="screenshot HTML at two widths")
    ap.add_argument("html")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--widths", nargs="*", default=[1280, 380])
    args = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("screenshot: playwright not installed — try: pip install playwright && "
              "playwright install chromium. Or use any browser/screenshot tool you have.",
              file=sys.stderr)
        sys.exit(2)

    target = os.path.abspath(args.html)
    if not os.path.isfile(target):
        print(f"screenshot: no such file: {target}", file=sys.stderr)
        sys.exit(1)
    os.makedirs(args.out_dir, exist_ok=True)
    base = os.path.splitext(os.path.basename(target))[0]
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


if __name__ == "__main__":
    main()
