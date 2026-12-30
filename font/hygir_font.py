#!/usr/bin/env python3
"""Build the Hygir font (hygir.ttf) from pen strokes.

    uv run python -m font.hygir_font

Lean, line heights, letter widths, pen thickness and spacing are in settings.yaml.
Letters are assembled from shared strokes (STROKES, LOWERCASE, CAPITALS);
punctuation is drawn sign by sign (GLYPHS). See STROKES.md for the reasons.

Letters below are drawn UPRIGHT as pen paths on a fixed grid, 100 = 1 unit:

     300  α3  ascender, cap height
     200  α2
     150  α1  x-height, lowercase top
       0  α0  baseline, the main line
    -100  α4  descender

Bends end on helper lines 30 from an α line: β is above its α, γ is below it,
so γ3 = 270, γ1 = 120, β0 = 30, β4 = -70. If you move lines in settings.yaml the
letters are stretched to follow; the points below stay as they are.

A path is a list of "x,y" points joined by a smooth curve.
    *x,y   makes a sharp corner at that point
    |      lifts the pen and starts a new path
"""
import functools
import math
from pathlib import Path

import yaml
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from shapely.affinity import translate
from shapely.geometry import LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

SETTINGS = yaml.safe_load((Path(__file__).parent / "settings.yaml").read_text("utf-8"))
LINES = SETTINGS["lines"]
SLANT = math.tan(math.radians(SETTINGS["lean_degrees"]))  # sideways per unit up
PEN = SETTINGS["pen"] * 100
SPACING = SETTINGS["letter_spacing"] * 100
TAIL_GAP = SETTINGS["tail_gap"] * 100
CLEARANCE = 14       # least white space between a tail and the next letter
WORD_SPACE = SETTINGS["word_space"] * 100
ABOVE = [LINES["alpha"][n] * 100 for n in (1, 2, 3)]  # wanted α1, α2, α3
BELOW = -LINES["alpha"][4] * 100                      # wanted depth of α4
BEND = LINES["offset"] * 100                          # wanted β and γ offset

# The grid the letters below are drawn on. Not a setting: see settings.yaml.
DRAWN_ALPHAS = {"1": 150, "2": 200, "3": 300, "4": -100, "0": 0}
DRAWN_BENDS = {"γ3": 270, "γ1": 120, "β0": 30, "β4": -70}
TUCK = 20           # how far a foot below the line reaches under the next letter
SCALE = 2.5         # font units per drawing unit (1000 units per em)
FONT_FILE = "hygir.ttf"
# Pairs always drawn as one glyph. Unicode has no code for them (և has one), so
# they also get private codes for programs without ligature support.
LIGATURES = {"ու": 0xE000, "Ու": 0xE001}

GLYPHS = {
    # ---- punctuation ----
    ".": "0,1 0,8",
    ",": "0,5 -8,-30",
    "։": "0,1 0,8 | 0,90 0,97",
    "-": "0,70 45,70",
    "՝": "0,300 18,240",
    "՛": "0,240 18,300",
    "՞": "-8,262 4,292 26,294 32,274 14,254 18,234",
    "«": "30,130 0,85 30,40 | 62,130 32,85 62,40",
    "»": "0,130 30,85 0,40 | 32,130 62,85 32,40",
}

# The lowercase is put together from these shared strokes, so every arch, cup and
# exit is the same. 60 across = the distance between two stems (1 letter width).
# The arch is the cup turned upside down.
STROKES = {
    # straight stems, all parallel
    "stem": "0,150 0,0",
    "low stem": "0,150 0,-100",
    "tall stem": "0,300 0,0",
    "long stem": "0,300 0,-100",
    # stems that end in a turn
    "exit": "0,150 0,100 0,50 2,20 9,4 18,0 28,8 38,30",
    "foot": "0,150 0,50 0,-50 2,-80 9,-96 18,-100 28,-92 38,-70",
    "tall foot": "0,300 0,100 0,-50 2,-80 9,-96 18,-100 28,-92 38,-70",
    "loop": "0,150 0,70 0,0 -5,-50 -18,-86 -34,-100 -44,-90 -40,-62 -18,-28 8,2 38,30",
    # joins between two stems
    "cup": "0,150 0,100 0,50 2,24 10,6 24,0 38,10 50,32 60,60",
    "tall cup": "0,300 0,200 0,100 0,50 2,24 10,6 24,0 38,10 50,32 60,60",
    "arch": "0,90 10,118 22,140 36,150 50,144 58,126 60,100 60,50 62,20 69,4 78,0 88,8 98,30",
    "arch cup": "0,90 10,118 22,140 36,150 50,144 58,126 60,100 60,50 62,24 70,6 84,0 98,10 110,32 120,60",
    "arch stem": "0,90 10,118 22,140 36,150 50,144 58,126 60,100 60,50 60,0",
    "arch low stem": "0,90 10,118 22,140 36,150 50,144 58,126 60,100 60,0 60,-100",
    "arch foot": "0,90 10,118 22,140 36,150 50,144 58,126 60,100 60,20 60,-50 62,-80 69,-96 78,-100 88,-92 98,-70",
    "shoulder": "0,90 10,118 22,140 36,150 50,144 58,126 60,95",
    "oval": "60,100 52,136 36,150 19,142 6,114 0,75 2,34 10,8 24,0 38,10 50,32 60,60",
    # small parts
    "tick": "0,6 8,22 17,29 25,22 29,9 36,0 45,5 52,24",
    "bar": "0,200 78,200",
    "under loop": "0,0 14,11 30,14 44,4 49,-22 42,-66 28,-92 13,-100 3,-88 7,-60 26,-26 54,4 86,31",
}

# stroke@n puts a stroke n letter widths to the right. Plain points are a part
# only that letter has.
LOWERCASE = {
    "ա": "cup@0 | cup@1 | exit@2",
    "բ": "low stem@0 | shoulder@0 | tick@0",
    "գ": "oval@0 | low stem@1 | tick@1",
    "դ": "stem@0 | arch low stem@0 | tick@1",
    "ե": "tall cup@0 | exit@1 | bar@0",
    "զ": "cup@0 | foot@1",
    "է": "tall stem@0 | bar@0 | under loop@0",
    "ը": "wide foot@0 | arch@0",
    "թ": "low stem@0 | 0,90 10,118 22,140 36,150 50,144 58,126 60,100 57,50 47,14 33,0 21,8 19,32 30,60 50,78 72,84 98,84",
    "ժ": "60,300 60,200 60,110 56,50 44,12 27,0 11,12 1,50 4,102 18,136 40,149 68,149 98,150",
    "ի": "long stem@0 | arch@0",
    "լ": "wide foot@0",
    "խ": "long stem@0 | arch cup@0 | exit@2",
    "ծ": "-8,170 28,182 62,208 82,248 82,284 70,300 60,284 58,240 60,170 60,110 56,50 44,12 27,0 11,12 1,50 4,102 18,136 40,146 66,140 98,146",
    "կ": "tall cup@0 | low stem@1",
    "հ": "tall stem@0 | arch@0",
    "ձ": "38,150 *26,106 *58,112 *0,0 | under loop@0",
    "ղ": "stem@0 | arch foot@0",
    "ճ": "0,300 *0,0 22,9 40,1 54,10 62,45 56,95 40,132 18,149 -24,150",
    "մ": "cup@0 | 50,32 59,62 60,105 50,155 32,200 12,235 4,262 10,284 24,291 44,281 66,266 82,269 96,286",
    "յ": "loop@0",
    "ն": "-10,300 *-16,228 *8,224 3,170 0,110 0,50 2,24 10,6 24,0 38,10 50,32 60,60 | exit@1",
    "շ": "-12,94 -8,122 8,143 32,150 54,140 65,114 58,72 36,20 12,-34 2,-72 8,-93 25,-100 50,-93 76,-70",
    "ո": "stem@0 | arch@0",
    "չ": "22,150 *4,106 *56,106 48,68 28,14 14,-40 9,-78 14,-97 28,-101 48,-91 68,-70",
    "պ": "cup@0 | cup@1 | low stem@2",
    "ջ": "oval@0 | foot@1",
    "ռ": "stem@0 | arch stem@0 | tick@1",
    "ս": "cup@0 | exit@1",
    "վ": "cup@0 | tall foot@1",
    "տ": "cup@0 | low stem@1 | arch@1",
    "ր": "low stem@0 | arch@0",
    "ց": "cup@0 | loop@1",
    "ւ": "stem@0 | tick@0",
    "ու": "stem@0 | arch cup@0 | stem@2 | tick@2",
    "փ": "cup@0 | long stem@1 | arch@1",
    "ք": "60,100 52,136 36,150 19,142 6,114 0,75 2,34 10,8 26,0 48,3 72,14 98,36 | long stem@1",
    "և": "tall cup@0 | stem@1 | tick@1",
    "օ": "60,82 54,124 40,148 24,146 8,118 0,72 4,28 16,2 34,8 52,42 60,82",
    "ֆ": "36,300 8,300 -10,288 -8,264 28,220 64,172 84,120 80,58 62,14 30,0 4,8 -8,46 | 36,300 36,-100",
}

# Letter numbers, as printed on the sheets: 1 Ա ... 39 Ֆ. Both cases share one.
ALPHABET = ("ա բ գ դ ե զ է ը թ ժ ի լ խ ծ կ հ ձ ղ ճ մ յ ն շ ո չ պ ջ ռ ս վ տ ր ց ու փ ք "
            "և օ ֆ").split()
NUMBERS = {ch: n for n, ch in enumerate(ALPHABET, 1)}

# Strokes only capitals use. 100 across = one capital width. Capitals also use the
# lowercase strokes above wherever they fit.
CAPITAL_STROKES = {
    "hook stem": "-40,268 -31,288 -17,298 -5,291 0,266 0,200 0,100 0,0",
    "hook long stem": "-40,268 -31,288 -17,298 -5,291 0,266 0,200 0,100 0,-100",
    "big hook cup": "-40,268 -31,288 -17,298 -5,291 0,266 0,200 0,100 0,60 4,24 16,6 34,0 56,10 78,38 92,72 100,110",
    "big arch": "0,250 14,274 34,292 54,300 76,294 92,274 100,240 100,180 100,50 102,20 109,4 118,0 128,8 138,30",
    "big arch low stem": "0,250 14,274 34,292 54,300 76,294 92,274 100,240 100,100 100,-100",
    "big arch foot": "0,250 14,274 34,292 54,300 76,294 92,274 100,240 100,100 100,-50 102,-80 109,-96 118,-100 128,-92 138,-70",
    "big arch cup": "0,250 14,274 34,292 54,300 76,294 92,274 100,240 100,180 100,50 102,24 110,6 124,0 138,10 150,32 160,60",
    "big shoulder": "0,250 14,274 34,292 54,300 76,294 92,274 100,240 100,200",
    "big oval": "100,250 88,282 68,299 44,294 22,266 6,215 0,150 1,80 8,30 22,6 42,0 64,12 85,46 100,100",
    "swash": "0,150 0,60 -1,-5 -9,-52 -26,-86 -48,-100 -67,-93 -72,-76 -58,-62 -30,-67 6,-84 36,-98 62,-96 84,-70",
}
# Capital strokes as narrow as the lowercase: 60 across, they follow its width.
NARROW_CAPITAL_STROKES = {
    "hook cup": "-40,268 -31,288 -17,298 -5,291 0,266 0,200 0,100 0,50 2,24 10,6 24,0 38,10 50,32 60,60",
    "low hook cup": "-34,122 -26,140 -14,150 -4,144 0,122 0,100 0,50 2,24 10,6 24,0 38,10 50,32 60,60",
}
STROKES |= CAPITAL_STROKES | NARROW_CAPITAL_STROKES
# Added later; kept apart so the stroke numbers above never change.
CAPITAL_STROKES |= {
    "tall swash": "0,300 0,150 0,60 -1,-5 -9,-52 -26,-86 -48,-100 -67,-93 -72,-76 -58,-62 -30,-67 6,-84 36,-98 62,-96 84,-70",
}
STROKES |= CAPITAL_STROKES
STROKES |= {  # the lowercase arch moved up to capital height, and a wider foot
    "top shoulder": "0,240 10,268 22,290 36,300 50,294 58,276 60,250 60,205",
    "top arch stem": "0,240 10,268 22,290 36,300 50,294 58,276 60,250 60,150 60,0",
    "top arch low stem": "0,240 10,268 22,290 36,300 50,294 58,276 60,250 60,100 60,-100",
    "wide foot": "0,150 0,50 0,-45 3,-78 11,-95 23,-100 41,-93 58,-70",
}

# As LOWERCASE. A big stroke, or a position ending in C, counts capital widths:
# tick@1C is one capital width to the right, stem@1C+1 one lowercase width more.
CAPITALS = {
    "Ա": "hook cup@0 | tall stem@1 | arch@1",
    "Բ": "hook long stem@0 | big shoulder@0 | tick@0",
    "Գ": "big oval@0 | long stem@1C | tick@1C",
    "Դ": "hook stem@0 | big arch low stem@0 | tick@1C",
    "Ե": "hook cup@0 | exit@1 | bar@0",
    "Զ": "88,272 70,290 48,282 30,240 23,185 27,146 43,135 63,148 84,176 | 88,290 88,150 84,8 | -6,62 0,14 18,3 58,1 98,8 128,8 138,-12 132,-70",
    "Է": "hook stem@0 | bar@0 | 0,30 12,48 34,58 54,52 65,32 62,-15 48,-65 30,-98 10,-101 -3,-85 0,-65 22,-35 60,-2 100,28",
    "Ը": "tall swash@0 | big arch@0",
    "Թ": "hook long stem@0 | 4,262 28,291 52,294 74,268 92,200 102,130 102,60 94,16 80,3 66,16 62,42 78,72 104,110 130,146",
    "Ժ": "-2,266 18,288 46,298 72,288 90,262 100,215 106,160 106,100 98,40 82,6 60,1 38,14 14,62 4,105 12,130 36,144 80,148 172,150",
    "Ի": "hook long stem@0 | arch@0",
    "Լ": "0,150 -1,60 -4,0 -16,-50 -40,-88 -70,-100 -96,-90 -102,-66 -84,-46 -50,-50 -4,-74 38,-96 74,-98 104,-66",
    "Խ": "hook long stem@0 | arch cup@0 | exit@2",
    "Ծ": "70,270 35,235 5,150 2,70 18,12 48,1 78,18 102,70 114,150 110,220 100,258 | -8,297 30,298 50,284 75,264 105,255 140,266 172,290",
    "Կ": "hook cup@0 | low stem@1",
    "Հ": "hook stem@0 | arch@0",
    "Ձ": "96,272 70,292 48,290 24,265 10,225 18,185 38,150 65,142 98,160 | 100,300 100,220 92,130 74,40 52,3 25,1 6,16 12,31 45,32 75,24 105,6 135,0 155,8 172,30",
    "Ղ": "hook stem@0 | 0,250 14,274 34,292 54,300 76,294 92,274 100,240 100,150 | swash@1C",
    "Ճ": "62,282 78,298 96,298 110,280 112,250 100,195 60,108 *0,0 50,2 100,0 130,4 145,22 140,62 118,118 84,158 42,184 0,199 -30,195 -52,183",
    "Մ": "low hook cup@0 | tall stem@1 | top shoulder@1",
    "Յ": "0,262 20,284 44,298 64,296 72,276 66,240 48,200 26,168 *4,152 28,146 52,130 66,100 68,52 63,0 53,-50 37,-86 17,-100 0,-92 0,-64 22,-28 54,4 98,34",
    "Ն": "-20,252 5,257 34,268 48,284 38,301 20,298 6,276 *10,254 *42,225 28,200 12,130 1,75 2,24 10,6 24,0 38,10 50,32 60,60 | exit@1",
    "Շ": "-30,286 -6,298 22,296 50,282 78,264 104,252 128,252 150,262 | 66,270 36,230 13,160 4,95 12,36 34,8 62,0 86,12 106,34",
    "Ո": "hook stem@0 | big arch@0",
    "Չ": "90,160 72,149 50,145 22,162 4,203 4,248 20,278 48,292 78,281 96,248 96,205 90,160 72,98 45,44 | -50,109 45,44 95,10",
    "Պ": "-40,268 -31,288 -17,298 -5,291 0,266 0,200 0,150 | top arch stem@0 | top arch low stem@1",
    "Ջ": "big oval@0 | tall swash@1C",
    "Ռ": "hook stem@0 | 4,262 34,290 70,299 98,282 106,240 104,150 100,70 90,22 76,5 58,16 56,36 74,46 106,32 140,13 172,10",
    "Ս": "big hook cup@0 | 100,300 100,150 | exit@1C",
    "Վ": "low hook cup@0 | tall swash@1",
    "Տ": "hook cup@0 | tall stem@1 | big arch@1",
    "Ր": "hook long stem@0 | big arch@0",
    "Ց": "-32,272 -16,293 6,298 20,284 22,245 16,180 14,115 26,80 46,74 74,96 102,140 | 108,300 108,180 100,60 90,-10 82,-65 66,-98 44,-101 20,-88 8,-62 20,-32 60,4 100,28 144,42",
    "Ւ": "-20,270 0,296 10,270 0,60 15,3 80,30",
    "Ու": "hook stem@0 | big arch cup@0 | stem@1C+1 | tick@1C+1",
    "Փ": "low hook cup@0 | long stem@1 | arch@1",
    "Ք": "5,-100 5,100 8,230 24,280 52,299 80,285 98,238 102,190 92,164 68,150 38,146 5,150 | -62,72 -54,24 -30,4 5,8 40,18 70,8 88,-15 90,-70",
    "Օ": "76,300 38,270 12,205 1,120 10,40 28,5 52,3 80,30 110,95 124,170 120,240 104,286 76,300",
    "Ֆ": "62,299 42,297 18,280 4,250 6,218 28,192 62,168 100,134 128,100 136,68 124,36 94,12 60,2 26,6 -4,25 -20,46 -28,72 | 62,300 62,-100",
}

DRAWN_WIDTH = {"lowercase": 60, "capital": 100}  # not settings: see settings.yaml
WIDTHS = {k: SETTINGS["letter_width"][k] * 100 for k in DRAWN_WIDTH}


def case_of(ch):
    return "capital" if ch[0].isupper() else "lowercase"


def stroke_case(name):
    """Which width a stroke follows."""
    return "capital" if name in CAPITAL_STROKES else "lowercase"


def widen(text, scale, shift=0):
    """Scale a path sideways, then move it."""
    return " ".join(
        ("*" if token[0] == "*" else "")
        + f"{float(token.lstrip('*').split(',')[0]) * scale + shift:g},{token.split(',')[1]}"
        for token in text.split())


def position(text):
    """1 = one lowercase width, 1C = one capital width, 1C+1 = both."""
    return sum(float(n.rstrip("C")) * WIDTHS["capital" if n.endswith("C") else "lowercase"]
               for n in text.split("+"))


def parts(recipe):
    """Split a recipe into (stroke name or None, position, points)."""
    for part in recipe.split("|"):
        name, at, where = part.strip().partition("@")
        yield (name, position(where), STROKES[name]) if at else (None, 0, name)


def assemble(recipe, case="lowercase"):
    """Turn a recipe into plain points, at the widths asked for in the settings."""
    return " | ".join(
        widen(points, WIDTHS[c] / DRAWN_WIDTH[c], shift)
        for name, shift, points in parts(recipe)
        for c in [stroke_case(name) if name else case])


RECIPES = LOWERCASE | CAPITALS
GLYPHS = {**{ch: assemble(recipe, case_of(ch)) for ch, recipe in RECIPES.items()}, **GLYPHS}


def body(ch):
    """Where the letter's first line stands in its box, and its width lines."""
    xs = [x for piece in parse(GLYPHS[ch]) for x, _ in smooth(piece)]
    lines = set()
    for name, at, _ in parts(RECIPES[ch]):
        if name and name != "tick":
            lines.add(at)
            if any(word in name for word in ("cup", "arch", "oval", "shoulder", "under loop")):
                lines.add(at + WIDTHS[stroke_case(name)])
            if name == "big arch cup":
                lines.add(at + position("1C+1"))
            if name == "arch cup":
                lines.add(at + position("2"))
    if len(lines) < 2 and any(name is None for name, *_ in parts(RECIPES[ch])):
        lines |= {0, WIDTHS[case_of(ch)]}
    return PEN / 2 + SPACING - min(xs), sorted(lines)


def parse(text):
    """Turn a glyph description into smooth pieces: lists of (x, y)."""
    pieces = []
    for path in text.split("|"):
        piece = []
        for token in path.split():
            x, y = map(float, token.lstrip("*").split(","))
            piece.append((x, y))
            if token.startswith("*") and len(piece) > 1:
                pieces.append(piece)
                piece = [(x, y)]
        if len(piece) > 1:
            pieces.append(piece)
    return pieces


def alphas(above, below):
    """Heights of the α lines by number."""
    return dict(zip("1234", [*sorted(above), -below]), **{"0": 0})


def bend_lines(above, below):
    """Heights of the β and γ lines chosen in the settings."""
    heights = alphas(above, below)
    return {f"{sign}{n}": heights[str(n)] + side * BEND
            for sign, key, side in (("β", "beta", 1), ("γ", "gamma", -1))
            for n in LINES[key] or []}


def fit_guides(y, above, below):
    """Move a drawn height onto the wanted lines (all in drawing units)."""
    wanted = alphas(above, below)
    pairs = [(height, wanted[n]) for n, height in DRAWN_ALPHAS.items()]
    pairs += [(height, wanted[name[1]] + (BEND if name[0] == "β" else -BEND))
              for name, height in DRAWN_BENDS.items()]
    old, new = zip(*sorted(pairs))
    if any(b <= a for a, b in zip(new, new[1:])):
        raise SystemExit("The lines cross each other: spread the alpha lines out "
                         "or reduce the offset in settings.yaml.")
    i = next((i for i in range(1, len(old) - 1) if y <= old[i]), len(old) - 1)
    return new[i - 1] + (y - old[i - 1]) * (new[i] - new[i - 1]) / (old[i] - old[i - 1])


def smooth(points, steps=10):
    """Centripetal Catmull-Rom curve through the points."""
    if len(points) == 2:
        return points
    closed = points[0] == points[-1]
    first, last = points[0], points[-1]
    if closed:
        before, after = points[-2], points[1]
    else:
        before = (2 * first[0] - points[1][0], 2 * first[1] - points[1][1])
        after = (2 * last[0] - points[-2][0], 2 * last[1] - points[-2][1])
    p = [before, *points, after]
    out = [first]

    def mix(a, b, ta, tb, t):
        k = (t - ta) / (tb - ta)
        return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)

    for p0, p1, p2, p3 in zip(p, p[1:], p[2:], p[3:]):
        t = [0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            t.append(t[-1] + max(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.25, 1e-6))
        for s in range(1, steps + 1):
            u = t[1] + (t[2] - t[1]) * s / steps
            a1 = mix(p0, p1, t[0], t[1], u)
            a2 = mix(p1, p2, t[1], t[2], u)
            a3 = mix(p2, p3, t[2], t[3], u)
            out.append(mix(mix(a1, a2, t[0], t[2], u), mix(a2, a3, t[1], t[3], u), t[1], t[2], u))
    return out


@functools.lru_cache(maxsize=None)
def outline(text, above=tuple(ABOVE), below=BELOW):
    """Pen lines of a path (upright) and the same as leaning ink."""
    lines = [smooth([(x, fit_guides(y, above, below)) for x, y in piece])
             for piece in parse(text)]
    ink = unary_union([LineString([(x + SLANT * y, y) for x, y in line]).buffer(PEN / 2)
                       for line in lines])
    return [point for line in lines for point in line], ink


@functools.lru_cache(maxsize=None)
def tail_shift(first, second, above=tuple(ABOVE), below=BELOW):
    """How far `second` moves (0 or less) to sit over a tail between the two letters."""
    if not (first.isalpha() and second.isalpha() and first in GLYPHS and second in GLYPHS):
        return 0
    (a, ink_a), (b, ink_b) = (outline(GLYPHS[ch], above, below) for ch in (first, second))
    side = PEN / 2 + SPACING
    now = max(x - TUCK if y < 0 else x for x, y in a) + side + side - min(x for x, _ in b)
    body_a = max(x for x, y in a if y >= 0)
    body_b = min(x for x, y in b if y >= 0)
    tail = max(x for x, _ in a) > body_a + 1
    if not tail and min(x for x, _ in b) > body_b - 1:
        return 0
    place = body_a - body_b + (max(TAIL_GAP, 2 * side) if tail else 2 * side)
    while place < now and ink_a.distance(translate(ink_b, place)) < CLEARANCE:
        place += 1
    return min(0, round((place - now) * SCALE))


def shifts(text):
    """[(character, how far it moves)] for programs that skip the font's own rules.

    Joined letters come back as their private codes; shifts are per 1000 of the size.
    """
    for pair, code in LIGATURES.items():
        text = text.replace(pair, chr(code))
    joined = {chr(code): pair for pair, code in LIGATURES.items()}
    letters = [joined.get(ch, ch) for ch in text]
    return [(ch, tail_shift(*letters[i - 1:i + 1]) if i else 0) for i, ch in enumerate(text)]


def draw(text, above, below):
    """Return (TrueType glyph, advance width)."""
    lines = [smooth([(x, fit_guides(y, above, below)) for x, y in piece])
             for piece in parse(text)]
    xs = [x for line in lines for x, _ in line]
    left = min(xs) - PEN / 2 - SPACING
    # A foot below the line tucks a little under the next letter.
    right = max(x - TUCK if y < 0 else x for line in lines for x, y in line)
    advance = right + PEN / 2 + SPACING - left
    ink = unary_union([
        LineString([((x - left + SLANT * y) * SCALE, y * SCALE) for x, y in line])
        .buffer(PEN * SCALE / 2, quad_segs=6)
        for line in lines]).simplify(0.6)
    pen = TTGlyphPen(None)
    for shape in getattr(ink, "geoms", [ink]):
        shape = orient(shape, -1)  # TrueType: outside clockwise
        for ring in [shape.exterior, *shape.interiors]:
            points = [(round(x), round(y)) for x, y in ring.coords[:-1]]
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()
    return pen.glyph(), round(advance * SCALE)


def build(path=FONT_FILE, above=ABOVE, below=BELOW, *, timestamp=None):
    """Write the font. `above`/`below` move the guides the letters sit on."""
    names = {ch: "uni" + "".join(f"{ord(c):04X}" for c in ch) for ch in GLYPHS}
    box, w = TTGlyphPen(None), 300
    for ring in (((40, 0), (40, 700), (260, 700), (260, 0)),
                 ((70, 30), (230, 30), (230, 670), (70, 670))):
        box.moveTo(ring[0])
        for point in ring[1:]:
            box.lineTo(point)
        box.closePath()
    glyphs = {".notdef": box.glyph(), "space": TTGlyphPen(None).glyph()}
    widths = {".notdef": w, "space": round(WORD_SPACE * SCALE)}
    for ch, text in GLYPHS.items():
        glyphs[names[ch]], widths[names[ch]] = draw(text, above, below)

    top, bottom = round((max(above) + 20) * SCALE), -round((below + 20) * SCALE)
    fb = FontBuilder(1000, isTTF=True)
    if timestamp is not None:
        fb.font["head"].created = fb.font["head"].modified = timestamp
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap({32: "space", **{LIGATURES.get(ch) or ord(ch): n for ch, n in names.items()}})
    fb.setupGlyf(glyphs)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics(
        {n: (widths[n], getattr(glyf[n], "xMin", 0)) for n in glyphs})
    fb.setupHorizontalHeader(ascent=top, descent=bottom)
    fb.setupNameTable({"familyName": "Hygir", "styleName": "Regular",
                       "uniqueFontIdentifier": "Hygir-Draft", "fullName": "Hygir",
                       "psName": "Hygir-Regular", "version": "Version 0.11"})
    fb.setupOS2(sTypoAscender=top, sTypoDescender=bottom, sTypoLineGap=0,
                usWinAscent=top, usWinDescent=-bottom)
    fb.setupPost()
    rules = "".join(f"sub {' '.join(names[c] for c in pair)} by {names[pair]}; "
                    for pair in LIGATURES)
    scripts = "languagesystem DFLT dflt; languagesystem armn dflt; "
    above = tuple(above)
    pairs = "".join(f"pos {names[a]} {names[b]} {shift}; "
                    for a in names for b in names
                    if (shift := tail_shift(a, b, above, below)))
    addOpenTypeFeaturesFromString(
        fb.font, scripts + f"feature liga {{ {rules}}} liga; feature kern {{ {pairs}}} kern;")
    fb.save(path)
    return path


if __name__ == "__main__":
    print("Wrote", build(), f"({len(GLYPHS)} characters)")
