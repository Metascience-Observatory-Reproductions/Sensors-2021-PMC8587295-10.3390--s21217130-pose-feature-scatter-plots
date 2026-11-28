"""Overlay the generated points on Figures 12 and 13 of the article PDF.

For each figure: left, the figure as published; right, the same figure with
  - a red ring around every plotted point that replay.py reproduces,
  - a black + at each generated point (both coordinates converted to PDF positions with the same
    tick-mark calibration as extract_figure_points.py),
  - a grey ring around every plotted marker that is not reproduced (rows 31-45 of each class),
  - each reproduced group labelled with its draws and its constants (lo + (hi - lo) u).

Writes overlays/figure_12_overlay.png and overlays/figure_13_overlay.png. Needs PyMuPDF, NumPy and
matplotlib. Run extract_figure_points.py and replay.py first (they write the CSV files read here).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s21217130.pdf"
POINTS = HERE / "Sensors-2021-PMC8587295-10.3390--s21217130-pose-feature-scatter-plots.csv"
OUT = HERE / "overlays"
ZOOM = 6      # render scale, pixels per pt
DPI = 100
PAGE = {"Figure 12": 17, "Figure 13": 18}
RED = "#d62728"
# class -> (colour, label anchor in axis units, x draws, y draws, x constants, y constants)
GROUPS = {
    0: ("blue", (2.15, 86), "5-34", "35-64", "0.45 + 1.58 u", "60.34 + 10.68 u"),
    1: ("orange", (-3.7, 118), "185-214", "215-244", "-2.00 + 1.58 u", "61.48 + 9.97 u"),
    2: ("yellow", (0.75, 142), "365-394", "395-424", "0.13 + 0.03 u", "89 + 21 u"),
    3: ("purple", (-3.7, 214), "545-574", "575-604", "-0.22 + 1.82 u", "175 + 46 u"),
    4: ("green", (4.1, 162), "725-754", "755-784", "3.80 + 4.40 u", "175 + 46 u"),
}


def main():
    OUT.mkdir(exist_ok=True)
    pts = list(csv.DictReader(open(POINTS, encoding="utf-8")))
    cmp = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    axes = {}
    for r in csv.DictReader(open(HERE / "axes.csv", encoding="utf-8")):
        axes.setdefault((r["figure"], r["panel"], r["axis"]), []).append((float(r["tick_label"]), float(r["tick_pt"])))
    # axis value -> PDF position (pt), per panel
    cal = {k: np.polyfit(*zip(*v), 1) for k, v in axes.items()}
    doc = fitz.open(str(PDF))
    for fig, pno in PAGE.items():
        page = doc[pno - 1]
        mk = [r for r in pts if r["figure"] == fig]
        ok_ids = {(r["panel"], r["pdf_draw_order"]) for r in cmp if r["figure"] == fig}
        rep = [r for r in mk if (r["panel"], r["draw_order"]) in ok_ids]
        rest = [r for r in mk if (r["panel"], r["draw_order"]) not in ok_ids]
        gen = [r for r in cmp if r["figure"] == fig]
        xs = [float(r["x_pt"]) for r in mk]
        ys = [float(r["y_pt"]) for r in mk]
        clip = fitz.Rect(min(xs) - 16, min(ys) - 12, max(xs) + 12, max(ys) + 44)
        pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
        k = ZOOM * 72 / DPI                               # matplotlib points per PDF pt
        w_in, h_in = clip.width * ZOOM / DPI, clip.height * ZOOM / DPI
        fg, axs = plt.subplots(1, 2, figsize=(2 * w_in + 0.2, h_in + 0.8), dpi=DPI)
        for ax in axs:
            ax.imshow(img, extent=[clip.x0, clip.x1, clip.y1, clip.y0], interpolation="lanczos")
            ax.set_xlim(clip.x0, clip.x1)
            ax.set_ylim(clip.y1, clip.y0)
            ax.axis("off")
        n_rep, n_all = len(rep), len(mk)
        axs[0].set_title(f"{fig} as published", fontsize=15)
        axs[1].set_title(f"{fig}: {n_rep} of {n_all} points reproduced by MATLAB rng('default'); rand", fontsize=15)
        ax = axs[1]
        pos = lambda rows: ([float(r["x_pt"]) for r in rows], [float(r["y_pt"]) for r in rows])
        ax.scatter(*pos(rest), s=(3.6 * k) ** 2, facecolors="none", edgecolors="0.45", linewidths=0.8)
        ax.scatter(*pos(rep), s=(3.6 * k) ** 2, facecolors="none", edgecolors=RED, linewidths=0.9)
        gx, gy = [], []
        for r in gen:
            a, b = cal[(fig, r["panel"], "x")]
            c, d = cal[(fig, r["panel"], "y")]
            gx.append(a * float(r["x_generated"]) + b)
            gy.append(c * float(r["y_generated"]) + d)
        ax.scatter(gx, gy, s=(1.6 * k) ** 2, marker="+", color="black", linewidths=0.7)
        for panel in "abcd":
            a, b = cal[(fig, panel, "x")]
            c, d = cal[(fig, panel, "y")]
            for cl, (name, (lx, ly), xd, yd, xc, yc) in GROUPS.items():
                sel = [r for r in rep if r["panel"] == panel and r["colour"] == name]
                if not sel:
                    continue
                cx = np.mean([float(r["x_pt"]) for r in sel])
                cy = np.mean([float(r["y_pt"]) for r in sel])
                ax.annotate(f"x {xc}, draws {xd}\ny {yc}, draws {yd}", (cx, cy), xytext=(a * lx + b, c * ly + d),
                            fontsize=8.5, color=RED, ha="left", va="center", linespacing=1.15,
                            bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=RED, lw=0.4, alpha=0.92),
                            arrowprops=dict(arrowstyle="-", color=RED, lw=0.4, alpha=0.7, shrinkA=0, shrinkB=2))
        mx = max(abs(float(r["x_diff"])) for r in gen)
        my = max(abs(float(r["y_diff"])) for r in gen)
        handles = [Line2D([], [], ls="", marker="o", mfc="none", mec=RED, markersize=9, label="published point, reproduced"),
                   Line2D([], [], ls="", marker="+", color="black", markersize=9, label="generated value"),
                   Line2D([], [], ls="", marker="o", mfc="none", mec="0.45", markersize=9, label="published point, not reproduced")]
        fg.legend(handles=handles, loc="lower center", ncol=3, fontsize=12, frameon=False)
        fg.text(0.5, 0.062, f"largest |published - generated| in this figure: x {mx:.1e}, y {my:.1e} axis units",
                ha="center", fontsize=11, color="0.3")
        fg.subplots_adjust(left=0.005, right=0.995, top=0.94, bottom=0.1, wspace=0.02)
        fg.savefig(OUT / f"figure_{fig.split()[1]}_overlay.png", pil_kwargs={"optimize": True})
        plt.close(fg)
        print(f"{fig}: {n_rep} of {n_all} points reproduced")
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
