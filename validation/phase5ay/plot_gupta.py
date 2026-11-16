"""Phase 5ay: picture for inspection.  Simulated boron profiles (setting V: model A; thick = 0/0, thin = 8/30) and the SIMS
crossings read from Gupta 1992 Fig. 3(a) (circles 0/0, squares 8/30; bars = half width).  Red 8e15 (1,638,400 ions),
green 1e14, blue 1e13 (102,400 ions).  -> runs/profiles.png        usage: python validation/phase5ay/plot_gupta.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
COL = {'8e15': (220, 0, 0), '1e14': (0, 150, 0), '1e13': (0, 0, 230)}; DOSE = {'8e15': 8e15, '1e14': 1e14, '1e13': 1e13}
W, H, m = 900, 640, 70; img = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(img); xmax = 2500.0; ylo, yhi = 16.0, 21.6
X = lambda d: m + (W - m - 20) * d / xmax
Y = lambda L: 25 + (H - 25 - 45) * (yhi - L) / (yhi - ylo)
dr.rectangle((X(0), Y(yhi), X(xmax), Y(ylo)), outline='black')
for L in range(16, 22):
    dr.line((X(0), Y(L), X(xmax), Y(L)), fill=(200, 200, 200)); dr.text((10, Y(L) - 6), '1e%d' % L, fill='black')
for d in range(0, int(xmax) + 1, 500):
    dr.line((X(d), Y(ylo), X(d), Y(ylo) + 5), fill='black'); dr.text((X(d) - 12, Y(ylo) + 8), '%d' % d, fill='black')
dr.text((X(1300), Y(21.3)), 'BF2 35 keV; depth (A); lines: simulation (model A)', fill='black')
edges = np.arange(0.0, 4525.0, 25.0); c = 0.5 * (edges[:-1] + edges[1:])
for dose in DOSE:
    for tilt, rot in ((0, 0), (8, 30)):
        tag, n = ('_16x', 1638400) if dose == '8e15' else ('', 102400)
        x = np.load(os.path.join(here, 'runs', 'BF2_35_%s_t%d_r%d_V%s.npz' % (dose, tilt, rot, tag)))['x']
        h = np.histogram(x, edges)[0] * DOSE[dose] / (n * 25e-8)
        pts = [(X(a), Y(np.log10(b))) for a, b in zip(c, h) if b > 0 and a <= xmax and np.log10(b) >= ylo]
        dr.line(pts, fill=COL[dose], width=3 if tilt == 0 else 1)
for l in open(os.path.join(root, 'data', 'gupta1992', 'fig3a_crossings.csv')):
    q = l.strip().split(',')
    if l.startswith('#') or q[0] == 'dose':
        continue
    d, hw, L = float(q[4]), float(q[5]), float(q[3]); col = COL[q[0]]
    dr.line((X(d - hw), Y(L), X(d + hw), Y(L)), fill=col, width=3)
    (dr.ellipse if q[1] == '0' else dr.rectangle)((X(d) - 6, Y(L) - 6, X(d) + 6, Y(L) + 6), outline='black', width=2)
img.save(os.path.join(here, 'runs', 'profiles.png')); print('written runs/profiles.png')
