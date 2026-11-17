"""Phase 5bm, step 1: what can be read from Yang et al., IEEE Trans. Semicond. Manuf. 9, 49 (1996), Fig. 7(b), (c)
(arsenic on axis, dose series at 50 and 180 keV; dotted = SIMS, solid = UT-MARLOWE).
The dotted SIMS curves CANNOT be read curve by curve: in the tails the four to six curves lie on top of each other and
under the solid lines; near the peaks the solid lines hide them.  What is read here is the BAND of the SIMS dots in the
channeling tail at fixed depths: all free dots (connected ink of at most 16 px in a 6 x 6 px box, not touching a line)
in a window of +-2 % of the depth axis; split into an upper cluster and a lower one where the largest gap between dot
heights exceeds 0.12 decades (the lower one is then the 1e13 curve, which the figure shows below the rest); band = lowest
to highest dot of the upper cluster.  Dots hidden under the solid lines are missed, so the band can be too narrow by the
line width (about 0.03 decades) at either side.
Axes: frame lines; depth 0 to 0.5 um (b) / 1.5 um (c); 1e15 at the bottom frame line, 1e22 at the top one (checked on the
decade ticks of the left frame: logged).
Output: data/yang1996/fig7_bands.csv, overlay validation/phase5bm/overlay_fig7<panel>.png, log.
usage: python validation/phase5bm/read_bands.py
"""
import os, hashlib
import numpy as np
import pypdfium2 as pdfium
from scipy import ndimage
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'uploaded_2026-11-16', 'Yang1996_IEEE_TSM9_49_arsenic_Monte_Carlo.pdf')
logf = open(os.path.join(here, 'read_bands.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
log('PDF sha256 %s' % hashlib.sha256(open(PDF, 'rb').read()).hexdigest())
pg = pdfium.PdfDocument(PDF)[7]; A = np.asarray([o for o in pg.get_objects() if o.type == 3][0].get_bitmap().to_pil().convert('L')) < 128
def runs(idx, gap=3):
    idx = np.asarray(idx)
    if len(idx) == 0: return []
    g = np.split(idx, np.where(np.diff(idx) > gap)[0] + 1); return [(int(q[0]), int(q[-1])) for q in g]
PAN = {'b': dict(win=(450, 1420, 1200, 1980), xmax=0.5, kev=50, depths=(0.20, 0.25, 0.30, 0.35, 0.40)),
       'c': dict(win=(450, 1420, 2050, 2820), xmax=1.5, kev=180, depths=(0.50, 0.625, 0.75, 0.875, 1.00))}
rows = []
for name, P in PAN.items():
    x0, x1, y0, y1 = P['win']; R = A[y0:y1, x0:x1]
    rs = runs(np.where(R.sum(1) > 0.7 * 810)[0], 6); cs = runs(np.where(R.sum(0) > 0.6 * 620)[0], 6)
    yt, yb = y0 + np.mean(rs[0]), y0 + np.mean(rs[-1]); xl = x0 + np.mean(cs[0]); xr = x0 + np.mean(cs[-1]) if len(cs) > 1 and cs[-1][0] - cs[0][0] > 700 else xl + 812.5
    xi = int(round(xl)) + 3; rr = np.arange(int(yt) + 4, int(yb) - 3)
    ln = np.array([int(np.argmin(A[r, xi:xi + 60])) for r in rr]); tk = [np.mean(q) + int(yt) + 4 for q in runs(np.where(ln >= 0.7 * ln.max())[0], 1)]
    fy = lambda py: 15.0 + 7.0 * (yb - py) / (yb - yt); fx = lambda px: (px - xl) * P['xmax'] / (xr - xl)
    log('fig7(%s), As %d keV: frame x %.1f-%.1f, y %.1f-%.1f px; %.2f px per decade; long ticks of the left frame at log10 C = %s'
        % (name, P['kev'], xl, xr, yt, yb, (yb - yt) / 7.0, ' '.join('%.2f' % fy(t) for t in tk)))
    lab, n = ndimage.label(A[int(yt):int(yb), int(xl):int(xr)], structure=np.ones((3, 3))); sl = ndimage.find_objects(lab)
    area = ndimage.sum(A[int(yt):int(yb), int(xl):int(xr)], lab, range(1, n + 1)); dots = []
    for i, s in enumerate(sl):
        if area[i] <= 16 and s[0].stop - s[0].start <= 6 and s[1].stop - s[1].start <= 6 and area[i] >= 3:
            dots.append((0.5 * (s[1].start + s[1].stop) + int(xl), 0.5 * (s[0].start + s[0].stop) + int(yt)))
    dots = np.array(dots); dd, dc = fx(dots[:, 0]), fy(dots[:, 1])
    ov = np.full(A.shape + (3,), 255, np.uint8); ov[A] = (190, 190, 190); ov = Image.fromarray(ov[int(yt) - 10:int(yb) + 10, int(xl) - 10:int(xr) + 10]); ov = ov.resize((ov.size[0] * 2, ov.size[1] * 2), Image.NEAREST)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(ov); X = lambda um: 2 * (xl + um * (xr - xl) / P['xmax'] - int(xl) + 10); Y = lambda c: 2 * (yb - (c - 15.0) * (yb - yt) / 7.0 - int(yt) + 10)
    for x in P['depths']:
        w = 0.02 * P['xmax']; m = (np.abs(dd - x) <= w) & (dc < 18.2); c = np.sort(dc[m]); g = np.diff(c); lower = None; up = c
        if len(g) and g.max() > 0.12:
            k = int(np.argmax(g)); lower, up = c[:k + 1], c[k + 1:]
            if len(up) < 3: lower, up = None, c
        rows.append((P['kev'], x, len(up), up.min(), up.max(), (lower.min() if lower is not None else np.nan), (lower.max() if lower is not None else np.nan)))
        log('   depth %.3f um: %2d dots in the upper cluster, band 10^%.2f to 10^%.2f (width %.2f decades)%s'
            % (x, len(up), up.min(), up.max(), up.max() - up.min(), '' if lower is None else '; lower cluster (%d dots): 10^%.2f to 10^%.2f' % (len(lower), lower.min(), lower.max())))
        dr.rectangle((X(x - w), Y(up.max()), X(x + w), Y(up.min())), outline=(220, 0, 0), width=2)
        if lower is not None: dr.rectangle((X(x - w), Y(lower.max()), X(x + w), Y(lower.min())), outline=(0, 0, 220), width=2)
    for px, py in dots:
        dr.point((2 * (px - int(xl) + 10), 2 * (py - int(yt) + 10)), fill=(220, 0, 0))
    ov.save(os.path.join(here, 'overlay_fig7%s.png' % name))
np.savetxt(os.path.join(root, 'data', 'yang1996', 'fig7_bands.csv'), np.array(rows), fmt=['%d', '%.3f', '%d', '%.3f', '%.3f', '%.3f', '%.3f'], delimiter=',',
           header='Yang et al., IEEE TSM 9, 49 (1996), Fig. 7(b), (c): band of the free SIMS dots in the channeling tail (all doses of 1e14 and more together; lower cluster = 1e13 where separated); validation/phase5bm/read_bands.py\nenergy_keV,depth_um,n_dots,log10C_low,log10C_high,lower_cluster_low,lower_cluster_high')
