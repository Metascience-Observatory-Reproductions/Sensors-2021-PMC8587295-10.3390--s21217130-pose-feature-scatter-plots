"""Consistency checks for the reproduction of Figures 12 and 13 (no generator needed except for
the controls in checks 3 and 4, which use plain NumPy). Run:  python checks.py"""

import csv
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / "Sensors-2021-PMC8587295-10.3390--s21217130-pose-feature-scatter-plots.csv"
COLOURS = ["blue", "orange", "yellow", "purple", "green"]
TOL = {"x": 1e-4, "y": 1e-3}
R = list(csv.DictReader(open(POINTS, encoding="utf-8")))
CMP = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
panels = sorted({(r["figure"], r["panel"]) for r in R})


def pts(fig, panel, marker=None, cls=None):
    return [(float(r["x"]), float(r["y"]), r) for r in R if r["figure"] == fig and r["panel"] == panel
            and (marker is None or r["marker"] == marker) and (cls is None or int(r["class"]) == cls)]


print("1. Markers per panel (dots + crosses) and whether all eight panels show the same points")
for fig, p in panels:
    n = Counter(r["marker"] for r in R if r["figure"] == fig and r["panel"] == p)
    print(f"   {fig}({p}): {sum(n.values())} markers = {n['dot']} dots + {n['cross']} crosses")
ref = sorted((round(x, 3), round(y, 2)) for x, y, _ in pts("Figure 12", "a"))
same = [all(abs(a[0] - b[0]) < 2e-3 and abs(a[1] - b[1]) < 2e-2 for a, b in zip(ref, sorted(
    (round(x, 3), round(y, 2)) for x, y, _ in pts(f, p)))) for f, p in panels]
print(f"   the sorted (x, y) positions agree with Figure 12(a) in {sum(same)} of {len(panels)} panels "
      "(x to 2e-3, y to 2e-2 axis units)")

print("2. Which plotted rows are reproduced (compare.csv)")
per = Counter((r["colour"]) for r in CMP)
print("   generated points per class over the 8 panels:", dict(per))
print(f"   markers that are crosses at a generated point: {sum(r['marker'] == 'cross' for r in CMP)}")
used = defaultdict(int)
for r in CMP:
    used[(r["figure"], r["panel"])] += 1
left = {fp: sum(1 for r in R if (r["figure"], r["panel"]) == fp) - used[fp] for fp in panels}
print(f"   markers per panel not reproduced: {sorted(set(left.values()))} (15 per class: rows 31-45)")
# rows 31-45 per class from dots of Figure 12(a): are they inside the box of the first 30?
print("   unreproduced dots of Figure 12(a) (rows 31-45 of each class) against the box of rows 1-30:")
for c, name in enumerate(COLOURS):
    d = pts("Figure 12", "a", "dot", c)
    core, extra = d[:30], d[30:]
    for ax, i in (("x", 0), ("y", 1)):
        lo, hi = min(t[i] for t in core), max(t[i] for t in core)
        out = sum(not (lo <= t[i] <= hi) for t in extra)
        print(f"     {name:7s} {ax}: rows 1-30 span {lo:.3f} to {hi:.3f}; {out} of {len(extra)} later rows fall outside")

print("3. Free fit of lo and hi (least squares of the published values on the draws, Figure 12(a), dots)")
u = np.random.RandomState(5489).random_sample(905)
for c, name in enumerate(COLOURS):
    d = pts("Figure 12", "a", "dot", c)[:30]
    for ax, i, off in (("x", 0, 5), ("y", 1, 35)):
        a = off + 180 * c
        A = np.vstack([np.ones(30), u[a:a + 30]]).T
        (lo, b), *_ = np.linalg.lstsq(A, np.array([t[i] for t in d]), rcond=None)
        print(f"   {name:7s} {ax}: lo {lo:.4f}, hi {lo + b:.4f}  (draws {a}-{a + 29})")

print("4. Controls: the same recipe with other seeds, and with shifted stream positions")
mk = {fp: (np.array([float(r["x"]) for r in R if (r["figure"], r["panel"]) == fp]),
           np.array([float(r["y"]) for r in R if (r["figure"], r["panel"]) == fp])) for fp in panels}
SPEC = [((0.45, 2.03), (60.34, 71.02)), ((-2.0, -0.42), (61.48, 71.45)), ((0.13, 0.16), (89.0, 110.0)),
        ((-0.22, 1.6), (175.0, 221.0)), ((3.8, 8.2), (175.0, 221.0))]


def hits(seed, shift, fp=("Figure 12", "a")):
    s = np.random.RandomState(seed).random_sample(905 + 10)
    mx, my = mk[fp]
    n = 0
    for c, ((xl, xh), (yl, yh)) in enumerate(SPEC):
        a = 5 + 180 * c + shift
        gx, gy = xl + (xh - xl) * s[a:a + 30], yl + (yh - yl) * s[a + 30:a + 60]
        for x, y in zip(gx, gy):
            n += bool(np.any((abs(mx - x) <= TOL["x"]) & (abs(my - y) <= TOL["y"])))
    return n


print(f"   seed 5489, stream positions as published: {hits(5489, 0)} of 150 points of Figure 12(a) found")
other = [hits(s, 0) for s in range(0, 1000) if s != 5489]
print(f"   seeds 0-999 except 5489, same positions: most points found for any of them = {max(other)} of 150")
sh = {k: hits(5489, k) for k in range(31, 61)}
print(f"   seed 5489 with every block moved 31 to 60 draws later: most found = {max(sh.values())} of 150")

print("5. Crosses (misclassified points) per panel against the accuracies of Tables 2 and 3")
T2 = [98.2, 98.7, 99.1, 80.4]
T3 = [98.7, 93.8, 99.1, 97.1]
for fig, tab, name in (("Figure 12", T2, "Table 2"), ("Figure 13", T3, "Table 3")):
    for k, p in enumerate("abcd"):
        cr = [r for _, _, r in pts(fig, p, "cross")]
        n = len(pts(fig, p))
        cols = Counter(r["colour"] for r in cr)
        print(f"   {fig}({p}): {len(cr)} crosses of {n} markers -> {100 * (1 - len(cr) / n):.1f}% correct "
              f"({name} states {tab[k]}%; predicted-class colours {dict(cols)})")
print("   errors of 225 implied by the table accuracies (98.2, 98.7, 99.1, 93.8, 97.1, 80.4 percent):",
      [round(225 * (1 - a / 100), 1) for a in (98.2, 98.7, 99.1, 93.8, 97.1, 80.4)])

print("6. Scan of the unreproduced rows 31-45 (Figure 12(a), x and y of each class) against 300,000 draws of seed 5489")
N = 300000
S = np.random.RandomState(5489).random_sample(N)
cs, cs2 = np.cumsum(np.r_[0, S]), np.cumsum(np.r_[0, S * S])


def best_r(v):
    n = len(v)
    vz = (v - v.mean()) / v.std()
    m = (cs[n:] - cs[:-n]) / n
    sd = np.sqrt((cs2[n:] - cs2[:-n]) / n - m * m)
    size = 1 << (N + n).bit_length()
    dot = np.fft.irfft(np.fft.rfft(S, size) * np.conj(np.fft.rfft(vz, size)), size)[:N - n + 1]
    return float(np.abs(dot / n / sd).max())


for c, name in enumerate(COLOURS):
    out = []
    for ax, i in (("x", 0), ("y", 1)):
        v = np.array([t[i] for t in pts("Figure 12", "a", "dot", c)][30:])
        out.append(f"{ax} (n={len(v)}) best |r| {best_r(v):.3f}")
    print(f"   {name:7s} " + "; ".join(out))
print("   an exact affine match would give |r| = 1.000")
