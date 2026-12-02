"""Builds Little Wonder from the glyph tables in src/.

    python build.py

The font is src/latin.txt, then src/kana.txt for every character the Latin
table doesn't draw, then src/extra.txt (ー). Every glyph is drawn as pixel
squares of 100 font units, 1000 units per em.

Writes fonts/LittleWonder.ttf, .woff2 and .bdf and fonts/LittleWonder-chart.png
(every glyph, 4x), checks that every outline point and advance is on the pixel
grid, and renders every glyph from the built TTF to compare it with the source
pixels.
"""
import datetime
import re
import unicodedata
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

import render

from glyphfile import Glyph, read_glyphs, BASELINE_ROW, PX, UPM

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
FAMILY = "Little Wonder"
STEM = "LittleWonder"     # file names and the PostScript name
VERSION = "1.005"
RELEASE_DATE = datetime.datetime(2026, 12, 2, tzinfo=datetime.timezone.utc)

# Vertical metrics: 7 px above the baseline, 2 below, and a 30-unit line gap,
# as the games that use the font have always laid it out.
ASCENT, DESCENT, LINE_GAP = 700, 200, 30
WIN_ASCENT, WIN_DESCENT = 956, 356
CAP_HEIGHT = X_HEIGHT = 500

COPYRIGHT = [
    "Copyright 2026 The x5y8pxNegaTape Project Authors (https://github.com/hicchicc/x5y8pxNegaTape)",
    "Copyright 2026 The NegaPico Project Authors (https://github.com/hicchicc/NegaPico)",
    "Copyright 2026 explodi (https://github.com/explodi/little-wonder)",
]
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
LICENSE_URL = "https://openfontlicense.org"


def load():
    """All glyphs: Latin first, then kana, then the additions."""
    merged = {}
    for name in ("latin.txt", "kana.txt", "extra.txt"):
        for g in read_glyphs(ROOT / "src" / name):
            merged.setdefault(g.char, g)
    return sorted(merged.values(), key=lambda g: ord(g.char))


def glyph_name(ch):
    if ch == " ":
        return "space"
    cp = ord(ch)
    return f"uni{cp:04X}" if cp <= 0xFFFF else f"u{cp:05X}"


def outline(pixels):
    """Traces the union of the lit pixels into closed contours, clockwise
    (TrueType's outer direction), in pixels, y up from the baseline."""
    edges = set()
    for x, row in pixels:
        b, t = BASELINE_ROW - row, BASELINE_ROW - row + 1
        for e in (((x, b), (x, t)), ((x, t), (x + 1, t)), ((x + 1, t), (x + 1, b)), ((x + 1, b), (x, b))):
            if (e[1], e[0]) in edges:
                edges.remove((e[1], e[0]))   # shared with a neighbouring pixel: interior
            else:
                edges.add(e)
    out = {}
    for a, b in sorted(edges):
        out.setdefault(a, []).append(b)
    contours = []
    while out:
        start = min(out)
        pts, cur, prev = [start], start, None
        while True:
            nexts = out[cur]
            if len(nexts) > 1 and prev is not None:
                # Two pixels touching at a corner: take the right-hand turn so
                # each pixel group stays its own contour.
                dx, dy = cur[0] - prev[0], cur[1] - prev[1]
                nexts.sort(key=lambda n: -((n[0] - cur[0]) * dy - (n[1] - cur[1]) * dx))
            nxt = nexts.pop(0)
            if not nexts:
                del out[cur]
            prev, cur = cur, nxt
            if cur == start:
                break
            pts.append(cur)
        n = len(pts)   # drop the points in the middle of straight runs
        contours.append([p for i, p in enumerate(pts)
                         if (pts[i - 1][0] - p[0]) * (pts[(i + 1) % n][1] - p[1])
                         != (pts[i - 1][1] - p[1]) * (pts[(i + 1) % n][0] - p[0])])
    return contours


def draw_glyph(contours):
    pen = TTGlyphPen(None)
    for c in contours:
        pen.moveTo((c[0][0] * PX, c[0][1] * PX))
        for x, y in c[1:]:
            pen.lineTo((x * PX, y * PX))
        pen.closePath()
    return pen.glyph()


def fullwidth(chars):
    """Full-width ASCII forms (U+FF01-U+FF5E) whose ASCII character the font draws,
    each with that character: they share its glyph and its half-width advance."""
    return {chr(cp): chr(cp - 0xFEE0) for cp in range(0xFF01, 0xFF5F)
            if chr(cp - 0xFEE0) in chars and chr(cp) not in chars}


def build_ttf(glyphs):
    # Characters that draw the same (a-z and A-Z) share one glyph.
    names, glyf, metrics, cmap = {}, {}, {}, {}
    notdef = [(x, y) for y in range(3, 8) for x in range(3) if x in (0, 2) or y in (3, 7)]
    glyf[".notdef"], metrics[".notdef"] = draw_glyph(outline(notdef)), (400, 0)
    for g in glyphs:
        key = (tuple(sorted(g.pixels())), g.advance)
        if key not in names:
            names[key] = glyph_name(g.char)
            glyf[names[key]] = draw_glyph(outline(g.pixels()))
            metrics[names[key]] = (g.advance, min((x for x, _ in g.pixels()), default=0) * PX)
        cmap[ord(g.char)] = names[key]
    for wide, ascii_ in fullwidth({g.char for g in glyphs}).items():
        cmap[ord(wide)] = cmap[ord(ascii_)]
    order = [".notdef"] + sorted(set(cmap.values()), key=lambda n: min(c for c, m in cmap.items() if m == n))
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=ASCENT, descent=-DESCENT, lineGap=LINE_GAP)
    fb.setupNameTable({
        "copyright": " ".join(COPYRIGHT),
        "familyName": FAMILY,
        "styleName": "Regular",
        "uniqueFontIdentifier": f"{VERSION};NONE;{STEM}-Regular",
        "fullName": FAMILY,
        "version": f"Version {VERSION}",
        "psName": f"{STEM}-Regular",
        "manufacturer": "explodi",
        "designer": "explodi, hicc",
        "description": "A tiny pixel font for games: Latin and Cyrillic capitals and Japanese kana on one grid, "
                       "with the long-vowel mark ー.",
        "vendorURL": "https://github.com/explodi/little-wonder",
        "designerURL": "https://github.com/explodi/little-wonder",
        "licenseDescription": LICENSE,
        "licenseInfoURL": LICENSE_URL,
    })
    fb.setupOS2(
        version=4, achVendID="NONE", fsType=0,
        usWeightClass=400, usWidthClass=5,
        fsSelection=0x40,                      # REGULAR
        sTypoAscender=ASCENT, sTypoDescender=-DESCENT, sTypoLineGap=LINE_GAP,
        usWinAscent=WIN_ASCENT, usWinDescent=WIN_DESCENT,
        sxHeight=X_HEIGHT, sCapHeight=CAP_HEIGHT,
        ulCodePageRange1=(1 << 0) | (1 << 2) | (1 << 17),   # Latin 1, Cyrillic, JIS/Japan
        ulCodePageRange2=0,
    )
    fb.setupPost(isFixedPitch=0, underlinePosition=-PX, underlineThickness=PX)
    fb.setupHead(unitsPerEm=UPM, fontRevision=float(VERSION))
    font = fb.font
    # FreeType hands a TrueType font with no instructions at all to its
    # autohinter, which may nudge rows. One no-op instruction on .notdef keeps
    # it on the TrueType interpreter, which leaves these outlines alone.
    from fontTools.ttLib.tables import ttProgram
    program = ttProgram.Program()
    program.fromAssembly(["SVTCA[0]"])
    font["glyf"][".notdef"].program = program
    font["maxp"].maxSizeOfInstructions = len(program.getBytecode())
    font["OS/2"].recalcUnicodeRanges(font)
    stamp = timestampSinceEpoch(int(RELEASE_DATE.timestamp()))
    font["head"].created = font["head"].modified = stamp
    return font


def write_bdf(glyphs, path):
    """The same glyphs as a 10-pixel bitmap font."""
    rows = len(glyphs[0].rows)
    desc = rows - BASELINE_ROW - 1
    lines = [
        "STARTFONT 2.1",
        f"FONT -explodi-{FAMILY}-Medium-R-Normal--{UPM // PX}-{UPM // PX * 10}-75-75-P-40-ISO10646-1",
        f"SIZE {UPM // PX} 75 75",
        f"FONTBOUNDINGBOX 10 {rows} 0 -{desc}",
        "STARTPROPERTIES 8",
        f'FAMILY_NAME "{FAMILY}"',
        'WEIGHT_NAME "Medium"',
        f"PIXEL_SIZE {UPM // PX}",
        f"FONT_ASCENT {BASELINE_ROW + 1}",
        f"FONT_DESCENT {desc}",
        f'COPYRIGHT "{" ".join(COPYRIGHT)}"',
        f'NOTICE "{LICENSE}"',
        "DEFAULT_CHAR 32",
        "ENDPROPERTIES",
        f"CHARS {len(glyphs)}",
    ]
    for g in glyphs:
        width = len(g.rows[0])
        nbytes = (width + 7) // 8
        lines += [
            f"STARTCHAR {glyph_name(g.char)}",
            f"ENCODING {ord(g.char)}",
            f"SWIDTH {g.advance} 0",
            f"DWIDTH {(g.advance + PX // 2) // PX} 0",
            f"BBX {width} {rows} {g.x} -{desc}",
            "BITMAP",
        ]
        for r in g.rows:
            bits = int(r.replace("#", "1").replace(".", "0").ljust(nbytes * 8, "0"), 2)
            lines.append(f"{bits:0{nbytes * 2}X}")
        lines.append("ENDCHAR")
    lines.append("ENDFONT")
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def chart(glyphs, ttf, path, scale=4):
    """Every glyph in code point order, rendered from the TTF at 1 px per pixel."""
    cols, cw, ch = 16, 13, 12
    rows = -(-len(glyphs) // cols)
    im = Image.new("RGB", (cols * cw + 2, rows * ch + 2), (24, 20, 37))
    d = ImageDraw.Draw(im)
    for i, g in enumerate(glyphs):
        x, y = 2 + i % cols * cw, 2 + i // cols * ch
        d.rectangle([x, y, x + -(-g.advance // PX) - 1, y + 9], fill=(45, 38, 68))
        im.paste((255, 241, 232), (x - 1, y), render.line(ttf, g.char, UPM // PX, pad=1))
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(path)


def check_ttf(glyphs, ttf):
    """Renders each glyph from the built TTF at 10 px (one pixel per font pixel)
    and compares it with the source pixels and advance."""
    tt = TTFont(ttf)
    cmap = tt.getBestCmap()
    for g in glyphs:
        assert tt["hmtx"][cmap[ord(g.char)]][0] == g.advance, g.char
        im = render.line(ttf, g.char, UPM // PX, pad=2)
        got = [(x - 2, y) for y in range(im.height) for x in range(im.width) if im.getpixel((x, y))]
        assert sorted(got) == sorted(g.pixels()), (g.char, got, g.pixels())


def check_charset(ttf):
    """The font has every character of charsets/en-es-de-fr-pt-it-pl-tr-ru-uk-ja.txt,
    and the spaces: the space, the no-break space and French's narrow no-break space."""
    need = " \u00a0\u202f" + "".join(line.strip() for line in open(ROOT / "charsets" / "en-es-de-fr-pt-it-pl-tr-ru-uk-ja.txt", encoding="utf-8")
                         if line.strip() and not line.startswith("#"))
    cmap = TTFont(ttf).getBestCmap()
    missing = [ch for ch in need if ord(ch) not in cmap]
    assert not missing, f"missing from the eleven-language set: {''.join(missing)!r}"
    return len(set(need))


def check_fullwidth(glyphs, ttf):
    """Every full-width form maps to its ASCII character's glyph."""
    cmap = TTFont(ttf).getBestCmap()
    pairs = fullwidth({g.char for g in glyphs})
    assert len(pairs) == 94, len(pairs)
    for wide, ascii_ in pairs.items():
        assert cmap[ord(wide)] == cmap[ord(ascii_)], (wide, cmap.get(ord(wide)), cmap[ord(ascii_)])
    return len(pairs)


def check_grid(ttf):
    """Every advance and outline point must be a whole number of pixels."""
    font = TTFont(ttf)
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        adv, lsb = font["hmtx"][name]
        assert adv % PX == 0 and lsb % PX == 0, (name, adv, lsb)
        coords = glyf[name].getCoordinates(glyf)[0] if glyf[name].numberOfContours else []
        off = [p for p in coords if p[0] % PX or p[1] % PX]
        assert not off, (name, off)


def main():
    glyphs = load()
    by_char = {g.char: g for g in glyphs}
    for g in glyphs:   # voiced kana: the base, then the mark's cell
        m = re.fullmatch(r"= (.) \+ (.)", g.note)
        if m:
            base, mark = by_char[m.group(1)], by_char[m.group(2)]
            assert g.rows == [a + b for a, b in zip(base.rows, mark.rows)], g.char
            assert unicodedata.normalize("NFD", g.char)[0] == base.char
        m = re.fullmatch(r"= (.)", g.note)   # drawn exactly as another character (Cyrillic А = Latin A)
        if m:
            same = by_char[m.group(1)]
            assert (g.rows, g.advance, g.x) == (same.rows, same.advance, same.x), (g.char, same.char)
    FONTS.mkdir(exist_ok=True)
    ttf = FONTS / f"{STEM}.ttf"
    build_ttf(glyphs).save(ttf, reorderTables=True)
    check_grid(ttf)
    font = TTFont(ttf)
    font.flavor = "woff2"
    font.save(FONTS / f"{STEM}.woff2")
    by_char = {g.char: g for g in glyphs}
    wide = [Glyph(w, by_char[a].rows, by_char[a].advance, by_char[a].x) for w, a in fullwidth(by_char).items()]
    write_bdf(sorted(glyphs + wide, key=lambda g: ord(g.char)), FONTS / f"{STEM}.bdf")
    chart(glyphs, ttf, FONTS / f"{STEM}-chart.png")
    check_ttf(glyphs, ttf)
    n = check_fullwidth(glyphs, ttf)
    m = check_charset(ttf)
    print(f"{len(glyphs)} characters and {n} full-width forms; all {m} of the eleven-language set; wrote {', '.join(sorted(p.name for p in FONTS.iterdir()))}")


if __name__ == "__main__":
    main()
