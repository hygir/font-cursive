# Hygir strokes: where they come from

For agents (and people) working on the cursive Hygir letters. It explains how the
shared strokes were chosen, which sources they rest on, and how they were fitted
to the author's own handwriting. State: font version 0.11, 24 December 2026.

The code is the truth, this file is the reasoning. If they disagree, trust
[hygir_font.py](font/hygir_font.py) (`STROKES`, `LOWERCASE`, `CAPITALS`) and
[settings.yaml](font/settings.yaml), then fix this file.

## In short

- **Shapes** follow the handwriting taught in Armenian schools.
- **Proportions** (line heights, where bends end, stem distance) come from the
  author's own pen drawings.
- **Lean** is the author's choice: 12 degrees. Their hand leans about 18.
- Where the author redrew a letter after seeing the school shape, **the author's
  version wins**.
- No official list of strokes was found. The split into 37 strokes is our own
  reading of the letters.
- Both cases are built from strokes. Capitals reuse the lowercase strokes where they
  fit (S1–S20) and add larger ones (S21–S36).

## Sources

| Source | What it gave us |
|---|---|
| [imdproc.am, grade 2 Armenian lesson](https://www.imdproc.am/p/mayreni/2-dasaran/aybuben-hnchyun-tar-14841/-aybuben-taranunner-14844/re-1e4336a1-c830-44d6-ad60-b7cc05186bd1) | **Main model.** A chart of all handwritten letters, capital and lowercase (under "Ձեռագիր տառեր"). |
| [Wikimedia Commons: handwritten pairs with lines](https://commons.wikimedia.org/wiki/Category:Armenian_handwritten_upper-_and_lower-case_pairs_with_font_lines), also shown on [Wikipedia: Armenian alphabet](https://en.wikipedia.org/wiki/Armenian_alphabet) | **Second model.** One large drawing per letter on guide lines, good for detail. Example: [Մ մ](https://commons.wikimedia.org/wiki/File:%D5%84_handwritten.svg). |
| [ARLIS, textbook requirements](https://www.arlis.am/hy/acts/211738/print/act) (section on the Այբբենարան, points 10, 11 and 13) | **The method.** Writing is taught as letter parts, then letters, then joining strokes, then words. Models show the direction of the hand. All primers must use the same handwriting. It does not list the parts. |

The two models agree on nearly every letter.

Looked at, no use for strokes: the
[Mayreni 1 workbook](https://hmk.am/wp-content/uploads/2021/12/mayreni1-ashxatanqayin-girq-tetr.pdf)
(the pages seen are picture exercises) and the
[2011 primer teacher's guide](https://vachagan.am/wp-content/uploads/2024/08/ajb_dzernak_2011.pdf)
(236 pages, only skimmed; it may hold more). A real Այբբենարան writing notebook
would be the best source still missing.

**Rights:** use the sources to look at, not to copy. The example Commons file is
CC BY-SA 4.0. All Hygir points were placed by eye; no outlines were imported. Keep
it that way.

## How the strokes were found

1. **First try, from the author's writing only.** Shared strokes were guessed from
   the traced letters. Letters of one family came out uneven: bodies that should
   match ran from 102 to 138 units wide, and մ was 154. That set was dropped.
2. **Look at the school model.** The same few movements repeat in almost every
   letter: a straight stem, a cup, an arch, a short exit, a foot or loop below the
   line.
3. **Make them exact.** All stems are parallel. The arch is the cup turned upside
   down. Stems stand exactly one letter width apart. These three rules are our
   design choices, not something a source states.
4. **Build the letters** as `stroke@n`, where `n` is how many letter widths to the
   right the stroke starts.
5. **Let the author correct it** on a printed sheet, and take the ink back in.

## The strokes

Drawn in `strokes.pdf`: pages 1–2 the strokes, pages 3–4 the
letters in color by stroke, pages 5–6 the letters over the author's tracing.

The "used by" column lists the lowercase; capitals are in the next table.

| No. | Name | What it is | Used by |
|---|---|---|---|
| S1 | stem | α1 to baseline | դ ղ ո ռ ւ ու և |
| S2 | low stem | α1 to descender | բ գ թ կ պ տ ր |
| S3 | tall stem | ascender to baseline | է հ |
| S4 | long stem | ascender to descender | ի խ փ ք |
| S5 | exit | stem ending in a short turn up | ա ե խ ն ս |
| S6 | foot | the same turn at the descender | զ ջ |
| S7 | tall foot | foot starting at the ascender | վ |
| S8 | loop | stem looping back below the line | յ ց |
| S9 | cup | down, round, up into the next stem | ա զ մ պ ս վ տ ց փ |
| S10 | tall cup | cup starting at the ascender | ե կ և |
| S11 | arch | out of a stem, over, down, exit | ը ի հ ո տ ր փ |
| S12 | arch cup | arch running into the next stem | խ ու |
| S13 | arch stem | arch ending straight on the baseline | ռ |
| S14 | arch low stem | arch ending at the descender | դ |
| S15 | arch foot | arch ending in a foot | ղ |
| S16 | shoulder | only the top of the arch | բ |
| S17 | oval | closed by the stem on its right | գ ջ |
| S18 | tick | small wave on the baseline | բ գ դ ռ ւ ու և |
| S19 | bar | crossbar at α2, starts at the stem | ե է |
| S20 | under loop | small arch, then a loop below | է ձ |
| S37 | wide foot | the foot (S6), half again as wide | ը լ |

Fully their own shape: ժ ծ ճ շ չ օ ֆ. Partly: թ ձ մ ն ք.

### Capitals

| No. | Name | What it is | Used by |
|---|---|---|---|
| S21 | hook stem | small hook, then ascender to baseline | Դ Է Հ Ղ Ո Ռ Ու |
| S22 | hook long stem | the same, down to the descender | Բ Թ Ի Խ Ր |
| S23 | big hook cup | hook, then a cup one capital width wide | Ս |
| S24 | big arch | the arch at capital height and width | Ը Ո Տ Ր |
| S25 | big arch low stem | big arch ending at the descender | Դ |
| S26 | big arch foot | big arch ending in a foot | none now (Ղ until 0.8) |
| S27 | big arch cup | big arch running into the next stem | Ու |
| S28 | big shoulder | top of the big arch, ending at α2 | Բ |
| S29 | big oval | closed by the stem on its right | Գ Ջ |
| S30 | swash | stem with a small loop below, then an exit | Ղ |
| S31 | hook cup | hook, then a cup one lowercase width wide | Ա Ե Կ Տ |
| S32 | low hook cup | the same, starting at α1 | Մ Վ Փ |
| S33 | tall swash | the swash (S30) on an ascender | Ը Ջ Վ |
| S34 | top shoulder | the lowercase arch at capital height, ending at α2 | Մ |
| S35 | top arch stem | the same arch, down to the baseline | Պ |
| S36 | top arch low stem | the same arch, down to the descender | Պ |

Lowercase strokes in capitals: S1 Ու, S2 Կ, S3 Ա Մ Տ, S4 Գ Փ, S5 Ե Խ Ն Ս,
S11 Ա Ի Հ Փ, S12 Խ, S18 Բ Գ Դ Ու, S19 Ե Է.

Fully their own shape: Զ Ժ Լ Ծ Ձ Ճ Յ Շ Չ Ց Ք Օ Ֆ.

Two widths are at work: S21–S30 and S33 follow the capital width; S31, S32, S34–S36 and every
lowercase stroke follow the lowercase width. In a recipe `@1` is one lowercase width
to the right, `@1C` one capital width.

**Tails and spacing.** A letter slides over its neighbor's tail (լ Լ Ղ Ջ Վ) and the loop
of յ slides under the letter before it (`tail_shift` in the code, `tail_gap` in
settings.yaml). A letter that itself goes below the line moves only as far as it fits.
The font does this through its kerning table; the PDF scripts use `shifts()`.

Numbers S1–S37 and letter numbers 1–39 (`NUMBERS` in the code) are how the author
refers to things. **Add new strokes at the end; never renumber.**

## How it was adapted to the author's writing

| What | From the author | In the font |
|---|---|---|
| Line heights | written on their second scan | α3 = 3, α2 = 2, α1 = 1.5, α0 = 0, α4 = −1 |
| Where bends end | asked for extra lines at a fixed distance | β = α + 0.3, γ = α − 0.3 |
| Stem distance | about 0.56 to 0.60 in the tracing | exactly 0.6 |
| Lean | ink about 18 degrees, then asked for less | 12 degrees, stems parallel |
| Exits | longer in the tracing | short; the author checked and said they are fine |

School models use equal thirds (ascender : x-height : descender). Hygir keeps the
author's taller proportions instead.

Letter by letter, where the author's hand decided:

| Letter | Decision |
|---|---|
| 7 է | Redrawn lower loop, now S20, shared with ձ. Bars start at the stem. |
| 17 ձ | Traced and ticked as good. S20 was drawn from this ink. |
| 20 մ | School shape rejected. Starts with the cup, then flows up to the left and over in a short wave. |
| 22 ն | School notch kept but moved lower. |
| 25 չ | Wider notch than the school shape. |
| 34 Ու ու | Marked "same": both end in the same short stem and tick. |
| 12 Լ | Traced version was too wide, the first narrow one too plain. The author chose the school form: short stem from α1, big loop, long tail. |
| 12 լ, 8 ը | The short foot was too narrow, the traced one too wide. Now halfway (S37): it reaches 58, against 38 and 78. |
| 18 Ղ | Chosen by the author: the ending of Ջ and Վ (S30) instead of a simple foot. |
| 27 Ջ, 30 Վ | Ending below the line like Լ, a little smaller, as in the school model. |
| 21 Յ | The "3" shape looked wrong. Now the school shape: a zigzag top, then the loop of յ. |
| 25 Չ | The bar must not go past the right side of the circle. |
| 26 Պ | Narrowed: three hooks one lowercase width apart. |
| 36 Ք | The bowl closes on the stem at α1, no gap. |
| 2 Բ | Flat base line replaced by the tick of բ. Chosen by the author. |
| 20 Մ | Top right is a plain shoulder (S34), which makes it narrower. Chosen by the author. |
| 11 Ի | Had its own tall arch. Now the same arch as ի (S11), as in the school model. |
| 23 շ | Was too narrow. Now fills a full letter width. |
| 38 օ | The small school accent was dropped. |
| 2 3 4 6 8 10 | Lowercase ticked as good: բ գ դ զ ը ժ. Also 1 ա. |

**Nothing is open now.** The author chose Լ, Բ, Մ, Յ and Ղ from drawn options on
24 December 2026.
An earlier sheet offered ideas for Է է, Ն ն, Չ, Ֆ ֆ and ռ; the author has since
corrected only Չ and said the rest looks good. The font has the school ռ,
but in free writing the author makes a loop at the bottom.

### Where the handwriting is

- [traced-lowercase.yaml](font/traced-lowercase.yaml): the red tracing as pen paths,
  before shared strokes. Any letter can go back to it.
- [traced-capitals.yaml](font/traced-capitals.yaml): the same for capitals, including the
  corrections from the `beta 1` scan.
- `hygir-raw.ttf`: a local copy of that version as a font (0.4, 12 degree lean).
- `compare.pdf`: current Hygir alongside the raw version and other fonts when available.
- The paper scans are the author's own files and not in this repo:
  `2026-12-24 alpha 1`, `alpha 2`, a red tracing, and `beta 1`. Ask for them.

## Rules for changing letters

1. Change a shared stroke only if every letter using it should change.
2. Use a shared stroke before drawing a new shape. If two letters need the same new
   shape, make it a stroke.
3. Points are upright on a fixed grid, 100 = 1 unit. Lean, widths and line heights
   are applied later from `settings.yaml`. Do not draw the lean in.
4. End bends on a β or γ line and tops on an α line.
5. ու, Ու and և are single glyphs (see [AGENTS.md](AGENTS.md)).
6. On the author's scans a tick means good, "!" means a big change, and an untouched
   letter means no comment, not approval.
7. Rebuild and look at the result. The stroke, tracing, and retry proofs use macOS system fonts.

```bash
uv run python -m font.hygir_font
uv run python -m font.show_strokes
uv run python -m font.make_blank_letter --fill
uv run python -m font.make_retry_sheet
uv run python -m font.compare_fonts
```
