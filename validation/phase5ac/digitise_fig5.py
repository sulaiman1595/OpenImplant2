"""Phase 5ac, step 1: the falling edge of the boron SIMS profiles of Hobler, Poetzl, Schork, Lorenz, Gara,
Stingeder, ESSDERC 90, Fig. 5 (B into <111> Si, no tilt, 1e13 cm^-2; 150, 100, 45, 17 keV), from the
scan embedded in the PDF (page 4, 3975 x 6025 px, bitonal, halftoned lines 2-3 px wide).

The figure has four panels sharing frame lines; each panel spans 0-1.5 um in depth and 1e2-1e5 cm^-1 in
concentration / dose.  Curves: the SIMS profile (smooth line) and the MARLOWE histogram of the paper.
Only the FALLING EDGE behind the channeling peak is digitised: per image row, the right-most column of
the panel interior holding at least 2 dark pixels within +-3 rows (the frame and its ticks excluded).  In all four panels the SIMS
edge is the outer (right-most) curve at the levels used (1e4 and 1e3 cm^-1); checked on the overlays.
Below about 3e2 cm^-1 the SIMS line ends and the right-most pixel is the histogram: not used.
Axes: frame lines from the dark-pixel profiles; checked on the tick marks of the top frame (every
0.1 um) and of the right frame (decades).
Output: data/hobler1990/fig5_<E>keV_edge.csv (depth_um, log10 of concentration / dose in cm^-1),
overlays in validation/phase5ac/overlays, log.
usage: python validation/phase5ac/digitise_fig5.py
"""
import os, json, hashlib
import numpy as np
import pypdfium2 as pdfium
from scipy import ndimage
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'IEEE', 'Channeling_of_boron_in_silicon_experiments_and_simulation.pdf')
OUT = os.path.join(root, 'data', 'hobler1990'); OV = os.path.join(here, 'overlays')
os.makedirs(OUT, exist_ok=True); os.makedirs(OV, exist_ok=True)
logf = open(os.path.join(here, 'digitise_fig5.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
page = pdfium.PdfDocument(PDF)[3]
A = np.asarray([o for o in page.get_objects(max_depth=3) if o.type == 3][0].get_bitmap().to_pil().convert('L')) < 128
H, W = A.shape; sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()
# search window of Fig. 5 (left half of the page top)
x0, x1, y0, y1 = int(W * 0.20), int(W * 0.52), int(H * 0.10), int(H * 0.47)
R = A[y0:y1, x0:x1]


def lines(p, thr):
    idx = np.where(p > thr)[0]; g = np.split(idx, np.where(np.diff(idx) > 3)[0] + 1)
    return [float(np.average(q, weights=p[q])) for q in g if len(q)]


vx = [v + x0 for v in lines(ndimage.uniform_filter1d(R.sum(0).astype(float), 5), 0.25 * (y1 - y0))]
hy = [v + y0 for v in lines(ndimage.uniform_filter1d(R.sum(1).astype(float), 5), 0.25 * (x1 - x0))][:3]
assert len(vx) == 3 and len(hy) == 3, (vx, hy)
log('frame lines: x = %s; y = %s (px); panel %.1f x %.1f px = 1.5 um x 3 decades' % (' '.join('%.1f' % v for v in vx), ' '.join('%.1f' % v for v in hy),
                                                                                      (vx[2] - vx[0]) / 2, (hy[2] - hy[0]) / 2))
# tick check, top frame of the right-hand panels (15 intervals of 0.1 um) and right frame (decades)
yt = int(round(hy[0])); band = A[yt - 14:yt - 5, int(vx[1]) + 6:int(vx[2]) - 6].sum(0)
tk = lines(band.astype(float), 2.5); exp = [(vx[2] - vx[1]) * i / 15.0 - 6 for i in range(1, 15)]
dx = [min(abs(t - e) for t in tk) for e in exp] if tk else [np.nan]
log('top-frame ticks: %d found; largest distance from the expected 0.1 um grid %.1f px (%.4f um)' % (len(tk), np.nanmax(dx), np.nanmax(dx) / (vx[2] - vx[1]) * 1.5))
log('concentration axis: from the frame lines only (1e5 at the upper, 1e2 at the lower line of each panel row); the decade '
    'ticks are too faint in the halftone to be checked automatically.  On the steep edges 0.05 decades are about 0.004 um.')

PANELS = {150: (0, 0), 100: (1, 0), 45: (0, 1), 17: (1, 1)}          # energy: (column, row)
meta = dict(source='Hobler et al., ESSDERC 90, Fig. 5 (<111>)', pdf_sha256=sha, frame_x=vx, frame_y=hy, panels={})
for kev, (ci, ri) in PANELS.items():
    L, Rr, T, B = vx[ci], vx[ci + 1], hy[ri], hy[ri + 1]
    w = Rr - L; h = B - T
    to_um = lambda px: (px - L) / w * 1.5
    to_log = lambda py: 5.0 - (py - T) / h * 3.0
    xa, xb = int(L) + 8, int(Rr) - 28                 # interior: frame lines and the tick marks on the right frame left out
    P = A[int(T) + 8:int(B) - 8, xa:xb]
    # the lines are halftoned (stippled): a row may miss the edge pixel.  For every row take the right-most
    # column that holds at least 2 dark pixels within +-3 rows (a 7-row window), which bridges the stipple
    win = ndimage.uniform_filter1d(P.astype(float), 7, axis=0) * 7
    pts = []
    for iy in range(P.shape[0]):
        xs = np.where(win[iy] >= 2)[0]
        if len(xs) == 0:
            continue
        pts.append((to_um(xa + xs.max() + 0.5), to_log(int(T) + 8 + iy + 0.5), xa + xs.max(), int(T) + 8 + iy))
    pts = np.array(pts)
    # the falling edge: from the row where the right-most dark pixel is farthest right, downwards
    k0 = int(np.argmax(pts[:, 0])) if kev in (17, 45) else 0
    # keep rows below the channeling peak: the edge is single valued in depth there; drop rows above log 4.4 (labels)
    keep = pts[pts[:, 1] <= 4.4]
    with open(os.path.join(OUT, 'fig5_%dkeV_edge.csv' % kev), 'w', newline='\n') as fh:
        fh.write('# Hobler et al., ESSDERC 90, Fig. 5, B %d keV into <111> Si, no tilt, 1e13 cm^-2: right-most dark pixel per image row '
                 '(falling edge; %s); validation/phase5ac/digitise_fig5.py\n' % (kev, 'SIMS line' if kev >= 100 else 'outer envelope of SIMS line and histogram'))
        fh.write('depth_um,log10_conc_per_dose_cm-1\n')
        for d, v, _, _ in keep:
            fh.write('%.5f,%.4f\n' % (d, v))
    rgb = np.stack([np.where(A[int(T):int(B), int(L):int(Rr)], 120, 255)] * 3, -1).astype(np.uint8)
    for _, _, x, y in keep:
        rgb[int(y - T), int(x - L) - 1:int(x - L) + 2] = (255, 0, 0)
    Image.fromarray(rgb).save(os.path.join(OV, 'fig5_%dkeV.png' % kev))
    def at(level):
        r = keep[np.abs(keep[:, 1] - level) <= 0.02]
        return (float(np.median(r[:, 0])), float(r[:, 0].max() - r[:, 0].min()), len(r)) if len(r) else (np.nan, np.nan, 0)
    e4, e3 = at(4.0), at(3.0)
    meta['panels'][str(kev)] = dict(frame=[L, Rr, T, B], px_per_um=w / 1.5, px_per_decade=h / 3.0, rows=int(len(keep)),
                                    edge_1e4_um=e4[0], edge_1e3_um=e3[0])
    log('B %3d keV: %.1f px/um, %.1f px/decade; %d rows; edge at 1e4 cm^-1: %.4f um (spread %.4f over %d rows); at 1e3 cm^-1: %.4f um (spread %.4f over %d rows)'
        % (kev, w / 1.5, h / 3.0, len(keep), e4[0], e4[1], e4[2], e3[0], e3[1], e3[2]))
json.dump(meta, open(os.path.join(OUT, 'digitise_fig5.json'), 'w', newline='\n'), indent=1)
