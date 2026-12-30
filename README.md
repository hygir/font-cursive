# Hygir Cursive

Hygir Cursive is a work-in-progress Armenian cursive font for macOS, iOS, Windows, Linux, and Android.

The [stroke practice workbook](exercises/stroke-practice.pdf) contains exercises for drawing the font's strokes.

## Build the font and workbook

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run either command from the repository root:

```sh
uv run python -m font.hygir_font
uv run python -m exercises.make_stroke_sheet
```

The first command writes `hygir.ttf`. The second writes `exercises/stroke-practice.pdf` and builds its own Armenian label font from the same source.

- [`font/`](font/) contains the shared strokes, letter recipes, settings, and design proof tools. See [STROKES.md](STROKES.md) before editing a letter.
- [`exercises/`](exercises/) contains the printable workbook and its generator.

You can contribute a worksheet idea in plain language. See [Contributing](CONTRIBUTING.md) for a sample prompt and the pull request workflow.
