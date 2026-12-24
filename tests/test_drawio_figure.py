"""Unit tests for scripts/drawio_figure.py (pure stdlib, no draw.io binary required)."""

from __future__ import annotations

import base64
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.parse import quote
import zlib

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import drawio_figure as df  # noqa: E402


VALID_XML = """\
<mxfile host="app.diagrams.net">
  <diagram id="p1" name="Architecture">
    <mxGraphModel dx="800" dy="400" grid="1" gridSize="10">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <mxCell id="a" value="Input&#xa;Sequence" style="rounded=1;whiteSpace=nowrap;html=0;fontSize=12;strokeWidth=1.5;fillColor=#E8F1FA;strokeColor=#0072B2;" vertex="1" parent="1">
          <mxGeometry x="20" y="20" width="140" height="50" as="geometry" />
        </mxCell>
        <mxCell id="b" value="Encoder" style="rounded=1;whiteSpace=nowrap;html=0;fontSize=12;strokeWidth=1.5;fillColor=#F3F4F6;strokeColor=#4B5563;" vertex="1" parent="1">
          <mxGeometry x="220" y="20" width="140" height="50" as="geometry" />
        </mxCell>
        <mxCell id="e1" style="edgeStyle=orthogonalEdgeStyle;rounded=1;strokeWidth=1.5;strokeColor=#1F2937;" edge="1" parent="1" source="a" target="b">
          <mxGeometry relative="1" as="geometry" />
        </mxCell>
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
"""


class DrawioFigureTests(unittest.TestCase):
    def _write(self, content: str, name: str = "fig.drawio") -> Path:
        tmp = Path(tempfile.mkdtemp(prefix="pfs-test-"))
        path = tmp / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_valid_uncompressed_and_print_scale(self):
        path = self._write(VALID_XML)
        reports = df.check(path, width_mm=85.0)
        self.assertEqual(len(reports), 1)
        r = reports[0]
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["warnings"], [])
        self.assertEqual(r["metrics"]["vertices"], 2)
        self.assertEqual(r["metrics"]["edges"], 1)
        # BBox is 340px wide -> natural width = 340 * 25.4 / 96 = 89.96 mm
        # At 85 mm placement, scale ~= 0.945 -> 12px font * 0.75 * 0.945 ~= 8.5 pt
        lo_pt, hi_pt = r["metrics"]["effective_font_pt_range"]
        self.assertGreater(lo_pt, 8.0)
        self.assertLess(hi_pt, 9.0)

    def test_valid_compressed_diagram(self):
        inner = VALID_XML.split("<mxGraphModel", 1)[1].rsplit("</mxGraphModel>", 1)[0]
        model_xml = "<mxGraphModel" + inner + "</mxGraphModel>"
        co = zlib.compressobj(level=9, wbits=-zlib.MAX_WBITS)
        raw = co.compress(quote(model_xml).encode("utf-8")) + co.flush()
        b64 = base64.b64encode(raw).decode("ascii")
        doc = f'<mxfile><diagram id="c1" name="Compressed">{b64}</diagram></mxfile>'
        path = self._write(doc)
        reports = df.check(path)
        self.assertEqual(len(reports), 1)
        self.assertEqual(reports[0]["metrics"]["vertices"], 2)

    def test_parent_cycle_detected(self):
        bad = VALID_XML.replace('id="a"', 'id="a"').replace(
            'parent="1">\n          <mxGeometry x="20"',
            'parent="b">\n          <mxGeometry x="20"',
        ).replace(
            'parent="1">\n          <mxGeometry x="220"',
            'parent="a">\n          <mxGeometry x="220"',
        )
        path = self._write(bad)
        with self.assertRaises(ValueError) as ctx:
            df.check(path)
        self.assertIn("parent cycle", str(ctx.exception))

    def test_small_effective_font_warns(self):
        # 340px wide placed into 40mm -> scale ~= 0.445 -> 12px -> ~4.0 pt (< 6.0 pt)
        path = self._write(VALID_XML)
        reports = df.check(path, width_mm=40.0)
        self.assertTrue(any("smallest effective font" in w for w in reports[0]["warnings"]))

    def test_html_label_and_strict_mode(self):
        html_doc = VALID_XML.replace("html=0", "html=1")
        path = self._write(html_doc)
        self.assertEqual(df.main(["check", str(path)]), 0)
        self.assertEqual(df.main(["check", "--strict", str(path)]), 1)

    def test_dangling_edge_fails(self):
        bad = VALID_XML.replace('target="b"', 'target="missing"')
        path = self._write(bad)
        with self.assertRaises(ValueError) as ctx:
            df.check(path)
        self.assertIn("missing target", str(ctx.exception))

    def test_svg_foreignobject_warning(self):
        svg_path = self._write(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 50"><foreignObject /></svg>',
            name="out.svg",
        )
        notes = df.verify_export(svg_path, "svg")
        self.assertTrue(any("foreignObject" in n for n in notes))

    def test_pdf_mediabox_note(self):
        tmp = Path(tempfile.mkdtemp(prefix="pfs-pdf-"))
        pdf_path = tmp / "out.pdf"
        pdf_path.write_bytes(b"%PDF-1.4\n1 0 obj << /MediaBox [0 0 240.94 141.73] >> endobj\n")
        notes = df.verify_export(pdf_path, "pdf")
        self.assertTrue(any("85.0 x 50.0 mm" in n for n in notes))


if __name__ == "__main__":
    unittest.main()
