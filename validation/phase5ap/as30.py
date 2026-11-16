"""Phase 5ap, investigation (asked by the user): why As 30 keV at 30 deg tilt through 10 nm oxide comes out 10-14 % too
shallow (Bohmayr Fig. 6.24).  Diagnosis only, nothing fixed beforehand, nothing adopted.
 A. the amorphous (TRIM) engine on the same layered target: is the range short without any crystal?
 B. the crystal engine (preset arsenic_weak) with other oxides and tilts: what would it take?
Reported: centre of the region above 70 % of the maximum, the maximum, depth at 1e19 and 3e18 (deepest crossing).
usage: python validation/phase5ap/as30.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C, engine
from openimplant.validation import cases
RUNS = os.path.join(here, 'runs'); DATA = os.path.join(root, 'data', 'bohmayr1995'); IONS = 102400; BIN = 25.0
logf = open(os.path.join(here, 'as30.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def centre70(x, y):
    L = y.max() + np.log10(0.7); idx = np.where(y >= L)[0]; i, j = idx[0], idx[-1]
    a = x[i] if i == 0 else x[i - 1] + (L - y[i - 1]) / (y[i] - y[i - 1]) * (x[i] - x[i - 1])
    b = x[j] if j == len(x) - 1 else x[j] + (y[j] - L) / (y[j] - y[j + 1]) * (x[j + 1] - x[j])
    return 0.5 * (a + b)


def measures(x, y):
    out = [centre70(x, y), 10 ** y.max()]
    for L in (1e19, 3e18):
        q = M.deepest_crossing(x, y, np.log10(L)); out.append(np.nan if q is None else q[0])
    return np.array(out)


def profile(depths, dose, n):
    edges = np.arange(0.0, 2000 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    h = np.histogram(depths, edges)[0].astype(float); hs = np.convolve(h, np.ones(3) / 3, mode='same')
    with np.errstate(divide='ignore'):
        y = np.log10(h * dose / (n * BIN * 1e-8)); ys = np.log10(hs * dose / (n * BIN * 1e-8))
    y[~np.isfinite(y)] = -30.0; ys[~np.isfinite(ys)] = -30.0
    m = measures(c, y); m[0] = centre70(c, ys); m[1] = 10 ** ys.max()
    return m


def cached(tag, fn):
    f = os.path.join(RUNS, 'as30__%s.npz' % tag)
    if not os.path.exists(f):
        t = time.time(); x = fn(); np.savez_compressed(f, x=x); print('   run %s: %.0f s' % (tag, time.time() - t), flush=True)
    return np.load(f)['x']


def amorphous(kev, tilt, oxide):
    layers = ([('SiO2', float(oxide))] if oxide > 0 else []) + ['Si']
    ti = cases.trim_input('As', kev, layers, 1, tilt, 3000.0)
    r = engine.simulate(ti, n_ions=IONS)
    F = r.FIN
    return F[F[:, 4] == 0, 0]


def crystal(kev, tilt, oxide, **kw):
    r = C.implant_si('As', kev, 1e14, tilt=float(tilt), twist=0.0, n_ions=IONS, depth=1500 if kev == 30 else 2500, oxide=float(oxide), **kw)
    return r.FIN[r.FIN[:, 4] == 0, 0]


for name, kev, tilt in (('As30', 30, 30), ('As50', 50, 7)):
    d = np.loadtxt(os.path.join(DATA, name + '_sims.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]; d = d[d[:, 0] * 1e4 >= 100.0]
    s = measures(d[:, 0] * 1e4, d[:, 1])
    log(''); log('=== %s (As %d keV, 1e14, tilt %d, 10 nm oxide): centre of the top 30 %% (A) | maximum (cm^-3) | depth at 1e19 | at 3e18' % (name, kev, tilt))
    log('   %-52s %5.0f | %.2e | %5.0f | %5.0f' % ('SIMS (points beyond 100 A)', s[0], s[1], s[2], s[3]))
    rows = [('amorphous engine, oxide 100 A', 'am_%d_t%d_ox100' % (kev, tilt), lambda: amorphous(kev, tilt, 100)),
            ('crystal, arsenic_weak, oxide 100 A (nominal)', 'cr_%d_t%d_ox100' % (kev, tilt), lambda: crystal(kev, tilt, 100, preset='arsenic_weak')),
            ('crystal, no damage, oxide 100 A', 'cr_%d_t%d_ox100_nodmg' % (kev, tilt), lambda: crystal(kev, tilt, 100, damage=False))]
    if name == 'As30':
        rows += [('amorphous engine, oxide 50 A', 'am_30_t30_ox50', lambda: amorphous(30, 30, 50)),
                 ('amorphous engine, no oxide', 'am_30_t30_ox0', lambda: amorphous(30, 30, 0)),
                 ('amorphous engine, oxide 100 A, tilt 7', 'am_30_t7_ox100', lambda: amorphous(30, 7, 100)),
                 ('amorphous engine, oxide 100 A, tilt 0', 'am_30_t0_ox100', lambda: amorphous(30, 0, 100)),
                 ('crystal, arsenic_weak, oxide 50 A', 'cr_30_t30_ox50', lambda: crystal(30, 30, 50, preset='arsenic_weak')),
                 ('crystal, arsenic_weak, oxide 100 A, tilt 20', 'cr_30_t20_ox100', lambda: crystal(30, 20, 100, preset='arsenic_weak')),
                 ('crystal, arsenic_weak, oxide 100 A, tilt 7', 'cr_30_t7_ox100', lambda: crystal(30, 7, 100, preset='arsenic_weak'))]
    for label, tag, fn in rows:
        x = cached(tag, fn); m = profile(x, 1e14, IONS)
        log('   %-52s %5.0f (%+5.1f %%) | %.2e (%+3.0f %%) | %5.0f (%+5.1f %%) | %5.0f (%+5.1f %%)   [%.1f %% of the ions in the profile]'
            % (label, m[0], 100 * (m[0] / s[0] - 1), m[1], 100 * (m[1] / s[1] - 1), m[2], 100 * (m[2] / s[2] - 1), m[3], 100 * (m[3] / s[3] - 1), 100.0 * len(x) / IONS))
