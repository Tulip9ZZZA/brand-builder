#!/usr/bin/env python3
"""Convert text in an OFL/free-licensed font into pure SVG <path> outlines.

Uses fontTools for glyph outlines and libharfbuzz (when installed) for complex
script shaping such as Thai vowel/tone-mark positioning.

Usage:
  python3 scripts/text_to_path.py "Brand" --font /path/to/Font.ttf --size 72
  python3 scripts/text_to_path.py "บ้านระย้า" --font /path/to/NotoSerifThai-Bold.ttf --size 72 --tracking 0.02
"""
import argparse
import ctypes
import ctypes.util
import json
import os
import sys

sys.dont_write_bytecode = True


def _load_harfbuzz():
    lib_name = ctypes.util.find_library("harfbuzz") or "libharfbuzz.so.0"
    try:
        hb = ctypes.CDLL(lib_name)
    except OSError:
        return None

    class HbGlyphInfo(ctypes.Structure):
        _fields_ = [("codepoint", ctypes.c_uint32), ("mask", ctypes.c_uint32),
                    ("cluster", ctypes.c_uint32), ("var1", ctypes.c_uint32), ("var2", ctypes.c_uint32)]

    class HbGlyphPos(ctypes.Structure):
        _fields_ = [("x_advance", ctypes.c_int32), ("y_advance", ctypes.c_int32),
                    ("x_offset", ctypes.c_int32), ("y_offset", ctypes.c_int32), ("var", ctypes.c_uint32)]

    hb.hb_blob_create_from_file.argtypes = [ctypes.c_char_p]
    hb.hb_blob_create_from_file.restype = ctypes.c_void_p
    hb.hb_face_create.argtypes = [ctypes.c_void_p, ctypes.c_uint]
    hb.hb_face_create.restype = ctypes.c_void_p
    hb.hb_font_create.argtypes = [ctypes.c_void_p]
    hb.hb_font_create.restype = ctypes.c_void_p
    hb.hb_buffer_create.restype = ctypes.c_void_p
    hb.hb_buffer_add_utf8.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int, ctypes.c_uint, ctypes.c_int]
    hb.hb_buffer_guess_segment_properties.argtypes = [ctypes.c_void_p]
    hb.hb_shape.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
    hb.hb_buffer_get_glyph_infos.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint)]
    hb.hb_buffer_get_glyph_infos.restype = ctypes.POINTER(HbGlyphInfo)
    hb.hb_buffer_get_glyph_positions.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint)]
    hb.hb_buffer_get_glyph_positions.restype = ctypes.POINTER(HbGlyphPos)
    for fn in ("hb_buffer_destroy", "hb_font_destroy", "hb_face_destroy", "hb_blob_destroy"):
        getattr(hb, fn).argtypes = [ctypes.c_void_p]
    return hb


def _shape_with_harfbuzz(font_path, text, ttfont):
    hb = _load_harfbuzz()
    if hb is None:
        return None
    blob = hb.hb_blob_create_from_file(os.fsencode(font_path))
    face = hb.hb_face_create(blob, 0)
    hfont = hb.hb_font_create(face)
    buf = hb.hb_buffer_create()
    encoded = text.encode("utf-8")
    hb.hb_buffer_add_utf8(buf, encoded, len(encoded), 0, len(encoded))
    hb.hb_buffer_guess_segment_properties(buf)
    hb.hb_shape(hfont, buf, None, 0)
    n_info = ctypes.c_uint(0)
    n_pos = ctypes.c_uint(0)
    infos = hb.hb_buffer_get_glyph_infos(buf, ctypes.byref(n_info))
    poses = hb.hb_buffer_get_glyph_positions(buf, ctypes.byref(n_pos))
    glyph_order = ttfont.getGlyphOrder()
    shaped = []
    for i in range(n_info.value):
        gid = infos[i].codepoint
        gname = glyph_order[gid] if 0 <= gid < len(glyph_order) else ".notdef"
        shaped.append((gname, poses[i].x_advance, poses[i].x_offset, poses[i].y_offset))
    hb.hb_buffer_destroy(buf)
    hb.hb_font_destroy(hfont)
    hb.hb_face_destroy(face)
    hb.hb_blob_destroy(blob)
    return shaped


def _font_metadata(ttfont):
    name_tbl = ttfont["name"]
    family = name_tbl.getDebugName(1) or "Unknown"
    subfamily = name_tbl.getDebugName(2) or "Regular"
    license_str = name_tbl.getDebugName(13) or name_tbl.getDebugName(14) or "unspecified"
    return {"family": family, "style": subfamily, "license": license_str[:160]}


def text_to_svg_paths(text, font_path, size=72.0, fill="#141111", tracking=0.0, x=0.0, y=0.0):
    """Convert text to an SVG <g> of outlined <path> elements.

    tracking is in em units (e.g. 0.04 = +4% of size). Values with abs(tracking) > 1.0
    are rejected to prevent accidental pixel-unit inputs.
    """
    if abs(tracking) > 1.0:
        raise ValueError(f"tracking must be in em units (abs(tracking) <= 1.0), got {tracking}")
    if not os.path.isfile(font_path):
        raise FileNotFoundError(f"font not found: {font_path}")

    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.ttLib import TTFont

    ttfont = TTFont(font_path)
    upm = ttfont["head"].unitsPerEm
    scale = float(size) / float(upm)
    glyph_set = ttfont.getGlyphSet()
    shaped = _shape_with_harfbuzz(font_path, text, ttfont)
    if shaped is None:
        cmap = ttfont.getBestCmap() or {}
        hmtx = ttfont["hmtx"]
        shaped = []
        for ch in text:
            gname = cmap.get(ord(ch), ".notdef")
            adv = hmtx[gname][0] if gname in hmtx.metrics else upm // 2
            shaped.append((gname, adv, 0, 0))

    cursor_x = float(x)
    baseline_y = float(y)
    track_px = float(tracking) * float(size)
    paths = []
    for gname, x_adv, x_off, y_off in shaped:
        if gname in glyph_set:
            pen = SVGPathPen(glyph_set)
            tx = cursor_x + x_off * scale
            ty = baseline_y - y_off * scale
            tpen = TransformPen(pen, (scale, 0, 0, -scale, tx, ty))
            glyph_set[gname].draw(tpen)
            d = pen.getCommands()
            if d:
                paths.append(f'<path d="{d}" fill="{fill}"/>')
        cursor_x += x_adv * scale + (track_px if x_adv > 0 else 0.0)

    width = max(0.0, cursor_x - float(x) - (track_px if shaped else 0.0))
    return {
        "svg_group": "<g>" + "".join(paths) + "</g>",
        "paths": paths,
        "width": round(width, 2),
        "font": _font_metadata(ttfont),
        "shaped_with": "harfbuzz" if _load_harfbuzz() else "cmap",
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text")
    ap.add_argument("--font", required=True, help="path to .ttf or .otf font file")
    ap.add_argument("--size", type=float, default=72.0)
    ap.add_argument("--fill", default="#141111")
    ap.add_argument("--tracking", type=float, default=0.0, help="letter spacing in em units (|tracking| <= 1.0)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    res = text_to_svg_paths(args.text, args.font, size=args.size, fill=args.fill, tracking=args.tracking)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(res["svg_group"])


if __name__ == "__main__":
    main()
