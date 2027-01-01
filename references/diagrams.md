# Designing a Scientific Diagram

## 1. Choose the layout from the scientific relationship

| Main relationship | Starting layout |
| --- | --- |
| Stages or branching pipeline | Shared reading direction (left-to-right or top-to-bottom), same-role nodes aligned, explicit fork/merge points |
| Parallel, train vs. inference, or interacting subsystems | Parallel lanes or light neutral region boxes with a dedicated connector corridor |
| Inside a component | High-level overview + one linked inset, or anatomy panel with compact callouts |
| Mechanism, state change, or ablation | Aligned small multiples with identical geometry and only the changed element highlighted |
| Worked example | One real (or explicitly marked illustrative) input carried through each step, values verified against source |
| Graphical abstract | 3–6 source-grounded objects linked by their principal relationship; supporting detail goes in the caption |

Use 2–3 reference figures from the target venue or the author's prior papers before sketching a main figure. Study hierarchy, whitespace, typography, and routing—never copy unverified structure.

### Anti-"AI slop" craft rules for architecture & protocol diagrams
- **Concrete instance over abstract placeholders:** Anchor the left/input block with one real source-grounded example (e.g., an actual accession ID, sequence/text snippet with soft inline highlight bands carried cleanly from Input → Output) instead of abstract placeholder boxes (`Pos i`, `Neg j`, `Box A`) or generic decorative clip-art icons.
- **Computational micro-glyphs over empty boxes:** Represent real operations visually (individual token tiles, layered encoder cards with sub-blocks like `Self-attention` / `Feed-forward`, framed matrix slices, bracketed pooled vectors `[⋮]`, tapered projection/head trapezoids, plus a compact bottom symbol legend strip) rather than empty rectangles labeled only with a model name.
- **Show structure, don't label it:** Draw a shared module **once** and let each input cross it in its own parallel lane. One box says "same weights"; separate lanes say "processed independently". Two boxes joined by a dashed line, the word *shared*, or wires to a weight block all make the reader decode a symbol first.
- **Clean strokes & pure vector symbols:** Prefer crisp orthogonal connectors (`0.6–0.75 pt`) that never cross text; **never apply diagonal hatching (`hatch`) over text**; draw special symbols (`✓`, `×`, frozen snowflake `❄`) as pure vector line/polygon paths instead of Unicode glyphs that may trigger font fallback boxes.

## 2. Plan at manuscript print size

- **Target widths (when venue is unspecified):** `85–90 mm` single-column, `170–180 mm` two-column.
- **Typography & strokes at placed size:** Default to a soft rounded sans-serif (`Nunito`: regular for labels, bold for names, italic for symbols; it covers Vietnamese). Use a soft serif (`Palatino Linotype` / `Charter` with `STIX` math) when the author or venue wants figures to match serif body text. Embed the fonts, zero Type 3. Aim for **7–9 pt** body labels (never below **6 pt**), **8–10 pt** panel titles, unified bold panel tags `(a)`, `(b)`, `(c)`, soft charcoal ink (`#2B3440`), and **0.6–0.75 pt** primary strokes (never below **0.4 pt**).
- **Canvas sizing tip:** At 96 px/inch, `1 mm ≈ 3.78 px`. Designing a two-column figure around `640–680 px` wide (or single-column around `320–340 px` wide) makes `12 px` text render at `~9 pt` with almost `1:1` scaling (`scale ≈ 1.0`).
- **Grid & whitespace:** Snap coordinates to a `10 px` grid. Let alignment carry reading order instead of redundant numbering. Route connectors in dedicated whitespace corridors; keep feedback, residual, or training-only paths visually distinct (e.g., dashed stroke + explicit legend).

## 3. Colorblind-safe academic palettes (print-friendly)

Prefer **clear but softened colors** on near-white tinted panels over harsh slide colors or washed-out pastels. Use light neutral containers (`#FAFBFD`) for grouping and at most **2–3 accented roles** per figure; always pair color with text, shape, or line style.

### Default: Soft Clear Palette
A midpoint between saturated slide colors and the quieter mineral palette below, which can look washed out on sans-serif figures.

| Semantic role | Panel tint | Accent / stroke / text |
| --- | --- | --- |
| Ink / muted text / hairline | - | `#2C3249` / `#6A738A` / `#DADEE9` |
| Indigo (backbone, baseline) | `#F4F6FD` | `#4F66B0` |
| Brick red (the paper's main evidence, final result) | `#FEF7F4` | `#C04E3A` |
| Teal (second evidence source, structure) | - | `#2A857A` |
| Amber (learned weights) | - | `#DDA03C` |
| Violet / sky blue (image / text modality) | - | `#A184CF` / `#60A3D6` |

Use 12-25% tints of the accent for fills inside a panel. Mark the key result with a tint and an outline, not a solid block.

### Alternative: Muted Mineral / Botanical Palette (quieter, serif figures)
| Semantic role | Soft Fill | Accent / Stroke | Ink / Text |
| --- | --- | --- | --- |
| Primary ink / strokes | `#FAFBFD` (card) | `#8D9BAA` (dashed/hairline) | `#2B3440` / `#5A6878` |
| Slate-Blue (primary / full context) | `#EAF0F6` | `#466C8F` | `#2B3440` |
| Sage-Teal (positive / target span) | `#E6F2EE` | `#3E7B6D` | `#2B3440` |
| Warm Ochre (auxiliary / head) | `#F7EFE2` | `#B5813E` | `#2B3440` |
| Dusty Rose (negative / contrast) | `#F8EAE8` | `#B35C52` | `#2B3440` |

### Alternative: High-Contrast Okabe-Ito Palette (when venue uses bright sans-serif)
| Semantic role | Fill | Border / Accent | Text |
| --- | --- | --- | --- |
| Neutral module / backbone | `#F8FAFC` | `#475569` | `#0F172A` |
| Group / stage container | `#F1F5F9` | `#94A3B8` (dashed) | `#334155` |
| Primary proposed component (Blue) | `#E8F1FA` | `#0072B2` | `#0C3B5E` |
| Secondary / auxiliary path (Teal) | `#E6F4F1` | `#009E73` | `#064E3B` |
| Highlight / loss / key signal (Vermilion) | `#FCECE8` | `#D55E00` | `#7C2D12` |
| Caution / ablation / frozen (Amber) | `#FEF6E4` | `#E69F00` | `#78350F` |
| Connector / arrow (default) | — | `#1E293B` | `#1E293B` |

## 4. Native draw.io XML cheat sheet

Save `.drawio` files as **uncompressed** `<mxfile><diagram><mxGraphModel><root>...</root></mxGraphModel></diagram></mxfile>` so diffs, reviews, and scripts stay readable.

- **Portable text (no `<foreignObject>` in SVG):** Prefer `html=0;whiteSpace=nowrap;` with explicit XML newlines (`&#xa;`) for multi-line labels. Only use `html=1` when rich inline formatting (subscripts/superscripts) is essential and verified in the exported PDF/SVG.
- **Consistent font:** Specify `fontFamily=Helvetica;` (or `Arial;`) and explicit `fontSize=...;strokeWidth=...;` on styled cells so `drawio_figure.py check --width-mm` computes exact effective print sizes.
- **Clean module box:**
  ```text
  rounded=1;arcSize=12;whiteSpace=nowrap;html=0;fontFamily=Helvetica;fontSize=11;fontColor=#0C3B5E;fillColor=#E8F1FA;strokeColor=#0072B2;strokeWidth=1.5;
  ```
- **Light region / stage container (draw BEFORE its child nodes so it renders behind):**
  ```text
  rounded=1;arcSize=8;whiteSpace=nowrap;html=0;dashed=1;dashPattern=6 4;verticalAlign=top;align=left;spacingLeft=8;spacingTop=4;fontFamily=Helvetica;fontSize=10;fontStyle=1;fontColor=#334155;fillColor=#F1F5F9;strokeColor=#94A3B8;strokeWidth=1;
  ```
- **Orthogonal data-flow edge with explicit ports:**
  ```text
  edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=0;strokeWidth=1.5;strokeColor=#1E293B;endArrow=block;endFill=1;exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;
  ```
- **Training-only / supervision edge (dashed):** add `dashed=1;dashPattern=5 4;strokeColor=#D55E00;` and label it in a compact legend.
- **Stop-gradient / inhibitory edge:** use `endArrow=oval;endFill=0;` or explicit `sg` badge / T-bar (`endArrow=dash;`) and explain in the caption.
- **Waypoints:** Whenever an edge crosses a box or overlaps another arrow, add `<Array as="points"><mxPoint x="..." y="..."/></Array>` inside `<mxGeometry relative="1" as="geometry">`.

## 5. TikZ masters

- Build each figure as a standalone PDF and include it with `\includegraphics`. The figure font then needs no change to the manuscript preamble and renders the same under any engine. If a packaging script only collects `\input` files, extend it to ship the PDFs.
- In Tectonic/XeLaTeX load the font by file name; the italic file is `Nunito-Italic`:
  ```latex
  \setmainfont{Nunito}[Extension=.otf,UprightFont=*-Regular,BoldFont=*-Bold,ItalicFont=*-Italic,BoldItalicFont=*-BoldItalic]
  ```
- Accents and descenders shift centered labels. Give every label the same cap-height box:
  ```latex
  t/.style={inner sep=0pt,outer sep=0pt,
    execute at begin node={\setbox0\hbox\bgroup},
    execute at end node={\egroup\ht0=\fontcharht\font`H\dp0=0pt\box0}}
  ```
- Keep colors in one `style.tex` read by every figure, and language labels behind one switch in the same master.
- Set the bounding box explicitly and make the page exactly that size. When replacing a figure, measure the old one with `\setbox0\hbox{...}\typeout{\the\ht0}` and trim the canvas to match.

## 6. Optional concept pass

When a graphical abstract or unfamiliar visual metaphor is genuinely open-ended, sketch 2 rough compositions locally or run an ImageGen concept pass. Treat generated text, arrows, and shapes strictly as layout inspiration; rebuild the final `.drawio` independently from the verified brief.
