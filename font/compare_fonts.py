#!/usr/bin/env python3
"""Draw compare.pdf: the same Armenian text in Hygir and in other fonts.

    uv run python -m font.compare_fonts

Every font is scaled to the same capital height. Edit TEXTS or FONTS below.
"""
import os
import tempfile

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont as Reader
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from font import hygir_font

OUTPUT = "compare.pdf"
CAP_HEIGHT = 3.7  # mm, the same for every font
MARGIN = 15       # mm
TEXTS = [
    # Pangram, every lowercase letter: "The Chinese physicist treats the swollen
    # left arm of the Armenian colonel by spraying it with soapwater."
    "Չին ֆիզիկոսը օճառաջուր ցողելով բժշկում է հայ գնդապետի փքված ձախ թևը։",
    # One name for every capital, in alphabetical order.
    "Արսեն, Բագրատ, Գայանե, Դավիթ, Եղիշե, Զարուհի, Էմմա, Ըղձուհի, Թամար, Ժիրայր, "
    "Իսահակ, Լուսինե, Խաչատուր, Ծովինար, Կարապետ, Հայկ, Ձյունիկ, Ղազարոս, Ճանիկ, "
    "Մերի, Յուրի, Նարեկ, Շուշան, Ոսկան, Չարենց, Պարույր, Ջիվան, Ռուբեն, Սևակ, "
    "Վարդան, Տիգրան, Րաֆֆի, Ցոլակ, Ուրարտու, Փառանձեմ, Քրիստինե, Օհան, Ֆրունզիկ։",
]
FONTS = [  # (name on the page, file or None for Hygir, index inside a .ttc)
    # hygir-raw.ttf: version 0.4, straight from the red tracing, before shared strokes
    ("Hygir, raw tracing", "hygir-raw.ttf", 0),
    ("Hygir, after strokes", None, 0),
    ("Mshtakan Oblique", "/System/Library/Fonts/Supplemental/Mshtakan.ttc", 1),
    ("Noto Sans Armenian", "/System/Library/Fonts/NotoSansArmenian.ttc", 6),
    ("Arial Unicode", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 0),
]


KERNED = "Hygir, after strokes"
MISSING = {}  # font name: characters it lacks


def load(name, path, index):
    """Register a font; return its size in points for the wanted cap height."""
    pdfmetrics.registerFont(TTFont(name, path, subfontIndex=index))
    font = Reader(path, fontNumber=index)
    glyphs, cmap = font.getGlyphSet(), font.getBestCmap()
    missing = sorted({c for t in TEXTS for c in t if ord(c) not in cmap})
    if missing:
        print(f"{name} has no {' '.join(missing)} (drawn in Helvetica)")
    MISSING[name] = missing
    pen = BoundsPen(glyphs)
    glyphs[cmap[ord("Ա")]].draw(pen)
    return CAP_HEIGHT * mm * font["head"].unitsPerEm / pen.bounds[3]


def runs(text, font):
    """Split text into (font, piece), using Helvetica for missing characters."""
    pieces = []
    for char in text:
        use = "Helvetica" if char in MISSING[font] else font
        if pieces and pieces[-1][0] == use:
            pieces[-1][1] += char
        else:
            pieces.append([use, char])
    return pieces


def pieces(text, font, size):
    """[(font, piece, move before it)]. PDFs made here ignore the font's tail spacing."""
    if font != KERNED:
        return [(use, piece, 0) for use, piece in runs(text, font)]
    return [(runs(ch, font)[0][0], ch, shift * size / 1000)
            for ch, shift in hygir_font.shifts(text)]


def text_width(text, font, size):
    return sum(move + pdfmetrics.stringWidth(piece, use, size)
               for use, piece, move in pieces(text, font, size))


def wrap(text, font, size, width):
    lines, line = [], ""
    for word in text.split():
        wider = f"{line} {word}".strip()
        if line and text_width(wider, font, size) > width:
            lines.append(line)
            line = word
        else:
            line = wider
    return lines + [line]


def main():
    width, height = letter
    c = canvas.Canvas(OUTPUT, pagesize=letter)
    c.setTitle("Hygir compared")
    y = height - MARGIN * mm
    with tempfile.TemporaryDirectory() as folder:
        for name, path, index in FONTS:
            if path and not os.path.exists(path):
                print(f"Skipped {name}: not on this computer")
                continue
            hygir = name.startswith("Hygir")
            size = load(name, path or hygir_font.build(os.path.join(folder, "h.ttf")), index)
            texts = TEXTS
            if hygir:  # PDFs made here don't apply ligatures on their own
                for pair, code in hygir_font.LIGATURES.items():
                    texts = [t.replace(pair, chr(code)) for t in texts]
            step = CAP_HEIGHT * 1.6 * mm
            blocks = [wrap(t, name, size, width - 2 * MARGIN * mm) for t in texts]
            need = 7 * mm + sum(map(len, blocks)) * step + 4 * mm
            if y - need < MARGIN * mm:
                c.showPage()
                y = height - MARGIN * mm
            c.setFillGray(0.45)
            c.setFont("Helvetica", 8)
            c.drawString(MARGIN * mm, y - 3 * mm, name)
            y -= 4 * mm
            c.setFillGray(0)
            for lines in blocks:
                for line in lines:
                    y -= step
                    x = MARGIN * mm
                    for use, piece, move in pieces(line, name, size):
                        x += move
                        c.setFont(use, size)
                        c.drawString(x, y, piece)
                        x += pdfmetrics.stringWidth(piece, use, size)
                y -= 2 * mm
            y -= 4 * mm
    c.save()
    print("Wrote", OUTPUT)


if __name__ == "__main__":
    main()
