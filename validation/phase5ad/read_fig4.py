"""Phase 5ad, step 1: Hobler et al., ESSDERC 90, Fig. 4 (B 150 keV into <111> Si at tilts 0, 0.4, 0.8, 1.2 deg):
the SIMS line (smooth) read at two depths, 0.50 um (the shoulder) and 0.85 um (the channeling peak region).

The scan (page 3, 3975 x 6025 px) is cropped to the figure; the frame lines give the axes (each panel 1.5 um
wide and 3 decades high, 1e5 at its upper and 1e2 at its lower line, as in Fig. 6 / Phase 5o).  At each depth
the SIMS line is the dark run nearest to a position picked by eye on the enlarged figure (listed below; the
other dark runs in the column belong to the MARLOWE staircase); its centre is averaged over the columns within
+-4 px (0.012 um) of the depth.  The log prints the picked and the found positions.
Output: data/hobler1990/fig4_tilt_points.csv, overlay validation/phase5ad/fig4_overlay.png.
usage: python validation/phase5ad/read_fig4.py
"""
import os, hashlib
import numpy as np
import pypdfium2 as pdfium
from scipy import ndimage
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'IEEE', 'Channeling_of_boron_in_silicon_experiments_and_simulation.pdf')
logf = open(os.path.join(here, 'read_fig4.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
img = [o for o in pdfium.PdfDocument(PDF)[2].get_objects(max_depth=3) if o.type == 3][0].get_bitmap().to_pil().convert('L')
W, H = img.size; X0, Y0 = int(W * 0.58), int(H * 0.14)
A = np.asarray(img.crop((X0, Y0, int(W * 0.90), int(H * 0.40)))) < 128
h, w = A.shape


def lines(p, thr):
    idx = np.where(p > thr)[0]; g = np.split(idx, np.where(np.diff(idx) > 3)[0] + 1)
    return [float(np.average(q, weights=p[q])) for q in g if len(q)]


px = ndimage.uniform_filter1d(A.sum(0).astype(float), 5); py = ndimage.uniform_filter1d(A.sum(1).astype(float), 5)
def near(p, guess, half=25):
    """frame line = centre of gravity of the dark-pixel profile within +-half px of where the line is seen on the figure
    (the frame is halftoned in this scan and too faint for a global threshold)"""
    i = np.arange(int(guess) - half, int(guess) + half + 1); q = p[i] - np.median(p[i]); q[q < 0.5 * q.max()] = 0.0
    return float(np.average(i, weights=q))
vx = [near(px, g) for g in (121, 622, 1125)]; hy = [near(py, g) for g in (135, 812, 1491)]
log('frame lines in the crop: x = %s; y = %s; panel %.1f x %.1f px' % (' '.join('%.1f' % v for v in vx), ' '.join('%.1f' % v for v in hy), (vx[2] - vx[0]) / 2, (hy[2] - hy[0]) / 2))
# tilt: (column, row), picked y (crop px) of the SIMS line at 0.50 um and at 0.85 um
PICK = {0.0: ((0, 0), 378, 250), 0.4: ((1, 0), 362, 268), 0.8: ((0, 1), 975, 970), 1.2: ((1, 1), 945, 1012)}
rgb = np.stack([np.where(A, 110, 255)] * 3, -1).astype(np.uint8)
rows = []
for tilt, ((ci, ri), y50, y85) in PICK.items():
    L, R, T, B = vx[ci], vx[ci + 1], hy[ri], hy[ri + 1]
    out = []
    for depth, ypick in ((0.50, y50), (0.85, y85)):
        xc = L + depth / 1.5 * (R - L); ys = []
        for x in range(int(round(xc)) - 4, int(round(xc)) + 5):
            col = np.where(A[int(T) + 6:int(B) - 6, x])[0] + int(T) + 6
            if len(col) == 0:
                continue
            runs = np.split(col, np.where(np.diff(col) > 1)[0] + 1)
            best = min(runs, key=lambda r: abs(r.mean() - ypick))
            if abs(best.mean() - ypick) <= 14 and len(best) <= 12:
                ys.append(best.mean()); rgb[int(best.mean()) - 1:int(best.mean()) + 2, x] = (255, 0, 0)
        y = float(np.mean(ys)); v = 5.0 - (y - T) / (B - T) * 3.0
        out.append((depth, v, y, ypick, len(ys), float(np.std(ys))))
    log('tilt %.1f deg: ' % tilt + '; '.join('%.2f um: picked y %d, found %.1f (%d columns, spread %.1f px) -> log10 C/dose = %.3f' % (d, yp, y, n, sp, v)
                                             for d, v, y, yp, n, sp in out) + ' | R = log10[C(0.85) / C(0.50)] = %+.3f' % (out[1][1] - out[0][1]))
    rows.append((tilt, out[0][1], out[1][1]))
Image.fromarray(rgb).save(os.path.join(here, 'fig4_overlay.png'))
sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()
with open(os.path.join(root, 'data', 'hobler1990', 'fig4_tilt_points.csv'), 'w', newline='\n') as fh:
    fh.write('# Hobler et al., ESSDERC 90, Fig. 4: B 150 keV into <111> Si, 1e13 cm^-2, SIMS line read at 0.50 and 0.85 um; validation/phase5ad/read_fig4.py; pdf sha256 %s\n' % sha)
    fh.write('# reading uncertainty about 0.03 decades per value (line width 6 px = 0.027 decades; position picked by eye, refined on the pixels)\n')
    fh.write('tilt_deg,log10_conc_per_dose_at_0.50um,log10_conc_per_dose_at_0.85um\n')
    for t, a, b in rows:
        fh.write('%.1f,%.3f,%.3f\n' % (t, a, b))
