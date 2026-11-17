"""Phase 5bk: pictures for inspection.  One panel per figure of Hobler et al. 1995: the digitised SIMS line (black) and the
simulated profile 'preset, damage' (colour: red 1e13, green 1e14, blue 1e15, purple 1e16; 50 A bins), each scaled to its
own maximum = the SIMS maximum (the comparison is relative to the own maximum).  Thin grey at 1e13: 'srim, no damage'.
-> profiles.png        usage: python validation/phase5bk/plot_hobler95.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
COL = {'1e13': (220, 0, 0), '1e14': (0, 150, 0), '1e15': (0, 0, 230), '1e16': (150, 0, 180)}
FIG = [('fig3', ('1e13', '1e14', '1e15')), ('fig4', ('1e13', '1e14', '1e15')), ('fig5', ('1e13', '1e14', '1e15')), ('fig6', ('1e13', '1e14', '1e15')), ('fig7', ('1e16',))]
TITLE = {'fig3': 'Fig. 3: [110], (110) wafer', 'fig4': 'Fig. 4: [100], (100) wafer', 'fig5': 'Fig. 5: (111) plane, tilt 10', 'fig6': 'Fig. 6: [211], tilt 30', 'fig7': 'Fig. 7: [110], 1e16'}
PW, PH, m = 640, 520, 55; img = Image.new('RGB', (2 * PW, 3 * PH), 'white'); dr = ImageDraw.Draw(img); xmax = 7000.0
edges = np.arange(0.0, 11050.0, 50.0); cen = 0.5 * (edges[:-1] + edges[1:])
for i, (fig, doses) in enumerate(FIG):
    ox, oy = PW * (i % 2), PH * (i // 2); ylo, yhi = (16.0, 20.5) if fig != 'fig7' else (17.0, 21.5)
    X = lambda d: ox + m + (PW - m - 15) * d / xmax
    Y = lambda L: oy + 25 + (PH - 25 - 40) * (yhi - L) / (yhi - ylo)
    dr.rectangle((X(0), Y(yhi), X(xmax), Y(ylo)), outline='black')
    for L in range(int(ylo), int(yhi) + 1):
        dr.line((X(0), Y(L), X(xmax), Y(L)), fill=(210, 210, 210)); dr.text((ox + 8, Y(L) - 6), '1e%d' % L, fill='black')
    for d in range(0, int(xmax) + 1, 1000):
        dr.line((X(d), Y(ylo), X(d), Y(ylo) + 5), fill='black'); dr.text((X(d) - 12, Y(ylo) + 8), '%d' % d, fill='black')
    dr.text((X(3300), Y(yhi) + 6), TITLE[fig] + '; depth (A)', fill='black')
    for dose in doses:
        a = np.loadtxt(os.path.join(root, 'data', 'hobler1995', '%s_%s.csv' % (fig, dose)), delimiter=',', skiprows=2); smax = a[:, 1].max()
        for tag, col, w in (('srim_nodamage', (150, 150, 150), 1), ('preset_damage', COL[dose], 2)):
            f = os.path.join(here, 'runs', '%s_%s_%s.npz' % (fig, dose, tag))
            if not os.path.exists(f): continue
            h = np.histogram(np.load(f)['x'], edges)[0].astype(float)
            with np.errstate(divide='ignore'):
                y = np.log10(h) - np.log10(h.max()) + smax
            pts = [(X(c), Y(v)) for c, v in zip(cen, y) if np.isfinite(v) and v >= ylo and c <= xmax]
            if len(pts) > 1: dr.line(pts, fill=col, width=w)
        pts = [(X(d * 1e4), Y(c)) for d, c in a[:, :2] if c >= ylo]
        dr.line(pts, fill='black', width=2)
img.save(os.path.join(here, 'profiles.png')); print('written profiles.png')
