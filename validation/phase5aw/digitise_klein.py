"""Phase 5aw: read the SIMS curves of Klein, Park, Tasch, IEDM 1990, Figs. 3 and 4 (boron 15 and 35 keV, 1e13 cm^-2, (100) Si,
tilt 0, 4, 9 deg at rotation 0 and 30 deg) at fixed concentration levels.
The SIMS curves are chains of open diamonds (thick bands), the paper's own simulation thin lines.  Method: page 3 of the
PDF at 400 dpi; mask of the diamonds (their small enclosed holes filled, then opening 7 x 7: lines thinner than 7 px vanish); for each
level the mask is scanned along the level's line (slightly inclined: the scan is skewed, so the level row is interpolated
between the tick marks of the left and the right axis, and the depth zero follows the left frame line); each run of the
band along the line is one crossing: centre and half width.  Crossings beyond the profile maximum, in order of depth,
are the curves of 9, 4 and 0 deg tilt (the order the figure labels show); where two curves run together, one wide run
is returned for both.
usage: python validation/phase5aw/digitise_klein.py     (writes data/klein1990/crossings.csv, digitise_klein.log, runs/mask_*.png)
"""
import os, sys
import numpy as np
import pypdfium2 as pdfium
from PIL import Image
from scipy import ndimage
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'IEEE', 'monte carlo klien park et all .pdf'); OUT = os.path.join(root, 'data', 'klein1990'); os.makedirs(OUT, exist_ok=True)
os.makedirs(os.path.join(here, 'runs'), exist_ok=True)
logf = open(os.path.join(here, 'digitise_klein.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')

# calibration, pixels of the 400 dpi page image (found from the frame lines and major ticks; see the log of the search in
# VALIDATION.md): rows of the decade ticks 1e18, 1e17, 1e16 on the left and on the right axis and of the bottom frame (1e15);
# columns of the depth ticks on the bottom axis of the lower panel (the upper panel shares it), with the row they were read at
PAN = {'fig3a': dict(kev=15, rot=0, left=694, right=1584, top=444, yl=(505.0, 713.5, 918.5, 1122.0), yr=(502.5, 709.5, 916.0, 1119.5),
                     xt={100: 952.0, 200: 1207.5, 300: 1463.5}, xrow=1122),
       'fig3b': dict(kev=15, rot=30, left=702, right=1593, top=1122, yl=(1186.0, 1390.5, 1598.5, 1798.5), yr=(1184.0, 1388.0, 1594.5, 1796.5),
                     xt={100: 959.5, 200: 1215.5, 300: 1470.5}, xrow=1798),
       'fig4a': dict(kev=35, rot=0, left=1970, right=2857, top=429, yl=(491.5, 702.5, 904.5, 1111.0), yr=(485.5, 695.0, 898.5, 1105.0),
                     xt={100: 2135.0, 200: 2297.0, 300: 2459.5, 400: 2621.0, 500: 2784.2}, xrow=1111),
       'fig4b': dict(kev=35, rot=30, left=1980, right=2866, top=1111, yl=(1174.5, 1378.5, 1585.5, 1787.7), yr=(1168.5, 1373.5, 1581.0, 1783.1),
                     xt={100: 2145.5, 200: 2307.0, 300: 2468.5, 400: 2631.0, 500: 2793.5}, xrow=1786)}
KX = 7.5 / 676.0                    # skew: columns move by this much per row (100 nm tick of fig3a against fig3b)
LEVELS = (17.0, 16.5, 16.0)          # below 1e16 the curves run into the noise floor of the SIMS
FALL = {15: 100.0, 35: 170.0}       # nm: crossings beyond this depth are on the falling side (the maxima lie at 40-90 and 100-150 nm)
# rectangles (depth nm, depth nm, log10 C, log10 C) where the mask holds a tilt label or an arrow / ellipse fragment, not a curve
# (seen on runs/mask_*.png)
ARTEFACT = {'fig3a': [(276, 300, 16.9, 17.25)], 'fig3b': [(276, 300, 16.9, 17.25)], 'fig4a': [(255, 285, 15.85, 16.15)], 'fig4b': [(392, 410, 15.9, 16.1)]}


def row_of(p, logc, col):
    dec = np.array([18.0, 17.0, 16.0, 15.0])
    rl = np.interp(-logc, -dec, p['yl']); rr = np.interp(-logc, -dec, p['yr'])
    return rl + (rr - rl) * (col - p['left']) / (p['right'] - p['left'])


def depth_of(p, col, row):
    ks = sorted(p['xt']); cols = np.array([p['xt'][k] for k in ks]) + KX * (row - p['xrow'])
    a, b = np.polyfit(cols, ks, 1)
    return a * col + b


if __name__ == "__main__":
    g = np.asarray(pdfium.PdfDocument(PDF)[2].render(scale=400 / 72, grayscale=True).to_pil()) < 128
    # the diamonds are hollow: fill the small enclosed holes (under 200 px; larger enclosed areas are regions between
    # curves), then remove everything thinner than 7 px (lines, text strokes, ticks)
    holes = ndimage.binary_fill_holes(g) & ~g
    lab, n = ndimage.label(holes); size = ndimage.sum(holes, lab, np.arange(1, n + 1))
    small = np.isin(lab, np.flatnonzero(size < 200) + 1)
    band = ndimage.binary_opening(g | small, structure=np.ones((7, 7), bool))
    rows = ['figure,kev,rotation_deg,tilt_deg,log10_conc,depth_nm,half_width_nm,merged_4_and_9']
    log('Klein, Park, Tasch (IEDM 1990), Figs. 3, 4: crossings of the SIMS bands with fixed levels (400 dpi; 1 px = 0.39 nm (15 keV) or 0.62 nm (35 keV), 0.005 decades)')
    for name, p in PAN.items():
        x0 = int(p['left']) + 12; x1 = int(p['right']) - 10
        Image.fromarray((~band[int(p['top']):int(p['yl'][3]) + 5, int(p['left']) - 5:int(p['right']) + 5]).astype(np.uint8) * 255).save(os.path.join(here, 'runs', 'mask_%s.png' % name))
        log(''); log('=== %s: boron %d keV, rotation %d deg' % (name, p['kev'], p['rot']))
        for L in LEVELS:
            cols = np.arange(x0, x1); r = np.round(row_of(p, L, cols)).astype(int)
            on = band[r, cols] | band[r - 1, cols] | band[r + 1, cols]
            idx = np.flatnonzero(np.diff(np.concatenate(([0], on.view(np.int8), [0]))))
            runs = [[cols[a], cols[b - 1]] for a, b in zip(idx[::2], idx[1::2]) if b - a >= 4]
            merged = []
            for q in runs:                                  # single diamonds of one sparse chain: join runs closer than 12 px
                if merged and q[0] - merged[-1][1] <= 12:
                    merged[-1][1] = q[1]
                else:
                    merged.append(q)
            runs = merged
            out = []
            for a, b in runs:
                c = 0.5 * (a + b); rr = float(row_of(p, L, c)); out.append((depth_of(p, c, rr), 0.5 * (depth_of(p, b, rr) - depth_of(p, a, rr))))
            fall = [q for q in out if q[0] > FALL[p['kev']] and not any(a <= q[0] <= b and c <= L <= d for a, b, c, d in ARTEFACT[name])]
            if len(fall) == 3:
                tag = dict(zip((9, 4, 0), fall))
            elif len(fall) == 2:                            # the 4 and 9 deg curves run together: one wide band for both
                tag = {9: fall[0], 4: fall[0], 0: fall[1]}
            else:
                tag = {}
            log('   10^%.1f: ' % L + ('NOT ASSIGNED (%d runs): ' % len(fall) if not tag else '') + ' | '.join('%.1f +- %.1f nm' % q for q in fall)
                + ('   (4 and 9 deg merged)' if len(fall) == 2 else ''))
            for tilt, (dpt, hw) in tag.items():
                rows.append('%s,%d,%d,%d,%.1f,%.2f,%.2f,%d' % (name, p['kev'], p['rot'], tilt, L, dpt, hw, int(len(fall) == 2 and tilt != 0)))
    open(os.path.join(OUT, 'crossings.csv'), 'w', newline='\n').write(
        '# Klein, Park, Tasch, IEDM 1990, pp. 745-748, Figs. 3 and 4: depth at which each SIMS curve falls through the level (centre and half width of the band of symbols; merged = the 4 and 9 deg curves are one band there), validation/phase5aw/digitise_klein.py\n' + '\n'.join(rows) + '\n')
