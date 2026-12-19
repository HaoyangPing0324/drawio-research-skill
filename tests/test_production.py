import itertools
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts.plan_panels import plan, scaffold
from scripts.reference_gallery import candidates, gallery
from scripts.review_pdf import inspect

try:
    import pymupdf
except ImportError:
    pymupdf = None


class LayoutTests(unittest.TestCase):
    def test_layouts(self):
        for n in range(1, 14):
            for width in (88, 183):
                for lead in ([None, *range(1, n + 1)] if 3 <= n <= 6 else [None]):
                    boxes = plan(n, width, 520, 330, 10, lead)
                    self.assertEqual(len(ET.fromstring(scaffold(boxes)).findall(".//mxGeometry")), n)
                    for b in boxes:
                        for k, size, limit in (("x", "width", 520), ("y", "height", 330)):
                            self.assertGreaterEqual(b[k], 0)
                            self.assertLessEqual(b[k]+b[size], limit+1e-6)
                    for a, b in itertools.combinations(boxes, 2):
                        self.assertTrue(any(a[k]+a[s] < b[k] or b[k]+b[s] < a[k]
                                            for k, s in (("x", "width"), ("y", "height"))))

    def test_bad_layout(self):
        for lead in (0, 4):
            with self.assertRaises(ValueError):
                plan(3, 88, 520, 330, 10, lead)
        with self.assertRaises(ValueError):
            plan(3, 88, 10, 10, 20)


class GalleryTests(unittest.TestCase):
    def test_local_and_index(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            (root / "a.png").touch()
            (root / "b.jpg").touch()
            (root / "skip.py").touch()
            rows = candidates(root, "comparison", {"liked": ["preview:b.jpg"]})
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["preview_path_rel"], "b.jpg")
            index = {"candidates": [
                {"plot_type": "grid", "preview_path": "a.png", "global_preference_key": "hide"},
                {"plot_type": "grid", "preview_path_rel": "missing.jpg"},
                {"plot_type": "grid", "preview_path_rel": "b.jpg", "source_repo": "</script>"},
                {"plot_type": "other", "preview_path_rel": "a.png"}]}
            rows = candidates(root, "grid", {"rejected": ["hide"]}, index)
            self.assertEqual(len(rows), 1)
            self.assertEqual(gallery(root, rows, []).count("</script>"), 1)


@unittest.skipUnless(pymupdf, "Optional PDF inspection requires PyMuPDF")
class PrintTests(unittest.TestCase):
    def test_pdf(self):
        pdf = Path(__file__).resolve().parents[1] / "examples/deepseek-v4.1-flash/overview.pdf"
        with pymupdf.open(pdf) as doc:
            self.assertFalse(inspect(doc, 88)["errors"])
            self.assertTrue(inspect(doc, 88, min_pt=7)["undersized"])
            self.assertEqual(len(inspect(doc, 100, max_height_mm=80)["errors"]), 2)

    def test_raster_and_empty_pages(self):
        with pymupdf.open() as doc:
            page = doc.new_page(width=72, height=72)
            pix = pymupdf.Pixmap(pymupdf.csRGB, (0, 0, 10, 10), False)
            pix.clear_with(255)
            page.insert_image(page.rect, pixmap=pix)
            result = inspect(doc, 25.4, min_dpi=300)
            self.assertIn("No extractable text", result["errors"])
            self.assertIn("Raster 1 below requested resolution", result["errors"])
            doc.new_page()
            self.assertTrue(inspect(doc, 25.4)["errors"])
