# Data and Composite Figures

## 1. Ground every number in the analysis data

- Record the exact statistic, units, cohort/split/strata, aggregation level, and uncertainty definition (e.g., 95% bootstrap CI, ±1 SD across seeds, IQR) from the supplied data or results table.
- Treat metric definitions (e.g., average precision vs. trapezoidal AUPR; macro vs. micro F1) as part of the source of truth and state them in the caption.
- Generate all quantitative marks, error bars, legends, and axes programmatically from the data file. Keep the plotting script, data pointer, and exact parameters beside the figure.

## 2. Quantitative integrity & visual cleanliness rules

- Plot paired observations as paired (slopegraphs, paired deltas, or connected points) when the experimental design is paired.
- Use a zero baseline for length-encoded bars; if a zoomed axis, broken axis, log scale, or normalized metric is intentional, label it explicitly on the axis and in the caption.
- Do not double-encode unrelated variables with the same color across panels. Share encodings across panels only when the category meaning is identical.
- **No callout arrows or floating text boxes over curves/data:** Never annotate quantitative plots with arrows pointing onto curves or boxed callouts overlapping data regions. Separate dense series via dodged tracks, subtle alternating row bands (`#F7F9FC`), and frameless legends placed strictly outside curves/data.
- **Clean terminology:** Strip 100% of internal run IDs, split codes, and directory labels from tick names, legends, titles, and captions. Keep titles concise and put exhaustive CI tables in tables/SI rather than crowding plots or prose.

## 3. Common venue column widths

| Venue / Publisher | Single column | Double column | Min font size |
| --- | --- | --- | --- |
| Nature / Science | 89 mm (85 mm) | 183 mm (178 mm) | 5–7 pt (aim ≥ 7 pt) |
| IEEE Transactions / CVPR | 88.9 mm (3.5 in) | 181.9 mm (7.16 in) | 7–8 pt |
| NeurIPS / ICML / ICLR | — (single-col text ~139.7 mm) | 139.7 mm (5.5 in) | 7–8 pt |
| Bioinformatics / Oxford | 86 mm | 178 mm | 6–7 pt |
| Elsevier / Springer | 85–90 mm | 174–180 mm | 7–8 pt |

## 4. Matching Matplotlib / Seaborn plots to schematics

Save one shared style module for the entire manuscript and import it from **every** plotting script (Figures 1–N and TOC Graphic). Whenever font, palette, or panel-label formatting changes, re-export every figure together so the entire PDF stays visually unified.

Set physical figure size directly in inches (`mm / 25.4`), embed TrueType vector fonts (`pdf.fonttype = 42`, zero Type 3), and avoid missing-glyph Unicode symbols (draw `✓`, `×`, snowflakes as vector paths):

```python
import matplotlib as mpl

MM_TO_IN = 1 / 25.4

mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Palatino Linotype", "Georgia", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8.0,
    "axes.titlesize": 8.2,
    "axes.titleweight": "bold",
    "axes.labelsize": 7.8,
    "xtick.labelsize": 7.1,
    "ytick.labelsize": 7.3,
    "legend.fontsize": 7.1,
    "text.color": "#2B3440",
    "axes.labelcolor": "#2B3440",
    "xtick.color": "#2B3440",
    "ytick.color": "#2B3440",
    "axes.edgecolor": "#8D9BAA",
    "axes.linewidth": 0.65,
    "lines.linewidth": 1.25,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,       # Embed TrueType fonts (avoid Type 3)
    "ps.fonttype": 42,
    "svg.fonttype": "none",   # Preserve editable SVG text
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.04,
})

# Muted mineral / botanical palette matching diagrams.md
MINERAL_PALETTE = ["#466C8F", "#B35C52", "#3E7B6D", "#B5813E", "#9AA6B4"]
```

Use the font and palette chosen in [diagrams.md](diagrams.md) for the whole paper; the serif settings above suit serif figures. For Nunito, register the `.otf` files with `matplotlib.font_manager.fontManager.addfont(path)`, set `font.family` to `Nunito`, and check `pdffonts`, because a missing font silently falls back.

## 5. Composing mixed (schematic + data) figures

- Export each quantitative panel as vector PDF/SVG at its **final placed width** so no post-hoc rescaling shrinks fonts or strokes.
- Keep the schematic as an editable `.drawio` (or SVG) at the matching scale, typography, and color palette.
- Assemble multi-panel composites in LaTeX (`subcaption` / `graphicx` / `tikz`) or a vector compositor (Inkscape / Illustrator) so selectable text and vector plot marks survive intact.
- If a venue requires raster output (e.g., TIFF/PNG), export from the vector master at **≥ 300 DPI** for photos/heatmaps and **≥ 600 DPI** for line art and text.
- Inspect the composed figure at target manuscript width and verify every plotted value, error bar, tick label, and panel letter against the source data and caption.
