"""Phase 5j: read the empirical screening-length curve of the SRIM textbook (Ziegler, Biersack, Ziegler),
Fig. 3-24 (PDF page 123, scan): Lambda Z1^(1/3) versus q for nitrogen (curve already multiplied by
the nitrogen factor 1.04 printed in the figure). Frame found from the long dark lines; the curve is
traced column by column in clean stretches (no data symbols) and fitted by straight lines.
usage: python validation/phase5j/read_fig324.py
"""
import os, sys
import numpy as np, pypdfium2 as pdfium
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'SRIM-The Stopping and Range of Ions in Matter (James F. Ziegler etc.).pdf')
out = open(os.path.join(here, 'read_fig324.log'), 'w', newline='\n')
def log(s):
    print(s); out.write(s + '\n')
im = np.asarray(pdfium.PdfDocument(PDF)[122].render(scale=4).to_pil().convert('L')).astype(float)
dark = im < 110
H, W = dark.shape
# frame: the plot box is drawn with lines 2-3 px wide; take the columns whose longest continuous dark
# run (upper half of the page) exceeds 600 px but are not the outer figure box (the leftmost / rightmost
# such columns), the top line = the longest horizontal run, the bottom line = the row near the lower
# end of the vertical lines with most dark pixels.  Checked against the minor ticks (every 0.1).
def longest(a):
    best = cur = 0; end = 0
    for i, v in enumerate(a):
        cur = cur + 1 if v else 0
        if cur > best:
            best, end = cur, i
    return best, end
vr = [(x,) + longest(dark[:H // 2, x]) for x in range(W)]
cand = [v for v in vr if v[1] > 600]
outer_l = min(v[0] for v in cand)                    # left edge of the figure's outer box
inner = [v for v in cand if v[0] > outer_l + 20]     # (its right edge has no run > 600 px)
Li = np.mean([v[0] for v in inner if v[0] < W / 2]); Ri = np.mean([v[0] for v in inner if v[0] > W / 2])
ybot = max(v[2] for v in inner)
hr = [(y,) + longest(dark[y, int(Li) + 2: int(Ri) - 2]) for y in range(H // 2)]
Ti = np.mean([h[0] for h in hr if h[1] > 0.9 * (Ri - Li - 4)][:3])
rows = [(y, dark[y, int(Li) + 5: int(Ri) - 5].sum()) for y in range(ybot - 15, ybot + 5)]
mx = max(r[1] for r in rows); Bi = np.mean([r[0] for r in rows if r[1] > 0.6 * mx])
log('plot frame (px, scale 4): q = 0 at x %.1f, q = 1 at x %.1f; value 1.0 at y %.1f, 0 at y %.1f' % (Li, Ri, Ti, Bi))
ticks = [y for y in range(int(Ti) + 5, int(Bi) - 5) if dark[y, int(Li) + 3: int(Li) + 15].sum() >= 10 and not dark[y, int(Li) + 40: int(Li) + 50].any()]
log('minor ticks on the left axis at value: ' + ', '.join('%.3f' % ((Bi - y) / (Bi - Ti)) for y in ticks))
q = lambda x: (x - Li) / (Ri - Li)
val = lambda y: (Bi - y) / (Bi - Ti)
def trace(q0, q1):
    pts = []
    for x in range(int(Li + q0 * (Ri - Li)), int(Li + q1 * (Ri - Li))):
        if x < Li + 18:
            continue
        ys = np.where(dark[int(Ti) + 4: int(Bi) - 4, x])[0] + int(Ti) + 4
        if len(ys) == 0:
            continue
        # runs of dark pixels in this column; keep columns with exactly one run (the curve only)
        runs = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
        if len(runs) == 1 and len(runs[0]) < 25:
            pts.append((q(x), val(runs[0].mean())))
    return np.array(pts)
def track(q0, q1, seed, step=1):
    """follow the curve column by column from q0 towards q1, starting at value `seed`: in each column
    take the dark run (< 16 px tall) closest to the previous value; accept it only within 0.02;
    columns with a second run within 0.03 (a data symbol touching the line) are skipped"""
    pts = []; prev = seed
    xs = range(int(Li + q0 * (Ri - Li)), int(Li + q1 * (Ri - Li)), step)      # step -1: right to left
    for x in xs:
        if x < Li + 18:
            continue
        ys = np.where(dark[int(Ti) + 4: int(Bi) - 4, x])[0] + int(Ti) + 4
        if len(ys) == 0:
            continue
        runs = [r for r in np.split(ys, np.where(np.diff(ys) > 1)[0] + 1) if len(r) < 16]
        if not runs:
            continue
        v = np.array([val(r.mean()) for r in runs]); i = int(np.argmin(abs(v - prev)))
        others = np.delete(v, i)
        if abs(v[i] - prev) > 0.02 or (len(others) and np.min(abs(others - v[i])) < 0.03):
            continue
        pts.append((q(x), v[i])); prev = v[i]
    return np.array(pts)


def fit(name, p):
    k, c = np.polyfit(p[:, 0], p[:, 1], 1); res = p[:, 1] - (k * p[:, 0] + c)
    log('%-34s q %.3f-%.3f, %3d columns: value = %.4f %+.4f q  (rms %.4f)' % (name, p[:, 0].min(), p[:, 0].max(), len(p), c, k, res.std()))
    return c, k


log('')
log('straight pieces of the curve (Lambda Z1^(1/3) for nitrogen, factor 1.04 included):')
pa = track(0.0, 0.085, 0.83); pb = track(0.66, 0.60, 0.28, step=-1)
fit('first segment, start only', pa); fit('first segment, before the kink only', pb)
c1, k1 = fit('first segment, both clean stretches', np.vstack([pa, pb]))
c2, k2 = fit('rise after the kink', track(0.665, 0.715, 0.29))
c3, k3 = fit('plateau', track(0.74, 0.81, 0.325))
c4, k4 = fit('fall to q = 1', track(0.85, 0.98, 0.27))
qk1 = (c2 - c1) / (k1 - k2); qk2 = (c3 - c2) / (k2 - k3); qk3 = (c4 - c3) / (k3 - k4)
log('corners (intersections of the fitted lines): q = %.3f (%.3f), %.3f (%.3f), %.3f (%.3f); at q = 0: %.3f; at q = 1: %.3f'
    % (qk1, c1 + k1 * qk1, qk2, c2 + k2 * qk2, qk3, c3 + k3 * qk3, c1, c4 + k4))
log('generic curve (divided by the nitrogen factor 1.04): Lambda Z1^(1/3) = %.4f %+.4f q for q < %.3f' % (c1 / 1.04, k1 / 1.04, qk1))
log('Brandt-Kitagawa (Eq. 3-31) for comparison: 2 x 0.24005 (1-q)^(2/3) / (1 - (1-q)/7): q = 0: %.4f, q = 0.15: %.4f, q = 0.3: %.4f'
    % tuple(2 * 0.24005 * (1 - x) ** (2 / 3) / (1 - (1 - x) / 7) for x in (0.0, 0.15, 0.3)))
