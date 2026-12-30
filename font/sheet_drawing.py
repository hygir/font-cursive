"""Drawing primitives shared by font proofs and practice worksheets."""

from reportlab.lib.units import mm

from font import hygir_font as h

MARGIN = 15
NUMBER = {name: f"S{number}" for number, name in enumerate(h.STROKES, 1)}
LINE_NAME = 1.5  # mm, size of the line names


def draw_paths(c, x, base, text, unit, color, width=0.9):
    """Draw pen paths with the lean, x and base in mm."""
    c.setStrokeColor(color)
    c.setLineWidth(width * mm)
    c.setLineCap(1)
    c.setLineJoin(1)
    for piece in h.parse(text):
        points = [((x + (px + h.SLANT * py) * unit) * mm, (base + py * unit) * mm)
                  for px, py in ((a, h.fit_guides(b, h.ABOVE, h.BELOW)) for a, b in h.smooth(piece))]
        path = c.beginPath()
        path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        c.drawPath(path)


def draw_lines(c, x, base, width, unit):
    c.setLineWidth(0.12 * mm)
    for n, y in h.alphas(h.ABOVE, h.BELOW).items():
        c.setStrokeGray(0.35 if n == "0" else 0.8)
        c.line(x * mm, (base + y * unit) * mm, (x + width) * mm, (base + y * unit) * mm)
    bends = h.bend_lines(h.ABOVE, h.BELOW)
    c.setStrokeGray(0.72)
    c.setDash([0.4 * mm, 0.8 * mm])
    for y in bends.values():
        c.line(x * mm, (base + y * unit) * mm, (x + width) * mm, (base + y * unit) * mm)
    c.setDash([])
    c.setFillGray(0.4)
    c.setFont("Symbol", LINE_NAME * mm)
    names = {f"α{n}": y for n, y in h.alphas(h.ABOVE, h.BELOW).items()} | bends
    for name, y in names.items():
        c.drawString((x - 0.2) * mm, (base + y * unit + 0.25) * mm, name)
