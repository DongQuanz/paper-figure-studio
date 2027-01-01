import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import page_flow  # noqa: E402


def page(*words):
    return [(w, x, 10.0, x + 5, 20.0) for w, x in words]


class PageFlowTest(unittest.TestCase):
    def run_main(self, before, after):
        out = io.StringIO()
        with mock.patch.object(page_flow, "pages", side_effect=[before, after]), \
                mock.patch.object(sys, "argv", ["page_flow.py", "a.pdf", "b.pdf"]), \
                contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as stop:
            page_flow.main()
        return stop.exception.code, out.getvalue()

    def test_identical(self):
        code, out = self.run_main([page(("a", 1.0))], [page(("a", 1.0))])
        self.assertEqual(code, 0)
        self.assertIn("identical", out)

    def test_changed_words_and_shift(self):
        code, out = self.run_main([page(("a", 1.0)), page(("b", 1.0))], [page(("c", 1.0)), page(("b", 3.0))])
        self.assertEqual(code, 1)
        self.assertIn("page 1: words differ", out)
        self.assertIn("page 2: same words, moved up to 2.00 pt", out)

    def test_page_count(self):
        code, out = self.run_main([page(("a", 1.0))], [page(("a", 1.0)), page(("b", 1.0))])
        self.assertEqual(code, 1)
        self.assertIn("pages: 1 -> 2", out)


if __name__ == "__main__":
    unittest.main()
