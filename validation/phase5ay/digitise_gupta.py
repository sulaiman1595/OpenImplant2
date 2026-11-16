"""Phase 5ay: Gupta et al., Mat. Res. Soc. Symp. Proc. 235, 203 (1992), Fig. 3(a): SIMS boron profiles of BF2 35 keV at
1e13, 1e14, 8e15 cm^-2, tilt / rotation 0 / 0 (solid) and 8 / 30 (dotted).  Reads the depth at which each curve falls through
fixed concentration levels.  The axes are calibrated from the tick marks (found here); the curve crossing a level is
found as the dark pixels on the level row inside a column window.  The WINDOWS below are the assignment of crossings to
curves, made by eye on enlarged crops (runs/zoom_*.png) BEFORE any simulation; the overlay runs/overlay_fig3a.png is for checking.
Levels left out on purpose: those inside the label circles, those in the SIMS noise, and 1e17 for the two 0 / 0 curves of
1e13 and 1e14 (they run together there).
The PDF is refs/uploaded_2026-11-16/Gupta1992_MRS235_203_BF2_tilt_rotation.pdf (supplied by the user; not in git).
usage: python validation/phase5ay/digitise_gupta.py   -> data/gupta1992/fig3a_crossings.csv, digitise_gupta.log
"""
import os
import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
from scipy import ndimage
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'uploaded_2026-11-16', 'Gupta1992_MRS235_203_BF2_tilt_rotation.pdf')
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
BOX = (1000, 800, 2640, 2000)                       # Fig. 3(a) on page 208 (PDF page 6) at 600 dpi
# (dose, tilt, rotation, log10 level): (first column, last column, kind).  kind: 'line' = dark pixels on the level row;
# 'dots' = dotted curve, rows +-3; 'hidden' = the dotted curve is under a solid one there: the window is the bracket
# between the last dot seen above the level and the first below it.
WINDOWS = {
    ('8e15', 0, 0, 20.5): (560, 585, 'line'), ('8e15', 0, 0, 20.0): (603, 621, 'line'), ('8e15', 0, 0, 19.5): (640, 655, 'line'),
    ('8e15', 0, 0, 19.0): (676, 694, 'line'), ('8e15', 0, 0, 18.5): (731, 742, 'line'), ('8e15', 0, 0, 18.0): (830, 850, 'line'),
    ('8e15', 8, 30, 18.5): (719, 730, 'dots'), ('8e15', 8, 30, 18.0): (772, 794, 'dots'),
    ('1e14', 0, 0, 18.5): (615, 633, 'line'), ('1e14', 0, 0, 18.0): (733, 750, 'line'), ('1e14', 0, 0, 17.5): (870, 906, 'line'),
    ('1e14', 8, 30, 18.5): (587, 599, 'dots'), ('1e14', 8, 30, 18.0): (650, 667, 'dots'), ('1e14', 8, 30, 17.5): (713, 762, 'hidden'),
    ('1e14', 8, 30, 17.0): (866, 878, 'dots'),
    ('1e13', 0, 0, 17.5): (745, 793, 'line'),
    ('1e13', 8, 30, 17.5): (606, 617, 'dots'), ('1e13', 8, 30, 17.0): (697, 710, 'dots'), ('1e13', 8, 30, 16.5): (786, 828, 'dots'),
}
# maxima of the three 0 / 0 curves: (columns, rows) searched in the mask of thick strokes
PEAKS = {'8e15': ((360, 560), (122, 250)), '1e14': ((340, 440), (380, 520)), '1e13': ((380, 480), (592, 650))}
logf = open(os.path.join(here, 'digitise_gupta.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')


def groups(idx):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= 1:
            out[-1].append(i)
        else:
            out.append([i])
    return [0.5 * (g[0] + g[-1]) for g in out]


def runlen(v):
    n = 0
    for q in v:
        if not q:
            break
        n += 1
    return n


g = np.asarray(pdfium.PdfDocument(PDF)[5].render(scale=600 / 72, grayscale=True).to_pil().crop(BOX)); dark = g < 128
rows = np.flatnonzero(dark.sum(1) > 900); cols = np.flatnonzero(dark.sum(0) > 700)
top, bot = groups(rows); left, right = groups(cols)
log('frame: rows %.1f / %.1f, columns %.1f / %.1f' % (top, bot, left, right))
il, ir, it, ib = int(left) + 5, int(right) - 5, int(top) + 5, int(bot) - 5
yl = groups([r for r in range(it, ib) if runlen(dark[r, il:]) >= 30]); yr = groups([r for r in range(it, ib) if 30 <= runlen(dark[r, ir::-1]) < 45])
xb = groups([c for c in range(il, ir) if 30 <= runlen(dark[ib::-1, c]) < 60])
log('major ticks, left axis (1e21 ... 1e16): %s' % yl); log('major ticks, right axis: %s' % yr); log('major ticks, bottom axis (500 ... 2500 A): %s' % xb)
assert len(yl) == 6 and len(yr) == 6 and len(xb) == 5
DEC = np.array([21.0, 20.0, 19.0, 18.0, 17.0, 16.0]); yl = np.array(yl); yr = np.array(yr)
log('decade spacing left %.1f, right %.1f px; 1e15 extrapolated to row %.1f (frame bottom %.1f)' % (np.mean(np.diff(yl)), np.mean(np.diff(yr)), yl[-1] + np.mean(np.diff(yl)), bot))
XA, XB = np.polyfit([500.0, 1000.0, 1500.0, 2000.0, 2500.0], xb, 1)
log('depth axis: %.4f px per A, zero at column %.1f (left frame edge %.1f: %.0f A apart, the uncertainty of the depth origin); tick residuals %s px'
    % (XA, XB, left, (left - XB) / XA, np.round(np.polyval([XA, XB], [500, 1000, 1500, 2000, 2500]) - np.array(xb), 1)))
SKEW = (yr[0] - yl[0]) / (ir - il)                                  # rows per column (the scan is slightly rotated)
def row_of(L, col):
    return np.interp(-L, -DEC, yl) + SKEW * (col - il)
def depth_of(col, row):
    return (col + SKEW * (row - bot) - XB) / XA                  # same rotation applied to the columns
def level_of(row, col):
    r = row - SKEW * (col - il)
    return float(np.interp(r, yl, DEC)) if r >= yl[0] else float(21.0 + (yl[0] - r) / np.mean(np.diff(yl)))   # above 1e21: extrapolated

rgb = Image.fromarray(g).convert('RGB'); dr = ImageDraw.Draw(rgb); out = []
COL = {'8e15': (220, 0, 0), '1e14': (0, 150, 0), '1e13': (0, 0, 230)}
log(''); log('crossings: dose, tilt / rotation, level, depth (A), half width (A), kind')
for (dose, tilt, rot, L), (c0, c1, kind) in WINDOWS.items():
    cc = np.arange(c0, c1 + 1); rr = np.round(row_of(L, cc)).astype(int)
    if kind == 'hidden':
        lo, hi = c0, c1
    else:
        pad = 3 if kind == 'dots' else 0
        hit = np.array([dark[r - pad:r + pad + 1, c].any() for r, c in zip(rr, cc)]); assert hit.any(), (dose, tilt, rot, L)
        lo, hi = cc[hit][0], cc[hit][-1]
    cen = 0.5 * (lo + hi); r = float(row_of(L, cen)); d = depth_of(cen, r); hw = max(0.5 * (hi - lo), 4.0) / XA
    out.append((dose, tilt, rot, L, d, hw, kind)); log('   %s  %d / %-2d  10^%.1f  %7.1f  %5.1f  %s' % (dose, tilt, rot, L, d, hw, kind))
    dr.line((lo, r, hi, r), fill=COL[dose], width=2); dr.ellipse((cen - 9, r - 9, cen + 9, r + 9), outline=COL[dose], width=2)
    if tilt:
        dr.line((cen - 12, r - 12, cen + 12, r + 12), fill=COL[dose], width=1)          # stroke marks the 8 / 30 curves
thick = ndimage.binary_opening(dark, structure=np.ones((5, 5), bool)); peaks = {}
log(''); log('maxima of the 0 / 0 curves (top edge of the thick stroke + half its thickness)')
for dose, ((c0, c1), (r0, r1)) in PEAKS.items():
    best = None
    for c in range(c0, c1):
        q = np.flatnonzero(thick[r0:r1, c])
        if len(q) and (best is None or r0 + q[0] < best[0]):
            best = (r0 + q[0], c)
    r, c = best[0] + 3.0, best[1]; peaks[dose] = (level_of(r, c), depth_of(c, r))
    log('   %s: 10^%.2f = %.2e cm^-3 at about %.0f A' % (dose, peaks[dose][0], 10 ** peaks[dose][0], peaks[dose][1]))
    dr.rectangle((c - 8, r - 8, c + 8, r + 8), outline=COL[dose], width=2)
rgb.save(os.path.join(RUNS, 'overlay_fig3a.png'))
for name, box in (('zoom_A', (300, 90, 800, 500)), ('zoom_B', (480, 480, 900, 800)), ('zoom_C', (780, 480, 1200, 930))):
    rgb.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.LANCZOS).save(os.path.join(RUNS, name + '.png'))
os.makedirs(os.path.join(root, 'data', 'gupta1992'), exist_ok=True)
with open(os.path.join(root, 'data', 'gupta1992', 'fig3a_crossings.csv'), 'w', newline='\n') as f:
    f.write('# Gupta et al., MRS Symp. Proc. 235, 203 (1992), Fig. 3(a): BF2 35 keV, SIMS boron; depth (A, from the surface) at which each curve falls through the level; half width of the reading; kind: line / dots / hidden (dotted curve under a solid one: bracket). validation/phase5ay/digitise_gupta.py\n')
    f.write('dose,tilt_deg,rotation_deg,log10_conc,depth_A,half_width_A,kind\n')
    for o in out:
        f.write('%s,%d,%d,%.1f,%.1f,%.1f,%s\n' % o)
    f.write('# maxima of the 0 / 0 curves: dose, log10 concentration, depth A\n')
    for dose, (L, d) in peaks.items():
        f.write('#peak,%s,%.2f,%.0f\n' % (dose, L, d))
log(''); log('written data/gupta1992/fig3a_crossings.csv (%d crossings), runs/overlay_fig3a.png, runs/zoom_A/B/C.png' % len(out))
