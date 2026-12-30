#!/usr/bin/env python3
"""A sheet for redoing single letters (retry-letters.pdf).

    uv run python -m font.make_retry_sheet

Each row: A the letter in the font now, B and C other ideas, then two empty
places to draw it again. Put the letters to redo in RETRY.
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from font import hygir_font as h
from font import show_strokes as show

OUTPUT = "retry-letters.pdf"
UNIT = 0.09   # mm per drawing unit: 9 mm for 1 unit
ROW = 46      # mm
ROWS = 5      # per page
HOOK = "-38,270 -28,289 -12,298 1,290 5,268 4,200 4,100"  # start of many capitals
CUP = "0,50 2,24 10,6 24,0 38,10 50,32 60,60"
# letter: the ideas shown as B and C (written like LOWERCASE in hygir_font.py)
RETRY = {
    "Լ": (HOOK + " 4,100 | 4,150 4,60 3,-5 -5,-52 -22,-86 -44,-100 -63,-93 -68,-76 -54,-62 -26,-67 10,-84 40,-98 66,-96 88,-70",
          "0,150 -1,60 -4,0 -16,-50 -40,-88 -70,-100 -96,-90 -102,-66 -84,-46 -50,-50 -4,-74 38,-96 74,-98 104,-66"),
    "Բ": (HOOK + " 4,-100 | 4,262 25,288 55,299 84,286 98,255 100,222 106,204 120,199 140,212 | 4,8 45,6 98,6",
          HOOK + " 4,-100 | 4,250 18,274 38,292 58,300 80,294 96,274 104,240 104,150 | 4,6 18,24 36,31 54,24 68,8 84,0 100,6 112,26"),
    "Մ": ("low hook cup@0 | tall stem@1 | 60,240 70,268 82,290 96,300 110,294 118,276 118,250 110,215 101,186 100,164 111,151 126,155 136,174",
          "low hook cup@0 | tall stem@1 | 60,262 72,284 86,298 98,292 108,274 120,266 134,284"),
    "Յ": ("0,262 20,284 44,298 64,296 72,276 66,240 50,202 40,178 48,156 62,126 68,80 66,20 56,-40 38,-84 17,-100 0,-92 0,-64 22,-28 54,4 98,34",
          "0,262 20,284 44,298 66,296 76,276 70,242 52,204 28,172 *4,152 30,150 60,138 78,108 80,66 66,24 40,2 12,4 -6,30"),
    "Ղ": ("hook stem@0 | 0,250 14,274 34,292 54,300 76,294 92,274 100,240 100,150 | swash@1C",),
}


def main():
    pdfmetrics.registerFont(TTFont("Label", show.LABEL_FONT[0], subfontIndex=show.LABEL_FONT[1]))
    c = canvas.Canvas(OUTPUT, pagesize=letter)
    c.setTitle("Hygir letters to redo")
    width, height = letter[0] / mm, letter[1] / mm
    top, cell = height - show.MARGIN, (width - 2 * show.MARGIN) / 5
    empty = -len(RETRY) % ROWS or ROWS  # rows left for any other letter
    for i, ch in enumerate([*RETRY, *[None] * empty]):
        row = i % ROWS
        if row == 0:
            if i:
                c.showPage()
            c.setFillGray(0)
            c.setFont("Helvetica-Bold", 5 * mm)
            c.drawString(show.MARGIN * mm, (top - 4) * mm, "Letters to redo")
            c.setFillGray(0.35)
            c.setFont("Helvetica", 3.2 * mm)
            c.drawString(show.MARGIN * mm, (top - 9) * mm,
                         "A: in the font now.  B, C: other ideas.  "
                         "Circle one, or draw your own in the empty places.")
        base = top - 18 - row * ROW - max(h.ABOVE) * UNIT
        draw_retry_row(c, base, cell, ch)
    c.save()
    print("Wrote", OUTPUT)


def draw_retry_row(c, base, cell, ch):
    label = base + max(h.ABOVE) * UNIT + 1.5
    c.setFillGray(0)
    c.setFont("Helvetica-Bold", 3.6 * mm)
    number = h.NUMBERS[ch.lower()] if ch else "Any other letter, number: ____"
    c.drawString(show.MARGIN * mm, label * mm, str(number))
    if ch:
        c.setFont("Label", 5 * mm)
        c.drawString((show.MARGIN + 7) * mm, label * mm, ch)
    now = h.GLYPHS[ch] if ch else ""
    shapes = [now, *(h.assemble(idea, h.case_of(ch)) for idea in RETRY[ch])] if ch else []
    for i in range(5):
        x = show.MARGIN + i * cell
        show.draw_lines(c, x, base, cell - 3, UNIT)
        start = x + 12
        for line in h.body(ch or "ա")[1][:2]:  # where the body starts and ends
            at = start + line * UNIT
            c.setStrokeGray(0.7)
            c.setLineWidth(0.12 * mm)
            c.line((at - h.BELOW * h.SLANT * UNIT) * mm, (base - h.BELOW * UNIT) * mm,
                   (at + max(h.ABOVE) * h.SLANT * UNIT) * mm, (base + max(h.ABOVE) * UNIT) * mm)
        if i < len(shapes):
            show.draw_paths(c, start, base, shapes[i], UNIT, "#222222", 1.1)
            c.setFillGray(0.3)
            c.setFont("Helvetica-Bold", 3.4 * mm)
            c.drawRightString((x + cell - 4) * mm, label * mm, "ABC"[i])


if __name__ == "__main__":
    main()
