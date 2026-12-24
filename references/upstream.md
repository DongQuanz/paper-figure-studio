# Upstream Sources & Extensions

- **FigGenie** (reviewed at commit `c136a6aeefc6f6fe11fc615a5199cca57be3322a`): Informed print-size design, content-led layout selection, and the render/lint/review cycle. Consult the [FigGenie repository](https://github.com/Sleepy-Avacado/FigGenie-paper-diagram-skill/tree/c136a6aeefc6f6fe11fc615a5199cca57be3322a) when you need its larger venue-specific reference corpus, native SVG spec linter, or PowerPoint export pipeline.
- **Codex Paper Figure Skill** (reviewed at commit `5538ad98a8724ecb4ed70102514cd9e51c00c0ee`): Informed the optional visual concept pass, scientific dependency grounding, and editable draw.io workflow. See the [Codex Paper Figure Skill repository](https://github.com/pengqianhan/codex-paper-figure-skill/tree/5538ad98a8724ecb4ed70102514cd9e51c00c0ee).

## Notes for Windows / LaTeX venues

- On Windows, run Python helpers with UTF-8 (`python -X utf8 ...`) if passing non-ASCII paths or labels.
- For venues restricting Type 3 PDF fonts (e.g., IEEE, ACM), inspect the exported PDF with `pdffonts figure.pdf` and ensure Matplotlib uses `pdf.fonttype = 42`.
