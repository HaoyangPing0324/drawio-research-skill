"""Inspect a single exported schematic at its actual PDF page size."""
import argparse
import json
import math
from pathlib import Path


def positive(text):
    value = float(text)
    if not math.isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError("expected a finite positive value")
    return value


def inspect(doc, width_mm, max_height_mm=None, min_pt=None, min_dpi=None):
    errors = []
    if len(doc) != 1:
        return {"errors": ["Expected exactly one page"], "pages": len(doc)}
    page = doc[0]
    width, height = (v * 25.4 / 72 for v in (page.rect.width, page.rect.height))
    if abs(width - width_mm) > 0.25:
        errors.append("Width differs from target by more than 0.25 mm")
    if max_height_mm and height > max_height_mm:
        errors.append("Height exceeds target")
    spans = [s for b in page.get_text("dict", flags=0)["blocks"] for line in b.get("lines", [])
             for s in line["spans"] if s["text"].strip()]
    if not spans:
        errors.append("No extractable text")
    small = [{"text": s["text"], "pt": s["size"]} for s in spans if min_pt and s["size"] < min_pt]
    if small:
        errors.append("Undersized text")
    fonts = []
    for xref, _, kind, name, *_ in page.get_fonts():
        embedded = bool(xref and doc.extract_font(xref)[3])
        fonts.append({"name": name, "type": kind, "font_file_found": embedded})
    if not fonts or any(not f["font_file_found"] for f in fonts):
        errors.append("Font embedding could not be confirmed")
    images = []
    for image in page.get_image_info():
        a, b, c, d, _, _ = image["transform"]
        dpi = [pixels * 72 / length if length else 0 for pixels, length in
               ((image["width"], math.hypot(a, b)), (image["height"], math.hypot(c, d)))]
        images.append({"bbox": image["bbox"], "dpi": dpi})
        if min_dpi and min(dpi) < min_dpi:
            errors.append(f"Raster {len(images)} below requested resolution")
    return {"pages": 1, "width_mm": width, "height_mm": height, "fonts": fonts,
            "smallest_pt": min((s["size"] for s in spans), default=None),
            "undersized": small, "images": images, "errors": errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--width-mm", type=positive, required=True)
    parser.add_argument("--max-height-mm", type=positive)
    parser.add_argument("--min-pt", type=positive)
    parser.add_argument("--min-dpi", type=positive)
    args = parser.parse_args()
    try:
        import pymupdf
    except ImportError:
        parser.error("Install optional PyMuPDF >= 1.24.3 for PDF review")
    with pymupdf.open(args.pdf) as doc:
        if not doc.is_pdf:
            parser.error("Expected a PDF")
        report = inspect(doc, args.width_mm, args.max_height_mm, args.min_pt, args.min_dpi)
    print(json.dumps(report, indent=2))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    raise SystemExit(main())
