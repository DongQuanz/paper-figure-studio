---
name: paper-figure-studio
description: Decide, design, create, revise, or review publication-grade figures for scientific papers, including overview and motivation figures, model architectures, mechanisms, result plots, and composite panels. Use whenever a paper needs a figure, a figure looks weak or repeats a table, or the task calls for editable draw.io, TikZ, or plotting-script source, print-scale verification, or PDF/SVG/PNG export and placement in the manuscript.
---

# Paper Figure Studio

Turn one claim into one figure a reader gets in seconds, remembers afterwards, and can trust.

## Hard rules

- **Source-grounded only:** Trace every node, arrow, label, unit, and plotted number to the manuscript, code, or result files. Never invent edges, metrics, baselines, or sample sizes. Read numbers from files; never type them in.
- **A figure must earn its area:** It shows something the text and tables cannot: a mechanism, a shape, a trade-off, a failure. If it only redraws a table, drop it or change the question.
- **One editable master per panel:** Derive all exports from it. When revising, edit the master and re-export.
- **Inspect at print width:** Never deliver an unrendered or uninspected figure.
- **Colorblind- and grayscale-safe:** Pair color with labels, line styles, or markers.
- **Zero internal jargon:** Never leak internal run IDs, split codes, or folder names into labels, tables, titles, or captions; keep titles and captions concise without excessive inline CI clutter.
- **Paper-wide style sync:** Maintain one shared style file; whenever typography, palette, or panel-label formatting changes, re-export **every** figure and TOC graphic together—never restyle only one figure.
- **Preview outside the manuscript:** Draw and revise in a separate folder and show the author PDF/PNG. Touch the manuscript, its figure sources and its submission package only after approval.
- **Restyling keeps the science:** Before changing colors or shapes, list what each one encodes in the current figure (modality, role, path) and check the new version against that list.
- **No silent changes:** Never drop, shrink, merge, or move an existing figure without saying so.
- **Done means in the PDF:** An approved figure is finished only when the compiled manuscript shows it.

## Workflow

### 1. Write the figure contract
```text
Question the reader has at this point in the paper:
One-sentence answer the figure gives:
What would be lost without it (and why a table is not enough):
Panels: a - role | b - role ...
Evidence: result files / code / manuscript lines
Width, venue, formats:
```
- Give every panel a different job: setup, concrete example, main effect, control, breakdown, failure case. Two panels showing the same comparison under different metrics are one panel.
- Cover a panel with your hand. If the claim still stands, remove that panel.
- Ask only about missing facts that would change scientific meaning.

### 2. Look for the strongest form
Before drawing a new overview, motivation, or main-result figure:
- **Study venue & author references first:** Inspect 2–3 published figures from the target journal or the author's prior papers to match composition, visual density, typography, and aesthetic tone before sketching.
- Sketch **2–3 genuinely different ideas using the real numbers**: different visual form, not different colors. For each, state what the reader notices first and its weakness, then recommend one.

Memorable comes from the idea: one dominant element, a **real concrete data instance** carried cleanly from Input → Output (never abstract placeholder boxes like `Pos i / Neg j` or decorative clip-art icons), and **computational micro-glyphs** (tokens, stacked encoder layers, matrix slices, pooled vectors, tapered heads, compact symbol legend) instead of empty rectangles labeled with model names. It does not come from gradients, 3D, or loud neon blocks.

**Get the author's choice before polishing.** Skip this step for small edits, for a figure whose form is already decided, or when working unattended; then pick one, say why, and keep the sketches.

### 3. Choose the master format

| Figure type | Default master | Reference |
| --- | --- | --- |
| Architecture, workflow, mechanism, graphical abstract | Native `.drawio` (uncompressed XML) | [references/diagrams.md](references/diagrams.md) |
| Quantitative plot or mixed schematic + data panels | Plotting script (vector PDF/SVG) + `.drawio` / LaTeX composition | [references/data-figures.md](references/data-figures.md) |
| Manuscript already uses TikZ, SVG, or PPTX | Keep that format | [references/diagrams.md](references/diagrams.md) |

Generated images may suggest composition only. Rebuild everything from the contract.

### 4. Author at print scale
- **The project's style wins.** If the paper has a style file (fonts, sizes, palette, method colors), use it. The defaults in the references apply only when there is none; then create one shared style file for the whole paper.
- The same method keeps the same color and name in every figure and table.
- Label directly on the plot when possible. Use at most 2-3 accent roles, and give the strongest one to the main point.
- Give each color one meaning and keep it across all figures. When the author calls the colors too loud or too pale, move **every** color in the shared style file by the same step; after one "too loud" and one "too pale", take the midpoint.
- If a relation needs a word, a badge or a legend lookup to be understood, change the structure of the drawing first (see *Show structure* in [references/diagrams.md](references/diagrams.md)).
- Spend area on information. Remove empty margins, repeated legends, and boxes around boxes.

### 5. Validate and export
Read [references/review.md](references/review.md). For `.drawio` masters:
```sh
python scripts/drawio_figure.py check figure.drawio --width-mm 175
python scripts/drawio_figure.py export figure.drawio --width-mm 175 --formats pdf svg png --grayscale --force
```

### 6. Inspect the render
Open it at manuscript width (300 DPI color), then in grayscale, then inside the compiled PDF. Check in this order:
1. **Three-second test:** what does a newcomer notice first? Is it the answer in the contract?
2. **Truth:** every arrow, label, unit, error bar, and value against its source; zero internal codes or jargon.
3. **Craft:** clipping, overlap, crossing arrows, hatch over text, missing Unicode glyphs, aligned panels, legible type, and cross-figure font/palette parity.
4. **Anti-AI-slop self-critique:** explicitly diagnose area imbalance, empty placeholder boxes, noisy callout arrows/text boxes over data, or generic slide-deck styling—and fix before presenting to the author.

Fix the master, not the export. If the three-second test fails twice, return to step 2: the form is wrong, not the styling.

### 7. Put it in the paper
- Back up the manuscript source and PDF, insert the figure, reference it in the text, and compile. Open the page and look at it in place.
- Keep the old figure's placed height exactly; about 1 pt more can move text across many pages and break a page limit. Check with `python scripts/page_flow.py before.pdf after.pdf`: only the pages with changed figures may differ.
- Find every live copy of the paper (translation, co-author's edit, submission package). Update the ones in scope and name the ones that still hold the old figure, since a later merge would bring it back.
- The caption's first sentence states the finding; then the data split, sample size, uncertainty, and abbreviations.
- Update `figures/MANIFEST.md`: figure number, master, script, data file, status (`sketch / approved / in PDF / retired`), and date.
- Compare the manifest with the compiled PDF. A `retired` figure still in the PDF, or an `approved` one missing from it, is an error to fix or report.

## Deliverables
- Editable master, plus script and data pointer
- Vector PDF (SVG/PNG when useful)
- Caption
- The manuscript page showing the figure, or a clear note that it is not placed yet
- Attribution for reused assets

See [references/upstream.md](references/upstream.md) for credits.
