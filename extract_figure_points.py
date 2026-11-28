"""Read the plotted markers of Figures 12 and 13 (pages 17 and 18) out of the article PDF.

Needs PyMuPDF and the article PDF saved as sources/10.3390--s21217130.pdf (open access, kept
locally, not redistributed). Writes

  axes.csv     the tick marks of every panel (PDF position in pt, tick label)
  <name>.csv   one row per plotted marker: figure, panel, marker (dot or cross), colour, class,
               order within its colour, PDF position (pt) and the position read off the axes

How it works: each dot of these MATLAB figures is a small filled circle (four Bezier curves,
1.6 pt wide) drawn together with a larger translucent disc; its centre is the centre of its
bounding box. A misclassified point is drawn as a cross (two line segments) in the colour of the
predicted class. Each panel's axes are calibrated from its tick marks and tick labels by least
squares (value = a + b * position); the largest tick residual is printed. Markers keep the order
in which the PDF draws them, which is the order of the plotted rows.

Run:  python extract_figure_points.py
"""

import csv
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s21217130.pdf"
OUT = HERE / "Sensors-2021-PMC8587295-10.3390--s21217130-pose-feature-scatter-plots.csv"
AXES = HERE / "axes.csv"
FIGURES = {17: "Figure 12", 18: "Figure 13"}
PANELS = "abcd"
# MATLAB's default colour order: blue, orange, yellow, purple, green
COLOURS = {(0.0, 0.45, 0.74): "blue", (0.85, 0.32, 0.1): "orange", (0.93, 0.69, 0.12): "yellow",
           (0.49, 0.18, 0.56): "purple", (0.47, 0.68, 0.19): "green"}
CLASS_OF = {c: i for i, c in enumerate(["blue", "orange", "yellow", "purple", "green"])}


def colour_name(rgb):
    key = tuple(round(float(v), 2) for v in rgb)
    for k, name in COLOURS.items():
        if all(abs(a - b) < 0.011 for a, b in zip(k, key)):
            return name
    return None


def number(text):
    return float(text.replace("−", "-"))


def panel_axes(page, panel, ticks, words):
    """Calibrate x and y of one panel: returns ((ax, bx), (ay, by), tick rows)."""
    xs, ys = [], []
    for (x0, y0, x1, y1) in ticks:
        if x0 == x1 and abs((y1 - y0) - 1.4) < 0.1 and panel.x0 - 1 <= x0 <= panel.x1 + 1 \
                and panel.y1 - 2.5 <= y0 <= panel.y1 + 2.5:
            lab = [w for w in words if abs((w[0] + w[2]) / 2 - x0) < 2.5 and panel.y1 < w[1] < panel.y1 + 8]
            if lab:
                xs.append((x0, number(lab[0][4])))
        if y0 == y1 and abs((x1 - x0) - 1.4) < 0.1 and panel.y0 - 1 <= y0 <= panel.y1 + 1 \
                and panel.x0 - 1 <= x0 <= panel.x0 + 3:
            lab = [w for w in words if abs((w[1] + w[3]) / 2 - y0) < 2.5 and panel.x0 - 12 < w[2] < panel.x0 + 1]
            if lab:
                ys.append((y0, number(lab[0][4])))
    out = []
    fit = []
    for name, pts in (("x", xs), ("y", ys)):
        p = np.array(sorted(pts))
        b, a = np.polyfit(p[:, 0], p[:, 1], 1)
        resid = np.abs(a + b * p[:, 0] - p[:, 1]).max()
        fit.append((a, b, resid, len(p)))
        out += [(name, pos, val) for pos, val in p]
    return fit[0], fit[1], out


def main():
    if not PDF.exists():
        sys.exit(f"missing {PDF}: save the open-access article PDF there first")
    doc = fitz.open(str(PDF))
    rows, axes_rows = [], []
    for pno, fig in FIGURES.items():
        page = doc[pno - 1]
        words = page.get_text("words")
        panels, dots, crosses, ticks = [], [], [], []
        order = 0
        for d in page.get_drawings(extended=True):
            if "rect" not in d:
                continue
            order += 1
            r, ops = d["rect"], "".join(it[0] for it in d["items"])
            if d.get("type") == "f" and ops == "re" and abs(r.width - 139.5) < 0.2 and abs(r.height - 110) < 0.2:
                panels.append(r)
            elif d.get("type") == "f" and ops == "cccc" and abs(r.width - 1.6) < 0.1 and d.get("fill"):
                c = colour_name(d["fill"])
                if c:
                    dots.append((order, (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, c))
            elif d.get("type") == "s" and ops == "ll" and abs(r.width - 1.655) < 0.05 and d.get("color"):
                c = colour_name(d["color"])
                if c:
                    crosses.append((order, (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, c))
            elif d.get("type") == "s" and ops == "l" and (r.width == 0 or r.height == 0):
                ticks.append((r.x0, r.y0, r.x1, r.y1))
        panels = sorted(set((round(r.y0), round(r.x0), r) for r in panels), key=lambda t: (t[0], t[1]))
        panels = [t[2] for t in panels]
        assert len(panels) == 4, (pno, len(panels))
        for pi, r in enumerate(panels):
            (ax, bx, rx, nx), (ay, by, ry, ny), tickrows = panel_axes(page, r, ticks, words)
            print(f"{fig}({PANELS[pi]}): x = {ax:.5f} + {bx:.6f} * pt ({nx} ticks, largest residual {rx:.5f}); "
                  f"y = {ay:.4f} + {by:.6f} * pt ({ny} ticks, largest residual {ry:.5f})")
            for ax_name, pos, val in tickrows:
                axes_rows.append({"figure": fig, "panel": PANELS[pi], "axis": ax_name,
                                  "tick_pt": f"{pos:.3f}", "tick_label": f"{val:g}"})
            for marker, items in (("dot", dots), ("cross", crosses)):
                count = {}
                for o, x, y, c in sorted(items):
                    if not (r.x0 <= x <= r.x1 and r.y0 <= y <= r.y1):
                        continue
                    count[c] = count.get(c, 0) + 1
                    rows.append({"figure": fig, "panel": PANELS[pi], "marker": marker, "colour": c,
                                 "class": CLASS_OF[c], "order": count[c], "draw_order": o,
                                 "x_pt": repr(float(np.float32(x))), "y_pt": repr(float(np.float32(y))),
                                 "x": f"{ax + bx * x:.6f}", "y": f"{ay + by * y:.5f}"})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(AXES, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(axes_rows[0]))
        w.writeheader()
        w.writerows(axes_rows)
    nd = sum(r["marker"] == "dot" for r in rows)
    print(f"wrote {OUT.name}: {len(rows)} markers ({nd} dots, {len(rows) - nd} crosses); wrote {AXES.name}")


if __name__ == "__main__":
    main()
