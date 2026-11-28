# Reproducing data in "Wise Information Technology of Med: Human Pose Recognition in Elderly Care" with a random number generator

**Summary**

- In Figures 12 and 13 (eight scatter plots of the classified pose feature points, 225 points each), the first 30 points of each of the five classes have both coordinates equal to uniform draws from MATLAB's default random stream (Mersenne Twister, seed 5489). That is 150 points per panel and 1,200 points (2,400 coordinates) over the eight panels, every one reproduced within 1e-4 (x) and 1e-3 (y) axis units.
- The recipe is `lo + (hi - lo) * rand`, with `lo` and `hi` round two-decimal numbers (for example x between 0.45 and 2.03 for the blue class, y between 175 and 221 for the purple class). Each class uses a block of 180 consecutive draws after the first five.
- The paper presents these points as "the feature vector of each group of actions" from its "real experiment"; it does not say they were generated. The data availability statement is "Data Sharing not applicable."
- The other 15 points of every class (rows 31-45 of each colour in the PDF) are not reproduced by any generator tried.

## Paper

Xu D., Qi X., Li C., Sheng Z., Huang H. "Wise Information Technology of Med: Human Pose Recognition in Elderly Care." *Sensors* 2021, 21(21), 7130. [doi:10.3390/s21217130](https://doi.org/10.3390/s21217130) · [Europe PMC](https://europepmc.org/article/PMC/PMC8587295).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Figures 12 and 13 (pages 17 and 18) each show four panels (a-d) of the same 225 points: five classes of 45 points, coloured blue, orange, yellow, purple and green, with a cross where a point is classified wrongly. Figure 12 compares "Decision Tree, Gaussian Bayes, Gaussian SVM and KNN"; Figure 13 compares SVM kernels. The axes carry no labels.

What the paper says about the points (Section 5.4, "Kernel Function Comparison Analysis"):

> "In the results of different classification methods, the substituted data are the feature vector of each group of actions. The abscissas and ordinates have no specific physical meaning, and the numbers only represent the scale of the feature vector in the classification process. Four different classification methods are used for data training and classification after obtaining five human body posture feature data."

Section 5.1: "The training data set is a total of 225 sets of data. There are three testers, each of whom did 15 sets of actions." The abstract: "In the real experiment, there are two healthy men and one woman (22–26 years old) selected to imitate the movements of the elderly and slowly perform five postures". Data Availability Statement: "Data Sharing not applicable." The only mention of simulation is in the Introduction's outline: "Section 5 demonstrates the performance of this algorithm via simulations." No sentence says the plotted points were generated.

## Finding

Run in a fresh MATLAB session (the marker colours of the figures are MATLAB's default colour order; the paper does not name its software), this program regenerates the first 30 points of each class:

```matlab
rng('default')                          % Mersenne Twister, seed 5489
u = rand(905, 1);                       % draws 0-904 (u(1) is draw 0)
lo_x = [0.45 -2.00 0.13 -0.22 3.8];  hi_x = [2.03 -0.42 0.16 1.6 8.2];
lo_y = [60.34 61.48 89 175 175];     hi_y = [71.02 71.45 110 221 221];
x = zeros(30, 5);  y = zeros(30, 5);    % columns: blue, orange, yellow, purple, green
for c = 1:5
  a = 5 + 180*(c-1);                    % first draw of the class block
  x(:, c) = lo_x(c) + (hi_x(c) - lo_x(c))*u(a+1:a+30);    % draws a to a+29
  y(:, c) = lo_y(c) + (hi_y(c) - lo_y(c))*u(a+31:a+60);   % draws a+30 to a+59
end
disp([x(1, :); y(1, :)])                % first point of each class
```

- **Ranges.** Each coordinate is uniform between its own `lo` and `hi`. A free least-squares fit of `lo` and `hi` to the published points gives these round values within 3e-4 (`python checks.py`, check 3).
- **Stream positions** (0-based draws). Class *c* (0 to 4: blue, orange, yellow, purple, green) uses x = draws 5+180*c* to 34+180*c* and y = draws 35+180*c* to 64+180*c*. The next 120 draws of each block are not plotted, and draws 0-4 are not plotted.
- **Same points in eight panels.** The 225 points are the same in all eight panels; only the crosses differ. A generated point is counted when a marker of its panel (a dot, or the cross that replaces it) lies within the tolerance on both axes; no marker is matched twice.
- **Not stated.** The paper does not say any of these values were simulated.
- **Run.** `python extract_figure_points.py` reads the markers from the PDF (saved in `sources/`), `python replay.py` regenerates and compares them and ends with the line `2400 of 2400 plotted values reproduced within 0.0001 (x) and 0.001 (y) axis units`. `replay.m` ends with the same line.

The tolerance comes from the PDF: positions are 32-bit numbers and the axes are calibrated from tick marks, so the published positions are known to about 2e-5 (x) and 4e-4 (y) units; the largest differences are 1.6e-05 and 4.2e-04.

## Published vs generated values

Figure 12(a), first, second and last of the 30 rows of each class, with the paper's plotted positions read off the axes. "Published" is the position of the marker in the PDF; "generated" is the program's output, rounded for display (`compare.csv` has the unrounded values and differences for all 1,200 points). The seven other panels give the same values.

<table>
  <thead>
    <tr><th rowspan="2">class</th><th rowspan="2">row</th><th rowspan="2">draws (x, y)</th><th colspan="2">x</th><th colspan="2">y</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>blue</td><td align="center">1</td><td align="center">5, 35</td><td align="right">0.604</td><td align="right">0.604</td><td align="right">69.13</td><td align="right">69.13</td></tr>
    <tr><td>blue</td><td align="center">2</td><td align="center">6, 36</td><td align="right">0.890</td><td align="right">0.890</td><td align="right">67.76</td><td align="right">67.76</td></tr>
    <tr><td>blue</td><td align="center">30</td><td align="center">34, 64</td><td align="right">0.603</td><td align="right">0.603</td><td align="right">69.85</td><td align="right">69.85</td></tr>
    <tr><td>orange</td><td align="center">1</td><td align="center">185, 215</td><td align="right">-1.710</td><td align="right">-1.710</td><td align="right">63.42</td><td align="right">63.42</td></tr>
    <tr><td>orange</td><td align="center">2</td><td align="center">186, 216</td><td align="right">-1.418</td><td align="right">-1.418</td><td align="right">63.73</td><td align="right">63.73</td></tr>
    <tr><td>orange</td><td align="center">30</td><td align="center">214, 244</td><td align="right">-0.666</td><td align="right">-0.666</td><td align="right">70.74</td><td align="right">70.74</td></tr>
    <tr><td>yellow</td><td align="center">1</td><td align="center">365, 395</td><td align="right">0.141</td><td align="right">0.141</td><td align="right">89.47</td><td align="right">89.47</td></tr>
    <tr><td>yellow</td><td align="center">2</td><td align="center">366, 396</td><td align="right">0.144</td><td align="right">0.144</td><td align="right">97.93</td><td align="right">97.93</td></tr>
    <tr><td>yellow</td><td align="center">30</td><td align="center">394, 424</td><td align="right">0.148</td><td align="right">0.148</td><td align="right">92.23</td><td align="right">92.23</td></tr>
    <tr><td>purple</td><td align="center">1</td><td align="center">545, 575</td><td align="right">1.154</td><td align="right">1.154</td><td align="right">213.34</td><td align="right">213.34</td></tr>
    <tr><td>purple</td><td align="center">2</td><td align="center">546, 576</td><td align="right">0.222</td><td align="right">0.222</td><td align="right">210.37</td><td align="right">210.37</td></tr>
    <tr><td>purple</td><td align="center">30</td><td align="center">574, 604</td><td align="right">0.578</td><td align="right">0.578</td><td align="right">201.81</td><td align="right">201.81</td></tr>
    <tr><td>green</td><td align="center">1</td><td align="center">725, 755</td><td align="right">4.573</td><td align="right">4.573</td><td align="right">177.85</td><td align="right">177.85</td></tr>
    <tr><td>green</td><td align="center">2</td><td align="center">726, 756</td><td align="right">4.719</td><td align="right">4.719</td><td align="right">188.72</td><td align="right">188.72</td></tr>
    <tr><td>green</td><td align="center">30</td><td align="center">754, 784</td><td align="right">5.108</td><td align="right">5.108</td><td align="right">210.89</td><td align="right">210.89</td></tr>
  </tbody>
</table>

## Figure overlays

Red ring: a published point the generator reproduces. Black `+`: the generated value. Grey ring: a plotted marker that is not reproduced (`python make_overlays.py`).

![Figure 12: 600 of 900 points reproduced](overlays/figure_12_overlay.png)
Figure 12 of Xu et al. 2021 (CC BY 4.0), with markers added.

![Figure 13: 600 of 900 points reproduced](overlays/figure_13_overlay.png)
Figure 13 of Xu et al. 2021 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Eight panels, one point set.** Every panel has 225 markers (221, 223, 224, 222 dots in Figure 12 and 222, 209, 224, 223 in Figure 13, the rest crosses), and their positions agree with Figure 12(a) in all eight panels.
2. **Rows 1-30 versus rows 31-45.** Within each colour the PDF draws the markers in a fixed order. Rows 1-30 are reproduced; rows 31-45 are not (75 markers per panel). The paper gives 3 testers with 15 sets each, 45 per action; the reproduced rows are the first 30 per class. In Figure 12(a) the later rows of the green class all lie below the box of its first 30 (y about 89-126 against 175-217), while those of the blue class mostly lie inside its box.
3. **Controls.** The same recipe with each of the seeds 0-999 other than 5489 finds at most 1 of the 150 points of Figure 12(a); with seed 5489 and every block moved 31-60 draws later it finds 0 of 150.
4. **Crosses against the accuracy tables.** The number of crosses per panel gives 98.2, 99.1, 99.6 and 98.7 percent correct in Figure 12(a)-(d), against 98.2, 98.7, 99.1 and 80.4 in Table 2, and 98.7, 92.9, 99.6 and 99.1 in Figure 13(a)-(d), against 98.7, 93.8, 99.1 and 97.1 in Table 3. Only panels 12(a) and 13(a) agree. Two of the 16 crosses of Figure 13(b) are at reproduced points.
5. **Counts.** Section 5.1 gives 225 training and 75 test sets; Section 5.4 says "There are 225 sets of test data substituted into the model for classification." Each panel has 225 markers.
6. **Scan of rows 31-45.** Check 6 lists the best correlation of each unreproduced series with any window of the stream.

## Not explained

- **Rows 31-45 of every class** (15 markers per class and panel, 600 in all). No match was found by `rngdetect screen` (run on the 10 columns of Figure 12(a); input and output under `screen/`) or by a scan of 300,000 uniform draws of seed 5489 with a free affine map (`python checks.py`, check 6; best correlation 0.89-0.97). They may come from another program, other data or another seed. Normal draws were not tested.
- **The 120 unplotted draws of each class block, and draws 0-4.** Their use is unknown; they might be further features that are not plotted.
- **The accuracy figures** of Tables 2 and 3 against the crosses (observation 4).
- **Replay kit.** The "Generator details" section below and `rngdetect_replay_kit/` fit the markers in PDF points and count values at a 1e-8 precision that PDF positions do not have, so they report "0 of 28" for most blocks and 2 of 897 in all. The same draws reproduce the points in axis units within the tolerance stated above, which is what `replay.py` checks.

## Open checks

- Ask the authors for the feature values behind Figures 12 and 13 and for the source of the 15 points of each class that are not reproduced.
- The paper lists classes 0 to 4 as "standing, sitting, walking in place, falling, and boxing" and names the purple class "walking in place" and the yellow class "boxing" (Section 5.4). If the classes are plotted in order in MATLAB's default colours, purple would be class 3 and yellow class 2. Not verified.
- No earlier version (thesis, preprint, conference paper) of these figures was looked for or compared.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-28).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

## Technical notes

- NumPy's `RandomState(5489).random_sample()` returns the same doubles as MATLAB's `rand` after `rng('default')`; each double uses two 32-bit words of the generator. Stream positions are 0-based counts of doubles.
- Markers are the centres of 1.6 pt filled circles (dots) or two-segment crosses; each panel's axes are calibrated by least squares from nine y and six x tick marks (largest residual 2.5e-4).
- `replay.m` in Octave loads `mt19937_seed5489_state.txt` (the state of the seed-5489 generator) because Octave's own `rng('default')` is a different stream.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], x 'p17-fam0' | `np.random.seed(5489)`, then `285.49900521835445 + 48.98213721407087 * np.random.random_sample(755)` | `rng('default')`, then `285.49900521835445 + 48.98213721407087 * rand(755, 1)` | 725–754 | 0 of 28 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], x 'p17-fam0' | `np.random.seed(5489)`, then `240.74714268526853 + 20.26083870514351 * np.random.random_sample(575)` | `rng('default')`, then `240.74714268526853 + 20.26083870514351 * rand(575, 1)` | 545–574 | 0 of 29 |
| F1B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], x 'p17-fam0' | `np.random.seed(5489)`, then `220.9316428947016 + 17.589035470160187 * np.random.random_sample(215)` | `rng('default')`, then `220.9316428947016 + 17.589035470160187 * rand(215, 1)` | 185–214 | 0 of 28 |
| F1B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], x 'p17-fam0' | `np.random.seed(5489)`, then `248.20573221711916 + 17.589109688202747 * np.random.random_sample(35)` | `rng('default')`, then `248.20573221711916 + 17.589109688202747 * rand(35, 1)` | 5–34 | 0 of 28 |
| F1B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], y 'p17-fam0' | `np.random.seed(5489)`, then `200.85729194619097 + -27.679490351898945 * np.random.random_sample(785)` | `rng('default')`, then `200.85729194619097 + -27.679490351898945 * rand(785, 1)` | 755–784 | 0 of 28 |
| F1B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], y 'p17-fam0' | `np.random.seed(5489)`, then `200.8573801421367 + -27.679618810652865 * np.random.random_sample(605)` | `rng('default')`, then `200.8573801421367 + -27.679618810652865 * rand(605, 1)` | 575–604 | 0 of 29 |
| F1B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], y 'p17-fam0' | `np.random.seed(5489)`, then `252.60607547719192 + -12.636319439737964 * np.random.random_sample(425)` | `rng('default')`, then `252.60607547719192 + -12.636319439737964 * rand(425, 1)` | 395–424 | 0 of 28 |
| F1B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], y 'p17-fam0' | `np.random.seed(5489)`, then `269.1656723933804 + -5.999248844375046 * np.random.random_sample(245)` | `rng('default')`, then `269.1656723933804 + -5.999248844375046 * rand(245, 1)` | 215–244 | 0 of 29 |
| F1B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], y 'p17-fam0' | `np.random.seed(5489)`, then `269.8516549539516 + -6.426519239669445 * np.random.random_sample(65)` | `rng('default')`, then `269.8516549539516 + -6.426519239669445 * rand(65, 1)` | 35–64 | 0 of 29 |
| F1B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], y 'p17-fam2' | `np.random.seed(5489)`, then `252.60607547719192 + -12.636319439737964 * np.random.random_sample(425)` | `rng('default')`, then `252.60607547719192 + -12.636319439737964 * rand(425, 1)` | 395–424 | 0 of 28 |
| F1B11 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], x 'p17-fam4' | `np.random.seed(5489)`, then `220.9316428947016 + 17.589035470160187 * np.random.random_sample(215)` | `rng('default')`, then `220.9316428947016 + 17.589035470160187 * rand(215, 1)` | 185–214 | 0 of 28 |
| F1B12 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], x 'p17-fam4' | `np.random.seed(5489)`, then `248.20573221711916 + 17.589109688202747 * np.random.random_sample(35)` | `rng('default')`, then `248.20573221711916 + 17.589109688202747 * rand(35, 1)` | 5–34 | 0 of 28 |
| F1B13 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], y 'p17-fam4' | `np.random.seed(5489)`, then `412.6081018064607 + -12.636335437542149 * np.random.random_sample(425)` | `rng('default')`, then `412.6081018064607 + -12.636335437542149 * rand(425, 1)` | 395–424 | 0 of 28 |
| F1B14 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], x 'p17-fam6' | `np.random.seed(5489)`, then `421.91864836855865 + 17.589014909051187 * np.random.random_sample(215)` | `rng('default')`, then `421.91864836855865 + 17.589014909051187 * rand(215, 1)` | 185–214 | 1 of 28 |
| F1B15 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 17], x 'p17-fam6' | `np.random.seed(5489)`, then `449.19272475858867 + 17.589100645673867 * np.random.random_sample(35)` | `rng('default')`, then `449.19272475858867 + 17.589100645673867 * rand(35, 1)` | 5–34 | 0 of 28 |
| F2B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], x 'p18-fam0' | `np.random.seed(5489)`, then `285.49900521835445 + 48.98213721407087 * np.random.random_sample(755)` | `rng('default')`, then `285.49900521835445 + 48.98213721407087 * rand(755, 1)` | 725–754 | 0 of 28 |
| F2B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], x 'p18-fam0' | `np.random.seed(5489)`, then `240.74714268526853 + 20.26083870514351 * np.random.random_sample(575)` | `rng('default')`, then `240.74714268526853 + 20.26083870514351 * rand(575, 1)` | 545–574 | 0 of 29 |
| F2B3 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], x 'p18-fam0' | `np.random.seed(5489)`, then `220.9316428947016 + 17.589035470160187 * np.random.random_sample(215)` | `rng('default')`, then `220.9316428947016 + 17.589035470160187 * rand(215, 1)` | 185–214 | 0 of 28 |
| F2B4 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], x 'p18-fam0' | `np.random.seed(5489)`, then `248.20573221711916 + 17.589109688202747 * np.random.random_sample(35)` | `rng('default')`, then `248.20573221711916 + 17.589109688202747 * rand(35, 1)` | 5–34 | 0 of 28 |
| F2B5 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam0' | `np.random.seed(5489)`, then `242.7003105207413 + -27.679493811926996 * np.random.random_sample(785)` | `rng('default')`, then `242.7003105207413 + -27.679493811926996 * rand(785, 1)` | 755–784 | 0 of 28 |
| F2B6 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam0' | `np.random.seed(5489)`, then `242.70039532168798 + -27.6796146949476 * np.random.random_sample(605)` | `rng('default')`, then `242.70039532168798 + -27.6796146949476 * rand(605, 1)` | 575–604 | 0 of 29 |
| F2B7 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam0' | `np.random.seed(5489)`, then `294.4491056716648 + -12.636337115969686 * np.random.random_sample(425)` | `rng('default')`, then `294.4491056716648 + -12.636337115969686 * rand(425, 1)` | 395–424 | 0 of 28 |
| F2B8 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam0' | `np.random.seed(5489)`, then `311.00869007520777 + -5.999248990176345 * np.random.random_sample(245)` | `rng('default')`, then `311.00869007520777 + -5.999248990176345 * rand(245, 1)` | 215–244 | 0 of 29 |
| F2B9 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam0' | `np.random.seed(5489)`, then `311.6946726066781 + -6.426519387113933 * np.random.random_sample(65)` | `rng('default')`, then `311.6946726066781 + -6.426519387113933 * rand(65, 1)` | 35–64 | 0 of 29 |
| F2B10 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam2' | `np.random.seed(5489)`, then `294.4491056716648 + -12.636337115969686 * np.random.random_sample(425)` | `rng('default')`, then `294.4491056716648 + -12.636337115969686 * rand(425, 1)` | 395–424 | 0 of 28 |
| F2B11 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], x 'p18-fam4' | `np.random.seed(5489)`, then `220.9316428947016 + 17.589035470160187 * np.random.random_sample(215)` | `rng('default')`, then `220.9316428947016 + 17.589035470160187 * rand(215, 1)` | 185–214 | 0 of 28 |
| F2B12 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], x 'p18-fam4' | `np.random.seed(5489)`, then `248.20573221711916 + 17.589109688202747 * np.random.random_sample(35)` | `rng('default')`, then `248.20573221711916 + 17.589109688202747 * rand(35, 1)` | 5–34 | 0 of 28 |
| F2B13 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam4' | `np.random.seed(5489)`, then `454.4510832702856 + -12.636339574213071 * np.random.random_sample(425)` | `rng('default')`, then `454.4510832702856 + -12.636339574213071 * rand(425, 1)` | 395–424 | 0 of 28 |
| F2B14 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], x 'p18-fam6' | `np.random.seed(5489)`, then `421.91864836855865 + 17.589014909051187 * np.random.random_sample(215)` | `rng('default')`, then `421.91864836855865 + 17.589014909051187 * rand(215, 1)` | 185–214 | 1 of 28 |
| F2B15 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], x 'p18-fam6' | `np.random.seed(5489)`, then `449.19272475858867 + 17.589100645673867 * np.random.random_sample(35)` | `rng('default')`, then `449.19272475858867 + 17.589100645673867 * rand(35, 1)` | 5–34 | 0 of 28 |
| F2B16 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam6' | `np.random.seed(5489)`, then `454.4510832702856 + -12.636339574213071 * np.random.random_sample(425)` | `rng('default')`, then `454.4510832702856 + -12.636339574213071 * rand(425, 1)` | 395–424 | 0 of 28 |
| F2B17 | https://pmc-oa-opendata.s3.amazonaws.com/PMC8587295.1/PMC8587295.1.pdf [page 18], y 'p18-fam2' | `np.random.seed(5489)`, then `242.70035728128752 + -27.67958015777846 * np.random.random_sample(602)` | `rng('default')`, then `242.70035728128752 + -27.67958015777846 * rand(602, 1)` | 579–601 | 0 of 21 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `Sensors-2021-PMC8587295-10.3390--s21217130-pose-feature-scatter-plots.csv` | the 1,800 plotted markers read from the PDF (position in pt and in axis units) |
| `axes.csv` | tick marks of every panel used for the axis calibration |
| `extract_figure_points.py` | reads the markers and ticks from `sources/10.3390--s21217130.pdf` (PyMuPDF) |
| `replay.py` | regenerates the points with NumPy and compares them; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | consistency checks and controls |
| `compare.csv` | published, generated (exact) and diff (published - generated) for every reproduced coordinate |
| `make_overlays.py`, `overlays/` | the two overlay figures |
| `screen/` | the `rngdetect screen` input and output for the unreproduced rows |
| `sources/` | the downloaded article PDF; not committed (see `.gitignore`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python extract_figure_points.py
python replay.py
python checks.py
python make_overlays.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research received no external funding."
