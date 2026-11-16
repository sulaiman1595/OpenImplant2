"""Phase 5ax: picture for inspection. Simulated profiles (lines; preset, oxide 10 A, divergence 0.25 deg) and the SIMS
crossings of Phase 5aw (bars = band half width) per panel.  Red 0 deg, green 4 deg, blue 9 deg.  -> runs/profiles.png
usage: python validation/phase5ax/plot_conditions.py   (after compare_conditions.py)
"""
import csv, os
import numpy as np
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
IONS = 409600; DOSE = 1e13; COL = {0: (220, 0, 0), 4: (0, 150, 0), 9: (0, 0, 230)}
rows = list(csv.DictReader(l for l in open(os.path.join(root, 'data', 'klein1990', 'crossings.csv')) if not l.startswith('#')))
W, H, m = 620, 440, 60; img = Image.new('RGB', (2 * W, 2 * H), 'white'); dr = ImageDraw.Draw(img)
for i, (kev, rot) in enumerate(((15, 0), (15, 30), (35, 0), (35, 30))):
    ox, oy = (i % 2) * W, (i // 2) * H; xmax = 400.0 if kev == 15 else 600.0; ylo, yhi = 15.0, 18.5
    X = lambda d: ox + m + (W - m - 15) * d / xmax
    Y = lambda L: oy + 25 + (H - 25 - 40) * (yhi - L) / (yhi - ylo)
    dr.rectangle((X(0), Y(yhi), X(xmax), Y(ylo)), outline='black')
    for L in (15, 16, 17, 18):
        dr.line((X(0), Y(L), X(xmax), Y(L)), fill=(200, 200, 200)); dr.text((ox + 8, Y(L) - 6), '1e%d' % L, fill='black')
    for d in range(0, int(xmax) + 1, 100):
        dr.line((X(d), Y(ylo), X(d), Y(ylo) + 5), fill='black'); dr.text((X(d) - 10, Y(ylo) + 8), '%d' % d, fill='black')
    dr.text((ox + m + 10, oy + 30), 'B %d keV, 1e13, rotation %d deg; depth (nm)' % (kev, rot), fill='black')
    binw = 25.0 if kev == 15 else 50.0; edges = np.arange(0.0, 9000.0 + binw, binw); c = 0.05 * (edges[:-1] + edges[1:])
    for tilt in (0, 4, 9):
        f = os.path.join(here, 'runs', 'B%d_t%d_r%d_ox10_div0.250.npz' % (kev, tilt, rot if tilt else 0))
        h = np.histogram(np.load(f)['x'], edges)[0] * DOSE / (IONS * binw * 1e-8)
        pts = [(X(a), Y(np.log10(b))) for a, b in zip(c, h) if b > 0 and a <= xmax and ylo <= np.log10(b) <= yhi]
        dr.line(pts, fill=COL[tilt], width=2)
    for r in rows:
        if int(r['kev']) == kev and int(r['rotation_deg']) == rot:
            d, hw, L, t = float(r['depth_nm']), float(r['half_width_nm']), float(r['log10_conc']), int(r['tilt_deg'])
            dr.line((X(d - hw), Y(L), X(d + hw), Y(L)), fill=COL[t], width=3); dr.ellipse((X(d) - 5, Y(L) - 5, X(d) + 5, Y(L) + 5), outline=COL[t], width=2)
img.save(os.path.join(here, 'runs', 'profiles.png')); print('written runs/profiles.png')
