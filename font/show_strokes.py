#!/usr/bin/env python3
"""Show the shared strokes and the letters built from them (strokes.pdf).

    uv run python -m font.show_strokes
"""
from pathlib import Path

import yaml
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from shapely import affinity
from shapely.geometry import MultiLineString

from font import hygir_font as h
from font.sheet_drawing import MARGIN, NUMBER, draw_lines, draw_paths

OUTPUT = "strokes.pdf"
TRACED = {ch: h.assemble(path, h.case_of(ch))
          for name in ("traced-lowercase.yaml", "traced-capitals.yaml")
          for ch, path in yaml.safe_load((Path(__file__).parent / name).read_text("utf-8")).items()}
COLORS = ["#1f6fb4", "#d1495b", "#2a9d5c", "#b07d10"]  # one per part of a letter
LABEL_FONT = ("/System/Library/Fonts/Supplemental/Mshtakan.ttc", 0)


# In alphabet order; bare ւ has no number of its own and goes last.
LETTERS = [*h.ALPHABET, "ւ"]
CAPITALS = [ch.capitalize() for ch in h.ALPHABET if ch != "և"]


def grid(c, items, columns, cell_h, unit, top, draw):
    cell = (letter[0] / mm - 2 * MARGIN) / columns
    for i, item in enumerate(items):
        x = MARGIN + i % columns * cell
        base = top - (i // columns) * cell_h - max(h.ABOVE) * unit
        draw_lines(c, x, base, cell - 3, unit)
        draw(c, x + 10, base, item, unit)


def draw_stroke(c, x, base, name, unit):
    draw_paths(c, x, base, h.assemble(f"{name}@0"), unit, "#222222")
    users = [ch for ch, recipe in h.RECIPES.items() if name in [n for n, *_ in h.parts(recipe)]]
    c.setFillGray(0.1)
    c.setFont("Helvetica-Bold", 3 * mm)
    y = base - h.BELOW * unit - 4
    c.drawString((x - 10) * mm, y * mm, f"{NUMBER[name]}  {name}")
    c.setFillGray(0.3)
    c.setFont("Label", 3.2 * mm)
    for i in range(0, len(users), 9):
        c.drawString((x - 10) * mm, (y - 4.5 - i / 9 * 4) * mm, " ".join(users[i:i + 9]))


def draw_number(c, x, base, ch, unit, note=""):
    """Letter number at the top right of its cell, with a note under it."""
    right = x + (letter[0] / mm - 2 * MARGIN) / 5 - 14
    top = base + max(h.ABOVE) * unit
    c.setFillGray(0)
    c.setFont("Helvetica-Bold", 3.4 * mm)
    c.drawRightString(right * mm, (top - 3.4) * mm, str(h.NUMBERS.get(ch.lower(), "")))
    c.setFillGray(0.4)
    c.setFont("Helvetica", 1.9 * mm)
    for i, line in enumerate(note.split()):
        c.drawRightString(right * mm, (top - 6.6 - 2.3 * i) * mm, line)


def draw_letter(c, x, base, ch, unit):
    used = [name for name, *_ in h.parts(h.RECIPES[ch])]
    draw_number(c, x, base, ch, unit, " ".join(NUMBER[name] for name in used if name in NUMBER))
    for part, color in zip(h.RECIPES[ch].split("|"), COLORS):
        draw_paths(c, x, base, h.assemble(part, h.case_of(ch)), unit, color if "@" in part else "#999999")


def best_shift(traced, new):
    """Sideways move that lays the traced letter over the new one."""
    a, b = (MultiLineString([h.smooth(piece) for piece in h.parse(text)]).buffer(h.PEN)
            for text in (traced, new))
    return max(range(-70, 71, 2),
               key=lambda dx: affinity.translate(a, dx).intersection(b).area)


def draw_overlay(c, x, base, ch, unit):
    draw_number(c, x, base, ch, unit)
    shift = best_shift(TRACED[ch], h.GLYPHS[ch])
    draw_paths(c, x + shift * unit, base, TRACED[ch], unit, "#f2a7a0", 1.7)
    draw_paths(c, x, base, h.GLYPHS[ch], unit, "#111111", 0.6)


def main():
    pdfmetrics.registerFont(TTFont("Label", LABEL_FONT[0], subfontIndex=LABEL_FONT[1]))
    c = canvas.Canvas(OUTPUT, pagesize=letter)
    c.setTitle("Hygir strokes")
    top = letter[1] / mm - MARGIN
    built = "One color per stroke, stroke numbers on the right. Gray: a shape only that letter has."
    more_strokes = list(h.STROKES)[20:]
    for title, note, items, columns, cell_h, unit, draw in (
            ("Shared strokes", "Under each stroke: the letters that use it.",
             list(h.STROKES)[:20], 5, 56, 0.09, draw_stroke),
            ("More shared strokes", "S21 to S36 are only in capitals. Under each stroke: the letters that use it.",
             more_strokes, 5, 56, 0.09, draw_stroke),
            ("Lowercase built from strokes", built, LETTERS, 5, 29, 0.063, draw_letter),
            ("Capitals built from strokes", built, CAPITALS, 5, 29, 0.063, draw_letter),
            ("Lowercase over your tracing",
             "Wide pink: your first red tracing, leaned to the same angle. Thin black: the font now.",
             LETTERS, 5, 29, 0.063, draw_overlay),
            ("Capitals over your tracing",
             "Wide pink: your tracing, with the changes from your last scan. Thin black: the font now.",
             CAPITALS, 5, 29, 0.063, draw_overlay)):
        c.setFillGray(0)
        c.setFont("Helvetica-Bold", 5 * mm)
        c.drawString(MARGIN * mm, (top - 4) * mm, title)
        c.setFillGray(0.35)
        c.setFont("Helvetica", 3.2 * mm)
        c.drawString(MARGIN * mm, (top - 9) * mm, note)
        grid(c, items, columns, cell_h, unit, top - 14, draw)
        c.showPage()
    c.save()
    print("Wrote", OUTPUT)


if __name__ == "__main__":
    main()
