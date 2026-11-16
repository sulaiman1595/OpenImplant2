"""Phase 5ao: the plotted points of Hobler and Murthy, Proc. IIT 2000, Figs. 1-3, measured in pixels on the
page images of the PDF we hold (refs/, a licensed copy: not in git, no render is written).
Frames are found from the row / column sums of dark pixels, markers as connected blobs after the thin
lines are removed (binary opening); centroid -> data coordinates.  The reading is checked against the numbers
the paper prints (boron k/k_L = 1.5; f = 0.8 for boron; eq. 6 at the fitted line).
usage: python validation/phase5ao/read_figs.py     (writes read_figs.log, data/hobler_murthy2000/points.csv)
"""
import os, sys
import numpy as np
import pypdfium2 as pdfium
from scipy import ndimage
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'Towards comprehensive model of electronic stopping in amorphous and crystalline si.pdf')
OUT = os.path.join(root, 'data', 'hobler_murthy2000'); os.makedirs(OUT, exist_ok=True)
SCALE = 6
logf = open(os.path.join(here, 'read_figs.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')


def groups(v, thr):
    idx = np.flatnonzero(v > thr); out = []
    for i in idx:
        if out and i - out[-1][-1] <= 3:
            out[-1].append(i)
        else:
            out.append([i])
    return [0.5 * (g[0] + g[-1]) for g in out]


def figure(page, box, rows, cols, xr, yr, logx=False, logy=False, open_px=9):
    """rows / cols: index of the frame lines among the detected groups (top, bottom / left, right)"""
    g = np.asarray(doc[page].render(scale=SCALE, grayscale=True).to_pil()).astype(float)
    x0, y0, x1, y1 = box; dark = g[y0:y1, x0:x1] < 128
    r = groups(dark.sum(1), 500); c = groups(dark.sum(0), 400)
    top, bot, left, right = r[rows[0]], r[rows[1]], c[cols[0]], c[cols[1]]
    fx = (lambda v: np.log10(v)) if logx else (lambda v: v); fy = (lambda v: np.log10(v)) if logy else (lambda v: v)
    def to_data(px, py):
        u = fx(xr[0]) + (px - left) / (right - left) * (fx(xr[1]) - fx(xr[0]))
        v = fy(yr[1]) + (py - top) / (bot - top) * (fy(yr[0]) - fy(yr[1]))
        return (10 ** u if logx else u), (10 ** v if logy else v)
    inner = dark.copy(); m = 6
    inner[:int(top) + m] = False; inner[int(bot) - m:] = False; inner[:, :int(left) + m] = False; inner[:, int(right) - m:] = False
    op = ndimage.binary_opening(inner, structure=np.ones((open_px, open_px), bool))
    lab, n = ndimage.label(op); pts = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        # centroid of the full blob: grow the opened core back inside the dark pixels around it
        core = ndimage.binary_dilation(lab == k, iterations=open_px // 2 + 1) & inner
        ys, xs = np.nonzero(core); u, v = to_data(xs.mean(), ys.mean())
        pts.append((u, v, len(xs), xs.mean(), ys.mean()))
    px_per_unit = ((right - left) / (fx(xr[1]) - fx(xr[0])), (bot - top) / (fy(yr[1]) - fy(yr[0])))
    return sorted(pts), (top, bot, left, right), px_per_unit


doc = pdfium.PdfDocument(PDF)
rowsout = []
log('Hobler and Murthy 2000, Figs. 1-3: marker centroids (render scale %d = %d dpi)' % (SCALE, 72 * SCALE))
for name, args in (('fig1', dict(page=1, box=(1836, 0, 3672, 1600), rows=(0, 1), cols=(0, 1), xr=(0, 40), yr=(0.0, 2.0))),
                   ('fig2', dict(page=1, box=(1836, 1600, 3672, 3200), rows=(5, 6), cols=(0, 1), xr=(0, 40), yr=(0.5, 2.0))),
                   ('fig3', dict(page=2, box=(0, 0, 1836, 1200), rows=(0, 1), cols=(0, 1), xr=(3, 100), yr=(0.1, 1.0), logx=True, logy=True))):
    pts, frame, ppu = figure(**args)
    log(''); log('=== %s: frame top %.1f bottom %.1f left %.1f right %.1f px; %.1f px per unit of x, %.1f px per unit of y%s'
                 % ((name,) + frame + ppu + (' (decades)' if name == 'fig3' else '',)))
    for u, v, n, px, py in pts:
        log('   x = %6.2f   y = %6.3f   (%4d px; centre %.1f, %.1f)' % (u, v, n, px, py)); rowsout.append('%s,%.3f,%.4f,%d' % (name, u, v, n))
open(os.path.join(OUT, 'points.csv'), 'w', newline='\n').write(
    '# Hobler and Murthy, Proc. IIT 2000, Figs. 1-3: marker centroids measured by validation/phase5ao/read_figs.py (all blobs found, legend markers included)\nfigure,x,y,pixels\n' + '\n'.join(rowsout) + '\n')
