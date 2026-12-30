#!/usr/bin/env python3
"""Generate an Armenian handwriting page: every letter plus example words.

Each row has a solid baseline, 3 dashed guides above it and 1 below, plus faint
dotted lines for where bends end (γ3, γ1, β0, β4). Line heights, lean and page size are
in settings.yaml. To try other line heights (in mm) without editing it:

    uv run python -m font.make_blank_letter --above 7 10 15 --below 5

Add --fill to write the letters on the lines in the Hygir font; they are
redrawn to sit on whatever guides you choose.
"""
import argparse
import os
import tempfile

from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

from font import hygir_font

# ---- From settings.yaml, turned into mm --------------------------------------
SHEET = hygir_font.SETTINGS["sheet"]
UNIT = SHEET["unit"]
ABOVE = [y / 100 * UNIT for y in hygir_font.ABOVE]  # α1, α2, α3
BELOW = hygir_font.BELOW / 100 * UNIT               # depth of α4
GAP = SHEET["row_gap"]
MARGIN = SHEET["margin"]
PAPER = SHEET["paper"]
LETTER_COLUMNS = SHEET["columns"]

# ---- Printed samples, in mm --------------------------------------------------
LABEL_SPACE = 6     # room for the printed samples above each row
LABEL_SIZE = 5      # font size of the printed samples

# ---- Content ----------------------------------------------------------------
LETTERS = """
Աա Բբ Գգ Դդ Եե Զզ Էէ Ըը Թթ Ժժ Իի Լլ Խխ Ծծ Կկ Հհ Ձձ Ղղ Ճճ Մմ
Յյ Նն Շշ Ոո Չչ Պպ Ջջ Ռռ Սս Վվ Տտ Րր Ցց Ուու Փփ Քք և Օօ Ֆֆ
"""
WORDS = """
մայրիկ արև
"""

# ---- Look -------------------------------------------------------------------
MAIN_WIDTH, MAIN_GRAY = 0.30, 0.25    # width in mm; gray 0 = black, 1 = white
GUIDE_WIDTH, GUIDE_GRAY = 0.15, 0.60
DASH = (1.5, 1.2)                     # dash length, space length in mm
BEND_WIDTH, BEND_GRAY = 0.12, 0.72    # the faint extra lines
BEND_DASH = (0.5, 0.9)
BODY_WIDTH, BODY_GRAY = 0.18, 0.45    # slanted lines marking each letter's width
TILT_LINES = 5                        # slanted guides in rows without letters; 0 hides them
NAME_SIZE = 1.5                       # line names beside the first row; 0 hides them
LABEL_GRAY = 0.2
FILL_GRAY = 0.7                       # letters written by --fill; light, to trace over
PAIR_GAP = 5                          # mm between a capital and its lowercase
# First font found is used: (path, index inside a .ttc file)
FONTS = [
    ("/System/Library/Fonts/Supplemental/Mshtakan.ttc", 1),
    ("/System/Library/Fonts/NotoSansArmenian.ttc", 0),
]

OUTPUT = "blank-letter.pdf"
FILLED_OUTPUT = "filled-letter.pdf"
PAPERS = {"a4": (210, 297), "letter": (215.9, 279.4)}


def load_font():
    for path, index in FONTS:
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont("Label", path, subfontIndex=index))
            return "Label"
    raise SystemExit("No Armenian font found: add one to FONTS.")


def load_hygir(above, below):
    """Build Hygir for these guides; return its size in mm."""
    unit = UNIT / 100  # mm per drawing unit
    with tempfile.TemporaryDirectory() as folder:
        path = hygir_font.build(os.path.join(folder, "hygir.ttf"),
                                [a / unit for a in above], below / unit)
        pdfmetrics.registerFont(TTFont("Hygir", path))
    return 1000 / hygir_font.SCALE * unit


TALL = "ե է ժ ի խ ծ կ հ ճ մ ն վ փ ք և ֆ".split()  # lowercase that reaches α3


def split_pair(sample):
    """Աա -> Ա, ա and Ուու -> Ու, ու; words and և stay whole."""
    half = len(sample) // 2
    if sample[:1].isupper() and sample[:half].lower() == sample[half:]:
        return [sample[:half], sample[half:]]
    return [sample]


def rows_of(text, columns):
    """Rows of (samples, columns); 0 columns means one row holding everything."""
    samples = text.split()
    columns = columns or len(samples)
    return [(samples[i:i + columns], columns) for i in range(0, len(samples), columns)]


def bend_heights(above, below):
    """Heights in mm of the faint lines, moved along with the guides."""
    unit = UNIT / 100
    lines = hygir_font.bend_lines([a / unit for a in above], below / unit)
    return {name: unit * y for name, y in lines.items()}


def draw_proportions(c, top, width, above, below, margin):
    """Write every line's height, with a space under each for a correction."""
    a1, a2, a3 = sorted(above)
    heights = {"α3": a3, "α2": a2, "α1": a1, "α0": 0, "α4": -below, **bend_heights(above, below)}
    cells = [(name, y / UNIT) for name, y in sorted(heights.items(), key=lambda i: -i[1])]
    cells += [("offset", hygir_font.BEND / 100), ("lean", hygir_font.SETTINGS["lean_degrees"]),
              ("low", hygir_font.WIDTHS["lowercase"] / 100),
              ("cap", hygir_font.WIDTHS["capital"] / 100)]
    c.setFillGray(0.35)
    c.setFont("Helvetica", 2.6 * mm)
    c.drawString(margin * mm, (top - 3) * mm,
                 f"Proportions (1 = {UNIT:g} mm). Offset: faint lines to their main line. "
                 "Lean in degrees.")
    c.drawString(margin * mm, (top - 6.5) * mm,
                 "low / cap: width between the slanted lines, for lowercase / capitals. Write corrections in the boxes.")
    cell = (width - 2 * margin) / len(cells)
    for i, (name, value) in enumerate(cells):
        x = (margin + i * cell) * mm
        c.setFillGray(0.15)
        c.setFont("Symbol" if name[0] in "αβγ" else "Helvetica", 3 * mm)
        c.drawString(x, (top - 12) * mm, name)
        c.setFont("Helvetica-Bold", 3 * mm)
        c.drawRightString(x + (cell - 2) * mm, (top - 12) * mm, f"{round(value, 2):g}")
        c.setStrokeGray(0.6)
        c.setLineWidth(0.2 * mm)
        c.setDash([])
        c.rect(x, (top - 23) * mm, (cell - 2) * mm, 8.5 * mm)


def draw_names(c, main, above, below, margin):
    """Write the line names in the left margin."""
    a1, a2, a3 = sorted(above)
    lines = {"ascender α3": a3, "α2": a2, "x-height α1": a1, "baseline α0": 0, "descender α4": -below,
             **bend_heights(above, below)}
    c.setFillGray(0.45)
    for name, y in lines.items():
        x = (margin - 1) * mm
        for word in reversed(name.split()):
            font = "Symbol" if word[0] in "αβγ" else "Helvetica"
            c.setFont(font, NAME_SIZE * mm)
            c.drawRightString(x, (main + y - NAME_SIZE * 0.3) * mm, word)
            x -= pdfmetrics.stringWidth(word, font, NAME_SIZE * mm) + 0.5 * mm


def draw_width_lines(c, main, above, below, samples, cell, margin, fill_size):
    """Slanted lines where each letter's body should start and end."""
    lean, unit = hygir_font.SLANT, UNIT / 100
    c.setStrokeGray(BODY_GRAY)
    c.setLineWidth(BODY_WIDTH * mm)
    c.setDash([])
    for i, sample in enumerate(samples):
        x = margin + i * cell
        for part in split_pair(sample):
            start, lines = hygir_font.body(part)
            top = max(above) if part[0].isupper() or part in TALL else sorted(above)[0]
            for line in lines:
                at = x + (start + line) * unit
                c.line((at - below * lean) * mm, (main - below) * mm,
                       (at + top * lean) * mm, (main + top) * mm)
            code = chr(hygir_font.LIGATURES[part]) if part in hygir_font.LIGATURES else part
            x += pdfmetrics.stringWidth(code, "Hygir", fill_size) + PAIR_GAP


def draw_row(c, main, width, above, below, margin, samples, columns, font, fill_size):
    """Draw one row; `main` is the height of the main line on the page."""
    c.setStrokeGray(BEND_GRAY)
    c.setLineWidth(BEND_WIDTH * mm)
    c.setDash([d * mm for d in BEND_DASH])
    for y in bend_heights(above, below).values():
        c.line(margin * mm, (main + y) * mm, (width - margin) * mm, (main + y) * mm)
    letters = all(split_pair(s) != [s] or len(s) == 1 for s in samples)
    for i in range(0 if samples and letters and fill_size else TILT_LINES):
        x = margin + (width - 2 * margin) / TILT_LINES * (i + 1) - 5
        lean = hygir_font.SLANT
        c.line((x - below * lean) * mm, (main - below) * mm,
               (x + max(above) * lean) * mm, (main + max(above)) * mm)
    if samples and letters and fill_size:
        draw_width_lines(c, main, above, below, samples, (width - 2 * margin) / columns, margin, fill_size)
    c.setStrokeGray(GUIDE_GRAY)
    c.setLineWidth(GUIDE_WIDTH * mm)
    c.setDash([d * mm for d in DASH])
    for y in [main + a for a in above] + [main - below]:
        c.line(margin * mm, y * mm, (width - margin) * mm, y * mm)
    c.setStrokeGray(MAIN_GRAY)
    c.setLineWidth(MAIN_WIDTH * mm)
    c.setDash([])
    c.line(margin * mm, main * mm, (width - margin) * mm, main * mm)

    if samples:
        c.setFillGray(LABEL_GRAY)
        c.setFont(font, LABEL_SIZE * mm)
        cell = (width - 2 * margin) / columns
        y = main + max(above) + LABEL_SIZE * 0.35
        for i, sample in enumerate(samples):
            x = (margin + i * cell) * mm
            number = hygir_font.NUMBERS.get(split_pair(sample)[-1])
            if number:
                c.setFont("Helvetica-Bold", LABEL_SIZE * 0.7 * mm)
                c.drawString(x, y * mm, str(number))
                x += 6 * mm
                c.setFont(font, LABEL_SIZE * mm)
            c.drawString(x, y * mm, sample)
        if fill_size:
            c.setFillGray(FILL_GRAY)
            c.setFont("Hygir", fill_size * mm)
            for i, sample in enumerate(samples):
                x = (margin + i * cell) * mm
                for part in split_pair(sample):
                    for ch, shift in hygir_font.shifts(part):
                        x += shift * fill_size * mm / 1000
                        c.drawString(x, main * mm, ch)
                        x += pdfmetrics.stringWidth(ch, "Hygir", fill_size * mm)
                    x += PAIR_GAP * mm


def main():
    p = argparse.ArgumentParser(description="Generate an Armenian handwriting page (sizes in mm).")
    p.add_argument("--above", type=float, nargs=3, default=ABOVE, metavar="MM",
                   help="heights of the 3 upper guides above the main line")
    p.add_argument("--below", type=float, default=BELOW, metavar="MM",
                   help="depth of the lower guide")
    p.add_argument("--gap", type=float, default=GAP, metavar="MM",
                   help="space between rows")
    p.add_argument("--margin", type=float, default=MARGIN, metavar="MM")
    p.add_argument("--paper", choices=PAPERS, default=PAPER)
    p.add_argument("--blank", action="store_true", help="guide lines only, no samples")
    p.add_argument("--fill", action="store_true",
                   help=f"write the letters in the Hygir font (to {FILLED_OUTPUT})")
    p.add_argument("-o", "--output")
    a = p.parse_args()
    if a.fill and a.blank:
        p.error("choose either --fill or --blank")
    if len(set(a.above)) < 3:
        p.error("the 3 upper guides must be at different heights")
    a.output = a.output or (FILLED_OUTPUT if a.fill else OUTPUT)
    if min(a.above) <= 0 or a.below <= 0 or a.gap < 0 or a.margin < 0:
        p.error("guide distances must be positive; gap and margin can't be negative")

    width, height = PAPERS[a.paper]
    label_space = 0 if a.blank else LABEL_SPACE
    row = label_space + max(a.above) + a.below
    per_page = int((height - 2 * a.margin + a.gap + 1e-9) // (row + a.gap))
    if per_page < 1 or width <= 2 * a.margin:
        p.error("nothing fits on the page: reduce the sizes or margin")

    rows, font = [], None
    if not a.blank:
        font = load_font()
        rows = rows_of(LETTERS, LETTER_COLUMNS) + rows_of(WORDS, 0)
    # Fill the rest of the last page with empty rows for free writing; on the
    # filled sheet the very last row holds the proportions instead.
    pages = max(1, -(-(len(rows) + a.fill) // per_page))
    rows += [([], 1)] * (pages * per_page - len(rows))

    fill_size = load_hygir(a.above, a.below) if a.fill else None
    c = canvas.Canvas(a.output, pagesize=(width * mm, height * mm))
    c.setTitle("Armenian handwriting")
    first_top = (height + per_page * (row + a.gap) - a.gap) / 2
    for i, (samples, columns) in enumerate(rows):
        if i and i % per_page == 0:
            c.showPage()
        if a.fill and i == len(rows) - 1:
            draw_proportions(c, first_top - (i % per_page) * (row + a.gap),
                             width, a.above, a.below, a.margin)
            break
        line = first_top - (i % per_page) * (row + a.gap) - label_space - max(a.above)
        draw_row(c, line, width, a.above, a.below, a.margin, samples, columns, font, fill_size)
        if NAME_SIZE and i % per_page == 0:
            draw_names(c, line, a.above, a.below, a.margin)
    c.save()
    print(f"Wrote {a.output}: {pages} page(s), {per_page} rows each, {a.paper}")


if __name__ == "__main__":
    main()
