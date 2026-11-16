"""Phase 5ba: picture for inspection.  Simulated arsenic profiles with the preset 'arsenic_weak' (lines) and the SIMS
readings of Yang 1992 Fig. 1 (marks; bars = half width).  Red tilt 0, green tilt 2 (three rotations), blue tilt 10 at
rotations 22 / 45, magenta tilt 10 at rotation 0.  -> runs/profiles.png      usage: python validation/phase5ba/plot_yang.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
IONS = 819200; DOSE = 1e14; BINW = {15: 50.0, 50: 100.0, 180: 200.0}; XMAX = {15: 2500.0, 50: 5000.0, 180: 12500.0}
COL = {'t0': (220, 0, 0), 't2': (0, 150, 0), 't10r': (0, 0, 230), 't10r0': (200, 0, 200)}
RUN = {'t0': ((0, 0),), 't2': ((2, 0), (2, 22), (2, 45)), 't10r0': ((10, 0),), 't10r': ((10, 22), (10, 45))}
W, H, m = 620, 470, 60; img = Image.new('RGB', (3 * W, H), 'white'); dr = ImageDraw.Draw(img); ylo, yhi = 15.5, 19.6
rows = [l.strip().split(',') for l in open(os.path.join(root, 'data', 'yang1992', 'fig1_crossings.csv')) if not l.startswith('#') and not l.startswith('kev')]
for i, kev in enumerate((15, 50, 180)):
    ox = i * W; X = lambda d: ox + m + (W - m - 15) * d / XMAX[kev]; Y = lambda L: 25 + (H - 25 - 40) * (yhi - L) / (yhi - ylo)
    dr.rectangle((X(0), Y(yhi), X(XMAX[kev]), Y(ylo)), outline='black')
    for L in (16, 17, 18, 19):
        dr.line((X(0), Y(L), X(XMAX[kev]), Y(L)), fill=(200, 200, 200)); dr.text((ox + 8, Y(L) - 6), '1e%d' % L, fill='black')
    for k in range(6):
        d = XMAX[kev] * k / 5; dr.line((X(d), Y(ylo), X(d), Y(ylo) + 5), fill='black'); dr.text((X(d) - 12, Y(ylo) + 8), '%.0f' % d, fill='black')
    dr.text((ox + m + 150, 32), 'As %d keV, 1e14; depth (A); preset arsenic_weak' % kev, fill='black')
    edges = np.arange(0.0, XMAX[kev] + 4000.0, BINW[kev]); c = 0.5 * (edges[:-1] + edges[1:])
    for name, geo in RUN.items():
        for tilt, rot in geo:
            x = np.load(os.path.join(here, 'runs', 'As%d_t%g_r%d_P_div0.25.npz' % (kev, tilt, rot)))['x']; h = np.histogram(x, edges)[0] * DOSE / (IONS * BINW[kev] * 1e-8)
            dr.line([(X(a), Y(np.log10(b))) for a, b in zip(c, h) if b > 0 and a <= XMAX[kev] and np.log10(b) >= ylo], fill=COL[name], width=2)
    for q in rows:
        if int(q[0]) == kev and not (q[1] == 't0' and q[5] == '1'):
            d, hw, L = 1e4 * float(q[3]), 1e4 * float(q[4]), float(q[2])
            dr.line((X(d - hw), Y(L), X(d + hw), Y(L)), fill=COL[q[1]], width=3); dr.ellipse((X(d) - 5, Y(L) - 5, X(d) + 5, Y(L) + 5), outline='black', width=2)
img.save(os.path.join(here, 'runs', 'profiles.png')); print('written runs/profiles.png')
