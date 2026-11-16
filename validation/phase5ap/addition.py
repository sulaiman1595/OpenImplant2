"""Phase 5ap, ADDITIONS after the result was seen (METRIC.md, "Additions"):
(1) depth origin of the SIMS axis: position of the profile maximum (centre of the region above 70 % of the maximum),
    simulated against measured, for the two readings (depth from the oxide surface / from the silicon surface);
(2) phosphorus 50 keV: IMSIL stopping with the default dose model, and with IMSIL's f_rec / N_sat and the default
    de-channeling rule, to separate what the preset 'phosphorus_imsil' gains from what.
Uses the cached runs of compare_bohmayr.py; two new runs.   usage: python validation/phase5ap/addition.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); DATA = os.path.join(root, 'data', 'bohmayr1995'); IONS = 102400; NG = 20; N_SI = 8.0 / C.A_SI ** 3 * 1e24
logf = open(os.path.join(here, 'addition.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def centre70(x, y):
    """centre of the region where the curve (x increasing, y = log10 C) is above 70 % of its maximum: mean of the first
    and last crossing, linear interpolation"""
    L = y.max() + np.log10(0.7); idx = np.where(y >= L)[0]; i, j = idx[0], idx[-1]
    a = x[i] if i == 0 else x[i - 1] + (L - y[i - 1]) / (y[i] - y[i - 1]) * (x[i] - x[i - 1])
    b = x[j] if j == len(x) - 1 else x[j] + (y[j] - L) / (y[j] - y[j + 1]) * (x[j + 1] - x[j])
    return 0.5 * (a + b)


log('(1) centre of the region above 70 % of the maximum (A); SIMS surface region below 100 A left out (surface transient)')
for name, setting, binw, dose, depth in (('B40', 'boron_imsil', 50.0, 5e13, 6000), ('P50', 'phosphorus_imsil', 50.0, 3e14, 6000), ('As50', 'arsenic_weak', 25.0, 1e14, 2500),
                                         ('As30', 'arsenic_weak', 25.0, 1e14, 1500)):
    d = np.loadtxt(os.path.join(DATA, name + '_sims.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]; d = d[d[:, 0] * 1e4 >= 100.0]
    s = centre70(d[:, 0] * 1e4, d[:, 1])
    z = np.load(os.path.join(RUNS, '%s__%s__tw0__ox100.npz' % (name, setting))); x, grp = z['x'], z['grp']
    edges = np.arange(0.0, depth + 500 + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx):
        h = np.histogram(xx, edges)[0].astype(float); h = np.convolve(h, np.ones(3) / 3, mode='same')
        with np.errstate(divide='ignore'):
            y = np.log10(h)
        y[~np.isfinite(y)] = -30.0
        return centre70(c, y)
    full = one(x); jk = np.array([one(x[grp != g]) for g in range(NG)]); err = np.sqrt((NG - 1) / NG * np.sum((jk - jk.mean()) ** 2))
    log('   %-5s %-17s SIMS %5.0f | simulated, depth from the oxide surface %5.0f +- %.0f (%+.1f %%) | from the silicon surface %5.0f (%+.1f %%)'
        % (name, setting, s, full, err, 100 * (full / s - 1), full - 100, 100 * ((full - 100) / s - 1)))

log(''); log('(2) P 50 keV, 3e14, 7 / 0, oxide 100 A: deviation in depth (%) at 1e19, 3e18, 1e18, 3e17, 1e17, 3e16')
lv = (1e19, 3e18, 1e18, 3e17, 1e17, 3e16); binw = 50.0; depth = 6000; dose = 3e14
d = np.loadtxt(os.path.join(DATA, 'P50_sims.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
sd = np.array([M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L))[0] for L in lv])
H = dict(stopping='hobler', hobler_table='imsil')
for label, fn, kw in (('default (srim, default dose model)', 'P50__default__tw0__ox100', None),
                      ('IMSIL stopping, default dose model', 'P50__add_stop__tw0__ox100', dict(H)),
                      ('IMSIL stopping, f_rec 0.8, N_sat = N_Si, default rule', 'P50__add_stop_frec__tw0__ox100', dict(H, f_rec=0.8, n_sat=N_SI)),
                      ("preset 'phosphorus_imsil' (the same with the weak rule)", 'P50__phosphorus_imsil__tw0__ox100', None)):
    f = os.path.join(RUNS, fn + '.npz')
    if not os.path.exists(f):
        t = time.time(); r = C.implant_si('P', 50, dose, tilt=7.0, twist=0.0, n_ions=IONS, depth=depth, oxide=100.0, **kw)
        ok = r.FIN[:, 4] == 0; np.savez_compressed(f, x=r.FIN[ok, 0], grp=(np.arange(len(r.FIN)) % NG)[ok]); print('   run %s: %.0f s' % (fn, time.time() - t), flush=True)
    z = np.load(f); x, grp = z['x'], z['grp']
    edges = np.arange(0.0, depth + 500 + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    def one(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * dose / (nn * binw * 1e-8))
        y[~np.isfinite(y)] = -30.0
        return np.array([(np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in lv])
    full = one(x, IONS); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)]); err = np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))
    full = np.array([q if np.isfinite(q) and np.count_nonzero(x >= q) >= 20 else np.nan for q in full])
    log('   %-58s ' % label + ' | '.join('    no tail' if not np.isfinite(q) else '%+5.1f +- %.1f' % (100 * (q / s - 1), 100 * e / s) for q, e, s in zip(full, err, sd)))
