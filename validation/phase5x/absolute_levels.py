"""Phase 5x, addition beyond METRIC.md (made after the result was seen): the metric's levels are relative to each
profile's own maximum, and a de-channelled profile has a higher maximum, which moves every level.  Here Part 2 is
redone at ABSOLUTE concentrations (valid because the SIMS curves integrate to 1e13 cm^-2 as stated): depth of the
deepest crossing of 3e17, 1e17, 3e16 cm^-3 (50 A bins, counts x 1e13 / (ions x bin width)), from the cached runs;
the simulated maximum is printed beside the SIMS maximum.  Also: the on-axis arsenic curves with a beam
divergence of 0.5 deg (srim, damage off), which Cai et al. do not state.
usage: python validation/phase5x/absolute_levels.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
DATA = os.path.join(root, 'data', 'cai1999'); RUNS = os.path.join(here, 'runs'); IONS = 102400; BIN = 50.0; NG = 20
AS = {'As 15 keV 0/0': ('fig5_sims_15keV', 15, 0, 0, 6000), 'As 50 keV 0/0': ('fig5_sims_50keV', 50, 0, 0, 12000), 'As 180 keV 0/0': ('fig5_sims_180keV', 180, 0, 0, 30000),
      'As 15 keV 8/30': ('fig6_sims_15keV', 15, 8, 30, 4000), 'As 100 keV 8/30': ('fig6_sims_100keV', 100, 8, 30, 8000)}
LEVELS = (3e17, 1e17, 3e16)
logf = open(os.path.join(here, 'absolute_levels.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def prof(x, n, depth):
    edges = np.arange(0.0, depth + 100 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * 1e13 / (n * BIN * 1e-8))
    y[~np.isfinite(y)] = -30.0
    return c, y


def levels(x, grp, depth):
    c, y = prof(x, IONS, depth); out = []
    for L in LEVELS:
        r = M.deepest_crossing(c, y, np.log10(L))
        if r is None or np.count_nonzero(x >= r[0]) < 20:
            out.append((np.nan, np.nan)); continue
        jk = []
        for g in range(NG):
            cg, yg = prof(x[grp != g], IONS * (NG - 1) / NG, depth); q = M.deepest_crossing(cg, yg, np.log10(L)); jk.append(np.nan if q is None else q[0])
        jk = np.array(jk); out.append((r[0], float(np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk)) ** 2)))))
    return y.max(), out


log('absolute levels %s cm^-3; depth (A) and error against SIMS; srim stopping, oxide 16 A' % ', '.join('%.0e' % L for L in LEVELS))
for curve, (csv, kev, tilt, twist, depth) in AS.items():
    d = np.loadtxt(os.path.join(DATA, csv + '.csv'), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]
    sd = [M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], np.log10(L)) for L in LEVELS]; sd = [np.nan if q is None else q[0] for q in sd]
    log('%s | SIMS maximum 10^%.2f | SIMS depth (A): %s' % (curve, d[:, 1].max(), ' '.join('%.0f' % q for q in sd)))
    rows = [('damage off', 'srim'), ('REF', 'srim_REF'), ('W', 'srim_W')]
    for label, name in rows:
        z = np.load(os.path.join(RUNS, '%s__%s__ox16.npz' % (csv, name))); ymax, lv = levels(z['x'], z['grp'], depth)
        log('   %-22s maximum 10^%.2f | ' % (label, ymax) + ' | '.join(('%6.0f +- %-3.0f (%+5.1f %%)' % (q, e, 100 * (q / s - 1))) if np.isfinite(q) else '%22s' % 'no tail' for (q, e), s in zip(lv, sd)))
    if tilt == 0:
        f = os.path.join(RUNS, '%s__srim_div0.5__ox16.npz' % csv)
        if os.path.exists(f):
            z = np.load(f); x, grp = z['x'], z['grp']
        else:
            r = C.implant_si('As', kev, 1e13, tilt=0, twist=0, n_ions=IONS, depth=depth, oxide=16.0, damage=False, divergence=0.5)
            ok = r.FIN[:, 4] == 0; x = r.FIN[ok, 0]; grp = (np.arange(len(r.FIN)) % NG)[ok]; np.savez_compressed(f, x=x, grp=grp)
        ymax, lv = levels(x, grp, depth)
        log('   %-22s maximum 10^%.2f | ' % ('damage off, div 0.5', ymax) + ' | '.join(('%6.0f +- %-3.0f (%+5.1f %%)' % (q, e, 100 * (q / s - 1))) if np.isfinite(q) else '%22s' % 'no tail' for (q, e), s in zip(lv, sd)))
