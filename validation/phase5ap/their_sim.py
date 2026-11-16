"""Phase 5ap investigation: the dissertation's OWN simulation (the step line) in Figs. 6.24 (img507, As 30 keV, 30 deg)
and 6.14 (img482, As 50 keV, 7 deg), read from the images: horizontal dark runs of 8 pixels or more inside the frame
(the circles and dotted connectors have none), legend excluded; one value per pixel column.  Same measures as as30.py.
usage: python validation/phase5ap/their_sim.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, os.path.join(here, '..', 'phase5a')); sys.path.insert(0, here)       # this folder's digitise.py first
import compare as M
import digitise as D
DATA = os.path.join(root, 'data', 'bohmayr1995')
logf = open(os.path.join(here, 'their_sim.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')


def centre70(x, y):
    L = y.max() + np.log10(0.7); idx = np.where(y >= L)[0]; i, j = idx[0], idx[-1]
    a = x[i] if i == 0 else x[i - 1] + (L - y[i - 1]) / (y[i] - y[i - 1]) * (x[i] - x[i - 1])
    b = x[j] if j == len(x) - 1 else x[j] + (y[j] - L) / (y[j] - y[j + 1]) * (x[j + 1] - x[j])
    return 0.5 * (a + b)


def measures(x, y):
    out = [centre70(x, y), 10 ** y.max()]
    for L in (1e19, 3e18):
        q = M.deepest_crossing(x, y, np.log10(L)); out.append(np.nan if q is None else q[0])
    return out


for name in ('As30', 'As50'):
    img, title, ((xa, xva), (xb, xvb)), ((ya, yva), (yb, yvb)), leg, shapes = D.FIGS[name]
    g, dark, (top, bot, left, right), ymaj, xmaj = D.figure(name)
    ti, bi, li, ri = int(top) + 3, int(bot) - 2, int(left) + 3, int(right) - 2
    cols = {}
    for r in range(ti, bi):
        for a, b in D.runs1d(dark[r, li:ri]):
            if b - a >= 8:
                for c in range(li + a, li + b):
                    if not (leg[0] <= c <= leg[1] and leg[2] <= r <= leg[3]):
                        cols.setdefault(c, []).append(r)
    xs = np.array(sorted(cols)); ys = np.array([np.mean(cols[c]) for c in xs])
    x = (xva + (xs - xa) / (xb - xa) * (xvb - xva)) * 1e4; y = yva + (ys - ya) / (yb - ya) * (yvb - yva)
    keep = x >= 100.0; x, y = x[keep], y[keep]
    d = np.loadtxt(os.path.join(DATA, name + '_sims.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]; d = d[d[:, 0] * 1e4 >= 100.0]
    s = measures(d[:, 0] * 1e4, d[:, 1]); m = measures(x, y)
    steps = np.count_nonzero(np.abs(np.diff(y)) > 0.01) + 1
    log('%s: step line read on %d pixel columns (%d steps), depth %.0f to %.0f A, integral %.3g cm^-2' % (name, len(x), steps, x.min(), x.max(), np.trapezoid(10 ** y, x * 1e-8)))
    log('   SIMS:                   centre of the top 30 %% %5.0f A | maximum %.2e | depth at 1e19 %5.0f | at 3e18 %5.0f' % tuple(s))
    log('   their simulation:       centre of the top 30 %% %5.0f A (%+.1f %%) | maximum %.2e (%+.0f %%) | depth at 1e19 %5.0f (%+.1f %%) | at 3e18 %5.0f (%+.1f %%)'
        % (m[0], 100 * (m[0] / s[0] - 1), m[1], 100 * (m[1] / s[1] - 1), m[2], 100 * (m[2] / s[2] - 1), m[3], 100 * (m[3] / s[3] - 1)))
