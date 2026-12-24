---
name: paper-figure-studio
description: Create, revise, or review publication-grade figures for scientific papers, including model architectures, mechanisms, workflows, graphical abstracts, and composite panels combining schematics with quantitative plots. Use whenever a task calls for editable draw.io or vector source, print-scale verification, or publication-ready PDF/SVG/PNG exports.
---

# Paper Figure Studio

Design, author, validate, and visually verify publication figures grounded in the manuscript's actual methods, code, and data.

## Hard rules

- **Source-grounded only:** Trace every node, arrow, panel label, unit, and plotted number to the manuscript, code, or supplied results. Never invent edges, metrics, baselines, or sample sizes.
- **One editable master per panel:** Derive all deliverable exports (PDF/SVG/PNG) from the editable master; when revising, edit the master and re-export.
- **Inspect at print width:** Never deliver an unrendered or uninspected figure. Check typography, stroke weight, arrow routing, and clipping at the target column width.
- **Colorblind- and grayscale-safe:** Never rely on color alone for a scientifically meaningful distinction—pair color with labels, line styles, or markers.

## Workflow

1. **Ground in the source & write a compact brief.**
   Identify the figure's main message, reading order, target venue/column width (default: 85–90 mm single-col, 170–180 mm two-col), required formats, and draft caption. Distinguish data flow, training-only paths, interventions, and hypotheses explicitly. State reversible assumptions and proceed; ask only about missing facts that would change scientific meaning.

2. **Choose the master source format.**

   | Figure type | Default master | Reference to read |
   | --- | --- | --- |
   | Architecture, workflow, mechanism, graphical abstract | Native `.drawio` (uncompressed XML) | [references/diagrams.md](references/diagrams.md) |
   | Quantitative plot or mixed schematic + data panels | Reproducible plotting script (vector PDF/SVG) + `.drawio` / LaTeX composition | [references/data-figures.md](references/data-figures.md) |
   | User-requested SVG, TikZ, or PPTX | Requested format as master | [references/diagrams.md](references/diagrams.md) |

   For open spatial compositions or unfamiliar visual metaphors, an optional concept pass (rough layout sketch or ImageGen) may explore composition—treat generated text/arrows as layout ideas only and rebuild everything from the verified brief.

3. **Author at print scale.**
   Follow the layout patterns, typography rules, Okabe-Ito colorblind-safe palette, and draw.io XML conventions in [references/diagrams.md](references/diagrams.md) (and [references/data-figures.md](references/data-figures.md) for quantitative panels).

4. **Validate structure, print scale, and export.**
   Read [references/review.md](references/review.md). For `.drawio` masters, run the bundled helper (pure Python 3.10+ stdlib):
   ```sh
   python scripts/drawio_figure.py check figure.drawio --width-mm 175
   python scripts/drawio_figure.py export figure.drawio --width-mm 175 --formats pdf svg png --grayscale --force
   ```

5. **Inspect the actual render & revise.**
   Open the rendered PNG (and grayscale preview when color encodes categories) or rasterized PDF at manuscript width. Verify every arrow, label, equation, unit, and plotted value against the brief and caption. Fix issues in the master, re-export, and report which files were checked plus any remaining caveats.

## Deliverables

- Editable master source (`.drawio`, plotting script + data pointer, or requested vector source)
- Publication export (vector PDF by default, plus SVG/PNG when requested or helpful for review)
- Draft figure caption (with sample units, abbreviations, and line-style/color semantics)
- Source and license attribution for any reused external assets

See [references/upstream.md](references/upstream.md) for upstream credits and optional FigGenie / PowerPoint extensions.
