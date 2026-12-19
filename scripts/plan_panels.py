"""Panel coordinates and optional native Draw.io scaffolding.

Adapted from TingxiYu/academic-figure-skill scripts/compose.py (Apache-2.0).
Retains _grid_shape and the 1.35 lead ratio. Uses explicit page bounds,
compact model-unit gutters and editable Draw.io frames instead of plot axes.
"""
import argparse
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET


def _grid_shape(n: int, fig_width_mm: float) -> tuple[int, int]:
    if fig_width_mm >= 150:
        if n == 1:
            return 1, 1
        if n == 2:
            return 2, 1
        if n == 3:
            return 3, 1
        if n <= 4:
            return 2, 2
        if n <= 6:
            return 3, 2
        if n <= 9:
            return 3, 3
        return 4, (n + 3) // 4
    if n == 1:
        return 1, 1
    if n == 2:
        return 2, 1
    if n <= 4:
        return 2, 2
    return 3, (n + 2) // 3


def plan(n, width_mm, width, height, gap, lead=None, columns=None):
    if n < 1 or not all(math.isfinite(v) and v > 0 for v in (width_mm, width, height, gap)):
        raise ValueError("Count, dimensions and gap must be positive and finite")
    if lead is not None:
        if columns is not None or not 3 <= n <= 6 or not 1 <= lead <= n:
            raise ValueError("Lead layout requires 3-6 panels, a valid one-based lead and no column override")
        cols, rows = 2, n - 1
    else:
        cols = columns if columns is not None else _grid_shape(n, width_mm)[0]
        if not 1 <= cols <= n:
            raise ValueError("Column count must be between 1 and the panel count")
        rows = math.ceil(n / cols)
    w = (width - (cols - 1) * gap) / (2.35 if lead else cols)
    h = (height - (rows - 1) * gap) / rows
    if min(w, h) <= 0:
        raise ValueError("Gutters leave no usable panel area")
    boxes = []
    for i in range(n):
        row, col = divmod(i, cols)
        if lead == i + 1:
            box = (0, 0, w * 1.35, height)
        elif lead:
            box = (width - w, (i - int(i + 1 > lead)) * (h + gap), w, h)
        else:
            offset = (cols - min(cols, n - row * cols)) * (w + gap) / 2
            box = (offset + col * (w + gap), row * (h + gap), w, h)
        boxes.append(dict(zip(("x", "y", "width", "height"), box)))
    return boxes


def scaffold(boxes):
    file = ET.Element("mxfile")
    page = ET.SubElement(file, "diagram", id="layout", name="Layout")
    root = ET.SubElement(ET.SubElement(page, "mxGraphModel"), "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")
    for i, box in enumerate(boxes, 1):
        cell = ET.SubElement(root, "mxCell", id=f"panel-{i}", parent="1", vertex="1",
                             style="rounded=0;fillColor=none;strokeColor=#282B30;container=1;")
        ET.SubElement(cell, "mxGeometry", {"as": "geometry", **{k: str(v) for k, v in box.items()}})
    return ET.tostring(file, encoding="unicode")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("count", type=int)
    parser.add_argument("--width-mm", type=float, required=True)
    parser.add_argument("--width", type=float, default=520)
    parser.add_argument("--height", type=float, required=True)
    parser.add_argument("--gap", type=float, default=10)
    parser.add_argument("--lead", type=int)
    parser.add_argument("--columns", type=int)
    parser.add_argument("--drawio", type=Path)
    args = parser.parse_args()
    try:
        boxes = plan(args.count, args.width_mm, args.width, args.height, args.gap, args.lead, args.columns)
    except ValueError as exc:
        parser.error(str(exc))
    if args.drawio:
        with args.drawio.open("x", encoding="utf-8") as f:
            f.write(scaffold(boxes))
    print(json.dumps(boxes, indent=2))


if __name__ == "__main__":
    main()
