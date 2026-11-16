"""Phase 5aq: range against tilt angle, amorphous engine against the SIMS tables of Claudio's thesis (Surrey 2004,
Tables 6-7 and 6-11, pre-amorphised wafers), as fixed in validation/phase5aq/METRIC.md.
usage: python validation/phase5aq/tilt_range.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import engine
from openimplant.validation import cases
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True); IONS = 102400; NG = 20; BIN = 10.0
TILTS = (0, 15, 30, 45, 60)
DATA = {'Sb 70 keV': ('Sb', 70, (38.0, 35.8, 31.9, 25.3, 16.6)), 'B 10 keV': ('B', 10, (41.7, 39.8, 33.5, 28.0, 17.5))}      # R_p (nm), Tables 6-7, 6-11, a-Si rows
logf = open(os.path.join(here, 'tilt_range.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(ion, kev, tilt):
    f = os.path.join(RUNS, '%s_%d_t%d.npz' % (ion, kev, tilt))
    if not os.path.exists(f):
        t = time.time(); ti = cases.trim_input(ion, kev, ['Si'], 1, tilt, 5000.0)
        F = engine.simulate(ti, n_ions=IONS).FIN; np.savez_compressed(f, x=F[:, 0], flag=F[:, 4]); print('   run %s %d keV tilt %d: %.0f s' % (ion, kev, tilt, time.time() - t), flush=True)
    z = np.load(f); return z['x'], z['flag']


def centre70(x):
    edges = np.arange(0.0, 5000.0 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    h = np.convolve(np.histogram(x, edges)[0].astype(float), np.ones(3) / 3, mode='same')
    L = 0.7 * h.max(); idx = np.where(h >= L)[0]; i, j = idx[0], idx[-1]
    a = c[i] if i == 0 else c[i - 1] + (L - h[i - 1]) / (h[i] - h[i - 1]) * (c[i] - c[i - 1])
    b = c[j] + (h[j] - L) / (h[j] - h[j + 1]) * (c[j + 1] - c[j])
    return 0.5 * (a + b)


def jk(fn, x):
    g = np.arange(len(x)) % NG; full = fn(x); v = np.array([fn(x[g != k]) for k in range(NG)])
    return full, float(np.sqrt((NG - 1) / NG * np.sum((v - v.mean()) ** 2)))


verdict = []
log('Phase 5aq: range against tilt, amorphous engine, %d ions; measured R_p from SIMS (Claudio 2004, pre-amorphised wafers)' % IONS)
for name, (ion, kev, meas) in DATA.items():
    log(''); log('=== %s into silicon' % name)
    sim = {}
    for tilt in TILTS:
        x, flag = run(ion, kev, tilt); st = x[flag == 0]
        sim[tilt] = (jk(np.mean, st), jk(centre70, st), 1.0 - len(st) / len(x))
    m0, p0 = sim[0][0][0], sim[0][1][0]
    log('   tilt 0: measured R_p %.1f nm | simulated mean depth %.1f +- %.1f nm (%+.1f %%) | simulated maximum %.1f +- %.1f nm (%+.1f %%)'
        % (meas[0], m0 / 10, sim[0][0][1] / 10, 100 * (m0 / 10 / meas[0] - 1), p0 / 10, sim[0][1][1] / 10, 100 * (p0 / 10 / meas[0] - 1)))
    log('   tilt | measured R_p, ratio to tilt 0 | simulated mean, ratio (deviation of the ratio) | simulated maximum, ratio (deviation) | cos(tilt) | ions not stopped')
    for k, tilt in enumerate(TILTS[1:], 1):
        (m, em), (p, ep), refl = sim[tilt]; rm = meas[k] / meas[0]; r1 = m / m0; r2 = p / p0
        ok = abs(r1 / rm - 1) <= 0.05 or abs(r2 / rm - 1) <= 0.05
        if tilt <= 45:
            verdict.append((name, tilt, ok))
        log('   %4d | %5.1f nm, %.3f | %5.1f nm, %.3f (%+5.1f %%) | %5.1f nm, %.3f (%+5.1f %%) | %.3f | %.1f %%%s'
            % (tilt, meas[k], rm, m / 10, r1, 100 * (r1 / rm - 1), p / 10, r2, 100 * (r2 / rm - 1), np.cos(np.deg2rad(tilt)), 100 * refl, '' if tilt > 45 else ('   agrees' if ok else '   DOES NOT AGREE')))
log(''); log('TILT SCALING (15, 30, 45 deg; within 5 %% with either definition): %s' % ('AGREES for both ions at every tilt' if all(o for _, _, o in verdict)
                                                                                         else 'does not agree at: ' + ', '.join('%s %d deg' % (n, t) for n, t, o in verdict if not o)))
