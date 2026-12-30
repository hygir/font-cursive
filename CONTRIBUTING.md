# Contributing to Hygir Cursive

You can describe a change in plain language and use a coding assistant to prepare it for review.

1. Open [Hygir Cursive on GitHub](https://github.com/hygir/font-cursive) and select **Fork** to make a copy under your GitHub account.
2. Open your fork in your coding assistant. In Codex Cloud, connect your GitHub account and select your fork. For a local coding assistant, open a checkout of your fork using its HTTPS URL.
3. Describe what you want to change and ask to see the result. For example:

   > Make the stroke practice workbook easier for beginners by changing the instructions at the top of each page. Read `AGENTS.md`, run `uv run python -m exercises.make_stroke_sheet`, and show me the PDF before submitting it.

4. Once you're happy with the result, ask the assistant to push a branch to your fork. On GitHub, open a pull request with `hygir/font-cursive` and `main` as the base, and the new branch in your fork as the head. Describe what changed and how you checked it.

Keep each pull request focused on one change. For letter shapes, name the letter and describe the stroke you want to change. Include a before-and-after preview when you can.

For a worksheet change, include the generator change and the rebuilt PDF. If you have an idea and your chat tool cannot push to GitHub, [open an issue](https://github.com/hygir/font-cursive/issues/new) with the letters or strokes to practice and what you want on the page.
