# Data and Composite Figures

## 1. Ground every number in the analysis data

- Record the exact statistic, units, cohort/split/strata, aggregation level, and uncertainty definition (e.g., 95% bootstrap CI, ±1 SD across seeds, IQR) from the supplied data or results table.
- Treat metric definitions (e.g., average precision vs. trapezoidal AUPR; macro vs. micro F1) as part of the source of truth and state them in the caption.
- Generate all quantitative marks, error bars, legends, and axes programmatically from the data file. Keep the plotting script, data pointer, and exact parameters beside the figure.

## 2. Quantitative integrity rules

- Plot paired observations as paired (slopegraphs, paired deltas, or connected points) when the experimental design is paired.
- Use a zero baseline for length-encoded bars; if a zoomed axis, broken axis, log scale, or normalized metric is intentional, label it explicitly on the axis and in the caption.
- Do not double-encode unrelated variables with the same color across panels. Share encodings across panels only when the category meaning is identical.

## 3. Common venue column widths

| Venue / Publisher | Single column | Double column | Min font size |
| --- | --- | --- | --- |
| Nature / Science | 89 mm (85 mm) | 183 mm (178 mm) | 5–7 pt (aim ≥ 7 pt) |
| IEEE Transactions / CVPR | 88.9 mm (3.5 in) | 181.9 mm (7.16 in) | 7–8 pt |
| NeurIPS / ICML / ICLR | — (single-col text ~139.7 mm) | 139.7 mm (5.5 in) | 7–8 pt |
| Bioinformatics / Oxford | 86 mm | 178 mm | 6–7 pt |
| Elsevier / Springer | 85–90 mm | 174–180 mm | 7–8 pt |

## 4. Matching Matplotlib / Seaborn plots to schematics

If the paper already has a shared style file, import it and skip the defaults below. Otherwise save them once as the paper's style file and import that from every plotting script.

Set physical figure size directly in inches (`mm / 25.4`) and export TrueType vector fonts (`pdf.fonttype = 42`) so journals never reject Type 3 bitmap fonts:

```python
import matplotlib as mpl

MM_TO_IN = 1 / 25.4

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans"],
    "font.size": 8,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 7,
    "axes.linewidth": 0.7,
    "lines.linewidth": 1.2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,       # Embed TrueType fonts (avoid Type 3)
    "ps.fonttype": 42,
    "svg.fonttype": "none",   # Preserve editable SVG text
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
})

# Okabe-Ito colorblind-safe cycle matching diagrams.md
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#56B4E9", "#CC79A7", "#475569"]
```

## 5. Composing mixed (schematic + data) figures

- Export each quantitative panel as vector PDF/SVG at its **final placed width** so no post-hoc rescaling shrinks fonts or strokes.
- Keep the schematic as an editable `.drawio` (or SVG) at the matching scale, typography, and color palette.
- Assemble multi-panel composites in LaTeX (`subcaption` / `graphicx` / `tikz`) or a vector compositor (Inkscape / Illustrator) so selectable text and vector plot marks survive intact.
- If a venue requires raster output (e.g., TIFF/PNG), export from the vector master at **≥ 300 DPI** for photos/heatmaps and **≥ 600 DPI** for line art and text.
- Inspect the composed figure at target manuscript width and verify every plotted value, error bar, tick label, and panel letter against the source data and caption.
