# Export and Review

## 1. Validate structure and print scale

Run the bundled Python 3.10+ helper (zero required dependencies; accepts compressed and uncompressed `.drawio` files):

```sh
python scripts/drawio_figure.py check figure.drawio --width-mm 175
```

What `check` verifies:
- **Structural errors (fail):** valid XML, root cell `0` + layer, unique IDs, no missing parents or parent cycles, valid geometry, no dangling edge terminals.
- **Quality & print-scale warnings (fail with `--strict`):**
  - Effective font size (pt) and stroke width (pt) at `--width-mm` (warns below `--min-font-pt 6.0` or `--min-stroke-pt 0.4`).
  - Conservative text overflow heuristic for tight boxes.
  - `html=1` labels that may emit `<foreignObject>` in SVG exports.
  - Self-loops without explicit waypoints.
- Add `--json` for machine-readable CI/automation output.

## 2. Export publication assets

```sh
python scripts/drawio_figure.py export figure.drawio \
  --width-mm 175 \
  --formats pdf svg png \
  --grayscale \
  --force
```

Useful flags:
- `--output-dir <dir>` — keep generated artifacts separate from source files.
- `--page-index <0-based>` — export a specific page from a multi-page `.drawio` file.
- `--border <px>` (default `8`), `--scale <float>` (PNG scale, default `3.0`), `--transparent` (PNG).
- `--grayscale` — writes `<stem>_gray.png` alongside the PNG preview (requires Pillow) for colorblind/print review.
- `--drawio <path>` or `DRAWIO_EXECUTABLE` — override draw.io Desktop CLI location.

### Cross-platform draw.io CLI discovery
`drawio_figure.py` automatically searches:
- `PATH` (`drawio`, `draw.io`, `draw.io.exe`)
- **Windows:** `%CODEX_HOME%/tools/drawio/draw.io.exe`, `Program Files`, `LOCALAPPDATA/Programs`
- **macOS:** `/Applications/draw.io.app/Contents/MacOS/draw.io`
- **Linux:** `/usr/bin/drawio`, `/opt/drawio/drawio`, `/snap/bin/drawio`, `/usr/local/bin/drawio`, `~/.local/bin/drawio`. When `DISPLAY` is unset on headless Linux, it automatically wraps the call with `xvfb-run -a ... --no-sandbox` if `xvfb-run` is available.

Post-export, `export` automatically verifies file signatures, prints the SVG `viewBox` (flagging any `<foreignObject>`), and prints the PDF `/MediaBox` dimensions in mm.

If draw.io Desktop CLI is unavailable on the current machine, validate with `check` and export via draw.io Desktop or [app.diagrams.net](https://app.diagrams.net), then inspect the rendered file and report which formats still need local export.

## 3. Pre-delivery visual & scientific audit

1. **Inspect at manuscript width (color + grayscale):** Open the exported 300-DPI PNG and `_gray.png` (or rasterized PDF). Check both the full figure and zoomed dense regions for clipped labels, font substitution, missing Unicode glyphs (zero matplotlib missing-glyph warnings), hatch lines over text, callout arrows/text boxes overlapping curves, arrows crossing text, accidental edge crossings, misaligned boxes, or excessive dead whitespace.
2. **Verify print legibility & cross-figure parity:** Confirm effective font sizes (≥ 6–7 pt) and stroke widths (≥ 0.5 pt), and verify that **every figure and TOC graphic in the manuscript** shares the exact same font family, palette, and panel-label format (`(a), (b), (c)`). For embedded rasters, verify ≥ 300 DPI at placed width.
3. **Verify vector portability:** Confirm PDF/SVG preserves vector paths and selectable text. If a journal or vector editor rejects `<foreignObject>`, switch affected labels to `html=0;whiteSpace=nowrap` with `&#xa;` line breaks and re-export. Run `pdffonts figure.pdf` to confirm 0 Type 3 bitmap fonts and clean CJK/math glyphs in the actual PDF.
4. **Brutal anti-AI-slop self-critique & clean terminology:** Explicitly ask before handing to the author: *Does any block still look like generic AI slide boxes (`Pos i / Neg j`, empty labeled rectangles, clip-art icons, or loud neon fills)? Are any internal project/split codes still visible? Are titles and captions concise?* Fix every defect in the editable master, re-export, and report what was verified.

## 4. Placement check

A correct export can still be missing from the paper. After compiling the manuscript:

1. Open the page that contains the figure and inspect it at 100% zoom, next to the surrounding text.
2. Run `python scripts/page_flow.py before.pdf after.pdf` against a build made before the change. Any listed page without a changed figure means the text reflowed: correct the figure height, then recheck page limits.
3. Confirm the included file is the current export: check the path in the LaTeX source and that the export is newer than its master.
4. Compare `figures/MANIFEST.md` with the PDF. Report every `approved` figure that is missing and every `retired` figure that is still there.

```markdown
| Figure | Master | Script / data | Export used in the paper | Status | Date |
|---|---|---|---|---|---|
| 2 (overview) | figures/overview.drawio | - | figures/overview.pdf | in PDF | 2026-01-15 |
```
