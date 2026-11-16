"""Phase 5aj: overlays of the simulated profiles (nominal row: oxide 5 A, no divergence; cached runs) on the SIMS curves.
Writes sim_B.png and sim_As.png.   usage: python validation/phase5aj/plot_fzr.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
RUNS = os.path.join(here, 'runs'); DATA = os.path.join(root, 'data', 'posselt2005')
COL = {'REF': (31, 119, 180), 'W': (255, 127, 14), 'none': (44, 160, 44)}
W, H, X1 = 900, 620, 6000.0


def panel(name, curves, stop, y0, y1):
    im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    px = lambda x: 50 + x / X1 * (W - 70); py = lambda y: 20 + (y1 - y) / (y1 - y0) * (H - 50)
    dr.rectangle([px(0), py(y1), px(X1), py(y0)], outline='black')
    for xt in range(0, 6001, 1000):
        dr.line([px(xt), py(y0), px(xt), py(y0) - 5], fill='black'); dr.text((px(xt) - 10, py(y0) + 4), '%d nm' % (xt // 10), fill='black')
    for yt in range(int(y0), int(y1) + 1):
        dr.line([px(0), py(yt), px(X1), py(yt)], fill=(220, 220, 220)); dr.text((px(0) - 34, py(yt) - 5), '1e%d' % yt, fill='black')
    for stem, flu, ions, dmgs in curves:
        for dmg in dmgs:
            z = np.load(os.path.join(RUNS, '%s__%s__%s__ox5__div0__n%d.npz' % (stem, stop, dmg, ions)))
            edges = np.arange(0.0, 12600.0, 100.0); c = 0.5 * (edges[:-1] + edges[1:])
            with np.errstate(divide='ignore'):
                y = np.log10(np.histogram(z['x'], edges)[0] * flu / (ions * 100e-8))
            pts = [(px(a), py(max(b, y0))) for a, b in zip(c, y) if a <= X1]; dr.line(pts, fill=COL[dmg], width=2)
        s = np.loadtxt(os.path.join(DATA, stem + '_sims.csv'), delimiter=',', skiprows=2)
        for a, b in zip(s[:, 0] * 10, s[:, 1]):
            if y0 <= b <= y1:
                dr.ellipse([px(a) - 2, py(b) - 2, px(a) + 2, py(b) + 2], fill='black')
    for j, (k, col) in enumerate(COL.items()):
        dr.text((px(4300), py(y1) + 8 + 13 * j), {'REF': 'default dose model', 'W': 'weak rule', 'none': 'no damage'}[k], fill=col)
    dr.text((px(300), py(y1) + 6), name + '; black: SIMS', fill='black'); im.save(os.path.join(here, 'sim_%s.png' % name.split()[0]))


panel('B 35 keV [001], preset, oxide 5 A', [('fig1a_B35_2.3e13', 2.3e13, 102400, ('REF',)), ('fig1a_B35_5.6e15', 5.6e15, 1638400, ('REF', 'W'))], 'preset', 16, 21)
panel('As 50 keV [001], srim, oxide 5 A', [('fig1c_As50_8.1e10', 8.1e10, 102400, ('REF',)), ('fig1c_As50_1.2e12', 1.2e12, 102400, ('REF', 'none')), ('fig1c_As50_1.2e13', 1.2e13, 102400, ('REF', 'W', 'none')),
                                           ('fig2a_As50_1.3e14', 1.3e14, 409600, ('REF', 'W'))], 'srim', 14, 20)
