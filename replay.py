"""Regenerate the plotted points of Figures 12 and 13 of Xu et al., "Wise Information Technology of
Med: Human Pose Recognition in Elderly Care", Sensors 21(21), 7130 (2021), from NumPy's legacy
Mersenne Twister seeded with 5489 (MATLAB's default stream), and compare them with the points read
out of the article PDF (extract_figure_points.py writes the points CSV).

Each of the five classes (blue, orange, yellow, purple, green: MATLAB's default colour order) is
a block of 180 draws after the first 5: 30 draws for the first feature (plotted on x), 30 for the
second (y), and 120 draws that no plotted marker uses. Value = lo + (hi - lo) * draw, with lo and hi
read off the axes at two decimals (SPEC). The same 150 points appear in all eight panels.

A generated point is reproduced when a plotted marker of that panel (a dot, or the cross that
replaces a dot for a misclassified point) lies within the tolerance on both axes. The tolerance is
set by the PDF: positions are 32-bit floats and the axes are calibrated from tick marks, so the
published position is known to about 2e-5 (x) and 4e-4 (y) axis units; the tolerance is 1e-4 (x)
and 1e-3 (y), under a tenth of a percent of the plotted range.

Run:  python replay.py   (needs only numpy; exits non-zero unless every generated point is found)
Writes compare.csv.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Sensors-2021-PMC8587295-10.3390--s21217130-pose-feature-scatter-plots.csv"
SEED = 5489
FIRST = 5            # draws 0-4 are not plotted
BLOCK = 180          # draws per class: x (30), y (30), then 120 not plotted
N = 30               # plotted points per class and axis
TOL = {"x": 1e-4, "y": 1e-3}
# class, colour, (x lo, x hi), (y lo, y hi)
SPEC = [(0, "blue", (0.45, 2.03), (60.34, 71.02)),
        (1, "orange", (-2.00, -0.42), (61.48, 71.45)),
        (2, "yellow", (0.13, 0.16), (89.0, 110.0)),
        (3, "purple", (-0.22, 1.60), (175.0, 221.0)),
        (4, "green", (3.80, 8.20), (175.0, 221.0))]


def generate():
    """{class: (x values, y values)} and the stream positions of each block."""
    u = np.random.RandomState(SEED).random_sample(FIRST + 5 * BLOCK)
    out = {}
    for c, colour, (xlo, xhi), (ylo, yhi) in SPEC:
        a = FIRST + BLOCK * c
        out[c] = (xlo + (xhi - xlo) * u[a:a + N], ylo + (yhi - ylo) * u[a + N:a + 2 * N], a)
    return out


def main():
    gen = generate()
    markers = {}
    with open(POINTS, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            markers.setdefault((r["figure"], r["panel"]), []).append(r)
    rows, bad, used_twice = [], 0, 0
    for (fig, panel), ms in sorted(markers.items()):
        mx = np.array([float(m["x"]) for m in ms])
        my = np.array([float(m["y"]) for m in ms])
        taken = set()
        for c, colour, _, _ in SPEC:
            gx, gy, a = gen[c]
            for k in range(N):
                d = (mx - gx[k]) ** 2 / TOL["x"] ** 2 + (my - gy[k]) ** 2 / TOL["y"] ** 2
                j = int(np.argmin(d))
                if j in taken:
                    used_twice += 1
                taken.add(j)
                dx, dy = mx[j] - gx[k], my[j] - gy[k]
                ok = abs(dx) <= TOL["x"] and abs(dy) <= TOL["y"]
                bad += not ok
                rows.append({"figure": fig, "panel": panel, "class": c, "colour": colour, "row": k + 1,
                             "marker": ms[j]["marker"], "order": ms[j]["order"], "pdf_draw_order": ms[j]["draw_order"],
                             "x_draw": a + k, "y_draw": a + N + k,
                             "x_published": repr(float(mx[j])), "x_generated": repr(float(gx[k])),
                             "x_diff": "0" if dx == 0 else f"{dx:.2e}",
                             "y_published": repr(float(my[j])), "y_generated": repr(float(gy[k])),
                             "y_diff": "0" if dy == 0 else f"{dy:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    n = 2 * len(rows)
    mxx = max(abs(float(r["x_diff"])) for r in rows)
    myy = max(abs(float(r["y_diff"])) for r in rows)
    print(f"{len(rows)} generated points in {len(markers)} panels; largest |published - generated|: "
          f"x {mxx:.1e}, y {myy:.1e} axis units; a marker matched twice: {used_twice}")
    print(f"{n - 2 * bad} of {n} plotted values reproduced within {TOL['x']:g} (x) and {TOL['y']:g} (y) axis units")
    sys.exit(0 if bad == 0 and used_twice == 0 else 1)


if __name__ == "__main__":
    main()
