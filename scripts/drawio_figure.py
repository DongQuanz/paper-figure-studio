"""Check native draw.io figure structure, audit print scale, and export publication assets."""

from __future__ import annotations

import argparse
import base64
import binascii
import html
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import zlib


FORMATS = ("pdf", "svg", "png")
SVG_TAG = "{http://www.w3.org/2000/svg}svg"
PX_PER_INCH = 96.0
MM_PER_INCH = 25.4
PT_PER_PX = 72.0 / PX_PER_INCH  # 0.75 pt per CSS px
DEFAULT_FONT_SIZE_PX = 12.0
DEFAULT_STROKE_WIDTH_PX = 1.0
HTML_TAG_RE = re.compile(r"<[^>]+>")
PDF_MEDIABOX_RE = re.compile(
    rb"/MediaBox\s*\[\s*([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\s*\]"
)


def _configure_stdio() -> None:
    """Avoid UnicodeEncodeError on Windows legacy codepages."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(errors="replace")
            except Exception:
                pass


def parse_style(style_str: str | None) -> dict[str, str]:
    """Parse a draw.io semicolon-delimited style string into a dict."""
    if not style_str:
        return {}
    result: dict[str, str] = {}
    for token in style_str.split(";"):
        token = token.strip()
        if not token:
            continue
        if "=" in token:
            key, val = token.split("=", 1)
            result[key.strip()] = val.strip()
        else:
            result[token] = "1"
    return result


def clean_label_lines(raw_value: str | None) -> list[str]:
    """Extract readable plain-text lines from a draw.io cell value."""
    if not raw_value:
        return []
    text = re.sub(r"(?i)<br\s*/?>", "\n", raw_value)
    text = re.sub(r"(?i)</(div|p|li)>", "\n", text)
    text = HTML_TAG_RE.sub("", text)
    text = html.unescape(text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return lines


def page_models(document: ET.Element):
    if document.tag == "mxGraphModel":
        yield "Figure", document
        return

    if document.tag != "mxfile":
        raise ValueError("Expected native draw.io XML (mxfile or mxGraphModel).")
    diagrams = document.findall("diagram")
    if not diagrams:
        raise ValueError("The draw.io file has no diagram pages.")

    for index, page in enumerate(diagrams, start=1):
        label = f"Page {index} ({page.get('name', 'untitled')})"
        model = page.find("mxGraphModel")
        if model is None:
            try:
                payload = "".join((page.text or "").split())
                compressed = base64.b64decode(payload, validate=True)
                xml = unquote(zlib.decompress(compressed, -zlib.MAX_WBITS).decode("utf-8"))
                model = ET.fromstring(xml)
            except (binascii.Error, zlib.error, UnicodeError, ET.ParseError) as error:
                raise ValueError(f"{label}: could not read the embedded diagram.") from error
        if model.tag != "mxGraphModel":
            raise ValueError(f"{label}: missing mxGraphModel.")
        yield label, model


def _float_attr(elem: ET.Element | None, name: str, default: float = 0.0) -> float:
    if elem is None:
        return default
    raw = elem.get(name)
    if raw is None:
        return default
    try:
        val = float(raw)
        return val if math.isfinite(val) else default
    except ValueError:
        return default


def analyze_page(
    model: ET.Element,
    width_mm: float | None = None,
    min_font_pt: float = 6.0,
    min_stroke_pt: float = 0.4,
) -> dict:
    """Validate a single mxGraphModel page and collect structural/print-size diagnostics."""
    errors: list[str] = []
    warnings: list[str] = []

    root = model.find("root")
    if root is None:
        return {
            "errors": ["missing graph root."],
            "warnings": [],
            "metrics": {},
        }

    cells: dict[str, ET.Element] = {}
    wrappers: dict[str, ET.Element] = {}
    for element in root:
        cell = element if element.tag == "mxCell" else element.find("mxCell")
        if cell is None:
            continue
        cell_id = element.get("id") or cell.get("id")
        if not cell_id:
            errors.append("cell without an ID.")
        elif cell_id in cells:
            errors.append(f"duplicate cell ID {cell_id!r}.")
        else:
            cells[cell_id] = cell
            wrappers[cell_id] = element

    if "0" not in cells or cells["0"].get("parent") is not None:
        errors.append("expected root cell '0' without a parent.")
    if not any(cell.get("parent") == "0" for cell in cells.values()):
        errors.append("expected at least one graph layer below cell '0'.")
    if not any(cell.get("vertex") == "1" or cell.get("edge") == "1" for cell in cells.values()):
        errors.append("page has no vertices or edges.")

    # Detect missing parents and arbitrary-length parent cycles
    for cell_id, cell in cells.items():
        if cell_id == "0":
            continue
        parent_id = cell.get("parent")
        if parent_id not in cells:
            errors.append(f"cell {cell_id!r} refers to a missing parent.")
            continue
        seen = {cell_id}
        cur = parent_id
        while cur and cur != "0" and cur in cells:
            if cur in seen:
                errors.append(f"cell {cell_id!r} is in a parent cycle.")
                break
            seen.add(cur)
            cur = cells[cur].get("parent")

    # Compute absolute vertex origins for bounding-box estimation
    abs_pos_cache: dict[str, tuple[float, float]] = {}

    def get_abs_origin(cid: str, depth: int = 0) -> tuple[float, float]:
        if cid in abs_pos_cache:
            return abs_pos_cache[cid]
        if depth > 64 or cid not in cells or cid == "0":
            return (0.0, 0.0)
        c = cells[cid]
        geom = c.find("mxGeometry")
        x = _float_attr(geom, "x", 0.0) if geom is not None and geom.get("relative") != "1" else 0.0
        y = _float_attr(geom, "y", 0.0) if geom is not None and geom.get("relative") != "1" else 0.0
        pid = c.get("parent")
        if pid and pid in cells and pid != "0":
            px, py = get_abs_origin(pid, depth + 1)
            x += px
            y += py
        abs_pos_cache[cid] = (x, y)
        return (x, y)

    vertex_count = 0
    edge_count = 0
    min_x = math.inf
    min_y = math.inf
    max_x = -math.inf
    max_y = -math.inf
    font_sizes_px: list[float] = []
    stroke_widths_px: list[float] = []
    html_label_cells: list[str] = []

    for cell_id, cell in cells.items():
        is_edge = cell.get("edge") == "1"
        is_vertex = cell.get("vertex") == "1"
        if not is_edge and not is_vertex:
            continue

        geometry = cell.find("mxGeometry")
        if geometry is None:
            errors.append(f"cell {cell_id!r} has no geometry.")
            continue

        valid_geom = True
        for coordinate in ("x", "y", "width", "height"):
            raw = geometry.get(coordinate)
            if raw is None:
                continue
            try:
                number = float(raw)
            except ValueError:
                errors.append(f"cell {cell_id!r} has nonnumeric {coordinate}.")
                valid_geom = False
                continue
            if not math.isfinite(number) or (coordinate in ("width", "height") and number < 0):
                errors.append(f"cell {cell_id!r} has invalid {coordinate}.")
                valid_geom = False

        style = parse_style(cell.get("style"))
        raw_value = cell.get("value") or wrappers[cell_id].get("label") or ""
        lines = clean_label_lines(raw_value)

        if lines:
            try:
                fs = float(style.get("fontSize", DEFAULT_FONT_SIZE_PX))
                if math.isfinite(fs) and fs > 0:
                    font_sizes_px.append(fs)
            except ValueError:
                warnings.append(f"cell {cell_id!r} has nonnumeric fontSize in style.")

            if style.get("html") == "1":
                html_label_cells.append(cell_id)

        stroke_color = style.get("strokeColor", "").lower()
        if stroke_color != "none":
            try:
                sw = float(style.get("strokeWidth", DEFAULT_STROKE_WIDTH_PX))
                if math.isfinite(sw) and sw > 0:
                    stroke_widths_px.append(sw)
            except ValueError:
                warnings.append(f"cell {cell_id!r} has nonnumeric strokeWidth in style.")

        if is_vertex:
            vertex_count += 1
            if valid_geom and geometry.get("relative") != "1":
                ax, ay = get_abs_origin(cell_id)
                w = _float_attr(geometry, "width", 0.0)
                h = _float_attr(geometry, "height", 0.0)
                if w > 0 or h > 0:
                    min_x = min(min_x, ax)
                    min_y = min(min_y, ay)
                    max_x = max(max_x, ax + w)
                    max_y = max(max_y, ay + h)
                elif lines:
                    warnings.append(f"vertex {cell_id!r} has label text but zero width/height.")

                # Conservative text overflow heuristic for single-line / tight boxes
                if lines and w > 0 and h > 0:
                    try:
                        fs = float(style.get("fontSize", DEFAULT_FONT_SIZE_PX))
                    except ValueError:
                        fs = DEFAULT_FONT_SIZE_PX
                    longest_chars = max(len(line) for line in lines)
                    est_line_w = longest_chars * fs * 0.56
                    wraps = style.get("whiteSpace") == "wrap"
                    if not wraps and est_line_w > w * 1.35 and w >= 20:
                        warnings.append(
                            f"vertex {cell_id!r} label may overflow box width "
                            f"(~{est_line_w:.0f}px est. vs {w:.0f}px box; fontSize={fs:g})."
                        )
                    elif wraps:
                        est_lines = sum(max(1, math.ceil((len(line) * fs * 0.56) / max(w - 8, 12))) for line in lines)
                        est_h = est_lines * fs * 1.25
                        if est_h > h * 1.35 and h >= 14:
                            warnings.append(
                                f"vertex {cell_id!r} wrapped label may overflow box height "
                                f"(~{est_h:.0f}px est. vs {h:.0f}px box; fontSize={fs:g})."
                            )

        if is_edge:
            edge_count += 1
            src = cell.get("source")
            tgt = cell.get("target")
            for terminal in ("source", "target"):
                target_id = cell.get(terminal)
                if target_id:
                    if target_id not in cells:
                        errors.append(f"edge {cell_id!r} refers to missing {terminal} {target_id!r}.")
                elif geometry.find(f"mxPoint[@as='{terminal}Point']") is None:
                    errors.append(f"edge {cell_id!r} has no {terminal} cell or anchor point.")

            if src and tgt and src == tgt:
                pts = geometry.find("Array[@as='points']")
                if pts is None or not list(pts):
                    warnings.append(f"edge {cell_id!r} is a self-loop on {src!r} without explicit waypoints.")

            # Include explicit edge anchor points / waypoints in bounding box
            for pt in geometry.findall(".//mxPoint"):
                px = _float_attr(pt, "x", math.nan)
                py = _float_attr(pt, "y", math.nan)
                if math.isfinite(px) and math.isfinite(py):
                    min_x = min(min_x, px)
                    min_y = min(min_y, py)
                    max_x = max(max_x, px)
                    max_y = max(max_y, py)

    if html_label_cells:
        sample = ", ".join(repr(cid) for cid in html_label_cells[:5])
        extra = f" (+{len(html_label_cells) - 5} more)" if len(html_label_cells) > 5 else ""
        warnings.append(
            f"{len(html_label_cells)} cell(s) use html=1 ({sample}{extra}); "
            "SVG exports may emit <foreignObject> which some vector editors/journals reject."
        )

    bbox_w = (max_x - min_x) if math.isfinite(min_x) and max_x >= min_x else 0.0
    bbox_h = (max_y - min_y) if math.isfinite(min_y) and max_y >= min_y else 0.0

    metrics: dict[str, object] = {
        "vertices": vertex_count,
        "edges": edge_count,
        "bbox_px": [round(bbox_w, 1), round(bbox_h, 1)],
        "font_size_px_range": [min(font_sizes_px), max(font_sizes_px)] if font_sizes_px else None,
        "stroke_width_px_range": [min(stroke_widths_px), max(stroke_widths_px)] if stroke_widths_px else None,
    }

    if width_mm is not None:
        if width_mm <= 0:
            errors.append("--width-mm must be a positive number.")
        elif bbox_w > 0:
            natural_w_mm = bbox_w * MM_PER_INCH / PX_PER_INCH
            scale = width_mm / natural_w_mm
            placed_h_mm = bbox_h * MM_PER_INCH / PX_PER_INCH * scale
            metrics["target_width_mm"] = round(width_mm, 2)
            metrics["placed_height_mm"] = round(placed_h_mm, 2)
            metrics["scale_factor"] = round(scale, 3)

            if font_sizes_px:
                eff_min_pt = min(font_sizes_px) * PT_PER_PX * scale
                eff_max_pt = max(font_sizes_px) * PT_PER_PX * scale
                metrics["effective_font_pt_range"] = [round(eff_min_pt, 2), round(eff_max_pt, 2)]
                if eff_min_pt < min_font_pt:
                    warnings.append(
                        f"smallest effective font is {eff_min_pt:.2f} pt at {width_mm:g} mm width "
                        f"(below {min_font_pt:g} pt minimum)."
                    )
            if stroke_widths_px:
                eff_min_sw = min(stroke_widths_px) * PT_PER_PX * scale
                eff_max_sw = max(stroke_widths_px) * PT_PER_PX * scale
                metrics["effective_stroke_pt_range"] = [round(eff_min_sw, 2), round(eff_max_sw, 2)]
                if eff_min_sw < min_stroke_pt:
                    warnings.append(
                        f"thinnest effective stroke is {eff_min_sw:.2f} pt at {width_mm:g} mm width "
                        f"(below {min_stroke_pt:g} pt minimum)."
                    )

    return {"errors": errors, "warnings": warnings, "metrics": metrics}


def check(
    source: Path,
    width_mm: float | None = None,
    min_font_pt: float = 6.0,
    min_stroke_pt: float = 0.4,
) -> list[dict]:
    pages = list(page_models(ET.parse(source).getroot()))
    reports = []
    all_errors = []
    for label, model in pages:
        report = analyze_page(
            model,
            width_mm=width_mm,
            min_font_pt=min_font_pt,
            min_stroke_pt=min_stroke_pt,
        )
        report["page"] = label
        reports.append(report)
        for err in report["errors"]:
            all_errors.append(f"{label}: {err}")
    if all_errors:
        raise ValueError("\n".join(all_errors))
    return reports


def locate_drawio(override: str | None) -> str:
    selected = override or os.environ.get("DRAWIO_EXECUTABLE")
    if selected:
        explicit = shutil.which(selected) or (selected if Path(selected).is_file() else None)
        if explicit:
            return str(Path(explicit).resolve())
        raise ValueError(f"draw.io executable not found: {selected}")

    for name in ("drawio", "draw.io", "draw.io.exe"):
        match = shutil.which(name)
        if match:
            return match

    codex_dir = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    locations: list[Path] = []
    if os.name == "nt":
        locations.append(codex_dir / "tools/drawio/draw.io.exe")
        for variable, relative in (
            ("ProgramFiles", "draw.io/draw.io.exe"),
            ("ProgramFiles(x86)", "draw.io/draw.io.exe"),
            ("LOCALAPPDATA", "Programs/draw.io/draw.io.exe"),
        ):
            parent = os.environ.get(variable)
            if parent:
                locations.append(Path(parent) / relative)
    elif sys.platform == "darwin":
        locations.extend(
            [
                Path("/Applications/draw.io.app/Contents/MacOS/draw.io"),
                Path.home() / "Applications/draw.io.app/Contents/MacOS/draw.io",
            ]
        )
    else:
        locations.extend(
            [
                Path("/usr/bin/drawio"),
                Path("/opt/drawio/drawio"),
                Path("/snap/bin/drawio"),
                Path("/usr/local/bin/drawio"),
                Path.home() / ".local/bin/drawio",
            ]
        )

    for location in locations:
        if location.is_file():
            return str(location)
    raise ValueError("draw.io Desktop CLI not found. Set --drawio or DRAWIO_EXECUTABLE.")


def verify_export(path: Path, kind: str) -> list[str]:
    """Verify exported file integrity and return any post-export audit notes/warnings."""
    notes: list[str] = []
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"draw.io did not produce {path.name}.")
    if kind == "svg":
        raw_text = path.read_text(encoding="utf-8", errors="replace")
        svg = ET.fromstring(raw_text)
        if svg.tag != SVG_TAG or not svg.get("viewBox") or not len(svg):
            raise ValueError(f"{path.name} is missing a rendered SVG canvas.")
        notes.append(f"SVG viewBox={svg.get('viewBox')}")
        if "foreignObject" in raw_text:
            notes.append(
                f"WARNING: {path.name} contains <foreignObject> (use html=0;whiteSpace=nowrap for portable vector text)."
            )
    elif kind == "pdf":
        data = path.read_bytes()
        if not data.startswith(b"%PDF-"):
            raise ValueError(f"{path.name} has the wrong file signature.")
        match = PDF_MEDIABOX_RE.search(data)
        if match:
            x0, y0, x1, y1 = (float(v) for v in match.groups())
            w_mm = abs(x1 - x0) * MM_PER_INCH / 72.0
            h_mm = abs(y1 - y0) * MM_PER_INCH / 72.0
            notes.append(f"PDF MediaBox={w_mm:.1f} x {h_mm:.1f} mm")
    else:
        with path.open("rb") as stream:
            signature = stream.read(8)
        if not signature.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"{path.name} has the wrong file signature.")
    return notes


def _build_drawio_command(executable: str, args_list: list[str]) -> list[str]:
    """Wrap draw.io CLI with xvfb-run on headless Linux when DISPLAY is unset."""
    cmd = [executable, *args_list]
    if sys.platform.startswith("linux") and not os.environ.get("DISPLAY"):
        xvfb = shutil.which("xvfb-run")
        if xvfb:
            cmd = [xvfb, "-a", *cmd, "--no-sandbox"]
        else:
            cmd.append("--no-sandbox")
    return cmd


def _place_output(staged: Path, output: Path, force: bool) -> None:
    if force:
        staged.replace(output)
        return
    try:
        os.link(staged, output)
    except OSError:
        if output.exists():
            raise ValueError(f"Export already exists: {output}. Use --force to regenerate it.")
        shutil.copy2(staged, output)


def _write_grayscale_copy(png_path: Path) -> Path | None:
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        return None
    gray_path = png_path.with_name(f"{png_path.stem}_gray{png_path.suffix}")
    with Image.open(png_path) as img:
        img.convert("L").save(gray_path)
    return gray_path


def export(source: Path, args: argparse.Namespace, page_count: int) -> None:
    if args.page_index is not None:
        if args.page_index < 0 or args.page_index >= page_count:
            raise ValueError(f"--page-index {args.page_index} out of range (file has {page_count} page(s)).")
    elif page_count != 1:
        raise ValueError(
            f"Export expects a single figure page (found {page_count}); pass --page-index N (0-based) to select one."
        )

    executable = locate_drawio(args.drawio)
    output_dir = (args.output_dir or source.parent).resolve()
    formats = dict.fromkeys(args.formats or FORMATS)
    suffix = f"_p{args.page_index + 1}" if args.page_index is not None and page_count > 1 else ""
    outputs = {kind: output_dir / f"{source.stem}{suffix}.{kind}" for kind in formats}

    for output in outputs.values():
        if output.exists() and not args.force:
            raise ValueError(f"Export already exists: {output}. Use --force to regenerate it.")

    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".drawio-export-", dir=output_dir) as workspace:
        scratch = Path(workspace)
        audit_notes: dict[str, list[str]] = {}
        for kind, output in outputs.items():
            staged = scratch / output.name
            cli_args = ["-x", "-f", kind, "-b", str(args.border), "-o", str(staged)]
            if args.page_index is not None:
                cli_args.extend(["-p", str(args.page_index)])
            if kind == "pdf":
                cli_args.append("--crop")
            elif kind == "png":
                cli_args.extend(["--scale", str(args.scale)])
                if args.transparent:
                    cli_args.append("--transparent")
            cli_args.append(str(source))

            command = _build_drawio_command(executable, cli_args)
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=90,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            if result.returncode:
                details = result.stderr.strip() or result.stdout.strip() or str(result.returncode)
                raise ValueError(f"draw.io {kind} export failed: {details}")
            audit_notes[kind] = verify_export(staged, kind)

        for kind, output in outputs.items():
            staged = scratch / output.name
            _place_output(staged, output, args.force)
            notes = "; ".join(audit_notes.get(kind, []))
            print(f"{output}" + (f"  [{notes}]" if notes else ""))

        if args.grayscale and "png" in outputs:
            gray = _write_grayscale_copy(outputs["png"])
            if gray:
                print(f"{gray}  [grayscale review preview]")
            else:
                print("NOTE: Install Pillow (`pip install pillow`) to generate --grayscale PNG previews.", file=sys.stderr)


def _print_reports(reports: list[dict], source: Path, as_json: bool) -> int:
    warning_count = sum(len(r["warnings"]) for r in reports)
    if as_json:
        print(json.dumps({"source": str(source), "pages": reports}, indent=2))
        return warning_count

    print(f"Checked {len(reports)} native page(s): {source}")
    for report in reports:
        m = report["metrics"]
        bbox = m.get("bbox_px", [0, 0])
        summary = (
            f"  {report['page']}: {m.get('vertices', 0)} vertices, {m.get('edges', 0)} edges, "
            f"bbox={bbox[0]}x{bbox[1]} px"
        )
        if "target_width_mm" in m:
            summary += (
                f", placed={m['target_width_mm']}x{m['placed_height_mm']} mm "
                f"(scale={m['scale_factor']}x)"
            )
            if "effective_font_pt_range" in m:
                lo, hi = m["effective_font_pt_range"]
                summary += f", eff_font={lo}-{hi} pt"
            if "effective_stroke_pt_range" in m:
                lo, hi = m["effective_stroke_pt_range"]
                summary += f", eff_stroke={lo}-{hi} pt"
        print(summary)
        for warning in report["warnings"]:
            print(f"    WARNING: {warning}")
    return warning_count


def main(argv: list[str] | None = None) -> int:
    _configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    check_cmd = commands.add_parser("check", help="Validate XML structure and audit print scale")
    export_cmd = commands.add_parser("export", help="Validate and export a draw.io page to PDF/SVG/PNG")

    for sub in (check_cmd, export_cmd):
        sub.add_argument("source", type=Path, help="Path to native .drawio file")
        sub.add_argument("--width-mm", type=float, help="Target placed manuscript width in mm (e.g., 85 or 175)")
        sub.add_argument("--min-font-pt", type=float, default=6.0, help="Minimum effective font size in pt (default: 6.0)")
        sub.add_argument("--min-stroke-pt", type=float, default=0.4, help="Minimum effective stroke width in pt (default: 0.4)")
        sub.add_argument("--strict", action="store_true", help="Fail if any quality warnings are found")

    check_cmd.add_argument("--json", action="store_true", help="Emit machine-readable JSON report")

    export_cmd.add_argument("--formats", nargs="+", choices=FORMATS, help="Output formats (default: pdf svg png)")
    export_cmd.add_argument("--output-dir", type=Path, help="Directory for exported files")
    export_cmd.add_argument("--page-index", type=int, help="0-based page index for multi-page .drawio files")
    export_cmd.add_argument("--border", type=int, default=8, help="Export border margin in px (default: 8)")
    export_cmd.add_argument("--scale", type=float, default=3.0, help="PNG render scale factor (default: 3.0)")
    export_cmd.add_argument("--transparent", action="store_true", help="Transparent background for PNG export")
    export_cmd.add_argument("--grayscale", action="store_true", help="Also write a grayscale PNG copy (requires Pillow)")
    export_cmd.add_argument("--drawio", help="Explicit path to draw.io Desktop executable")
    export_cmd.add_argument("--force", action="store_true", help="Replace existing exports")

    args = parser.parse_args(argv)
    source = args.source.resolve()

    try:
        reports = check(
            source,
            width_mm=args.width_mm,
            min_font_pt=args.min_font_pt,
            min_stroke_pt=args.min_stroke_pt,
        )
        warning_count = _print_reports(reports, source, getattr(args, "json", False))
        if args.strict and warning_count > 0:
            raise ValueError(f"Strict mode failed with {warning_count} warning(s).")
        if args.command == "export":
            export(source, args, len(reports))
    except (ValueError, OSError, ET.ParseError, subprocess.TimeoutExpired) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
