"""Reads and writes Little Wonder's glyph text format.

A glyph is a header line, then 10 rows of pixels, top to bottom, '#' lit and
'.' unlit:

    glyph U+30AC ガ  advance=1000 x=0  = カ + ゛
    ..........
    (10 rows)

The rows cover the font's whole pixel frame: row 0 is 7-8 pixels above the
baseline, row 7 sits on the baseline, rows 8-9 are descenders. One pixel is 100
font units and the em is 1000 units (10 pixels). `advance` is in font units, a
whole number of pixels; `x` is the column of the first row character, in
pixels from the origin (a few accents start one pixel left of it). The header's text after the fields is a note.
A note "= A" says the glyph is drawn exactly as A (Cyrillic А as Latin A, а as А);
the build checks it.
Blank lines and lines starting with '#' between glyphs are comments.
"""
import re
from dataclasses import dataclass

ROWS = 10
BASELINE_ROW = 7     # the row whose bottom edge is the baseline
PX = 100             # font units per pixel
UPM = 1000

HEADER = re.compile(r"glyph U\+([0-9A-F]{4,6}) ?(\S*)  advance=(\d+) x=(-?\d+)(?:  (.*))?$")


@dataclass
class Glyph:
    char: str
    rows: list
    advance: int
    x: int = 0
    note: str = ""

    def pixels(self):
        """(column, row) of each lit pixel: column in pixels from the origin, row 0 at the top."""
        return [(self.x + i, y) for y, r in enumerate(self.rows) for i, c in enumerate(r) if c == "#"]


def read_glyphs(path):
    glyphs, lines = [], open(path, encoding="utf-8").read().split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("glyph "):
            m = HEADER.match(line)
            assert m, f"{path}:{i + 1}: bad glyph line {line!r}"
            rows = lines[i + 1: i + 1 + ROWS]
            assert len(rows) == ROWS and all(set(r) <= {"#", "."} for r in rows), line
            assert len({len(r) for r in rows}) == 1, line
            glyphs.append(Glyph(chr(int(m.group(1), 16)), rows, int(m.group(3)), int(m.group(4)),
                                (m.group(5) or "").strip()))
            i += 1 + ROWS
        else:
            assert line == "" or line.startswith("#"), f"{path}:{i + 1}: unexpected line {line!r}"
            i += 1
    return glyphs


def write_glyphs(path, glyphs, header):
    out = [f"# {line}".rstrip() for line in header.strip("\n").split("\n")]
    out += ["# Format: see glyphfile.py.", ""]
    for g in glyphs:
        shown = g.char if g.char.isprintable() and not g.char.isspace() else ""
        out.append(f"glyph U+{ord(g.char):04X} {shown}  advance={g.advance} x={g.x}"
                   + (f"  {g.note}" if g.note else ""))
        out.extend(g.rows)
        out.append("")
    open(path, "w", encoding="utf-8").write("\n".join(out))
