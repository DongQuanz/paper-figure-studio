# Paper Figure Studio

[Tiếng Việt (README.vi.md)](README.vi.md)

An agent skill and zero-dependency Python 3.10+ CLI toolkit for designing, authoring, linting, and verifying publication-grade scientific figures (model architectures, mechanisms, workflows, graphical abstracts, and composite schematic + data figures).

Works across **Antigravity**, **Claude Code**, and **Codex** on **Windows**, **macOS**, and **Linux**.

## What it provides

- **Source-grounded figure workflow** (`SKILL.md`): enforces tracing every node, arrow, unit, and plotted number back to the manuscript, code, or results.
- **Diagram design & draw.io XML cheat sheet** (`references/diagrams.md`): content-led layout patterns, print-size canvas sizing, soft, mineral and Okabe-Ito palettes, TikZ recipes, and portable draw.io XML style presets (`html=0;whiteSpace=nowrap` to avoid SVG `<foreignObject>` issues).
- **Data & composite figure standards** (`references/data-figures.md`): venue column widths (Nature/Science, IEEE, NeurIPS/ICML, Oxford/Bioinformatics, Elsevier/Springer) and a matching Matplotlib `rcParams` template (`pdf.fonttype = 42`).
- **Automated linter & cross-platform exporter** (`scripts/drawio_figure.py`, pure Python stdlib):
  - Validates compressed and uncompressed `.drawio` XML, root/layer hierarchy, unique IDs, parent cycles, geometry, and edge terminals.
  - Computes **effective font sizes (pt)** and **effective stroke widths (pt)** at your target manuscript column width (`--width-mm 85` or `--width-mm 175`).
  - Flags tight-box text overflow, `html=1` / `<foreignObject>` portability hazards, and unrouted self-loops (`--strict` for CI).
  - Exports cropped **PDF**, **SVG**, and high-DPI **PNG** (plus optional `--grayscale` review preview) using local draw.io Desktop CLI, with automatic `xvfb-run` wrapping on headless Linux.
  - Supports multi-page `.drawio` files via `--page-index`.

- **Page-flow check** (`scripts/page_flow.py`, needs Poppler): compares two builds of a paper and lists the pages whose text moved after a figure was replaced.

## Install as an agent skill

Clone directly into your agent's global skills folder (or a project's `.agents/skills/` folder):

```bash
# Antigravity
git clone https://github.com/DongQuanz/paper-figure-studio.git ~/.gemini/config/skills/paper-figure-studio

# Claude Code
git clone https://github.com/DongQuanz/paper-figure-studio.git ~/.claude/skills/paper-figure-studio

# Codex
git clone https://github.com/DongQuanz/paper-figure-studio.git ~/.codex/skills/paper-figure-studio

# Project-local (.agents/skills)
git clone https://github.com/DongQuanz/paper-figure-studio.git .agents/skills/paper-figure-studio
```

On Windows PowerShell, replace `~` with `$env:USERPROFILE`.

## CLI quick start

```bash
# Structural check + print-scale audit for a 175 mm two-column figure
python scripts/drawio_figure.py check examples/minimal_architecture.drawio --width-mm 175 --strict

# Export PDF, SVG, PNG (+ grayscale preview if Pillow is installed)
python scripts/drawio_figure.py export examples/minimal_architecture.drawio \
  --width-mm 175 \
  --formats pdf svg png \
  --grayscale \
  --output-dir out \
  --force

# After replacing a figure: which pages reflowed?
python scripts/page_flow.py before.pdf after.pdf

# Run unit tests (no draw.io installation required)
python -m unittest discover -s tests -v
```

### Requirements
- **Checking/linting:** Python 3.10+ (standard library only).
- **Exporting:** [draw.io Desktop](https://www.drawio.com/) CLI on `PATH`, in standard OS install locations, or specified via `--drawio` / `DRAWIO_EXECUTABLE`. On headless Linux, install `xvfb` (`xvfb-run` is detected automatically).
- **Optional `--grayscale` preview:** `pip install pillow`.

## Repository layout

```text
paper-figure-studio/
├── SKILL.md                          # Core skill instructions
├── agents/openai.yaml                # Codex skill metadata
├── references/
│   ├── diagrams.md                   # Layouts, palettes, draw.io XML and TikZ recipes
│   ├── data-figures.md               # Venue widths, Matplotlib rcParams, composite panels
│   ├── review.md                     # CLI reference & pre-delivery audit checklist
│   └── upstream.md                   # Upstream inspirations & extensions
├── scripts/
│   ├── drawio_figure.py              # Zero-dependency validator & exporter CLI
│   └── page_flow.py                  # Page-by-page reflow check for a compiled paper
├── examples/
│   └── minimal_architecture.drawio   # Reference two-branch schematic
└── tests/
    ├── test_drawio_figure.py         # draw.io CLI tests
    └── test_page_flow.py             # Reflow check tests
```

## Credits & License

Informed by [FigGenie](https://github.com/Sleepy-Avacado/FigGenie-paper-diagram-skill) and [Codex Paper Figure Skill](https://github.com/pengqianhan/codex-paper-figure-skill) (see [references/upstream.md](references/upstream.md)). Released under the [MIT License](LICENSE).
