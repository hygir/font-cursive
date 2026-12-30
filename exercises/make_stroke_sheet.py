#!/usr/bin/env python3
"""Exercise workbook for the shared strokes (exercises/stroke-practice.pdf).

    uv run python -m exercises.make_stroke_sheet        (from the top folder of the repo)

Each row: the stroke in the font now, light copies to trace, then empty places.
Strokes that no letter uses are left out.
The size on paper is the same as on the letter sheets (sheet: unit in settings.yaml).
"""
from io import BytesIO
from pathlib import Path

from fontTools.misc.timeTools import timestampSinceEpoch
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from font import hygir_font as h
from font.sheet_drawing import MARGIN, NUMBER, draw_lines, draw_paths

OUTPUT = Path(__file__).with_name("stroke-practice.pdf")
UNIT = h.SETTINGS["sheet"]["unit"] / 100  # mm per drawing unit
TRACE = 3     # light copies in a row
EMPTY = 3     # empty places in a row
LABEL = 6     # mm above each row for the stroke name
GAP = 2.5     # mm between rows
HEADER = 13   # mm
START = 9     # mm from the left of a cell to the stroke
DOT = "#d1495b"

WIDTH, HEIGHT = letter[0] / mm - 2 * MARGIN, letter[1] / mm
CELL = WIDTH / (1 + TRACE + EMPTY)
TOP = max(h.ABOVE) * UNIT
ROW = LABEL + TOP + h.BELOW * UNIT + GAP
ROWS = int((HEIGHT - 2 * MARGIN - HEADER + GAP) // ROW)


def draw_header(c, page, pages):
    top = HEIGHT - MARGIN
    c.setFillGray(0)
    c.setFont("Helvetica-Bold", 5 * mm)
    c.drawString(MARGIN * mm, (top - 4) * mm, "Stroke practice")
    c.setFillGray(0.35)
    c.setFont("Helvetica", 3.2 * mm)
    c.drawString(MARGIN * mm, (top - 9) * mm,
                 "Start at the red dot. Trace the light strokes, then write your own.")
    c.drawRightString((MARGIN + WIDTH) * mm, (top - 4) * mm, f"{page} / {pages}")


def draw_lean(c, x, base, width):
    """Slanted lines one letter width apart."""
    c.setStrokeGray(0.75)
    c.setLineWidth(0.12 * mm)
    for line in (0, width):
        at = x + line * UNIT
        c.line((at - h.BELOW * h.SLANT * UNIT) * mm, (base - h.BELOW * UNIT) * mm,
               (at + max(h.ABOVE) * h.SLANT * UNIT) * mm, (base + TOP) * mm)


def draw_start(c, x, base, path):
    """Red dot where the pen starts."""
    px, py = h.smooth(h.parse(path)[0])[0]
    py = h.fit_guides(py, h.ABOVE, h.BELOW)
    c.setFillColor(DOT)
    c.circle((x + (px + h.SLANT * py) * UNIT) * mm, (base + py * UNIT) * mm, 0.6 * mm,
             stroke=0, fill=1)


def users(name):
    """Letters that use a stroke."""
    return [ch for ch, recipe in h.RECIPES.items() if name in [part for part, *_ in h.parts(recipe)]]


def draw_row(c, base, name):
    label = (base + TOP + 1.8) * mm
    c.setFillGray(0)
    c.setFont("Helvetica-Bold", 3.4 * mm)
    title = f"{NUMBER[name]}  {name}" if name else "Free practice"
    c.drawString(MARGIN * mm, label, title)
    draw_lines(c, MARGIN, base, WIDTH, UNIT)
    path = h.assemble(f"{name}@0") if name else None
    if name:
        c.setFillGray(0.3)
        c.setFont("Label", 3.4 * mm)
        # ReportLab does not apply the font's OpenType ligatures here.
        letters = " ".join(chr(h.LIGATURES[ch]) if ch in h.LIGATURES else ch for ch in users(name))
        c.drawRightString((MARGIN + WIDTH) * mm, label, letters)
    big = name and (name.startswith("big") or "swash" in name)
    width = h.WIDTHS["capital" if big else "lowercase"]
    for i in range(1 + TRACE + EMPTY):
        x = MARGIN + i * CELL + START
        if not name or i > TRACE:
            draw_lean(c, x, base, width)
        else:
            draw_paths(c, x, base, path, UNIT, "#222222" if i == 0 else "#c4c4c4", 0.8)
            draw_start(c, x, base, path)


def main():
    label_font = BytesIO()
    h.build(label_font, timestamp=timestampSinceEpoch(0))
    label_font.seek(0)
    pdfmetrics.registerFont(TTFont("Label", label_font))
    c = canvas.Canvas(str(OUTPUT), pagesize=letter, invariant=True)
    c.setTitle("Hygir stroke practice")
    names = [name for name in h.STROKES if users(name)]
    names += [None] * (-len(names) % ROWS)  # spare rows on the last page
    pages = len(names) // ROWS
    for i, name in enumerate(names):
        row = i % ROWS
        if row == 0:
            if i:
                c.showPage()
            draw_header(c, i // ROWS + 1, pages)
        draw_row(c, HEIGHT - MARGIN - HEADER - row * ROW - LABEL - TOP, name)
    c.save()
    print(f"Wrote {OUTPUT}: {pages} pages, {ROWS} strokes each")


if __name__ == "__main__":
    main()
